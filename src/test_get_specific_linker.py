

from test_common import create_compiler_override_node, create_compiler_specific_override_node, create_feature_rule_node_list, create_feature_str_list, create_linker_node, create_linker_override_node, create_only_one_rule, create_profile_node, create_profile_override_node, create_profile_specific_override_node, create_project_type_override_node, create_project_type_specific_override_node, create_specific_linker_override_node, create_str_list, create_target_node
from toolchain.nodes.feature_node import FeatureRuleNodeList

def test_get_specific_linker_from_linker_specific_node():
    """
    Test that we extract linker specific from LinkersOverrideNode
    linkers:
      features: []
      ld:
        features: []

    If we have no linker specifics we must get the common linker configuration
    If we have a linker specifics we must get the linker configuration
    """
    # Test the following
    #
    # linkers:
    linker_override_node = create_linker_override_node(None, None, None)
    linker_override_node = linker_override_node.resolve_extends(None,{}).unwrap()
    linker_specific_override_node = linker_override_node.get_linker_specific_override("ld")

    assert linker_specific_override_node.name == "ld"
    assert linker_specific_override_node.flags.values == set([])

    # Test the following
    #
    # linkers:
    #   add-flags: ["C1"]
    common_flag = create_str_list(False, ["C1"], [])
    linker_override_node = create_linker_override_node(common_flag, None, None)
    linker_override_node = linker_override_node.resolve_extends(None,{}).unwrap()
    linker_specific_override_node = linker_override_node.get_linker_specific_override("ld")

    assert linker_specific_override_node.name == "ld"
    assert linker_specific_override_node.flags.values == set(["C1"])
    
    # Test the following
    #
    # linkers:
    #   add-flags: ["C1"]
    #   ld:
    #     add-flags: ["LD1"]
    ld_flags = create_str_list(False, ["LD1"], [])
    ld_linker = create_specific_linker_override_node("ld", ld_flags, None)
    linker_override_node = create_linker_override_node(common_flag, None, ld_linker)

    linker_override_node = linker_override_node.resolve_extends(None,{}).unwrap()
    linker_specific_override_node = linker_override_node.get_linker_specific_override("ld")

    assert linker_specific_override_node.name == "ld"
    assert linker_specific_override_node.flags.values == set(["C1", "LD1"])

    # Test the following
    # With only one rules we ld feature replace commmon feature
    #
    # linkers:
    #   add-features: ["LC1"]
    #   ld:
    #     add-features: ["LD1"]
    features = create_feature_str_list(False, ["LD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", None, features)
    features = create_feature_str_list(False, ["LC1"], [])
    linker_override_node = create_linker_override_node(None, features, linker_specific_override)
    features = create_feature_str_list(False, ["C1"], [])
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "LD1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    linker_override_node = linker_override_node.resolve_extends(None, {ld_linker.name: ld_linker}).unwrap()
    linker_specific = linker_override_node.get_linker_specific_override("ld")
    assert linker_specific
    assert linker_specific.name == "ld"
    assert linker_specific.features.values == set(["LD1"])


def test_get_specific_linker_from_compiler_specific_node():
    """
    compilers:
      add-defines: []
      enable-features: []
      gcc:
        add-defines: []
        enable-features: []
        linkers:
          enable-features: []
          ld:
            enable-features: []
    """
    # Test the following
    #
    #  - gcc:
    compiler = create_compiler_specific_override_node("gcc", None, None, None, None)
    compiler = compiler.resolve_extends(None,FeatureRuleNodeList(), {}).unwrap()
    result = compiler.get_linker_specific_override("ld")
    assert result
    assert result.name == "ld"
    assert result.flags.values == set([])

    # Test the following
    #
    #   - gcc:
    #     linkers:
    #       add-flags: ["LC1"]
    flag = create_str_list(False, ["LC1"], [])
    linker_override_node = create_linker_override_node(flag, None, None)
    flag = create_str_list(False, ["C1"], [])
    compiler = create_compiler_specific_override_node("gcc", flag, None, None, linker_override_node)
    compiler = compiler.resolve_extends(None, FeatureRuleNodeList(), {}).unwrap()
    linker_specific = compiler.get_linker_specific_override("ld")
    assert linker_specific
    assert linker_specific.name == "ld"
    assert linker_specific.flags.values == set(["LC1"])

    # Test the following
    #
    #   - gcc:
    #     add-flags: ["C1"]
    #     linkers:
    #       add-flags: ["LC1"]
    #       ld:
    #         add-flags: ["LD1"]
    flag = create_str_list(False, ["LD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", flag, None)
    flag = create_str_list(False, ["LC1"], [])
    linker_override_node = create_linker_override_node(flag, None, linker_specific_override)
    flag = create_str_list(False, ["C1"], [])
    compiler = create_compiler_specific_override_node("gcc", flag, None, None, linker_override_node)
    compiler = compiler.resolve_extends(None, FeatureRuleNodeList(), {}).unwrap()
    linker_specific = compiler.get_linker_specific_override("ld")
    assert linker_specific
    assert linker_specific.name == "ld"
    assert linker_specific.flags.values == set(["LD1", "LC1"])

    # Test the following
    # With only one rules we ld feature replace commmon feature
    #
    #   - gcc:
    #     add-features: ["C1"]
    #     linkers:
    #       add-features: ["LC1"]
    #       ld:
    #         add-features: ["LD1"]
    features = create_feature_str_list(False, ["LD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", None, features)
    features = create_feature_str_list(False, ["LC1"], [])
    linker_override_node = create_linker_override_node(None, features, linker_specific_override)
    features = create_feature_str_list(False, ["C1"], [])
    compiler = create_compiler_specific_override_node("gcc", None, features, None, linker_override_node)
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "LD1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    compiler = compiler.resolve_extends(None, FeatureRuleNodeList(), {ld_linker.name: ld_linker}).unwrap()
    linker_specific = compiler.get_linker_specific_override("ld")
    assert linker_specific
    assert linker_specific.name == "ld"
    assert linker_specific.features.values == set(["LD1"])


def test_get_specific_linker_from_project_type_specific_node():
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
      1- linkers specialization
      2- compiler's linker specialization
    2 is a more specialized linkers specific and must extends the 1, so the result must be 2 that extends 1.
    """
    # Test the following
    #
    # project-types:
    project_type_node = create_project_type_override_node([])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()
    result = project_type_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
    assert result.flags.values == set([])

    # Test the following
    #
    # project-types:
    #   - bin:
    #     linkers:
    #       add-flags: ["C1"]
    flag = create_str_list(False, ["C1"], [])
    linker_override_node = create_linker_override_node(flag, None, None)
    project_type_node_bin = create_project_type_specific_override_node("bin", linker_override_node, None)
    project_type_node = create_project_type_override_node([project_type_node_bin])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()

    result = project_type_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["C1"])

    # Test the following
    # project-types:
    # - bin:
    project_type_node_bin = create_project_type_specific_override_node("bin", None, None)
    project_type_node = create_project_type_override_node([project_type_node_bin])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()
    result = project_type_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
    assert result.flags.values == set([])

    # Test the following
    #
    # project-types:
    #   - bin:
    #     linkers:
    #       add-flags: ["C1"]
    #       ld:
    #         add-flags: ["LD1"]
    flag = create_str_list(False, ["LD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", flag, None)
    flag = create_str_list(False, ["C1"], [])
    linker_override_node = create_linker_override_node(flag, None, linker_specific_override)
    project_type_node_bin = create_project_type_specific_override_node("bin", linker_override_node, None)
    project_type_node = create_project_type_override_node([project_type_node_bin])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()
    
    result = project_type_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["C1", "LD1"])

    # Test the following
    # project-types:
    # - bin:
    #   compilers:
    #     add-flags: ["C1"]
    #     - gcc:
    #       linkers:
    #         add-flags: ["LC1"]
    #         ld:
    #           add-flags: ["LD1"]
    flag = create_str_list(False, ["LD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", flag, None)
    flag = create_str_list(False, ["LC1"], [])
    linker_override_node = create_linker_override_node(flag, None, linker_specific_override)
    flag = create_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flag, None, None, None) 
    gcc_compiler_specific = create_compiler_specific_override_node("gcc", None, None, None, linker_override_node) 
    compiler_override_node = create_compiler_override_node(common_compiler_specific, [gcc_compiler_specific] )
    project_type_node_bin = create_project_type_specific_override_node("bin", None, compiler_override_node)
    project_type_node = create_project_type_override_node([project_type_node_bin])
    project_type_node = project_type_node.resolve_extends(None,{}, {}).unwrap()
    
    result = project_type_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["LC1", "LD1"])

    # Test the following
    #
    # project-types:
    #   - bin:
    #     compilers:
    #       add-flags: ["C1"]
    #       - gcc:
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
    gcc_compiler_specific = create_compiler_specific_override_node("gcc", None, None, None, linker_override_node) 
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

    result = project_type_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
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
    features = create_feature_str_list(False, ["CLD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", None, features)
    features = create_feature_str_list(False, ["CLC1"], [])
    linker_override_node = create_linker_override_node(None, features, linker_specific_override)
    features = create_feature_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("", None, features, None, None) 
    gcc_compiler_specific = create_compiler_specific_override_node("gcc", None, None, None, linker_override_node) 
    compiler_override_node = create_compiler_override_node(common_compiler_specific, [gcc_compiler_specific] )
    
    # linkers:
    features = create_feature_str_list(False, ["LLD1"], [])
    linker_specific_override = create_specific_linker_override_node("ld", None, features)
    features = create_feature_str_list(False, ["LC1"], [])
    linker_override_node = create_linker_override_node(None, features, linker_specific_override)
    

    # bin:
    project_type_node_bin = create_project_type_specific_override_node("bin", linker_override_node, compiler_override_node)
    project_type_node = create_project_type_override_node([project_type_node_bin])

    ##
    # Test with rule that replace in linkers:

    # linker ld with only one rule
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "CLC1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    all_linkers = {ld_linker.name: ld_linker}
    
    project_type_node_ext = project_type_node.resolve_extends(None, all_linkers, {}).unwrap()
    result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.features.values == set(["LLD1", "CLC1", "CLD1"])


    ##
    # Test with rule that replace in compilers:

    # linker ld with only one rule
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["CLC1", "CLD1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    all_linkers = {ld_linker.name: ld_linker}

    project_type_node_ext = project_type_node.resolve_extends(None, all_linkers, {}).unwrap()
    result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.features.values == set(["LLD1", "LC1", "CLD1"])

    ##
    # Test that a compiler-specific linker setting overrides the corresponding linker-specific setting.
    # This test is important because it verifies that the most specific configuration takes precedence.
    
    # linker ld with only one rule
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LLD1", "CLD1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    all_linkers = {ld_linker.name: ld_linker}

    project_type_node_ext = project_type_node.resolve_extends(None, all_linkers, {}).unwrap()
    result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.features.values == set(["CLC1", "LC1", "CLD1"])

    # linker ld with only one rule
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LLD1", "CLC1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    all_linkers = {ld_linker.name: ld_linker}

    project_type_node_ext = project_type_node.resolve_extends(None, all_linkers, {}).unwrap()
    result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.features.values == set(["LC1", "CLC1", "CLD1"])


def test_get_specific_linker_from_profile_specific_node():
    """
    Test we extract linker specific from ProjectTypeNode
    profiles:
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
      project-types:
        project-type-name:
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
      1- profile linker specialization
      2- profile compiler's linker specialization
      3- project-type's linker specialization
    3 is more specialized than 2, that is a more specialized and must extends the 1, so the result must be 3 that extends 2 that extends 1.
    """
    # Test the following 
    #
    # debug:
    # 
    profile_node = create_profile_node("debug", None, None, None)
    profile_node = profile_node.resolve_extends(None, {}, {}).unwrap()
    result = profile_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
    assert result.features.values == set([])
    assert result.flags.values == set([])

    # Test the following 
    #
    # debug:
    #   linkers:
    #     add-flags: ["LC1"]
    #     ld:
    #       add-flags: ["LLD1"]
    flags = create_str_list(False, ["LLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["LC1"], [])
    linkers_node = create_linker_override_node(flags, None, ld_node)
    profile_node = create_profile_node("debug", None, linkers_node, None)
    profile_node = profile_node.resolve_extends(None, {}, {}).unwrap()
    result = profile_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["LC1", "LLD1"])


    # Test the following 
    #
    # debug:
    #   compilers:
    #     add-features: ["C1"]
    #     - gcc:
    #       linkers:
    #         add-features: ["CLC1"]
    #         ld:
    #           add-features: ["CLD1"]
    flags = create_str_list(False, ["CLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["CLC1"], [])
    linkers_node = create_linker_override_node(flags, None, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
    flags = create_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
    compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    profile_node = create_profile_node("debug", compilers_node, None, None)
    profile_node = profile_node.resolve_extends(None, {}, {}).unwrap()
    result = profile_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["CLC1", "CLD1"])

    # Test the following 
    #
    # debug:
    #   linkers:
    #     add-flags: ["LC1"]
    #     ld:
    #       add-flags: ["LLD1"]
    #   compilers:
    #     add-features: ["C1"]
    #     - gcc:
    #       linkers:
    #         add-features: ["CLC1"]
    #         ld:
    #           add-features: ["CLD1"]
    flags = create_str_list(False, ["LLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["LC1"], [])
    linkers_node = create_linker_override_node(flags, None, ld_node)
    flags = create_str_list(False, ["CLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["CLC1"], [])
    compiler_linkers_node = create_linker_override_node(flags, None, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, compiler_linkers_node)
    flags = create_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
    compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    profile_node = create_profile_node("debug", compilers_node, linkers_node, None)
    profile_node = profile_node.resolve_extends(None, {}, {}).unwrap()
    result = profile_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["LC1", "LLD1", "CLC1", "CLD1"])

    # Test the following
    #
    # debug:
    #   project-types:
    #     bin:
    #       linkers:
    #         add-flags: ["BLC1"]
    #         ld:
    #           add-flags: ["BLLD1"]
    flags = create_str_list(False, ["BLC1"], [])
    bin_ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["BLLD1"], [])
    linkers_node = create_linker_override_node(flags, None, bin_ld_node)
    bin_node = create_project_type_specific_override_node("bin", linkers_node, None)
    project_types_node = create_project_type_override_node([bin_node])
    profile_node = create_profile_node("debug", None, None, project_types_node)
    profile_node = profile_node.resolve_extends(None, {}, {}).unwrap()
    result = profile_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["BLC1", "BLLD1"])


    # Test the following
    #
    # debug:
    #   project-types:
    #     bin:
    #       compilers:
    #         add-features: ["BC1"]
    #         - gcc:
    #           linkers:
    #             add-features: ["BCLC1"]
    #             ld:
    #               add-features: ["BCLD1"]
    flags = create_str_list(False, ["BCLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["BCLC1"], [])
    linkers_node = create_linker_override_node(flags, None, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
    flags = create_str_list(False, ["BC1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
    compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    bin_node = create_project_type_specific_override_node("bin", None, compilers_node)
    project_types_node = create_project_type_override_node([bin_node])
    profile_node = create_profile_node("debug", None, None, project_types_node)
    profile_node = profile_node.resolve_extends(None, {}, {}).unwrap()
    result = profile_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["BCLC1", "BCLD1"])

    # Test the following
    #
    # debug:
    #   project-types:
    #     bin:
    #       linkers:
    #         add-flags: ["BLC1"]
    #         ld:
    #           add-flags: ["BLLD1"]
    #       compilers:
    #         add-features: ["BC1"]
    #         - gcc:
    #           linkers:
    #             add-features: ["BCLC1"]
    #             ld:
    #               add-features: ["BCLD1"]
    flags = create_str_list(False, ["BLLD1"], [])
    bin_ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["BLC1"], [])
    bin_linkers_node = create_linker_override_node(flags, None, bin_ld_node)
    flags = create_str_list(False, ["BCLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["BCLC1"], [])
    gcc_linkers_node = create_linker_override_node(flags, None, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, gcc_linkers_node)
    flags = create_str_list(False, ["BC1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
    bin_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    bin_node = create_project_type_specific_override_node("bin", bin_linkers_node, bin_compilers_node)
    project_types_node = create_project_type_override_node([bin_node])
    profile_node = create_profile_node("debug", None, None, project_types_node)
    profile_node = profile_node.resolve_extends(None, {}, {}).unwrap()
    result = profile_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1"])


    # Test the following
    #
    # debug:
    #   project-types:
    #     bin:
    #       linkers:
    #         add-flags: ["BLC1"]
    #         ld:
    #           add-flags: ["BLLD1"]
    #       compilers:
    #         add-features: ["BC1"]
    #         - gcc:
    #           linkers:
    #             add-features: ["BCLC1"]
    #             ld:
    #               add-features: ["BCLD1"]
    #   linkers:
    #     add-flags: ["LC1"]
    #     ld:
    #       add-flags: ["LLD1"]
    flags = create_str_list(False, ["LLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["LC1"], [])
    debug_linkers_node = create_linker_override_node(flags, None, ld_node)
    flags = create_str_list(False, ["BLLD1"], [])
    bin_ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["BLC1"], [])
    bin_linkers_node = create_linker_override_node(flags, None, bin_ld_node)
    flags = create_str_list(False, ["BCLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["BCLC1"], [])
    gcc_linkers_node = create_linker_override_node(flags, None, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, gcc_linkers_node)
    flags = create_str_list(False, ["BC1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
    bin_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    bin_node = create_project_type_specific_override_node("bin", bin_linkers_node, bin_compilers_node)
    project_types_node = create_project_type_override_node([bin_node])
    profile_node = create_profile_node("debug", None, debug_linkers_node, project_types_node)
    profile_node = profile_node.resolve_extends(None, {}, {}).unwrap()

    result = profile_node.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    
    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1", "LC1", "LLD1"])

    # Test the following
    #
    # debug:
    #   project-types:
    #     bin:
    #       linkers:
    #         add-flags: ["BLC1"]
    #         ld:
    #           add-flags: ["BLLD1"]
    #       compilers:
    #         add-flags: ["BC1"]
    #         - gcc:
    #           linkers:
    #             add-flags: ["BCLC1"]
    #             ld:
    #               add-flags: ["BCLD1"]
    #   compilers:
    #     add-flags: ["C1"]
    #     - gcc:
    #       linkers:
    #         add-flags: ["CLC1"]
    #         ld:
    #           add-flags: ["CLD1"]
    flags = create_str_list(False, ["CLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["CLC1"], [])
    linkers_node = create_linker_override_node(flags, None, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
    flags = create_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
    debug_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    flags = create_str_list(False, ["BLLD1"], [])
    bin_ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["BLC1"], [])
    bin_linkers_node = create_linker_override_node(flags, None, bin_ld_node)
    flags = create_str_list(False, ["BCLD1"], [])
    ld_node = create_specific_linker_override_node("ld", flags, None)
    flags = create_str_list(False, ["BCLC1"], [])
    gcc_linkers_node = create_linker_override_node(flags, None, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, gcc_linkers_node)
    flags = create_str_list(False, ["BC1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
    bin_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    bin_node = create_project_type_specific_override_node("bin", bin_linkers_node, bin_compilers_node)
    project_types_node = create_project_type_override_node([bin_node])
    profile_node = create_profile_node("debug", debug_compilers_node, None, project_types_node)
    profile_node_ext = profile_node.resolve_extends(None, {}, {}).unwrap()

    result = profile_node_ext.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    
    assert result
    assert result.name == "ld"
    assert result.flags.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1", "CLC1", "CLD1"])

    # Test the following
    #
    # debug:
    #   project-types:
    #     bin:
    #       linkers:
    #         add-features: ["BLC1"]
    #         ld:
    #           add-features: ["BLLD1"]
    #       compilers:
    #         add-features: ["BC1"]
    #         - gcc:
    #           linkers:
    #             add-features: ["BCLC1"]
    #             ld:
    #               add-features: ["BCLD1"]
    #   linkers:
    #     add-features: ["LC1"]
    #     ld:
    #       add-features: ["LLD1"]
    #   compilers:
    #     add-features: ["C1"]
    #     - gcc:
    #       linkers:
    #         add-features: ["CLC1"]
    #         ld:
    #           add-features: ["CLD1"]
    features = create_feature_str_list(False, ["LLD1"], [])
    ld_node = create_specific_linker_override_node("ld", None, features)
    features = create_feature_str_list(False, ["LC1"], [])
    debug_linkers_node = create_linker_override_node(None, features, ld_node)
    features = create_feature_str_list(False, ["CLD1"], [])
    ld_node = create_specific_linker_override_node("ld", None, features)
    features = create_feature_str_list(False, ["CLC1"], [])
    linkers_node = create_linker_override_node(None, features, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
    features = create_feature_str_list(False, ["C1"], [])
    common_compiler_specific = create_compiler_specific_override_node("", None, features, None, None) 
    debug_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    features = create_feature_str_list(False, ["BLLD1"], [])
    bin_ld_node = create_specific_linker_override_node("ld", None, features)
    features = create_feature_str_list(False, ["BLC1"], [])
    bin_linkers_node = create_linker_override_node(None, features, bin_ld_node)
    features = create_feature_str_list(False, ["BCLD1"], [])
    ld_node = create_specific_linker_override_node("ld", None, features)
    features = create_feature_str_list(False, ["BCLC1"], [])
    gcc_linkers_node = create_linker_override_node(None, features, ld_node)
    gcc_node = create_compiler_specific_override_node("gcc", None, None, None, gcc_linkers_node)
    features = create_feature_str_list(False, ["BC1"], [])
    common_compiler_specific = create_compiler_specific_override_node("",None, features, None, None) 
    bin_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
    bin_node = create_project_type_specific_override_node("bin", bin_linkers_node, bin_compilers_node)
    project_types_node = create_project_type_override_node([bin_node])
    profile_node = create_profile_node("debug", debug_compilers_node, debug_linkers_node, project_types_node)
    profile_node_ext = profile_node.resolve_extends(None, {}, {}).unwrap()

    # Check "ld"
    result = profile_node_ext.get_linker_specific_override("bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
    
    assert result
    assert result.name == "ld"
    assert result.features.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1", "CLC1", "CLD1", "LC1", "LLD1"])

    # Check "unkown" linker
    result = profile_node_ext.get_linker_specific_override("bin", "gcc", "unkown", FeatureRuleNodeList(), {}).unwrap()
        
    assert result
    assert result.name == "unkown"
    assert result.features.values == set(["LC1", "CLC1", "BCLC1", "BLC1"])

    # Check "unkown" compiler
    result = profile_node_ext.get_linker_specific_override("bin", "unkown", "ld", FeatureRuleNodeList(), {}).unwrap()
        
    assert result
    assert result.name == "ld"
    assert result.features.values == set(["LC1", "LLD1", "BLC1", "BLLD1"])

    # Check "unkown" linker and "unkown" compiler
    result = profile_node_ext.get_linker_specific_override("bin", "unkown", "unkown", FeatureRuleNodeList(), {}).unwrap()
        
    assert result
    assert result.name == "unkown"
    assert result.features.values == set(["LC1", "BLC1"])


    # Check "unkown" linker and "unkown" compiler and "unkown" project type
    result = profile_node_ext.get_linker_specific_override("unkown", "unkown", "unkown", FeatureRuleNodeList(), {}).unwrap()
        
    assert result
    assert result.name == "unkown"
    assert result.features.values == set(["LC1"])

    ##
    # Test with rule that replace in linkers:

    # linker ld with only one rule
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "LLD1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    all_linkers = {ld_linker.name: ld_linker}
    
    project_type_node_ext = profile_node.resolve_extends(None, all_linkers, {}).unwrap()
    result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.features.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1", "CLC1", "CLD1", "LLD1"])

    ##
    # Test with rule that replace in compilers:

    # linker ld with only one rule
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "CLC1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    all_linkers = {ld_linker.name: ld_linker}
    
    project_type_node_ext = profile_node.resolve_extends(None, all_linkers, {}).unwrap()
    result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.features.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1", "CLC1", "CLD1", "LLD1"])

    ##
    # Test with rule that replace in project type linkers:

    # linker ld with only one rule
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "BLC1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    all_linkers = {ld_linker.name: ld_linker}
    
    project_type_node_ext = profile_node.resolve_extends(None, all_linkers, {}).unwrap()
    result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.features.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1", "CLC1", "CLD1", "LLD1"])

    ##
    # Test with rule that replace in project type compiler linkers:

    # linker ld with only one rule
    feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "BCLD1"])])
    ld_linker = create_linker_node("ld", None, feature_rule_list)
    all_linkers = {ld_linker.name: ld_linker}
    
    project_type_node_ext = profile_node.resolve_extends(None, all_linkers, {}).unwrap()
    result = project_type_node_ext.get_linker_specific_override("bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

    assert result
    assert result.name == "ld"
    assert result.features.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1", "CLC1", "CLD1", "LLD1"])

def test_get_specific_linker_from_target_specific_node():
  """
  targets:
  - name: x86_64-unknown-linux-gnu
    icon : 🐧 🍎 🟪 🧩 💻
    arch:  x86_64, i686, aarch64, arm
    vendor: pc, unknown
    os: windows, linux, macos, none
    abi: msvc, gnu, musl, none
    endianness: little, big
    supported-compilers:[] List of supported compilers, also support compiler that extends supported compilers
    default-compiler: Default compiler to use if multiple supported compilers are available, default-linker is defind in msvc-compiler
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
    project-types:
      project-type-name:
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
    profiles:
      profile-name:
        name:
        description:
        icon:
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
        project-types:
          project-type-name:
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
  """
  # Test the following 
  #
  # targets:
  #   - x86_64-unknown-linux-gnu:
  target_node = create_target_node("x86_64-unknown-linux-gnu", None, None, None, None)
  target_node_ext = target_node.resolve_extends(None, {}, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

  assert result
  assert result.name == "ld"
  assert result.flags.values == set([])
  assert result.features.values == set([])

  # Test the following 
  #
  # targets:
  #   - x86_64-unknown-linux-gnu:
  #     linkers:
  #       add-flags: ["LC1"]
  #       ld:
  #         add-flags: ["LLD1"]
  flags = create_str_list(False, ["LLD1"], [])
  ld_node = create_specific_linker_override_node("ld", flags, None)
  flags = create_str_list(False, ["LC1"], [])
  linkers_node = create_linker_override_node(flags, None, ld_node)
  target_node = create_target_node("x86_64-unknown-linux-gnu", None, linkers_node, None, None)
  target_node_ext = target_node.resolve_extends(None, {}, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

  assert result
  assert result.name == "ld"
  assert result.flags.values == set(["LC1", "LLD1"])

  # Test the following 
  #
  # targets:
  #   - x86_64-unknown-linux-gnu:
  #     compilers:
  #       add-features: ["C1"]
  #       - gcc:
  #         linkers:
  #           add-features: ["CLC1"]
  #           ld:
  #             add-features: ["CLD1"]
  flags = create_str_list(False, ["CLD1"], [])
  ld_node = create_specific_linker_override_node("ld", flags, None)
  flags = create_str_list(False, ["CLC1"], [])
  linkers_node = create_linker_override_node(flags, None, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
  flags = create_str_list(False, ["C1"], [])
  common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
  compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
  target_node = create_target_node("x86_64-unknown-linux-gnu", compilers_node, None, None, None)
  target_node_ext = target_node.resolve_extends(None, {}, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()
  assert result
  assert result.name == "ld"
  assert result.flags.values == set(["CLC1", "CLD1"])

  # Test the following 
  #
  # targets:
  #   - x86_64-unknown-linux-gnu:
  #     linkers:
  #       add-flags: ["LC1"]
  #       ld:
  #         add-flags: ["LLD1"]
  #     compilers:
  #       add-features: ["C1"]
  #       - gcc:
  #         linkers:
  #           add-features: ["CLC1"]
  #           ld:
  #             add-features: ["CLD1"]
  flags = create_str_list(False, ["LLD1"], [])
  ld_node = create_specific_linker_override_node("ld", flags, None)
  flags = create_str_list(False, ["LC1"], [])
  linkers_node = create_linker_override_node(flags, None, ld_node)
  flags = create_str_list(False, ["CLD1"], [])
  ld_node = create_specific_linker_override_node("ld", flags, None)
  flags = create_str_list(False, ["CLC1"], [])
  compiler_linkers_node = create_linker_override_node(flags, None, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, compiler_linkers_node)
  flags = create_str_list(False, ["C1"], [])
  common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
  compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
  target_node = create_target_node("x86_64-unknown-linux-gnu", compilers_node, linkers_node, None, None)
  target_node_ext = target_node.resolve_extends(None, {}, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

  assert result
  assert result.name == "ld"
  assert result.flags.values == set(["LC1", "LLD1", "CLC1", "CLD1"])


  # Test the following
  #
  # targets:
  #   - x86_64-unknown-linux-gnu:
  #     project-types:
  #       bin:
  #         linkers:
  #           add-features: ["BLC1"]
  #           ld:
  #             add-features: ["BLLD1"]
  #         compilers:
  #           add-features: ["BC1"]
  #           - gcc:
  #             linkers:
  #               add-features: ["BCLC1"]
  #               ld:
  #                 add-features: ["BCLD1"]
  flags = create_str_list(False, ["BLLD1"], [])
  ld_node = create_specific_linker_override_node("ld", flags, None)
  flags = create_str_list(False, ["BLC1"], [])
  linkers_node = create_linker_override_node(flags, None, ld_node)
  flags = create_str_list(False, ["BCLD1"], [])
  ld_node = create_specific_linker_override_node("ld", flags, None)
  flags = create_str_list(False, ["BCLC1"], [])
  compiler_linkers_node = create_linker_override_node(flags, None, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, compiler_linkers_node)
  flags = create_str_list(False, ["BC1"], [])
  common_compiler_specific = create_compiler_specific_override_node("",flags, None, None, None) 
  compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
  bin_node = create_project_type_specific_override_node("bin", linkers_node, compilers_node)
  project_types_node = create_project_type_override_node([bin_node])
  target_node = create_target_node("x86_64-unknown-linux-gnu", None, None, project_types_node, None)
  target_node_ext = target_node.resolve_extends(None, {}, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

  assert result
  assert result.name == "ld"
  assert result.flags.values == set(["BCLD1", "BCLC1", "BLLD1", "BLC1"])

  # Test the following
  #
  # targets:
  #   - x86_64-unknown-linux-gnu:
  #     profiles:
  #       debug:
  #         project-types:
  #           bin:
  #             linkers:
  #               add-features: ["DBLC1"]
  #               ld:
  #                 add-features: ["DBLLD1"]
  #             compilers:
  #               add-features: ["DBC1"]
  #               - gcc:
  #                 linkers:
  #                   add-features: ["DBCLC1"]
  #                   ld:
  #                     add-features: ["DBCLD1"]
  #         linkers:
  #           add-features: ["DLC1"]
  #           ld:
  #             add-features: ["DLLD1"]
  #         compilers:
  #           add-features: ["DC1"]
  #           - gcc:
  #             linkers:
  #               add-features: ["DCLC1"]
  #               ld:
  #                 add-features: ["DCLD1"]

  # compilers:
  features = create_feature_str_list(False, ["DCLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["DCLC1"], [])
  linkers_node = create_linker_override_node(None, features, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
  features = create_feature_str_list(False, ["DC1"], [])
  common_compiler_specific = create_compiler_specific_override_node("", None, features, None, None) 
  debug_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])

  # linkers:
  features = create_feature_str_list(False, ["DLLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["DLC1"], [])
  debug_linkers_node = create_linker_override_node(None, features, ld_node)

  #project-types:
  features = create_feature_str_list(False, ["DBCLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["DBCLC1"], [])
  linkers_node = create_linker_override_node(None, features, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
  features = create_feature_str_list(False, ["DBC1"], [])
  common_compiler_specific = create_compiler_specific_override_node("", None, features, None, None) 
  project_type_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
  features = create_feature_str_list(False, ["DBLLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["DBLC1"], [])
  project_type_linkers_node = create_linker_override_node(None, features, ld_node)
  bin_node = create_project_type_specific_override_node("bin", project_type_linkers_node, project_type_compilers_node)
  project_types_node = create_project_type_override_node([bin_node])

  # debug:
  profile_debug_node = create_profile_specific_override_node("debug", debug_compilers_node, debug_linkers_node, project_types_node)
  # profile:
  profile_node = create_profile_override_node([profile_debug_node])
  # x86_64-unknown-linux-gnu:
  target_node = create_target_node("x86_64-unknown-linux-gnu", None, None, None, profile_node)
  target_node_ext = target_node.resolve_extends(None, {}, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

  assert result
  assert result.name == "ld"
  assert result.features.values == set(["DCLD1", "DCLC1", "DLLD1", "DLC1", "DBCLD1", "DBCLC1", "DBLLD1", "DBLC1" ])
 
  # Test the following
  #
  # targets:
  #   - x86_64-unknown-linux-gnu:
  #     project-types:
  #       bin:
  #         linkers:
  #           add-features: ["BLC1"]
  #           ld:
  #             add-features: ["BLLD1"]
  #         compilers:
  #           add-features: ["BC1"]
  #           - gcc:
  #             linkers:
  #               add-features: ["BCLC1"]
  #               ld:
  #                 add-features: ["BCLD1"]
  #     profiles:
  #       debug:
  #         project-types:
  #           bin:
  #             linkers:
  #               add-features: ["DBLC1"]
  #               ld:
  #                 add-features: ["DBLLD1"]
  #             compilers:
  #               add-features: ["DBC1"]
  #               - gcc:
  #                 linkers:
  #                   add-features: ["DBCLC1"]
  #                   ld:
  #                     add-features: ["DBCLD1"]
  #         linkers:
  #           add-features: ["DLC1"]
  #           ld:
  #             add-features: ["DLLD1"]
  #         compilers:
  #           add-features: ["DC1"]
  #           - gcc:
  #             linkers:
  #               add-features: ["DCLC1"]
  #               ld:
  #                 add-features: ["DCLD1"]
  #     linkers:
  #       add-flags: ["LC1"]
  #       ld:
  #         add-flags: ["LLD1"]
  #     compilers:
  #       add-features: ["C1"]
  #       - gcc:
  #         linkers:
  #           add-features: ["CLC1"]
  #           ld:
  #             add-features: ["CLD1"]
  
  # linkers:
  features = create_feature_str_list(False, ["LLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["LC1"], [])
  target_linkers_node = create_linker_override_node(None, features, ld_node)

  # compilers:
  features = create_feature_str_list(False, ["CLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["CLC1"], [])
  linkers_node = create_linker_override_node(None, features, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
  features = create_feature_str_list(False, ["C1"], [])
  common_compiler_specific = create_compiler_specific_override_node("", None, features, None, None) 
  target_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])

  # profile:
  features = create_feature_str_list(False, ["DCLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["DCLC1"], [])
  linkers_node = create_linker_override_node(None, features, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
  features = create_feature_str_list(False, ["DC1"], [])
  common_compiler_specific = create_compiler_specific_override_node("", None, features, None, None) 
  debug_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])

  features = create_feature_str_list(False, ["DLLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["DLC1"], [])
  debug_linkers_node = create_linker_override_node(None, features, ld_node)

  features = create_feature_str_list(False, ["DBCLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["DBCLC1"], [])
  linkers_node = create_linker_override_node(None, features, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, linkers_node)
  features = create_feature_str_list(False, ["DBC1"], [])
  common_compiler_specific = create_compiler_specific_override_node("", None, features, None, None) 
  project_type_compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
  features = create_feature_str_list(False, ["DBLLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["DBLC1"], [])
  project_type_linkers_node = create_linker_override_node(None, features, ld_node)
  bin_node = create_project_type_specific_override_node("bin", project_type_linkers_node, project_type_compilers_node)
  project_types_node = create_project_type_override_node([bin_node])

  profile_debug_node = create_profile_specific_override_node("debug", debug_compilers_node, debug_linkers_node, project_types_node)
  target_profile_node = create_profile_override_node([profile_debug_node])

  # project-types:
  features = create_feature_str_list(False, ["BLLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["BLC1"], [])
  linkers_node = create_linker_override_node(None, features, ld_node)
  features = create_feature_str_list(False, ["BCLD1"], [])
  ld_node = create_specific_linker_override_node("ld", None, features)
  features = create_feature_str_list(False, ["BCLC1"], [])
  compiler_linkers_node = create_linker_override_node(None, features, ld_node)
  gcc_node = create_compiler_specific_override_node("gcc", None, None, None, compiler_linkers_node)
  features = create_feature_str_list(False, ["BC1"], [])
  common_compiler_specific = create_compiler_specific_override_node("",None, features, None, None) 
  compilers_node = create_compiler_override_node(common_compiler_specific, [gcc_node])
  bin_node = create_project_type_specific_override_node("bin", linkers_node, compilers_node)
  target_project_types_node = create_project_type_override_node([bin_node])

  # x86_64-unknown-linux-gnu:
  target_node = create_target_node("x86_64-unknown-linux-gnu", target_compilers_node, target_linkers_node, target_project_types_node, target_profile_node )
  target_node_ext = target_node.resolve_extends(None, {}, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", FeatureRuleNodeList(), {}).unwrap()

   # Check "ld"
  assert result
  assert result.name == "ld"
  assert result.features.values == set(["DCLD1", "DCLC1", "DLLD1", "DLC1", "DBCLD1", "DBCLC1", "DBLLD1", "DBLC1",
                                        "BCLD1", "BCLC1", "BLLD1", "BLC1",
                                        "LC1", "LLD1",
                                        "CLC1", "CLD1"])

  # Check "unkown" linker
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "unkown", FeatureRuleNodeList(), {}).unwrap()
      
  assert result
  assert result.name == "unkown"
  assert result.features.values == set(["DCLC1","DLC1",  "DBCLC1", "DBLC1",
                                        "BCLC1", "BLC1",
                                        "LC1", 
                                        "CLC1"])

  # Check "unkown" compiler
  result = target_node_ext.get_linker_specific_override("debug","bin", "unkown", "ld", FeatureRuleNodeList(), {}).unwrap()
      
  assert result
  assert result.name == "ld"
  assert result.features.values == set(["BLC1", "BLLD1",
                                        "DBLC1", "DBLLD1",
                                        "DLC1", "DLLD1",
                                        "LC1", "LLD1"])

  # Check "unkown" linker and "unkown" compiler
  result = target_node_ext.get_linker_specific_override("debug", "bin", "unkown", "unkown", FeatureRuleNodeList(), {}).unwrap()
      
  assert result
  assert result.name == "unkown"
  assert result.features.values == set(["BLC1", 
                                        "DBLC1",
                                        "DLC1",
                                        "LC1"])


  # Check "unkown" linker, "unkown" compiler and "unkown" project type
  result = target_node_ext.get_linker_specific_override("debug", "unkown", "unkown", "unkown", FeatureRuleNodeList(), {}).unwrap()
      
  assert result
  assert result.name == "unkown"
  assert result.features.values == set(["DLC1",
                                        "LC1"])


  # Check "unkown" profile, "unkown" linker, "unkown" compiler and "unkown" project type
  result = target_node_ext.get_linker_specific_override("unkown", "unkown", "unkown", "unkown", FeatureRuleNodeList(), {}).unwrap()
      
  assert result
  assert result.name == "unkown"
  assert result.features.values == set(["LC1"])


  ##
  # Test with rule that replace in linkers:

  # linker ld with only one rule
  feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "LLD1"])])
  ld_linker = create_linker_node("ld", None, feature_rule_list)
  all_linkers = {ld_linker.name: ld_linker}
  
  target_node_ext = target_node.resolve_extends(None, all_linkers, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()
  

  assert result
  assert result.name == "ld"
  assert result.features.values == set(["DCLD1", "DCLC1", "DLLD1", "DLC1", "DBCLD1", "DBCLC1", "DBLLD1", "DBLC1",
                                        "BCLD1", "BCLC1", "BLLD1", "BLC1",
                                        "LLD1",
                                        "CLC1", "CLD1"])

  ##
  # Test with rule that replace in compilers:

  # linker ld with only one rule
  feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "CLD1"])])
  ld_linker = create_linker_node("ld", None, feature_rule_list)
  all_linkers = {ld_linker.name: ld_linker}
  
  target_node_ext = target_node.resolve_extends(None, all_linkers, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()
  

  assert result
  assert result.name == "ld"
  assert result.features.values == set(["DCLD1", "DCLC1", "DLLD1", "DLC1", "DBCLD1", "DBCLC1", "DBLLD1", "DBLC1",
                                        "BCLD1", "BCLC1", "BLLD1", "BLC1",
                                        "LLD1",
                                        "CLC1", "CLD1"])

  ##
  # Test with rule that replace in project type linkers:

  # linker ld with only one rule
  feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "BLLD1"])])
  ld_linker = create_linker_node("ld", None, feature_rule_list)
  all_linkers = {ld_linker.name: ld_linker}
  
  target_node_ext = target_node.resolve_extends(None, all_linkers, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()
  

  assert result
  assert result.name == "ld"
  assert result.features.values == set(["DCLD1", "DCLC1", "DLLD1", "DLC1", "DBCLD1", "DBCLC1", "DBLLD1", "DBLC1",
                                        "BCLD1", "BCLC1", "BLLD1", "BLC1",
                                        "LLD1",
                                        "CLC1", "CLD1"])
 

  ##
  # Test with rule that replace in project type compiler linkers:

  # linker ld with only one rule
  feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "BCLD1"])])
  ld_linker = create_linker_node("ld", None, feature_rule_list)
  all_linkers = {ld_linker.name: ld_linker}
  
  target_node_ext = target_node.resolve_extends(None, all_linkers, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()
  

  assert result
  assert result.name == "ld"
  assert result.features.values == set(["DCLD1", "DCLC1", "DLLD1", "DLC1", "DBCLD1", "DBCLC1", "DBLLD1", "DBLC1",
                                        "BCLD1", "BCLC1", "BLLD1", "BLC1",
                                        "LLD1",
                                        "CLC1", "CLD1"])

  ##
  # Test with rule that replace in profiles linkers:

  # linker ld with only one rule
  feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "DLLD1"])])
  ld_linker = create_linker_node("ld", None, feature_rule_list)
  all_linkers = {ld_linker.name: ld_linker}
  
  target_node_ext = target_node.resolve_extends(None, all_linkers, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

  assert result
  assert result.name == "ld"
  assert result.features.values == set(["DCLD1", "DCLC1", "DLLD1", "DLC1", "DBCLD1", "DBCLC1", "DBLLD1", "DBLC1",
                                        "BCLD1", "BCLC1", "BLLD1", "BLC1",
                                        "LLD1",
                                        "CLC1", "CLD1"])
  
  ##
  # Test with rule that replace in profiles compiler linkers:

  # linker ld with only one rule
  feature_rule_list = create_feature_rule_node_list([create_only_one_rule("_", "", ["LC1", "DBCLD1"])])
  ld_linker = create_linker_node("ld", None, feature_rule_list)
  all_linkers = {ld_linker.name: ld_linker}
  
  target_node_ext = target_node.resolve_extends(None, all_linkers, {}).unwrap()
  result = target_node_ext.get_linker_specific_override("debug", "bin", "gcc", "ld", ld_linker.feature_rule_list, {}).unwrap()

  assert result
  assert result.name == "ld"
  assert result.features.values == set(["DCLD1", "DCLC1", "DLLD1", "DLC1", "DBCLD1", "DBCLC1", "DBLLD1", "DBLC1",
                                        "BCLD1", "BCLC1", "BLLD1", "BLC1",
                                        "LLD1",
                                        "CLC1", "CLD1"])
  
def test_get_specific_linker():
  test_get_specific_linker_from_linker_specific_node()
  test_get_specific_linker_from_compiler_specific_node()
  test_get_specific_linker_from_project_type_specific_node()
  test_get_specific_linker_from_profile_specific_node()
  test_get_specific_linker_from_target_specific_node()