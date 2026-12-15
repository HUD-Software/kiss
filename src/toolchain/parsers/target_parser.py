import yaml
from toolchain.nodes.compiler_nodes import CompilersOverrideNode
from toolchain.nodes.linker_nodes import LinkersOverrideNode
from toolchain.nodes.profile_nodes import ProfilesOverrideNode
from toolchain.nodes.project_type_nodes import ProjectTypesOverrideNode
from toolchain.nodes.target_nodes import TargetNode
from toolchain.parsers.compiler_parser import yaml_parse_compiler_overrides
from toolchain.parsers.linker_parser import yaml_parse_linker_overrides
from toolchain.parsers.parse_utils import try_parse_list_modifier
from toolchain.parsers.project_type_parser import yaml_parse_project_types_overrides


def yaml_parse_target(data: dict) -> TargetNode:
    """Parse a target entry
    name: x86_64-unknown-linux-gnu
    icon: 🐧
    arch: x86_64
    vendor: unknown
    os: linux
    abi: gnu
    endianness: little
    supported-compilers: [clang, gcc]
    default-compiler: clang
    """

    # Target need 'name'
    name = data.get("name")
    if not name or not isinstance(name, str):
        raise ValueError("Missing 'name' for target as string")
    
    # Create the profile and load informations
    node = TargetNode(data["name"])
    for key, value in data.items():
        match key:
            case "name":
                pass
            case "arch":
                if not isinstance(value, str):
                    raise ValueError(f"'arch' must be a string value ({name})")
                node.arch = value
            case "vendor":
                if not isinstance(value, str):
                    raise ValueError(f"'vendor' must be a string value ({name})")
                node.vendor = value
            case "os":
                if not isinstance(value, str):
                    raise ValueError(f"'os' must be a string value ({name})")
                node.os = value
            case "abi":
                if not isinstance(value, str):
                    raise ValueError(f"'abi' must be a string value ({name})")
                node.abi = value
            case "pointer-width":
                if not isinstance(value, int):
                    raise ValueError(f"'pointer-width' must be a integer value ({name})")
                node.pointer_width = value
            case "endianess":
                if not isinstance(value, str):
                    raise ValueError(f"'endianness' must be a string value ({name})")
                node.endianness = value
           
            case "supported-compilers":
                if try_parse_list_modifier("supported-compilers", node.supported_compilers, key, value):
                   raise ValueError(f"'supported-compilers' must be a list of string value ({name})")
            case "default-compiler":
                if not isinstance(value, str):
                    raise ValueError(f"'default-compiler' must be a string value ({name})")
                node.default_compiler = value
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
            case "profiles":
                node.profile_overrides = yaml_parse_profiles_overrides(value)
            case _:
                raise ValueError(f"'{key}: {value}' is not a valid key ({name})")
    return node

def load_targets(path: str) ->  dict[str, TargetNode]:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    
    targets = {}
    if data:
        for t in data.get("targets", []):
            target = yaml_parse_target(t)
            targets[target.name] = target
    return targets
