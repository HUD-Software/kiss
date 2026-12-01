import yaml
from toolchain.nodes.compiler_nodes import CompilersOverrideNode
from toolchain.nodes.linker_nodes import LinkersOverrideNode
from toolchain.nodes.project_type_nodes import ProjectTypeNode, ProjectTypeSpecificOverrideNode, ProjectTypesOverrideNode
from toolchain.nodes.property import PropertyDict
from toolchain.parsers.compiler_parser import yaml_parse_compiler_overrides
from toolchain.parsers.linker_parser import yaml_parse_linker_overrides
from toolchain.parsers.parse_utils import parse_property, try_parse_list_modifier

def yaml_parse_project_type_specific_overrides(name: str, data: dict) -> ProjectTypeSpecificOverrideNode:
    node = ProjectTypeSpecificOverrideNode(name)
    for key, value in data.items():
        match key:
            case "compilers":
                node.compiler_overrides = yaml_parse_compiler_overrides(value)
            case "linkers":
                node.linker_overrides = yaml_parse_linker_overrides(value)
            case _:
                raise ValueError(f"'{key}: {value}' is not a valid key ({name})")
    return node



def yaml_parse_project_types_overrides(data: dict) -> ProjectTypesOverrideNode:
    """Parse the 'project-types:' block inside a profile entry.

    Handles a dict of project-type-specific overrides, each containing
    compiler and linker configuration scoped to that project type.

    project-types:
      dyn:
        compilers:
          enable-features: [DYNAMIC_LIBRARY_DEBUG]
          defines: []
          msvc-compiler:
            enable-features: []
            defines: []
        linkers:
          enable-features: []
          msvc-linker:
            enable-features: []
    """
    node = ProjectTypesOverrideNode()
    for key, value in data.items():
        if isinstance(value, dict):
            project_type = yaml_parse_project_type_specific_overrides(key, value)
            if project_type in node.project_type_overrides:
                raise ValueError(f"'{key} project_type override node alreayd exists'");
            node.project_type_overrides[project_type.name] = project_type
        else:
            raise ValueError(f"'{key}:{value}' is not a valid key")
    return node

def yaml_parse_project_type(data: dict) -> ProjectTypeNode:
    """Parse a project type entry (bin, lib, dyn or custom).

    - name: my_bin
      description: Executable binary
      extends: ...
      compilers: ...
      linkers: ...
    """
    # Project type need 'name'
    name = data.get("name")
    if not name or not isinstance(name, str):
        raise ValueError("Missing 'name' for profile as string")
    
    # Create the project type and load informations
    node = ProjectTypeNode(name)
    for key, value in data.items():
        match key:
            case "name":
                pass
            case "is_abstract":
                if not isinstance(value, bool):
                    raise ValueError(f"'is_abstract' must be a boolean value ({name})")
                node.is_abstract = value
            case "description":
                if not isinstance(value, str):
                    raise ValueError(f"'description' must be a string value ({name})")
                node.description = value
            case "icon":
                if not isinstance(value, str):
                    raise ValueError(f"'icon' must be a string value ({name})")
                node.icon = value
            case "extends":
                if not isinstance(value, str):
                    raise ValueError(f"'extends' must be a string value ({name})")
                node.extends = value
            case "compilers":
                node.compiler_overrides = yaml_parse_compiler_overrides(value)
            case "linkers":
                node.linker_overrides = yaml_parse_linker_overrides(value)
            case _:
                raise ValueError(f"'{key}: {value}' is not a valid key ({name})")
    return node


def load_project_types(path: str) -> dict[str, ProjectTypeNode]:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    project_types = {}
    if data:
        for p in data.get("project-types", []):
            project_type = yaml_parse_project_type(p)
            project_types[project_type.name] = project_type
    return project_types

