
from __future__ import annotations
import copy
from result import Result, Ok, Err
from toolchain.nodes.feature_node import FeatureArgsNode, FeatureNode, FeatureNodeList, FeatureRuleNodeList, FeatureStrList, InvalidExtends, MissingFeature, ValidationError, resolve_extends_feature_list
from toolchain.nodes.linker_nodes import LinkerNode, LinkerSpecificOverrideNode, LinkersOverrideNode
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
        feature-list:
          - name: ASAN
            linkers: # LinkersOverrideNode
              ld:
                enable-features: []
      ...
    """
    def __init__(self, name : str):
        self.name = name
        self.linker_overrides = LinkersOverrideNode()
        self.flags = StrList()
        self.features = FeatureStrList ()
        self.defines = StrList()
        self.feature_list = CompilerFeatureNodeList()
        self.feature_rule_list = FeatureRuleNodeList()

    def __eq__(self, other):
        if not isinstance(other, CompilerSpecificOverrideNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)

    def get_linker_specific_override(self, name: str) -> LinkerSpecificOverrideNode:
        return self.linker_overrides.get_linker_specific_override(name)
    
    def resolve_feature_dependencies(self, compiler : CompilerNode) -> Result[FeatureStrList, ValidationError]:
        assert self.name == compiler.name

        result = FeatureStrList()
        pending = list(self.features.values)

        while pending:
            feature_name = pending.pop()
            if feature_name in result.values:
                continue  # already resolved (also protects against cycles)

            # Find the feature in the compiler
            feature = compiler.feature_list.get_by_name(feature_name)
            if not feature:
                return Err(MissingFeature(feature_name, compiler.name))

            # Add this feature
            result.values.add(feature_name)

            # Queue its dependencies, they may bring their own
            pending.extend(feature.features.values)

        return Ok(result)
    
    def resolve_extends(self, parent: CompilerSpecificOverrideNode | None, compiler_feature_rules: FeatureRuleNodeList, linkers : dict[str, LinkerNode]) -> Result[CompilerSpecificOverrideNode, ValidationError]:
        # Only compiler with same name can be extended, otherwise it's an error
        if parent:
            if(self.name != parent.name):
                return Err(InvalidExtends(self.name, parent.name))

        result = CompilerSpecificOverrideNode(self.name)

        # Extends flags
        parent_flags = parent.flags if parent else StrList()
        result.flags = resolve_extends_str_list(self.flags, parent_flags)
        
        # Extends features
        parent_features = parent.features if parent else FeatureStrList()
        match resolve_extends_feature_list(self.features,parent_features, compiler_feature_rules):
            case Err() as err:
                return err
            case Ok(feature_list):
                result.features = feature_list

        # Extends defines
        parent_defines = parent.defines if parent else StrList()
        result.defines = resolve_extends_str_list(self.defines, parent_defines)

        # Extends the linker overrides, using the parent if available
        match self.linker_overrides.resolve_extends(parent.linker_overrides if parent else None, linkers):
            case Err() as err:
                return err
            case Ok(value):
                result.linker_overrides = value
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

    def get_compiler_specific_override(self, compiler_name: str, compilers: dict[str, CompilerNode]) -> CompilerSpecificOverrideNode:
        # Return the specific override if it exists
        specific_override = self.compiler_overrides.get(compiler_name)
        if specific_override:
            return specific_override

        # If we don't have the specific find one of the parent
        compiler = compilers.get(compiler_name)
        while compiler:
            if compiler.extends:
                specific_override = self.compiler_overrides.get(compiler.extends)
                if specific_override:
                    return specific_override
                compiler = compilers.get(compiler.extends)
            
        # We don't have any compiler with this name or a parent
        # Return a copy of the common_compiler with the name set
        # We apply the common configuration for all compiler if we don't find it
        common = copy.deepcopy(self.common_compiler)
        common.name = compiler_name
        return common

    def get_linker_specific_override(self, compiler_name: str, linker_name: str, compilers: dict[str, CompilerNode]) -> LinkerSpecificOverrideNode:
        compiler_override = self.get_compiler_specific_override(compiler_name, compilers)
        return compiler_override.get_linker_specific_override(linker_name)
    
    def resolve_extends(self, parent: CompilersOverrideNode | None,  compilers : dict[str, CompilerNode], linkers : dict[str, LinkerNode]) -> Result[CompilersOverrideNode, ValidationError]:
        result = CompilersOverrideNode()
        
        def merge_str_list_with_parent(own: StrList, common: StrList, parent: StrList) -> StrList:
            # Si le common ou la liste elle-même est en override, on ignore le parent
            base = common if (common.override or own.override) else resolve_extends_str_list(common, parent)
            return resolve_extends_str_list(own, base)


        def merge_feature_str_list_with_parent(
            own: FeatureStrList, common: FeatureStrList, parent: FeatureStrList, rules: FeatureRuleNodeList
        ) -> Result[FeatureStrList, ValidationError]:
            if common.override or own.override:
                return resolve_extends_feature_list(own, common, rules)

            match resolve_extends_feature_list(common, parent, rules):
                case Err() as err:
                    return err
                case Ok(base):
                    return resolve_extends_feature_list(own, base, rules)
                
        def feature_rules_for(name: str) -> FeatureRuleNodeList:
            rules = compilers.get(name)
            return rules.feature_rule_list if rules else FeatureRuleNodeList()

        # Applique d'abord les extends du common, pour que les overrides spécifiques
        # soient résolus sur une base déjà nettoyée.
        match self.common_compiler.resolve_extends(None, FeatureRuleNodeList(), linkers):
            case Err() as err:
                return err
            case Ok(value):
                common : CompilerSpecificOverrideNode = value

        if parent:
            # Overrides merge avec self + parent
            for name, override in self.compiler_overrides.items():
                # Si l'override est présent dans le parent, on merge avec le parent
                # Sinon on merge avec le common du parent
                parent_override = parent.compiler_overrides.get(name)
                parent_source = parent_override or parent.common_compiler  

                result_override = CompilerSpecificOverrideNode(name)
                # Merge flags
                result_override.flags = merge_str_list_with_parent(override.flags, common.flags, parent_source.flags or parent.common_compiler.flags)

                # Merge features
                match merge_feature_str_list_with_parent(
                    override.features, common.features,
                    parent_source.features or parent.common_compiler.features,
                    feature_rules_for(name),
                ):
                    case Err() as err:
                        return err
                    case Ok(feature_list):
                        result_override.features = feature_list
                # Merge defines
                result_override.defines = merge_str_list_with_parent(override.defines, common.defines, parent_source.defines or parent.common_compiler.defines)

                # Merge linker overrides
                match override.linker_overrides.resolve_extends(parent_override.linker_overrides if parent_override else None, linkers):
                    case Err() as err:
                        return err
                    case Ok(value):
                        result_override.linker_overrides = value
                
                result.compiler_overrides[name] = result_override

            # Overrides du parent absents de self
            for name, parent_override in parent.compiler_overrides.items():
                # Si l'override est déjà présent dans self, on l'a déjà traité dans la boucle précédente
                if name in self.compiler_overrides:
                    continue
                    
                result_override = CompilerSpecificOverrideNode(name)
                
                # Merge flags, on garde les flags supprimés du parent
                result_override.flags = merge_str_list_with_parent(result_override.flags, common.flags, parent_override.flags)
                result_override.flags.remove_modifiers = copy.deepcopy(parent_override.flags.remove_modifiers)

                # Merge features, on garde les features supprimées du parent
                match merge_feature_str_list_with_parent(
                    result_override.features, common.features, parent_override.features, feature_rules_for(name)
                ):
                    case Err() as err:
                        return err
                    case Ok(feature_list):
                        result_override.features = feature_list
                        result_override.features.remove_modifiers = copy.deepcopy(parent_override.features.remove_modifiers)

                # Merge defines, on garde les defines supprimés du parent
                result_override.defines = merge_str_list_with_parent(result_override.defines, common.defines, parent_override.defines)
                result_override.defines.remove_modifiers = copy.deepcopy(parent_override.defines.remove_modifiers)

                # Merge linker overrides
                match result_override.linker_overrides.resolve_extends(parent_override.linker_overrides, linkers):
                    case Err() as err:
                        return err
                    case Ok(value):
                        result_override.linker_overrides = value

                result.compiler_overrides[name] = result_override
        else:
            for name, override in self.compiler_overrides.items():
                result_override = CompilerSpecificOverrideNode(name)

                # Merge flags avec le common, en ignorant le parent car il n'y en a pas
                result_override.flags = resolve_extends_str_list(override.flags, common.flags)

                # Merge features avec le common, en ignorant le parent car il n'y en a pas
                match resolve_extends_feature_list(override.features, common.features, feature_rules_for(name)):
                    case Err() as err:
                        return err
                    case Ok(feature_list):
                        result_override.features = feature_list

                # Merge defines avec le common, en ignorant le parent car il n'y en a pas
                result_override.defines = resolve_extends_str_list(override.defines, common.defines)

                # Merge linker overrides
                match override.linker_overrides.resolve_extends(None, linkers):
                    case Err() as err:
                        return err
                    case Ok(value):
                        result_override.linker_overrides = value

                result.compiler_overrides[name] = result_override

        # Résolution du common
        match self.common_compiler.resolve_extends(
            parent.common_compiler if parent else None, FeatureRuleNodeList(),
            linkers
        ):
            case Err() as err:
                return err
            case Ok(value):
                result.common_compiler = value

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