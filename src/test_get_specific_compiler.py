

from test_common import create_compiler_override_node, create_linker_override_node, create_compiler_specific_override_node, create_project_type_override_node, create_project_type_specific_override_node, create_str_list, create_specific_linker_override_node

def test_get_specific_compiler_from_project_type_specific_node():
    """
    Test we extract linker specific from ProjectTypeNode
    project-types:
      - name:
        linkers:
            enable-features: []
            linker-name:
            enable-features: []
        compilers:
            add-defines: []
            enable-features: []
            compiler-name:
              add-defines: []
              enable-features: []
              linkers:
                enable-features: []
                linker-name:
                  enable-features: []

    We must get the linker specifics in the following priority order:
      1- project-types.linkers
      2- compilers.compiler_name.linkers if any
    2 is a more specialized linkers specific and must extends the 1, so the result must be 2 that extends 1.
    """
    # Test the following
    #
    # project-types:
    #   - bin:
    #     compilers:
    #       add-flags: ["C1"]
    flag = create_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flag, None, None, None) 
    compiler_override_node = create_compiler_override_node(common_compiler_specific, [])
    project_type_node_bin = create_project_type_specific_override_node("bin", None, compiler_override_node)
    project_type_node = create_project_type_override_node([project_type_node_bin])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()

    result = project_type_node.get_compiler_specific_override("bin", "gcc")
    assert result
    assert result.name == "gcc"
    assert result.flags.values == set(["C1"])

    # Test the following
    # project-types:
    # - bin:
    project_type_node_bin = create_project_type_specific_override_node("bin", None, None)
    project_type_node = create_project_type_override_node([project_type_node_bin])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()
    result = project_type_node.get_compiler_specific_override("bin", "gcc")
    assert result
    assert result.name == "gcc"
    assert result.flags.values == set([])

    # Test the following
    # project-types:
    # - bin:
    #   compilers:
    #     add-flags: ["C1"]
    #     - gcc:
    #       add-flags: ["GCC1"]
    flag = create_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flag, None, None, None) 
    flag = create_str_list(False, ["GCC1"], [])
    gcc_compiler_specific = create_compiler_specific_override_node("gcc", flag, None, None, None) 
    compiler_override_node = create_compiler_override_node(common_compiler_specific, [gcc_compiler_specific] )
    project_type_node_bin = create_project_type_specific_override_node("bin", None, compiler_override_node)
    project_type_node = create_project_type_override_node([project_type_node_bin])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()
    
    result = project_type_node.get_compiler_specific_override("bin", "gcc")
    assert result
    assert result.name == "gcc"
    assert result.flags.values == set(["GCC1", "C1"])

    # Test the following
    #
    # project-types:
    #   - bin:
    #     compilers:
    #       add-flags: ["C1"]
    #       - gcc:
    #         add-flags: ["GCC1"]
    #         linkers:
    #           add-flags: ["CLC1"]
    #           ld:
    #             add-flags: ["CLD1"]
    #     linkers:
    #       add-flags: ["LC1"]
    #       ld:
    #         add-flags: ["LLD1"]

    # compilers:
    flag = create_str_list(False, ["CLD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", flag, None)
    flag = create_str_list(False, ["CLC1"], [])
    linker_override_node = create_linker_override_node(flag, None, linker_specific_override)
    flag = create_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flag, None, None, None) 
    flag = create_str_list(False, ["GCC1"], [])
    gcc_compiler_specific = create_compiler_specific_override_node("gcc", flag, None, None, linker_override_node) 
    compiler_override_node = create_compiler_override_node(common_compiler_specific, [gcc_compiler_specific] )

    # linkers:
    flag = create_str_list(False, ["LLD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", flag, None)
    flag = create_str_list(False, ["LC1"], [])
    linker_override_node = create_linker_override_node(flag, None, linker_specific_override)

    # bin:
    project_type_node_bin = create_project_type_specific_override_node("bin", linker_override_node, compiler_override_node)
    project_type_node = create_project_type_override_node([project_type_node_bin])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()

    result = project_type_node.get_compiler_specific_override("bin", "gcc")
    assert result
    assert result.name == "gcc"
    assert result.flags.values == set(["LC1", "LLD1", "CLC1", "CLD1"])

    # Test the following
    #
    # project-types:
    #   - bin:
    #     compilers:
    #       add-features: ["C1"]
    #       - gcc:
    #         linkers:
    #           add-features: ["CLC1"]
    #           ld:
    #             add-features: ["CLD1"]
    #     linkers:
    #       add-features: ["LC1"]
    #       ld:
    #         add-features: ["LLD1"]
    
    # compilers:
    # features = create_feature_str_list(False, ["CLD1"], [])
    # linker_specific_override = create_specific_linker_override_node("ld", None, features)
    # features = create_feature_str_list(False, ["CLC1"], [])
    # linker_override_node = create_linker_override_node(None, features, linker_specific_override)
    # features = create_feature_str_list(False, ["C1"], [])
    # common_compiler_specific = create_compiler_specific_override_node("", None, features, None, None) 
    # gcc_compiler_specific = create_compiler_specific_override_node("gcc", None, None, None, linker_override_node) 
    # compiler_override_node = create_compiler_override_node(common_compiler_specific, [gcc_compiler_specific] )
    
    # linkers:
    # features = create_feature_str_list(False, ["LLD1"], [])
    # linker_specific_override = create_specific_linker_override_node("ld", None, features)
    # features = create_feature_str_list(False, ["LC1"], [])
    # linker_override_node = create_linker_override_node(None, features, linker_specific_override)
    

    # bin:
    # project_type_node_bin = create_project_type_specific_override_node("bin", linker_override_node, compiler_override_node)
    # project_type_node = create_project_type_override_node([project_type_node_bin])

    ##
    # Test with rule that replace in linkers:

    # linker ld with only one rule
    # feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "CLC1"])])
    # ld_linker = create_linker_node("ld", None, feature_rule_list)
    # all_linkers = {ld_linker.name: ld_linker}
    
    # project_type_node_ext = project_type_node.resolve_extends(None, all_linkers, {}).unwrap()
    # result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", all_linkers).unwrap()

    # assert result
    # assert result.name == "ld"
    # assert result.features.values == set(["LLD1", "CLC1", "CLD1"])


    ##
    # Test with rule that replace in compilers:

    # linker ld with only one rule
    # feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["CLC1", "CLD1"])])
    # ld_linker = create_linker_node("ld", None, feature_rule_list)
    # all_linkers = {ld_linker.name: ld_linker}

    # project_type_node_ext = project_type_node.resolve_extends(None, all_linkers, {}).unwrap()
    # result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", all_linkers).unwrap()

    # assert result
    # assert result.name == "ld"
    # assert result.features.values == set(["LLD1", "LC1", "CLD1"])

    ##
    # Test that a compiler-specific linker setting overrides the corresponding linker-specific setting.
    # This test is important because it verifies that the most specific configuration takes precedence.
    
    # linker ld with only one rule
    # feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LLD1", "CLD1"])])
    # ld_linker = create_linker_node("ld", None, feature_rule_list)
    # all_linkers = {ld_linker.name: ld_linker}

    # project_type_node_ext = project_type_node.resolve_extends(None, all_linkers, {}).unwrap()
    # result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", all_linkers).unwrap()

    # assert result
    # assert result.name == "ld"
    # assert result.features.values == set(["CLC1", "LC1", "CLD1"])

    # linker ld with only one rule
    # feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LLD1", "CLC1"])])
    # ld_linker = create_linker_node("ld", None, feature_rule_list)
    # all_linkers = {ld_linker.name: ld_linker}

    # project_type_node_ext = project_type_node.resolve_extends(None, all_linkers, {}).unwrap()
    # result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", all_linkers).unwrap()

    # assert result
    # assert result.name == "ld"
    # assert result.features.values == set(["LC1", "CLC1", "CLD1"])

def test_get_specific_compiler():
    test_get_specific_compiler_from_project_type_specific_node()