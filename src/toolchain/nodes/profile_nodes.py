from __future__ import annotations

from result import Err, Ok, Result
from toolchain.nodes.compiler_nodes import CompilerNode, CompilerSpecificOverrideNode, CompilersOverrideNode
from toolchain.nodes.feature_node import FeatureRuleNodeList, ValidationError
from toolchain.nodes.linker_nodes import LinkerNode, LinkerSpecificOverrideNode, LinkersOverrideNode
from toolchain.nodes.project_type_nodes import ProjectTypesOverrideNode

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

    def get_linker_specific_override(self, project_type: str, compiler_name: str, linker_name: str, linker_feature_rules : FeatureRuleNodeList, compilers: dict[str, CompilerNode]) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        compiler_override = self.compiler_overrides.get_compiler_specific_override(compiler_name, compilers)
        compiler_linker_override = compiler_override.get_linker_specific_override(linker_name)
        linker_override = self.linker_overrides.get_linker_specific_override(linker_name)
        match compiler_linker_override.resolve_extends(linker_override, linker_feature_rules):
            case Err() as err:
                return err
            case Ok(value):
                compiler_linker_override_ext = value

        project_type_linker = self.project_type_overrides.get_linker_specific_override(project_type, compiler_name, linker_name, linker_feature_rules, compilers)
        match project_type_linker:
            case Err() as err:
                return err
            case Ok(value):
                project_type_linker = value

        return project_type_linker.resolve_extends(compiler_linker_override_ext, linker_feature_rules)
        
    def get_compiler_specific_override(self, project_type: str, compiler_name: str, compiler_feature_rules : FeatureRuleNodeList, compilers: dict[str, CompilerNode], linkers : dict[str, LinkerNode]) -> Result[CompilerSpecificOverrideNode, ValidationError]:
        compiler_override = self.compiler_overrides.get_compiler_specific_override(compiler_name, compilers)
        project_type_compiler = self.project_type_overrides.get_compiler_specific_override(project_type, compiler_name, compilers)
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
    def __init__(self, name: str):
      self.name = name
      self.description = ""
      self.compiler_overrides = CompilersOverrideNode()
      self.linker_overrides = LinkersOverrideNode()
      self.project_types_overrides = ProjectTypesOverrideNode()

    def __eq__(self, other):
        if not isinstance(other, ProfileSpecificOverrideNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)
    
    def get_linker_specific_override(self, project_type_name: str, compiler_name: str, linker_name:str, linker_feature_rules : FeatureRuleNodeList,compilers: dict[str, CompilerNode]) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        linker_specific_override = self.linker_overrides.get_linker_specific_override(linker_name)
        compiler_linker_specific_override = self.compiler_overrides.get_linker_specific_override(compiler_name, linker_name, compilers)
        match compiler_linker_specific_override.resolve_extends(linker_specific_override, linker_feature_rules):
            case Err() as err:
                return err
            case Ok(value):
                compiler_linker_specific_override_ext = value 
        match self.project_types_overrides.get_linker_specific_override(project_type_name, compiler_name, linker_name, linker_feature_rules, compilers):
            case Err() as err:
                return err
            case Ok(value):
                project_types_linker_specific_overrides = value
        return project_types_linker_specific_overrides.resolve_extends(compiler_linker_specific_override_ext, linker_feature_rules)

    def get_compiler_specific_override(self, project_type_name: str, compiler_name: str, compiler_feature_rules : FeatureRuleNodeList, linkers: dict[str, LinkerNode])  -> Result[CompilerSpecificOverrideNode, ValidationError]:
        compiler_specific_override = self.compiler_overrides.get_compiler_specific_override(compiler_name)
        project_types_linker_specific_overrides = self.project_types_overrides.get_compiler_specific_override(project_type_name, compiler_name)
        return project_types_linker_specific_overrides.resolve_extends(compiler_specific_override, compiler_feature_rules, linkers)
    
    def resolve_extends(self, parent: ProfileSpecificOverrideNode | None, linkers: dict[str, LinkerNode], compilers: dict[str, CompilerNode]) -> Result[ProfileSpecificOverrideNode, ValidationError]:
        result = ProfileSpecificOverrideNode(self.name)

        # Extends the linker overrides, using the parent if available
        parent_linker_overrides = parent.linker_overrides if parent else None
        match self.linker_overrides.resolve_extends(parent_linker_overrides, linkers):
            case Err() as err:
                return err
            case Ok(value):
                result.linker_overrides = value

        # Extends the compiler overrides, using the parent if available
        parent_compiler_overrides = parent.compiler_overrides if parent else None
        match self.compiler_overrides.resolve_extends(parent_compiler_overrides, compilers, linkers):
            case Err() as err:
                return err
            case Ok(value):
                result.compiler_overrides = value

        # Extends the project type overrides, using the parent if available
        parent_project_types_overrides = parent.project_types_overrides if parent else None
        match self.project_types_overrides.resolve_extends(parent_project_types_overrides, linkers, compilers):
            case Err() as err:
                return err
            case Ok(value):
                result.project_types_overrides = value

        return Ok(result)

        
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
    def __init__(self):
        self.profile_overrides = dict[str, ProfileSpecificOverrideNode]()

    def get_linker_specific_override(self, profile_name: str, project_type_name: str, compiler_name: str, linker_name:str, linker_feature_rules : FeatureRuleNodeList, compilers: dict[str, CompilerNode]) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        specific_override = self.profile_overrides.get(profile_name)
        specific_override = specific_override if specific_override is not None else ProfileSpecificOverrideNode(profile_name)
        return specific_override.get_linker_specific_override(project_type_name, compiler_name, linker_name, linker_feature_rules, compilers)

    def get_compiler_specific_override(self, profile_name: str, project_type_name: str, compiler_name: str, compiler_feature_rules : FeatureRuleNodeList, linkers: dict[str, LinkerNode]):
        specific_override = self.profile_overrides.get(profile_name)
        specific_override = specific_override if specific_override is not None else ProfileSpecificOverrideNode(profile_name)
        return specific_override.get_compiler_specific_override(project_type_name, compiler_name, compiler_feature_rules, linkers)
    
    def resolve_extends(self, parent: ProfilesOverrideNode | None, linkers: dict[str, LinkerNode], compilers: dict[str, CompilerNode]) -> Result[ProfilesOverrideNode, ValidationError]:
        result = ProfilesOverrideNode()
        for name, override in self.profile_overrides.items():
            parent_override = parent.profile_overrides.get(name) if parent else None
            match override.resolve_extends(parent_override, linkers, compilers):
                case Err() as err:
                    return err
                case Ok(value):
                    result.profile_overrides[name] = value
        return Ok(result)