from __future__ import annotations
import copy
from result import Err, Ok, Result
from toolchain.nodes.compiler_nodes import CompilerNode, CompilerSpecificOverrideNode, CompilersOverrideNode
from toolchain.nodes.feature_node import FeatureRuleNodeList, ValidationError
from toolchain.nodes.linker_nodes import LinkerNode, LinkerSpecificOverrideNode, LinkersOverrideNode
from toolchain.nodes.project_type_nodes import ProjectTypeNode, ProjectTypesOverrideNode

class ProfileNode:
    """Represents a profile definition in profiles.yaml.
    
    A profile describes a set of configuration options for building a project.
    and can be abstract or concrete. Concrete profiles can extend another via 'extends',
    inheriting and overriding its compiler/linker configuration.

    Key attributes:
    - is_abstract: if True, this node is a base template and cannot be used directly
    - icon: emoji or symbol used for display purposes (e.g. 🚀 for bin, 📦 for lib)
    - description: human-readable label for the profile
    - compilers: compiler-side overrides applied when building this profile,
                    including features to enable and preprocessor defines — can be
                    specified globally or per compiler (e.g. under 'msvc-compiler')
    - linkers: linker-side overrides applied when building this profile,
                including features to enable — can be specified globally or per linker
    - project_types: project-type-specific overrides applied when building this profile,
                     including compiler and linker configuration scoped to that project type.

    Compiler and linker overrides support the standard add/remove-enable/disable operations
    (e.g. 'add-defines', 'remove-features') for fine-grained inheritance control.
    """
    def __init__(self, name : str):
        self.name = name
        self.is_abstract = False
        self.icon = None
        self.description = ""
        self.extends = None
        self.compiler_overrides = CompilersOverrideNode()
        self.linker_overrides = LinkersOverrideNode()
        self.project_type_overrides = ProjectTypesOverrideNode()
    
    def __eq__(self, other):
        if not isinstance(other, ProfileNode):
            return NotImplemented
        return self.name == other.name
    
    def __hash__(self):
        return hash(self.name)

    def get_linker_specific_override(self, project_type: str, compiler_name: str, linker_name: str, linker_feature_rules : FeatureRuleNodeList) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        compiler_override = self.compiler_overrides.get_compiler_specific_override(compiler_name)
        compiler_linker_override = compiler_override.get_linker_specific_override(linker_name)
        linker_override = self.linker_overrides.get_linker_specific_override(linker_name)
        match compiler_linker_override.resolve_extends(linker_override, linker_feature_rules):
            case Err() as err:
                return err
            case Ok(value):
                compiler_linker_override_ext = value

        project_type_linker = self.project_type_overrides.get_linker_specific_override(project_type, compiler_name, linker_name, linker_feature_rules)
        match project_type_linker:
            case Err() as err:
                return err
            case Ok(value):
                project_type_linker = value

        return project_type_linker.resolve_extends(compiler_linker_override_ext, linker_feature_rules)
        
    def get_compiler_specific_override(self, project_type: str, compiler_name: str, compiler_feature_rules : FeatureRuleNodeList, linkers : dict[str, LinkerNode]) -> Result[CompilerSpecificOverrideNode, ValidationError]:
        compiler_override = self.compiler_overrides.get_compiler_specific_override(compiler_name)
        project_type_compiler = self.project_type_overrides.get_compiler_specific_override(project_type, compiler_name)
        match project_type_compiler:
            case Err() as err:
                return err
            case Ok(value):
                project_type_compiler = value
        return project_type_compiler.resolve_extends(compiler_override, compiler_feature_rules, linkers)

    def resolve_extends(self, parent: ProfileNode | None, linkers: dict[str, LinkerNode], compilers: dict[str, CompilerNode]) -> Result[ProfileNode, ValidationError]:
        result = ProfileNode(self.name)
        result.is_abstract = self.is_abstract
        result.icon = self.icon
        result.description = self.description
        result.extends = self.extends

        # Extends the linker overrides, using the parent if available
        parent_linker_override = parent.linker_overrides if parent else None
        match self.linker_overrides.resolve_extends(parent_linker_override, linkers):
            case Err() as err:
                return err
            case Ok(value):
                result.linker_overrides = value

        # Extends the compiler overrides, using the parent if available
        parent_compiler_override = parent.compiler_overrides if parent else None
        match self.compiler_overrides.resolve_extends(parent_compiler_override, compilers, linkers):
            case Err() as err:
                return err
            case Ok(value):
                result.compiler_overrides = value
                
        # Extends the project type overrides, using the parent if available
        parent_project_type_override = parent.project_type_overrides if parent else None
        match self.project_type_overrides.resolve_extends(parent_project_type_override, linkers, compilers):
            case Err() as err:
                return err
            case Ok(value):
                result.project_type_overrides = value


        return Ok(result)
    
class ProfileSpecificOverrideNode:
    """Represents a per-profile override inside a 'profiles:' node.
      
    profiles:
        debug: # ProfileSpecificOverrideNode
            description:
            compilers: 
            linkers:
            project-types:
        release: # ProfileSpecificOverrideNode
            description:
            compilers: 
            linkers:
            project-types:
    """
    def __init__(self):
      self.compilers : CompilersOverrideNode = None
      self.linkers : LinkersOverrideNode = None
      self.project_types : ProjectTypesOverrideNode = None

class ProfilesOverrideNode:
    """Represents the 'profiles:' block.
    Contains global enable-features + per-profile overrides 'ProfileSpecificOverrideNode' nodes.

    profiles: # ProfilesOverrideNode
        debug:
            description:
            compilers: 
            linkers:
            project-types:
        release:
            description:
            compilers: 
            linkers:
            project-types:
    """
    NAME = "profiles"
    def __init__(self, name : str= NAME):
      super().__init__(name)
      self._properties = PropertyDict()
      self._profiles = dict[str, ProfileSpecificOverrideNode]()

    @property
    def properties(self) -> PropertyDict:
        return self._properties

    def get_property(self, name: str) -> Property | None:
        return self.properties.get_property(name)
    
    def add_property(self, property):
        self.properties.add_property(property)

    def add_profile(self, profile:ProfileSpecificOverrideNode):
        self._profiles[profile.name] = profile

    def merge_with(self, other: ProfilesOverrideNode, parent_list_name_to_ignore: set[str] = None) -> ProfilesOverrideNode:
        if not other:
            return copy.deepcopy(self)
        assert type(other) is type(self), "Type mismatch"
        result = ProfilesOverrideNode(self.name)
        result._properties = self.properties.merge_with(other.properties, parent_list_name_to_ignore)
        
        if parent_list_name_to_ignore:
            parent_list_name_to_ignore.update(self.properties.explicit_list_names())
        else :
            parent_list_name_to_ignore = self.properties.explicit_list_names()

        for profile in self._profiles.values():
            other_profile = other._profiles.get(profile.name)
            if other_profile: # project type in both
                result.add_project_type(profile.merge_with(other_profile, parent_list_name_to_ignore))
            else: # project type only in self
                result.add_project_type(copy.deepcopy(profile))
        
        for profile_name, other_profile in other._profiles.items():
            if profile_name not in self._profiles: # Only in parents
                self_linker = ProfilesOverrideNode(other_profile.name)
                result.add_project_type(self_linker.merge_with(other_profile, parent_list_name_to_ignore))

        return result
    
    def apply_modifiers(self) -> ProfilesOverrideNode:
        result = ProfilesOverrideNode(self.name)
        result._properties = self.properties.apply_modifiers()
        for project_type in self._profiles.values():
            result.add_project_type(project_type.apply_modifiers())
        return result

    def dispatch(self, properties: PropertyDict) -> ProfilesOverrideNode:
        result = ProfilesOverrideNode(self.name)
        result._properties = self.properties.dispatch(properties)
        for project_type in self._profiles.values():
            result.add_project_type(project_type.dispatch(result.properties))
        return result
    