import yaml
from toolchain.nodes.compiler_nodes import CompilersOverrideNode
from toolchain.nodes.linker_nodes import LinkersOverrideNode
from toolchain.nodes.profile_nodes import ProfileNode, ProfileSpecificOverrideNode, ProfilesOverrideNode
from toolchain.nodes.project_type_nodes import ProjectTypesOverrideNode
from toolchain.nodes.property import PropertyDict
from toolchain.parsers.compiler_parser import yaml_parse_compiler_overrides
from toolchain.parsers.linker_parser import yaml_parse_linker_overrides
from toolchain.parsers.parse_utils import parse_property
from toolchain.parsers.project_type_parser import yaml_parse_project_types_overrides

def yaml_parse_profile(data: dict) -> ProfileNode:
    """Parse a single profile entry from profiles.yaml.

    Handles the top-level keys of a profile, dispatching each to its
    dedicated parser. Unknown keys are parsed as generic properties.

    Expected structure:
      - name: release
        icon: ...
        description: ...
        extends: ...
        compilers:
          enable-features: [...]
          defines: [...]
          msvc-compiler:
            enable-features: [...]
        linkers:
          enable-features: [...]
          msvc-linker:
            enable-features: [...]
        project-types: 
          dyn:
            compilers:
              enable-features: [...]
            linkers:
              enable-features: [...]
    """
    # Profile need 'name'
    name = data.get("name")
    if not name or not isinstance(name, str):
        raise ValueError("Missing 'name' for profile as string")
    
    # Create the profile and load informations
    node = ProfileNode(data["name"])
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
            case "project-types":
                node.project_type_overrides = yaml_parse_project_types_overrides(value)
            case _:
                raise ValueError(f"'{key}: {value}' is not a valid key ({name})")
    return node


def load_profiles(path: str) -> dict[str, ProfileNode]:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    profiles = {}
    if data:
      for p in data.get("profiles", []):
          profile = yaml_parse_profile(p)
          profiles[profile.name] = profile
    return profiles
