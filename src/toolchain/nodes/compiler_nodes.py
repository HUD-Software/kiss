
from __future__ import annotations
import copy
from result import Result, Ok, Err
from toolchain.nodes.feature_node import FeatureArgsNode, FeatureNode, FeatureNodeList, FeatureRuleNodeList, FeatureStrList, InvalidExtends, ValidationError, resolve_extends_feature_list
from toolchain.nodes.linker_nodes import LinkerNode, LinkersOverrideNode
from toolchain.nodes.property import StrList, resolve_extends_str_list

class CompilerNode:
    """Represents a compiler definition in compilers.yaml.

    A compiler node can be abstract (base template, e.g. 'msvc-compiler') or concrete
    (e.g. 'cl', 'clangcl'). Concrete compilers can extend an abstract one via 'extends',
    inheriting its features and feature-rules while adding or overriding their own.

    Key attributes:
    - supported_linkers: list of linker names compatible with this compiler
    - default_linker: preferred linker when multiple supported linkers are available
    - is_abstract: if True, this node is a base template and cannot be used directly
    - features: compiler flags grouped by named capability (e.g. OPT_LEVEL_2, ASAN)
    - feature_rules: constraints between features (only-one and incompatible)

    Features can cascade to the linker layer via their 'linkers' sub-key,
    enabling linker-specific features when a given compiler feature is activated.
    """
    def __init__(self, name : str):
        self.name = name
        self.is_abstract = False
        self.extends = None
        self.supported_linkers = StrList()
        self.default_linker = None
        self.feature_list = CompilerFeatureNodeList()
        self.feature_rule_list = FeatureRuleNodeList()
    
    def __eq__(self, other):
        if not isinstance(other, CompilerNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)

    def resolve_extends(self, parent: CompilerNode, linkers: dict[str, LinkerNode]) -> Result[CompilerNode, ValidationError]:
        result = CompilerNode(self.name)
        result.is_abstract = self.is_abstract
        result.extends = self.extends   
        result.supported_linkers = resolve_extends_str_list(self.supported_linkers, parent.supported_linkers if parent else StrList())
        result.default_linker = self.default_linker

        if not parent:
            result.feature_rule_list = self.feature_rule_list.resolve_extends(FeatureRuleNodeList())
            match self.feature_list.resolve_extends(FeatureNodeList(), linkers, result.feature_rule_list):
                case Err() as err:
                    return err
                case Ok(feature_list):
                    result.feature_list = feature_list
        else:
            result.feature_rule_list = self.feature_rule_list.resolve_extends(parent.feature_rule_list)
            match self.feature_list.resolve_extends(parent.feature_list, linkers, result.feature_rule_list):
                case Err() as err:
                    return err
                case Ok(feature_list):
                    result.feature_list = feature_list
        return Ok(result)

class CompilerSpecificOverrideNode:
    """Represents a per-compiler override inside a 'compilers:' node.

    compilers:
      gcc : # CompilerSpecificOverrideNode
        enable-features: []
        defines: []
        features:
          - name: ASAN
            linkers:
      ...
    """
    def __init__(self, name : str):
        self.name = name
        self.linker_overrides = LinkersOverrideNode()
        self.flags = StrList()
        self.features = FeatureStrList ()
        self.defines = StrList()

    def __eq__(self, other):
        if not isinstance(other, CompilerSpecificOverrideNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)
    
    def resolve_extends(self, parent: CompilerSpecificOverrideNode | None, compiler_feature_rules: FeatureRuleNodeList, linkers : dict[str, LinkerNode]) -> Result[CompilerSpecificOverrideNode, ValidationError]:
        if parent:
            if(self.name != parent.name):
                return Err(InvalidExtends(self.name, parent.name))

        parent_flags = parent.flags if parent else StrList()
        parent_features = parent.features if parent else FeatureStrList()
        parent_defines = parent.defines if parent else StrList()

        result = CompilerSpecificOverrideNode(self.name)
        result.flags = resolve_extends_str_list(self.flags, parent_flags)
        match resolve_extends_feature_list(self.features,parent_features, compiler_feature_rules):
            case Err() as err:
                return err
            case Ok(feature_list):
                result.features = feature_list
        result.defines = resolve_extends_str_list(self.defines, parent_defines)
        result.linker_overrides = self.linker_overrides.resolve_extends(parent, linkers)
        return Ok(result)
        
class CompilersOverrideNode:
    """Represents the 'compilers:' block.
    Contains global enable-features + per-compiler overrides 'CompilerSpecificOverrideNode' nodes.

    compilers: # CompilersOverrideNode
      gcc : 
        enable-features: []
        defines: []
      ...
    """
    def __init__(self):
      self.common_compiler = CompilerSpecificOverrideNode("")
      self.compiler_overrides = dict[str, CompilerSpecificOverrideNode]()

    def resolve_extends(self, parent: CompilersOverrideNode | None,  compilers : dict[str, CompilerNode], linkers : dict[str, LinkerNode]) -> Result[CompilersOverrideNode, ValidationError]:
        result = CompilersOverrideNode()
        
        # Apply all extends modifiers of the common part first, so that the linker-specific
        # overrides (LinkerSpecificOverrideNode) are then resolved against an already-cleaned base.
        # Ingore compiler feature rule for now, the check will be done when we will merge common with childs
        match self.common_compiler.resolve_extends(None, FeatureRuleNodeList(), linkers):
            case Err() as err:
                return err
            case Ok(value):
                self_common_compiler_remove_applied = value

        if parent:
            def merge_str_list_with_parent(self_str_list: StrList, self_common_str_list: StrList, parent_str_list: StrList):
                # If self common or self str list override ignore parent
                # Merge list the common
                override = self_common_str_list.override or self_str_list.override
                # If common list don't have values we merge with parent
                base = self_common_str_list if override else resolve_extends_str_list(self_common_str_list, parent_str_list)
                return resolve_extends_str_list(self_str_list, base)
                
            def merge_feature_str_list_with_parent(self_feature_str_list: FeatureStrList, self_common_feature_str_list: FeatureStrList, parent_feature_str_list: FeatureStrList, feature_rules: FeatureRuleNodeList) -> Result[FeatureStrList, ValidationError]:
                # If self common or self feature str list override ignore parent
                # Merge list the common
                if self_common_feature_str_list.override or self_feature_str_list.override:
                    base = self_common_feature_str_list
                # If common list don't have values we merge with parent
                else:
                    match resolve_extends_feature_list(self_common_feature_str_list, parent_feature_str_list, feature_rules):
                        case Err() as err:
                            return err
                        case Ok(value):
                            base = value
                return resolve_extends_feature_list(self_feature_str_list, base, feature_rules)
                        
            # Merge all self compiler override with common and parent
            for compiler_override_name, compiler_override in self.compiler_overrides.items():
                result_override = CompilerSpecificOverrideNode(compiler_override_name)
                parent_compiler_override = parent.compiler_overrides.get(compiler_override_name)

                # Merge flags
                # If the parent have a specific compiler, merge with it else merge with common
                parent_compiler_flags = (parent_compiler_override.flags if parent_compiler_override else None) or parent.common_compiler.flags
                result_override.flags = merge_str_list_with_parent(compiler_override.flags, self_common_compiler_remove_applied.flags, parent_compiler_flags)

                # Merge defines
                # If the parent have a specific compiler, merge with it else merge with common
                parent_compiler_defines = (parent_compiler_override.defines if parent_compiler_override else None) or parent.common_compiler.defines
                result_override.defines = merge_str_list_with_parent(compiler_override.defines, self_common_compiler_remove_applied.defines, parent_compiler_defines)

                # Merge features
                parent_compiler_features = (parent_compiler_override.features if parent_compiler_override else None) or parent.common_compiler.features
                compiler_feature_rules = rules.feature_rule_list if (rules := compilers.get(compiler_override_name)) else FeatureRuleNodeList()
                match merge_feature_str_list_with_parent(compiler_override.features, self_common_compiler_remove_applied.features, parent_compiler_features, compiler_feature_rules):
                    case Err() as err:
                        return err
                    case Ok(feature_list):
                            result_override.features = feature_list

                result.compiler_overrides[compiler_override_name] = result_override
                
            # Copy all parent compiler override that are not in self
            for compiler_override_name, parent_compiler_override in parent.compiler_overrides.items():
                if compiler_override_name not in self.compiler_overrides:
                    result_override = CompilerSpecificOverrideNode(compiler_override_name)
                    result_override.flags.remove_modifiers = copy.deepcopy(parent_compiler_override.flags.remove_modifiers)
                    result_override.features.remove_modifiers = copy.deepcopy(parent_compiler_override.features.remove_modifiers)
    
                    # Extends flags
                    extended_common_flags = resolve_extends_str_list(self_common_compiler_remove_applied.flags, parent_compiler_override.flags)
                    result_override.flags = resolve_extends_str_list(result_override.flags, extended_common_flags)

                    # Extends defines
                    extended_common_defines = resolve_extends_str_list(self_common_compiler_remove_applied.defines, parent_compiler_override.defines)
                    result_override.defines = resolve_extends_str_list(result_override.defines, extended_common_defines)
                    
                    # Extends features
                    compiler_feature_rules = rules.feature_rule_list if (rules := compilers.get(compiler_override_name)) else FeatureRuleNodeList()
                    match resolve_extends_feature_list(self_common_compiler_remove_applied.features, parent_compiler_override.features, compiler_feature_rules):
                        case Err() as err:
                            return err
                        case Ok(feature_list):
                            match resolve_extends_feature_list(result_override.features, feature_list, compiler_feature_rules):
                                case Err() as err:
                                    return err
                                case Ok(feature_list):
                                    result_override.features = feature_list
                    result.compiler_overrides[compiler_override_name] = result_override
        else:
            for compiler_override_name, compiler_override in self.compiler_overrides.items():
                result_override = CompilerSpecificOverrideNode(compiler_override_name)

                # Remove flags specified in common if no value is specified in compiler override
                result_override.flags = resolve_extends_str_list(compiler_override.flags, self_common_compiler_remove_applied.flags)    

                # Remove defines specified in common if no value is specified in compiler override
                result_override.defines = resolve_extends_str_list(compiler_override.defines, self_common_compiler_remove_applied.defines)         

                # Remove features specified in common if no value is specified in compiler override
                compiler_feature_rules = rules.feature_rule_list if (rules := compilers.get(compiler_override_name)) else FeatureRuleNodeList()
                match resolve_extends_feature_list(compiler_override.features, self_common_compiler_remove_applied.features, compiler_feature_rules):
                    case Err() as err:
                        return err
                    case Ok(feature_list):
                        result_override.features = feature_list

                result.compiler_overrides[compiler_override_name] = result_override

        result.common_compiler = self_common_compiler_remove_applied
        return Ok(result)
    
class CompilerFeatureNodeList:
    """Represents the 'features:' block."""
    def __init__(self):
        self._features : set[CompilerFeatureNode] = set()
    
    def is_empty(self) -> bool:
        return not self._features
    
    @property
    def features(self) -> set[CompilerFeatureNode]:
        return self._features
    
    def add_feature(self, feature : CompilerFeatureNode):
        self._features.add(feature)
    
    def get_by_name(self, name: str) -> CompilerFeatureNode | None:
        for rule in self._features:
            if rule.name == name:
                return rule
        return None

    def resolve_extends(self, parent: CompilerFeatureNodeList, linkers: dict[str, LinkerNode], feature_rules: FeatureRuleNodeList) -> Result[CompilerFeatureNodeList, ValidationError]:
        result = CompilerFeatureNodeList()
        parent_features = parent.features if parent else set()
        self_by_name = {r.name: r for r in self.features}
        parent_by_name = {r.name: r for r in parent_features}

        for name in self_by_name.keys() | parent_by_name.keys():
            self_feature = self_by_name.get(name)
            parent_feature = parent_by_name.get(name)

            if self_feature:
                # In the case the feature exist in child
                # We extends the child with the parent feature
                # if the parent feature doesn't exist, feature resolve_extends handle this case
                match self_feature.resolve_extends(parent_feature, linkers, feature_rules):
                    case Err() as err:
                        return err
                    case Ok(feature):
                       result.add_feature(feature)

            elif parent_feature:
                # In the case the feature exist only in child
                # We create a new FeatureNode with the same name and description as the parent feature
                # Then we resolve the extends with the parent feature
                # This is to ensure that the child feature inherits the name and description from the parent feature
                # keeping same behavior as before, but without marking flags and features as override if not present in the childn the child
                self_feature = CompilerFeatureNode(parent_feature.name)
                self_feature.description = parent_feature.description
                match self_feature.resolve_extends(parent_feature, linkers, feature_rules):
                    case Err() as err:
                        return err
                    case Ok(feature):
                        result.add_feature(feature)
        return Ok(result)
    

class CompilerFeatureNode:
    def __init__(self, name: str):
        self.feature_node = FeatureNode(name)
        self.defines = StrList()
        self.linkers = LinkersOverrideNode()

    # --- Accesseurs délégués à FeatureNode ---
    @property
    def name(self) -> str:
        return self.feature_node.name

    @name.setter
    def name(self, value: str) -> None:
        self.feature_node.name = value

    @property
    def description(self) -> str:
        return self.feature_node.description

    @description.setter
    def description(self, value: str) -> None:
        self.feature_node.description = value

    @property
    def flags(self) -> StrList:
        return self.feature_node.flags

    @flags.setter
    def flags(self, value: StrList) -> None:
        self.feature_node.flags = value
    
    @property
    def features(self) -> FeatureStrList:
        return self.feature_node.features

    @features.setter
    def features(self, value: FeatureStrList) -> None:
        self.feature_node.features = value

    @property
    def args(self) -> FeatureArgsNode | None:
        return self.feature_node.args

    @args.setter
    def args(self, value: FeatureArgsNode | None) -> None:
        self.feature_node.args = value

    def resolve_extends(
        self,
        parent: "CompilerFeatureNode | None",
        linkers : dict[str, LinkerNode],
        feature_rules: FeatureRuleNodeList,
    ) -> Result["CompilerFeatureNode", ValidationError]:
        parent_feature = parent.feature_node if parent is not None else None
        match self.feature_node.resolve_extends(parent_feature, feature_rules):
            case Err() as err:
                return err
            case Ok(value):
                resolved_feature = value

        parent_linkers = parent.linkers if parent is not None else None
        match self.linkers.resolve_extends(parent_linkers, linkers): 
            case Err() as err:
                return err
            case Ok(value):
                resolved_linkers = value

        result = CompilerFeatureNode(self.name)
        result.feature_node = resolved_feature
        result.defines = resolve_extends_str_list(self.defines, parent.defines if parent else StrList())
        result.linkers = resolved_linkers
        return Ok(result)