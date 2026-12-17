
from context import load_context, extend_context
from context import load_context, find_compiler_and_linker_specific_overrides

def test_find_compiler_and_linker():
    context = load_context(".").unwrap()  # Load the context from the current directory (or adjust as needed)

    # Test finding existing compiler and linker
    target_name = "x86_64-unknown-linux-gnu"
    compiler_name = "clangcl"
    linker_name = "link"
    project_type_name = "test"
    profile_name = "asan"


   
    (compiler_conf, linker_override) = find_compiler_and_linker_specific_overrides(context, target_name, compiler_name, linker_name, project_type_name, profile_name).unwrap()
    print(f"{compiler_name}, {linker_name}, {project_type_name}, {profile_name}")
    print(f"compiler override: {compiler_conf.name}")
    print(f"   flags: {compiler_conf.flags}")
    print(f"   defines: {compiler_conf.defines}")
    print(f"   features: {compiler_conf.features}")

    print(f"linker override: {linker_override.name}")
    print(f"   flags: {linker_override.flags}")
    print(f"   features: {linker_override.features}")
    
