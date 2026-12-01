from __future__ import annotations
import copy
from result import Err, Ok, Result
from toolchain.nodes.compiler_nodes import CompilerNode, CompilerSpecificOverrideNode, CompilersOverrideNode
from toolchain.nodes.feature_node import ValidationError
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
    
    def get_linker_specific_override(self, name: str) -> LinkerSpecificOverrideNode:
        return self.linker_overrides.get_linker_specific_override(name)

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

class ProjectTypeSpecificOverrideNode(Property):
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
      super().__init__(name)
      self._properties = PropertyDict()
      self.compilers : CompilersOverrideNode = None
      self.linkers : LinkersOverrideNode = None


class ProjectTypesOverrideNode(Property):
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
    NAME = "project-types"
    def __init__(self, name : str= NAME):
      super().__init__(name)
      self._properties = PropertyDict()
      self._project_types = dict[str, ProjectTypeSpecificOverrideNode]()

    @property
    def properties(self) -> PropertyDict:
        return self._properties
    
    def get_property(self, name: str) -> Property | None:
        return self.properties.get_property(name)
    
    def add_property(self, property):
        self.properties.add_property(property)

    def add_project_type(self, project_type:ProjectTypeSpecificOverrideNode):
        self._project_types[project_type.name] = project_type

    def merge_with(self, other: ProjectTypesOverrideNode, parent_list_name_to_ignore: set[str] = None) -> ProjectTypesOverrideNode:
        if not other:
            return copy.deepcopy(self)
        assert type(other) is type(self), "Type mismatch"
        result = ProjectTypesOverrideNode(self.name)
        result._properties = self.properties.merge_with(other.properties, parent_list_name_to_ignore)
        
        if parent_list_name_to_ignore:
            parent_list_name_to_ignore.update(self.properties.explicit_list_names())
        else :
            parent_list_name_to_ignore = self.properties.explicit_list_names()

        for project_type in self._project_types.values():
            other_project_type = other._project_types.get(project_type.name)
            if other_project_type: # project type in both
                result.add_project_type(project_type.merge_with(other_project_type, parent_list_name_to_ignore))
            else: # project type only in self
                result.add_project_type(copy.deepcopy(project_type))
        
        for project_type_name, other_project_type in other._project_types.items():
            if project_type_name not in self._project_types: # Only in parents
                self_linker = ProjectTypeSpecificOverrideNode(other_project_type.name)
                result.add_project_type(self_linker.merge_with(other_project_type, parent_list_name_to_ignore))

        return result
    
    def apply_modifiers(self) -> ProjectTypesOverrideNode:
        result = ProjectTypesOverrideNode(self.name)
        result._properties = self.properties.apply_modifiers()
        for project_type in self._project_types.values():
            result.add_project_type(project_type.apply_modifiers())
        return result

    def dispatch(self, properties: PropertyDict) -> ProjectTypesOverrideNode:
        result = ProjectTypesOverrideNode(self.name)
        result._properties = self.properties.dispatch(properties)
        for project_type in self._project_types.values():
            result.add_project_type(project_type.dispatch(result.properties))
        return result