
from context import load_context
from context import load_context, find_compiler_and_linker_specific_overrides
from result import Err, Ok
from toolchain.nodes.compiler_nodes import CompilerNode
from toolchain.nodes.linker_nodes import LinkerNode
from toolchain.nodes.feature_node import ValidationError

def test_find_compiler_and_linker():
    context = load_context(".")  # Load the context from the current directory (or adjust as needed)
    

    # Test finding existing compiler and linker
    (compiler_override, linker_override) = find_compiler_and_linker_specific_overrides(context, "gcc", "ld", "test", "debug").unwrap()
    print(f"compiler override: {compiler_override.name}")
    print(f"   flags: {compiler_override.flags}")
    print(f"   defines: {compiler_override.defines}")
    print(f"   features: {compiler_override.features}")

    print(f"linker override: {linker_override.name}")
    print(f"   flags: {linker_override.flags}")
    print(f"   features: {linker_override.features}")
    
