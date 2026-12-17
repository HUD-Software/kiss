
from context import load_context, resolve_context
from context import load_context, find_compiler_and_linker_specific_overrides

def test_find_compiler_and_linker():
    context = load_context(".")  # Load the context from the current directory (or adjust as needed)
    context = resolve_context(context)

    # Test finding existing compiler and linker
    target_name = "x86_64-unknown-linux-gnu"
    compiler_name = "gcc"
    linker_name = "ld"
    project_type_name = "test"
    profile_name = "debug"

    (compiler_override, linker_override) = find_compiler_and_linker_specific_overrides(context, target_name, compiler_name, linker_name, project_type_name, profile_name).unwrap()
    print(f"{compiler_name}, {linker_name}, {project_type_name}, {profile_name}")
    print(f"compiler override: {compiler_override.name}")
    print(f"   flags: {compiler_override.flags}")
    print(f"   defines: {compiler_override.defines}")
    print(f"   features: {compiler_override.features}")

    print(f"linker override: {linker_override.name}")
    print(f"   flags: {linker_override.flags}")
    print(f"   features: {linker_override.features}")
    
