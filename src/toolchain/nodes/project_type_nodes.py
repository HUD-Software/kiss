from __future__ import annotations
import copy
from result import Err, Ok, Result
from toolchain.nodes.compiler_nodes import CompilerNode, CompilerSpecificOverrideNode, CompilersOverrideNode
from toolchain.nodes.feature_node import FeatureNodeList, FeatureRuleNodeList, ValidationError
from toolchain.nodes.linker_nodes import LinkerNode, LinkerSpecificOverrideNode, LinkersOverrideNode
from .property import Property, PropertyDict

class ProjectTypeNode:
    """Represents a project type definition in project-types.yaml.

    A project type describes the nature of a build output (e.g. 'bin', 'lib', 'dyn', 'test')
    and can be abstract or concrete. Concrete types can extend another via 'extends',
    inheriting and overriding its compiler/linker configuration.

    Key attributes:
    - is_abstract: if True, this node is a base template and cannot be used directly
    - icon: emoji or symbol used for display purposes (e.g. 🚀 for bin, 📦 for lib)
    - description: human-readable label for the project type
    - compilers: compiler-side overrides applied when building this project type,
                 including features to enable and preprocessor defines — can be
                 specified globally or per compiler (e.g. under 'msvc-compiler')
    - linkers: linker-side overrides applied when building this project type,
               including features to enable — can be specified globally or per linker

    Compiler and linker overrides support the standard add/remove-enable/disable operations
    (e.g. 'add-defines', 'remove-features') for fine-grained inheritance control.
    """
    def __init__(self, name : str):
        self.name = name
        self.is_abstract = False
        self.icon = None
        self.description = ""
        self.extends = None
        self.linker_overrides = LinkersOverrideNode()
        self.compiler_overrides = CompilersOverrideNode()

    def __eq__(self, other):
        if not isinstance(other, ProjectTypeNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)

    def get_compiler_specific_override(self, name: str) -> CompilerSpecificOverrideNode:
        return self.compiler_overrides.get_compiler_specific_override(name)
    
    def get_linker_specific_override(self, compiler_name: str, linker_name: str, linker_feature_rules : FeatureRuleNodeList) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        # Return the specific override for the given compiler and linker, resolving any inheritance from the compiler to the linker
        # The linker specific override in compiler specific override override the linker specific override in the project type
        compiler_override = self.compiler_overrides.get_compiler_specific_override(compiler_name)
        compiler_linker_override = compiler_override.get_linker_specific_override(linker_name)
        linker_override = self.linker_overrides.get_linker_specific_override(linker_name)
        return compiler_linker_override.resolve_extends(linker_override, linker_feature_rules)

    def resolve_extends(self, parent: ProjectTypeNode, linkers: dict[str, LinkerNode], compilers: dict[str, CompilerNode]) -> Result[ProjectTypeNode, ValidationError]:
        result = ProjectTypeNode(self.name)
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
        return Ok(result)

class ProjectTypeSpecificOverrideNode:
    """Represents a per-project-type override inside a 'project-types:' node.
      
    project-types:
        dyn: # ProjectTypeSpecificOverrideNode
            compilers:
                enable-features: []
                defines: []
                msvc-compiler:
                    enable-features: []
            linkers:
                add-features: []
                add-flags
        lib: # ProjectTypeSpecificOverrideNode
            compilers:
                enable-features: []
                defines: []
                msvc-compiler:
                    enable-features: []
            linkers:
                enable-features: []
    """
    def __init__(self, name : str):
        self.name = name
        self.linker_overrides = LinkersOverrideNode()
        self.compiler_overrides = CompilersOverrideNode()

    def __eq__(self, other):
        if not isinstance(other, ProjectTypeSpecificOverrideNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)
    
    def get_linker_specific_override(self, compiler_name: str, linker_name:str, linker_feature_rules : FeatureRuleNodeList, compilers: dict[str, CompilerNode]) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        """ We must get the linker specifics in the following priority order:
                1- project-types.linkers
                2- compilers.compiler_name.linkers if any
            2 is a more specialized linkers specific and must extends the 1, so the result must be 2 that extends 1.
        """
        linker_specific_override = self.linker_overrides.get_linker_specific_override(linker_name)
        compiler_linker_specific_override = self.compiler_overrides.get_linker_specific_override(compiler_name, linker_name, compilers)
        return compiler_linker_specific_override.resolve_extends(linker_specific_override, linker_feature_rules)

    def get_compiler_specific_override(self, name: str, compilers: dict[str, CompilerNode]) -> CompilerSpecificOverrideNode:
        return self.compiler_overrides.get_compiler_specific_override(name, compilers)

    def resolve_extends(self, parent: ProjectTypeSpecificOverrideNode | None, linkers: dict[str, LinkerNode], compilers: dict[str, CompilerNode]) -> Result[ProjectTypeSpecificOverrideNode, ValidationError]:
        result = ProjectTypeSpecificOverrideNode(self.name)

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
        return Ok(result)
    
class ProjectTypesOverrideNode:
    """Represents the 'project-types:' block.
    Contains global enable-features + per-project-type overrides 'ProjectTypeSpecificOverrideNode' nodes.

    project-types: # ProjectTypesOverrideNode
        dyn:
            compilers:
                enable-features: []
                defines: []
                msvc-compiler:
                    enable-features: []
            linkers:
             enable-features: []
        lib:
            compilers:
                enable-features: []
                defines: []
                msvc-compiler:
                    enable-features: []
            linkers:
                enable-features: []
    """
    def __init__(self):
       self.project_type_overrides = dict[str, ProjectTypeSpecificOverrideNode]()

    def get_linker_specific_override(self, project_type_name: str, compiler_name: str, linker_name:str, linker_feature_rules : FeatureRuleNodeList, compilers: dict[str, CompilerNode]) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        specific_override = self.project_type_overrides.get(project_type_name)
        if not specific_override:
            return ProjectTypeSpecificOverrideNode(project_type_name).get_linker_specific_override(compiler_name, linker_name, linker_feature_rules, compilers)
        return specific_override.get_linker_specific_override(compiler_name, linker_name, linker_feature_rules, compilers)
        
    def get_compiler_specific_override(self, project_type_name: str, compiler_name: str, compilers: dict[str, CompilerNode]) -> CompilerSpecificOverrideNode:
        specific_override = self.project_type_overrides.get(project_type_name)
        if not specific_override:
            return ProjectTypeSpecificOverrideNode(project_type_name).get_compiler_specific_override(compiler_name, compilers)
        return specific_override.get_compiler_specific_override(compiler_name, compilers)
    
    def resolve_extends(self, parent: ProjectTypesOverrideNode | None, linkers: dict[str, LinkerNode], compilers: dict[str, CompilerNode]) -> Result[ProjectTypesOverrideNode, ValidationError]:
        result = ProjectTypesOverrideNode()
        for name, override in self.project_type_overrides.items():
            parent_override = parent.project_type_overrides.get(name) if parent else None
            match override.resolve_extends(parent_override, linkers, compilers):
                case Err() as err:
                    return err
                case Ok(value):
                    result.project_type_overrides[name] = value
        return Ok(result)

