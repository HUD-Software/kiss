from __future__ import annotations
import copy
from result import Err, Ok, Result
from toolchain.nodes.feature_node import FeatureNodeList, FeatureRuleNodeList, FeatureStrList, InvalidExtends, MissingFeature, ValidationError, resolve_extends_feature_list
from toolchain.nodes.property import  StrList, resolve_extends_str_list

class LinkerNode:
    """Represents a linker definition in linkers.yaml.

    A linker node can be abstract (base template, e.g. 'msvc-linker') or concrete
    (e.g. 'link', 'lld-link'). Concrete linkers can extend an abstract one via 'extends',
    inheriting its features and feature-rules while adding or overriding their own.

    Key attributes:
    - is_abstract: if True, this node is a base template and cannot be used directly
    - features: linker flags grouped by named capability (e.g. LTO, TARGET_X64)
    - feature_rules: constraints between features (only-one and incompatible)

    Some features support parameterized arguments (e.g. LINK accepts one or more
    .lib filenames separated by commas), contrasting with simple flag-based features.
    Linker features can also be activated indirectly by compiler features via their
    'linkers' sub-key in compilers.yaml.
    """
    def __init__(self, name : str):
        self.name = name
        self.is_abstract = False
        self.extends = None
        self.feature_list = FeatureNodeList()
        self.feature_rule_list = FeatureRuleNodeList()
    
    def __eq__(self, other):
        if not isinstance(other, LinkerNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)
    
    def resolve_extends(self, parent: LinkerNode) -> Result[LinkerNode, ValidationError]:
        # Create a new LinkerNode that will contains extended feature list and feature rules
        result = LinkerNode(self.name)
        result.is_abstract = self.is_abstract
        result.extends = self.extends   
        
        if not parent:
            result.feature_rule_list = self.feature_rule_list.resolve_extends(FeatureRuleNodeList())
            match self.feature_list.resolve_extends(FeatureNodeList(), result.feature_rule_list):
                case Err() as err:
                    return err
                case Ok(feature_list):
                    result.feature_list = feature_list
        else:
            result.feature_rule_list = self.feature_rule_list.resolve_extends(parent.feature_rule_list)
            match self.feature_list.resolve_extends(parent.feature_list, result.feature_rule_list):
                case Err() as err:
                    return err
                case Ok(feature_list):
                    result.feature_list = feature_list
        return Ok(result)

    def extends_feature_rule_and_feature_list_with_linker_specific(self, specific: LinkerSpecificOverrideNode) -> Result[LinkerNode, ValidationError]:
        if specific.name != self.name:
            return Err(InvalidExtends(specific.name, self.name))
        
        result = LinkerNode(self.name)
        result.is_abstract = self.is_abstract
        result.extends = self.extends

        result.feature_rule_list = specific.feature_rule_list.resolve_extends(self.feature_rule_list)
        match specific.feature_list.resolve_extends(self.feature_list, result.feature_rule_list):
            case Err() as err:
                return err
            case Ok(feature_list):
                result.feature_list = feature_list
        return Ok(result)
        
        
class LinkerSpecificOverrideNode:
    """Represents a per-linker override inside a 'linkers:' node.
    
    linkers:
      lld-link : # LinkerSpecificOverrideNode
        enable-features: []
        add-flags: []
      link : # LinkerSpecificOverrideNode
        enable-features: []
        add-flags: []
      ...

    """
    def __init__(self, name : str):
        self.name = name
        self.flags = StrList()
        self.features = FeatureStrList ()
        
    def __eq__(self, other):
        if not isinstance(other, LinkerSpecificOverrideNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)

    def resolve_extends(self, parent: LinkerSpecificOverrideNode | None, linker_feature_rules: FeatureRuleNodeList) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        if parent:
            if(self.name != parent.name):
                return Err(InvalidExtends(self.name, parent.name))

        parent_flags = parent.flags if parent else StrList()
        parent_features = parent.features if parent else FeatureStrList()

        result = LinkerSpecificOverrideNode(self.name)
        result.flags = resolve_extends_str_list(self.flags, parent_flags)
        match resolve_extends_feature_list(self.features,parent_features, linker_feature_rules):
            case Err() as err:
                return err
            case Ok(features):
                result.features = features
        return Ok(result)

    def resolve_feature_dependencies(self, linker : LinkerNode) -> Result[FeatureStrList, ValidationError]:
        assert self.name == linker.name

        result = FeatureStrList()
        pending = list(self.features.values)

        while pending:
            feature_name = pending.pop()
            if feature_name in result.values:
                continue  # already resolved (also protects against cycles)

            # Find the feature in the linker
            feature = linker.feature_list.get_by_name(feature_name)
            if not feature:
                return Err(MissingFeature(feature_name, linker.name))

            # Add this feature
            result.values.add(feature_name)

            # Queue its dependencies, they may bring their own
            pending.extend(feature.features.values)

        return Ok(result)


class LinkersOverrideNode:
    """Represents the 'linkers:' block.
    Contains global enable-features + per-linker overrides 'LinkerSpecificOverrideNode' nodes.

    linkers: # LinkersOverrideNode
      enable-features: []
      add-flags: []
      lld-link : 
        enable-features: []
        add-flags: []
      link:
        enable-features: []
        add-flags: []
      ...
    """
    def __init__(self):
        self.common_linker = LinkerSpecificOverrideNode("")
        self.linker_overrides = dict[str, LinkerSpecificOverrideNode]()

    def get_linker_specific_override(self, linker_name: str) -> LinkerSpecificOverrideNode:
        # Return the specific override if it exists, otherwise return a copy of the common_linker with the name set
        specific_override = self.linker_overrides.get(linker_name)
        if specific_override:
            return specific_override
        common = copy.deepcopy(self.common_linker)
        common.name = linker_name
        return common

    def resolve_extends(self, parent: LinkersOverrideNode | None,  linkers : dict[str, LinkerNode]) -> Result[LinkersOverrideNode, ValidationError]:
        result = LinkersOverrideNode()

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
            rules = linkers.get(name)
            return rules.feature_rule_list if rules else FeatureRuleNodeList()

        # Applique d'abord les extends du common, pour que les overrides spécifiques
        # soient résolus sur une base déjà nettoyée.
        match self.common_linker.resolve_extends(None, FeatureRuleNodeList()):
            case Err() as err:
                return err
            case Ok(value):
                common = value

        if parent:
            # Overrides propres à self : merge avec common + parent
            for name, override in self.linker_overrides.items():
                parent_override = parent.linker_overrides.get(name)
                parent_source = parent_override or parent.common_linker  # sinon on retombe sur le common du parent

                result_override = LinkerSpecificOverrideNode(name)
                result_override.flags = merge_str_list_with_parent(
                    override.flags, common.flags, parent_source.flags or parent.common_linker.flags
                )
                match merge_feature_str_list_with_parent(
                    override.features, common.features,
                    parent_source.features or parent.common_linker.features,
                    feature_rules_for(name),
                ):
                    case Err() as err:
                        return err
                    case Ok(feature_list):
                        result_override.features = feature_list

                result.linker_overrides[name] = result_override

            # Overrides du parent absents de self : self est « vide », on réutilise les mêmes helpers
            for name, parent_override in parent.linker_overrides.items():
                if name in self.linker_overrides:
                    continue

                result_override = LinkerSpecificOverrideNode(name)
                result_override.flags = merge_str_list_with_parent(
                    result_override.flags, common.flags, parent_override.flags
                )
                result_override.flags.remove_modifiers = copy.deepcopy(parent_override.flags.remove_modifiers)

                match merge_feature_str_list_with_parent(
                    result_override.features, common.features, parent_override.features, feature_rules_for(name)
                ):
                    case Err() as err:
                        return err
                    case Ok(feature_list):
                        result_override.features = feature_list
                        result_override.features.remove_modifiers = copy.deepcopy(parent_override.features.remove_modifiers)

                result.linker_overrides[name] = result_override
        else:
            for name, override in self.linker_overrides.items():
                result_override = LinkerSpecificOverrideNode(name)
                # Retire les flags/features du common si l'override n'en spécifie pas
                result_override.flags = resolve_extends_str_list(override.flags, common.flags)
                match resolve_extends_feature_list(override.features, common.features, feature_rules_for(name)):
                    case Err() as err:
                        return err
                    case Ok(feature_list):
                        result_override.features = feature_list

                result.linker_overrides[name] = result_override

        # Résolution du common
        match self.common_linker.resolve_extends(
            parent.common_linker if parent else None, FeatureRuleNodeList()
        ): 
            case Err() as err:
                return err
            case Ok(value):
                result.common_linker = value

        return Ok(result)