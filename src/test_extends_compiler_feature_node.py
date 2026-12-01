# - name:
#     description:
#     flags: [] # Add/remove flags
#     features: [] # Add/remove features
#     args:
#       min: 1
#       max: ~
#       separator: ","
#       pattern: "*.lib"
#     linkers:
#       features: []
#       linker-name:
#         features: []
from test_common import create_feature_rule_node_list, create_feature_str_list, create_linker_override_node, create_linker_override_node_L0, create_linker_override_node_L1, create_linker_override_node_L2, create_linker_override_node_a_1, create_only_one_rule, create_str_list
from toolchain.nodes.compiler_nodes import CompilerFeatureNode
from toolchain.nodes.feature_node import FeatureRuleNodeList
from toolchain.nodes.linker_nodes import LinkerNode

def test_extends_parent_empty_1():
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    result = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {}, FeatureRuleNodeList()).unwrap()

    assert result.name == "level 0"
    assert result.description == "feature level 0"
    assert result.flags.override == False
    assert result.flags.values == set(["L0_2"])
    assert result.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert result.features.override == False
    assert result.features.values == set(["L0_F2", "L0_F3"])
    assert result.features.remove_modifiers.values == set( ["L0_F1"])
    assert result.linkers.common_linker.features.is_empty()
    assert result.linkers.common_linker.flags.is_empty()
    assert len(result.linkers.linker_overrides) == 0

def test_extends_parent_empty_2():
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(True, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(True, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    result = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},FeatureRuleNodeList()).unwrap()

    assert result.name == "level 0"
    assert result.description == "feature level 0"
    assert result.flags.override == True
    assert result.flags.values == set(["L0_2"])
    assert result.flags.remove_modifiers.values == set(["L0_1", "L0_3"] )
    assert result.features.override == True
    assert result.features.values == set(["L0_F2", "L0_F3"])
    assert result.features.remove_modifiers.values == set( ["L0_F1"])
    assert result.linkers.common_linker.features.is_empty()
    assert result.linkers.common_linker.flags.is_empty()
    assert len(result.linkers.linker_overrides) == 0

def test_extends_parent_empty_linker_override_1():
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0()

    result = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {}, FeatureRuleNodeList()).unwrap()

    assert result.name == "level 0"
    assert result.description == "feature level 0"
    assert result.flags.override == False
    assert result.flags.values == set(["L0_2"])
    assert result.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert result.features.override == False
    assert result.features.values == set(["L0_F2", "L0_F3"])
    assert result.features.remove_modifiers.values == set( ["L0_F1"])
    assert result.linkers.common_linker.flags.override == False
    assert result.linkers.common_linker.flags.values == set(["CL0_2"])
    assert result.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert result.linkers.common_linker.features.override == False
    assert result.linkers.common_linker.features.values == set(["CL0_F2"])
    assert result.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = result.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == False
    assert ld.flags.values == set(["CL0_2", "CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == False
    assert ld.features.values == set(["CL0_F2", "CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 

def test_extends_parent_empty_linker_override_2():
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(True, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(True, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0()

    result = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},FeatureRuleNodeList()).unwrap()

    assert result.name == "level 0"
    assert result.description == "feature level 0"
    assert result.flags.override == True
    assert result.flags.values == set(["L0_2"])
    assert result.flags.remove_modifiers.values == set(["L0_1", "L0_3"] )
    assert result.features.override == True
    assert result.features.values == set(["L0_F2", "L0_F3"])
    assert result.features.remove_modifiers.values == set( ["L0_F1"])
    assert result.linkers.common_linker.flags.override == False
    assert result.linkers.common_linker.flags.values == set(["CL0_2"])
    assert result.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert result.linkers.common_linker.features.override == False
    assert result.linkers.common_linker.features.values == set(["CL0_F2"])
    assert result.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = result.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == False
    assert ld.flags.values == set(["CL0_2", "CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == False
    assert ld.features.values == set(["CL0_F2", "CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 

def test_extends_no_rules_1():
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},FeatureRuleNodeList()).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(False, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(False, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {}, FeatureRuleNodeList()).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == False
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"] )
    assert feature_level_1.features.override == False
    assert feature_level_1.features.values == set(["L0_F2", "L0_F3", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"] )
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(False, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(False, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {}, FeatureRuleNodeList()).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == False
    assert feature_level_2.flags.values == set(["L0_2", "L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set( ["L2_1", "L2_3"] )
    assert feature_level_2.features.override == False
    assert feature_level_2.features.values == set(["L0_F2", "L0_F3", "L1_F2", "L1_F3", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_no_rules_2():
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {}, FeatureRuleNodeList()).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(True, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(True, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {}, FeatureRuleNodeList()).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == True
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"] )
    assert feature_level_1.features.override == True
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0


    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(False, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(False, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {}, FeatureRuleNodeList()).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == False
    assert feature_level_2.flags.values == set(["L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"])
    assert feature_level_2.features.override == False
    assert feature_level_2.features.values == set(["L1_F2", "L1_F3", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0


def test_extends_no_rules_3():
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},FeatureRuleNodeList()).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(False, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(False, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0,{}, FeatureRuleNodeList()).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == False
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == False
    assert feature_level_1.features.values == set(["L0_F2", "L0_F3", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(True, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(True, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},FeatureRuleNodeList()).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == True
    assert feature_level_2.flags.values == set(["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set( ["L2_1", "L2_3"] )
    assert feature_level_2.features.override == True
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_no_rules_4():
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"),{}, FeatureRuleNodeList()).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(True, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(True, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0,{}, FeatureRuleNodeList()).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == True
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set( ["L1_1", "L1_3"])
    assert feature_level_1.features.override == True
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"] )
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(True, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(True, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{}, FeatureRuleNodeList()).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == True
    assert feature_level_2.flags.values == set(["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"])
    assert feature_level_2.features.override == True
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_1():
    onlyone_rule = create_only_one_rule("one rule F3", "OnlyOne F3", ["L0_F3", "L1_F3", "L2_F3"])
    feature_rule_list = create_feature_rule_node_list([onlyone_rule])
       
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},feature_rule_list).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(False, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(False, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0,{}, feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == False
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == False
    assert feature_level_1.features.values == set(["L0_F2", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(False, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(False, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == False
    assert feature_level_2.flags.values == set(["L0_2", "L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"])
    assert feature_level_2.features.override == False
    assert feature_level_2.features.values == set(["L0_F2", "L1_F2", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_2():
    onlyone_rule = create_only_one_rule("one rule F3", "OnlyOne F3", ["L0_F3", "L1_F3", "L2_F3"])
    feature_rule_list = create_feature_rule_node_list([onlyone_rule])
       
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(True, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(True, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},feature_rule_list).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(False, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(False, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {},feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == False
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == False
    assert feature_level_1.features.values == set(["L0_F2", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0
    
    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(False, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(False, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == False
    assert feature_level_2.flags.values == set(["L0_2", "L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == False
    assert feature_level_2.features.values == set(["L0_F2", "L1_F2", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_3():
    onlyone_rule = create_only_one_rule("one rule F3", "OnlyOne F3", ["L0_F3", "L1_F3", "L2_F3"])
    feature_rule_list = create_feature_rule_node_list([onlyone_rule])
       
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"),{}, feature_rule_list).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(True, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(True, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {},feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == True
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == True
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(False, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(False, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == False
    assert feature_level_2.flags.values == set(["L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"])
    assert feature_level_2.features.override == False
    assert feature_level_2.features.values == set(["L1_F2", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_4():
    onlyone_rule = create_only_one_rule("one rule F3", "OnlyOne F3", ["L0_F3", "L1_F3", "L2_F3"])
    feature_rule_list = create_feature_rule_node_list([onlyone_rule])
       
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},feature_rule_list).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(False, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(False, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {},feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == False
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == False
    assert feature_level_1.features.values == set(["L0_F2", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(True, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(True, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == True
    assert feature_level_2.flags.values == set(["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"])
    assert feature_level_2.features.override == True
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_5():
    onlyone_rule = create_only_one_rule("one rule F3", "OnlyOne F3", ["L0_F3", "L1_F3", "L2_F3"])
    feature_rule_list = create_feature_rule_node_list([onlyone_rule])
       
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(True, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(True, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},feature_rule_list).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(True, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(True, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {},feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == True
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == True
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(False, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(False, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == False
    assert feature_level_2.flags.values == set(["L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"])
    assert feature_level_2.features.override == False
    assert feature_level_2.features.values == set(["L1_F2", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"] )
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_6():
    onlyone_rule = create_only_one_rule("one rule F3", "OnlyOne F3", ["L0_F3", "L1_F3", "L2_F3"])
    feature_rule_list = create_feature_rule_node_list([onlyone_rule])
       
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(True, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(True, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},feature_rule_list).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(False, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(False, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {},feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == False
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == False
    assert feature_level_1.features.values == set(["L0_F2", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(True, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(True, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == True
    assert feature_level_2.flags.values == set(["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"])
    assert feature_level_2.features.override == True
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0


def test_extends_7():
    onlyone_rule = create_only_one_rule("one rule F3", "OnlyOne F3", ["L0_F3", "L1_F3", "L2_F3"])
    feature_rule_list = create_feature_rule_node_list([onlyone_rule])
       
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(False, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(False, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {},feature_rule_list).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(True, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(True, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {},feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == True
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == True
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(True, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(True, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == True
    assert feature_level_2.flags.values == set(["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == True
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_8():
    onlyone_rule = create_only_one_rule("one rule F3", "OnlyOne F3", ["L0_F3", "L1_F3", "L2_F3"])
    feature_rule_list = create_feature_rule_node_list([onlyone_rule])
       
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level 0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(True, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(True, ["L0_F1", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node(None, None, None)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"),{}, feature_rule_list).unwrap()

    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(True, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(True, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node(None, None, None)

    feature_level_1 = feature_level_1.resolve_extends(feature_level_0,{}, feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == True
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == True
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.features.is_empty()
    assert feature_level_1.linkers.common_linker.flags.is_empty()
    assert len(feature_level_1.linkers.linker_overrides) == 0
    
    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(True, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(True, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node(None, None, None)

    feature_level_2 = feature_level_2.resolve_extends(feature_level_1, {},feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == True
    assert feature_level_2.flags.values == set(["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"])
    assert feature_level_2.features.override == True
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set(["L2_F1"])
    assert feature_level_2.linkers.common_linker.features.is_empty()
    assert feature_level_2.linkers.common_linker.flags.is_empty()
    assert len(feature_level_2.linkers.linker_overrides) == 0

def test_extends_linker_override_1():

    level_0_override = False
    level_1_override = False
    level_2_override = False

    compiler_onlyone_rule = create_only_one_rule("one rule", "OnlyOne", ["L0_F2", "L1_F2", "L2_F2"])
    compiler_feature_rule_list = create_feature_rule_node_list([compiler_onlyone_rule])
    linker = LinkerNode("ld")
    ld_compiler_onlyone_rule = create_only_one_rule("one rule LD", "OnlyOne", ["LDL0_F1", "LDL1_F1", "LDL2_F1"])
    ld_compiler_feature_rule_list = create_feature_rule_node_list([ld_compiler_onlyone_rule])
    linker.feature_rule_list = ld_compiler_feature_rule_list
    
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level_0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(level_0_override, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(level_0_override, ["L0_F2", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0(level_0_override, level_0_override)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_0.name == "level_0"
    assert feature_level_0.description == "feature level 0"
    assert feature_level_0.flags.override == level_0_override
    assert feature_level_0.flags.values == set(["L0_2"])
    assert feature_level_0.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert feature_level_0.features.override == level_0_override
    assert feature_level_0.features.values == set(["L0_F2", "L0_F3"])
    assert feature_level_0.features.remove_modifiers.values == set(["L0_F1"])
    assert feature_level_0.linkers.common_linker.flags.override == level_0_override
    assert feature_level_0.linkers.common_linker.flags.values == set(["CL0_2"])
    assert feature_level_0.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert feature_level_0.linkers.common_linker.features.override == level_0_override
    assert feature_level_0.linkers.common_linker.features.values == set(["CL0_F2"])
    assert feature_level_0.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = feature_level_0.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_0_override
    assert ld.flags.values == set(["CL0_2", "CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == level_0_override
    assert ld.features.values == set(["CL0_F2", "CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    
    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(level_1_override, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(level_1_override, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node_L1(level_1_override, level_1_override)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {linker.name: linker}, compiler_feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == level_1_override
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == level_1_override
    assert feature_level_1.features.values == set(["L0_F3", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.flags.override == level_1_override
    assert feature_level_1.linkers.common_linker.flags.values == set(["CL0_2", "CL1_2"])
    assert feature_level_1.linkers.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert feature_level_1.linkers.common_linker.features.override == level_1_override
    assert feature_level_1.linkers.common_linker.features.values == set(["CL0_F2", "CL1_F2"])
    assert feature_level_1.linkers.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = feature_level_1.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_1_override
    assert ld.flags.values == set(["CL0_2", "CL0_3", "LDL0_1", "CL1_2", "CL1_3", "LDL1_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == level_1_override
    assert ld.features.values == set(["CL0_F2", "CL0_F3", "CL1_F2", "CL1_F3", "LDL1_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(level_2_override, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(level_2_override, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node_L2(level_2_override, level_2_override)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == level_2_override
    assert feature_level_2.flags.values == set( ["L0_2", "L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == level_2_override
    assert feature_level_2.features.values == set(["L0_F3", "L1_F3", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.flags.override == level_2_override
    assert feature_level_2.linkers.common_linker.flags.values == set(["CL0_2", "CL1_2", "CL2_2"])
    assert feature_level_2.linkers.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert feature_level_2.linkers.common_linker.features.override == level_2_override
    assert feature_level_2.linkers.common_linker.features.values == set(["CL0_F2", "CL1_F2", "CL2_F2"])
    assert feature_level_2.linkers.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = feature_level_2.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_2_override
    assert ld.flags.values == set(["CL0_2", "CL0_3", "LDL0_1", "CL1_2", "CL1_3", "LDL1_1", "CL2_2", "CL2_3", "LDL2_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == level_2_override
    assert ld.features.values == set(["CL0_F2", "CL0_F3", "CL1_F2", "CL1_F3", "CL2_F2", "CL2_F3", "LDL2_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"]) 


def test_extends_linker_override_2():

    level_0_override = True
    level_1_override = False
    level_2_override = False

    compiler_onlyone_rule = create_only_one_rule("one rule", "OnlyOne", ["L0_F2", "L1_F2", "L2_F2"])
    compiler_feature_rule_list = create_feature_rule_node_list([compiler_onlyone_rule])
    linker = LinkerNode("ld")
    ld_compiler_onlyone_rule = create_only_one_rule("one rule LD", "OnlyOne", ["LDL0_F1", "LDL1_F1", "LDL2_F1"])
    ld_compiler_feature_rule_list = create_feature_rule_node_list([ld_compiler_onlyone_rule])
    linker.feature_rule_list = ld_compiler_feature_rule_list
    
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level_0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(level_0_override, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(level_0_override, ["L0_F2", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0(level_0_override, level_0_override)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_0.name == "level_0"
    assert feature_level_0.description == "feature level 0"
    assert feature_level_0.flags.override == level_0_override
    assert feature_level_0.flags.values == set(["L0_2"])
    assert feature_level_0.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert feature_level_0.features.override == level_0_override
    assert feature_level_0.features.values == set(["L0_F2", "L0_F3"])
    assert feature_level_0.features.remove_modifiers.values == set(["L0_F1"])
    assert feature_level_0.linkers.common_linker.flags.override == level_0_override
    assert feature_level_0.linkers.common_linker.flags.values == set(["CL0_2"])
    assert feature_level_0.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert feature_level_0.linkers.common_linker.features.override == level_0_override
    assert feature_level_0.linkers.common_linker.features.values == set(["CL0_F2"])
    assert feature_level_0.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = feature_level_0.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_0_override
    assert ld.flags.values == set(["CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == level_0_override
    assert ld.features.values == set(["CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    
    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(level_1_override, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(level_1_override, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node_L1(level_1_override, level_1_override)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {linker.name: linker}, compiler_feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == level_1_override
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == level_1_override
    assert feature_level_1.features.values == set(["L0_F3", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.flags.override == level_1_override
    assert feature_level_1.linkers.common_linker.flags.values == set(["CL0_2", "CL1_2"])
    assert feature_level_1.linkers.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert feature_level_1.linkers.common_linker.features.override == level_1_override
    assert feature_level_1.linkers.common_linker.features.values == set(["CL0_F2", "CL1_F2"])
    assert feature_level_1.linkers.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = feature_level_1.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_1_override
    assert ld.flags.values == set(["CL0_3", "LDL0_1", "CL1_2", "CL1_3", "LDL1_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == level_1_override
    assert ld.features.values == set(["CL0_F3", "CL1_F2", "CL1_F3", "LDL1_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(level_2_override, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(level_2_override, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node_L2(level_2_override, level_2_override)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == level_2_override
    assert feature_level_2.flags.values == set( ["L0_2", "L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == level_2_override
    assert feature_level_2.features.values == set(["L0_F3", "L1_F3", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.flags.override == level_2_override
    assert feature_level_2.linkers.common_linker.flags.values == set(["CL0_2", "CL1_2", "CL2_2"])
    assert feature_level_2.linkers.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert feature_level_2.linkers.common_linker.features.override == level_2_override
    assert feature_level_2.linkers.common_linker.features.values == set(["CL0_F2", "CL1_F2", "CL2_F2"])
    assert feature_level_2.linkers.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = feature_level_2.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_2_override
    assert ld.flags.values == set(["CL0_3", "LDL0_1", "CL1_2", "CL1_3", "LDL1_1", "CL2_2", "CL2_3", "LDL2_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == level_2_override
    assert ld.features.values == set(["CL0_F3", "CL1_F2", "CL1_F3", "CL2_F2", "CL2_F3", "LDL2_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"]) 


def test_extends_linker_override_3():

    level_0_override = False
    level_1_override = True
    level_2_override = False

    compiler_onlyone_rule = create_only_one_rule("one rule", "OnlyOne", ["L0_F2", "L1_F2", "L2_F2"])
    compiler_feature_rule_list = create_feature_rule_node_list([compiler_onlyone_rule])
    linker = LinkerNode("ld")
    ld_compiler_onlyone_rule = create_only_one_rule("one rule LD", "OnlyOne", ["LDL0_F1", "LDL1_F1", "LDL2_F1"])
    ld_compiler_feature_rule_list = create_feature_rule_node_list([ld_compiler_onlyone_rule])
    linker.feature_rule_list = ld_compiler_feature_rule_list
    
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level_0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(level_0_override, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(level_0_override, ["L0_F2", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0(level_0_override, level_0_override)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_0.name == "level_0"
    assert feature_level_0.description == "feature level 0"
    assert feature_level_0.flags.override == level_0_override
    assert feature_level_0.flags.values == set(["L0_2"])
    assert feature_level_0.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert feature_level_0.features.override == level_0_override
    assert feature_level_0.features.values == set(["L0_F2", "L0_F3"])
    assert feature_level_0.features.remove_modifiers.values == set(["L0_F1"])
    assert feature_level_0.linkers.common_linker.flags.override == level_0_override
    assert feature_level_0.linkers.common_linker.flags.values == set(["CL0_2"])
    assert feature_level_0.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert feature_level_0.linkers.common_linker.features.override == level_0_override
    assert feature_level_0.linkers.common_linker.features.values == set(["CL0_F2"])
    assert feature_level_0.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = feature_level_0.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_0_override
    assert ld.flags.values == set(["CL0_2", "CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == level_0_override
    assert ld.features.values == set(["CL0_F2", "CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    
    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(level_1_override, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(level_1_override, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node_L1(level_1_override, level_1_override)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {linker.name: linker}, compiler_feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == level_1_override
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == level_1_override
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.flags.override == level_1_override
    assert feature_level_1.linkers.common_linker.flags.values == set(["CL1_2"])
    assert feature_level_1.linkers.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert feature_level_1.linkers.common_linker.features.override == level_1_override
    assert feature_level_1.linkers.common_linker.features.values == set(["CL1_F2"])
    assert feature_level_1.linkers.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = feature_level_1.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_1_override
    assert ld.flags.values == set(["CL1_3", "LDL1_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == level_1_override
    assert ld.features.values == set(["CL1_F3", "LDL1_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(level_2_override, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(level_2_override, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node_L2(level_2_override, level_2_override)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == level_2_override
    assert feature_level_2.flags.values == set( ["L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == level_2_override
    assert feature_level_2.features.values == set(["L1_F3", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.flags.override == level_2_override
    assert feature_level_2.linkers.common_linker.flags.values == set(["CL1_2", "CL2_2"])
    assert feature_level_2.linkers.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert feature_level_2.linkers.common_linker.features.override == level_2_override
    assert feature_level_2.linkers.common_linker.features.values == set(["CL1_F2", "CL2_F2"])
    assert feature_level_2.linkers.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = feature_level_2.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_2_override
    assert ld.flags.values == set(["CL1_3", "LDL1_1", "CL2_2", "CL2_3", "LDL2_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == level_2_override
    assert ld.features.values == set(["CL1_F3", "CL2_F2", "CL2_F3", "LDL2_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"]) 

def test_extends_linker_override_4():

    level_0_override = False
    level_1_override = False
    level_2_override = True

    compiler_onlyone_rule = create_only_one_rule("one rule", "OnlyOne", ["L0_F2", "L1_F2", "L2_F2"])
    compiler_feature_rule_list = create_feature_rule_node_list([compiler_onlyone_rule])
    linker = LinkerNode("ld")
    ld_compiler_onlyone_rule = create_only_one_rule("one rule LD", "OnlyOne", ["LDL0_F1", "LDL1_F1", "LDL2_F1"])
    ld_compiler_feature_rule_list = create_feature_rule_node_list([ld_compiler_onlyone_rule])
    linker.feature_rule_list = ld_compiler_feature_rule_list
    
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level_0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(level_0_override, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(level_0_override, ["L0_F2", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0(level_0_override, level_0_override)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_0.name == "level_0"
    assert feature_level_0.description == "feature level 0"
    assert feature_level_0.flags.override == level_0_override
    assert feature_level_0.flags.values == set(["L0_2"])
    assert feature_level_0.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert feature_level_0.features.override == level_0_override
    assert feature_level_0.features.values == set(["L0_F2", "L0_F3"])
    assert feature_level_0.features.remove_modifiers.values == set(["L0_F1"])
    assert feature_level_0.linkers.common_linker.flags.override == level_0_override
    assert feature_level_0.linkers.common_linker.flags.values == set(["CL0_2"])
    assert feature_level_0.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert feature_level_0.linkers.common_linker.features.override == level_0_override
    assert feature_level_0.linkers.common_linker.features.values == set(["CL0_F2"])
    assert feature_level_0.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = feature_level_0.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_0_override
    assert ld.flags.values == set(["CL0_2", "CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == level_0_override
    assert ld.features.values == set(["CL0_F2", "CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    
    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(level_1_override, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(level_1_override, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node_L1(level_1_override, level_1_override)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {linker.name: linker}, compiler_feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == level_1_override
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == level_1_override
    assert feature_level_1.features.values == set(["L0_F3", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.flags.override == level_1_override
    assert feature_level_1.linkers.common_linker.flags.values == set(["CL0_2", "CL1_2"])
    assert feature_level_1.linkers.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert feature_level_1.linkers.common_linker.features.override == level_1_override
    assert feature_level_1.linkers.common_linker.features.values == set(["CL0_F2", "CL1_F2"])
    assert feature_level_1.linkers.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = feature_level_1.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_1_override
    assert ld.flags.values == set(["CL0_2", "CL0_3","CL1_2", "LDL0_1", "CL1_3", "LDL1_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == level_1_override
    assert ld.features.values == set(["CL0_F2", "CL0_F3","CL1_F2","CL1_F3", "LDL1_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(level_2_override, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(level_2_override, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node_L2(level_2_override, level_2_override)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == level_2_override
    assert feature_level_2.flags.values == set( ["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == level_2_override
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.flags.override == level_2_override
    assert feature_level_2.linkers.common_linker.flags.values == set(["CL2_2"])
    assert feature_level_2.linkers.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert feature_level_2.linkers.common_linker.features.override == level_2_override
    assert feature_level_2.linkers.common_linker.features.values == set(["CL2_F2"])
    assert feature_level_2.linkers.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = feature_level_2.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_2_override
    assert ld.flags.values == set(["CL2_3", "LDL2_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == level_2_override
    assert ld.features.values == set(["CL2_F3", "LDL2_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"]) 

def test_extends_linker_override_5():

    level_0_override = True
    level_1_override = True
    level_2_override = False

    compiler_onlyone_rule = create_only_one_rule("one rule", "OnlyOne", ["L0_F2", "L1_F2", "L2_F2"])
    compiler_feature_rule_list = create_feature_rule_node_list([compiler_onlyone_rule])
    linker = LinkerNode("ld")
    ld_compiler_onlyone_rule = create_only_one_rule("one rule LD", "OnlyOne", ["LDL0_F1", "LDL1_F1", "LDL2_F1"])
    ld_compiler_feature_rule_list = create_feature_rule_node_list([ld_compiler_onlyone_rule])
    linker.feature_rule_list = ld_compiler_feature_rule_list
    
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level_0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(level_0_override, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(level_0_override, ["L0_F2", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0(level_0_override, level_0_override)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_0.name == "level_0"
    assert feature_level_0.description == "feature level 0"
    assert feature_level_0.flags.override == level_0_override
    assert feature_level_0.flags.values == set(["L0_2"])
    assert feature_level_0.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert feature_level_0.features.override == level_0_override
    assert feature_level_0.features.values == set(["L0_F2", "L0_F3"])
    assert feature_level_0.features.remove_modifiers.values == set(["L0_F1"])
    assert feature_level_0.linkers.common_linker.flags.override == level_0_override
    assert feature_level_0.linkers.common_linker.flags.values == set(["CL0_2"])
    assert feature_level_0.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert feature_level_0.linkers.common_linker.features.override == level_0_override
    assert feature_level_0.linkers.common_linker.features.values == set(["CL0_F2"])
    assert feature_level_0.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = feature_level_0.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_0_override
    assert ld.flags.values == set(["CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == level_0_override
    assert ld.features.values == set(["CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    
    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(level_1_override, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(level_1_override, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node_L1(level_1_override, level_1_override)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {linker.name: linker}, compiler_feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == level_1_override
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == level_1_override
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.flags.override == level_1_override
    assert feature_level_1.linkers.common_linker.flags.values == set(["CL1_2"])
    assert feature_level_1.linkers.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert feature_level_1.linkers.common_linker.features.override == level_1_override
    assert feature_level_1.linkers.common_linker.features.values == set(["CL1_F2"])
    assert feature_level_1.linkers.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = feature_level_1.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_1_override
    assert ld.flags.values == set(["CL1_3", "LDL1_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == level_1_override
    assert ld.features.values == set(["CL1_F3", "LDL1_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(level_2_override, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(level_2_override, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node_L2(level_2_override, level_2_override)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == level_2_override
    assert feature_level_2.flags.values == set( ["L1_2", "L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == level_2_override
    assert feature_level_2.features.values == set(["L1_F3", "L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.flags.override == level_2_override
    assert feature_level_2.linkers.common_linker.flags.values == set(["CL1_2", "CL2_2"])
    assert feature_level_2.linkers.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert feature_level_2.linkers.common_linker.features.override == level_2_override
    assert feature_level_2.linkers.common_linker.features.values == set(["CL1_F2", "CL2_F2"])
    assert feature_level_2.linkers.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = feature_level_2.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_2_override
    assert ld.flags.values == set(["CL1_3", "LDL1_1", "CL2_2", "CL2_3", "LDL2_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == level_2_override
    assert ld.features.values == set(["CL1_F3", "CL2_F2", "CL2_F3", "LDL2_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"])

def test_extends_linker_override_6():

    level_0_override = True
    level_1_override = False
    level_2_override = True

    compiler_onlyone_rule = create_only_one_rule("one rule", "OnlyOne", ["L0_F2", "L1_F2", "L2_F2"])
    compiler_feature_rule_list = create_feature_rule_node_list([compiler_onlyone_rule])
    linker = LinkerNode("ld")
    ld_compiler_onlyone_rule = create_only_one_rule("one rule LD", "OnlyOne", ["LDL0_F1", "LDL1_F1", "LDL2_F1"])
    ld_compiler_feature_rule_list = create_feature_rule_node_list([ld_compiler_onlyone_rule])
    linker.feature_rule_list = ld_compiler_feature_rule_list
    
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level_0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(level_0_override, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(level_0_override, ["L0_F2", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0(level_0_override, level_0_override)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_0.name == "level_0"
    assert feature_level_0.description == "feature level 0"
    assert feature_level_0.flags.override == level_0_override
    assert feature_level_0.flags.values == set(["L0_2"])
    assert feature_level_0.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert feature_level_0.features.override == level_0_override
    assert feature_level_0.features.values == set(["L0_F2", "L0_F3"])
    assert feature_level_0.features.remove_modifiers.values == set(["L0_F1"])
    assert feature_level_0.linkers.common_linker.flags.override == level_0_override
    assert feature_level_0.linkers.common_linker.flags.values == set(["CL0_2"])
    assert feature_level_0.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert feature_level_0.linkers.common_linker.features.override == level_0_override
    assert feature_level_0.linkers.common_linker.features.values == set(["CL0_F2"])
    assert feature_level_0.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = feature_level_0.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_0_override
    assert ld.flags.values == set(["CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == level_0_override
    assert ld.features.values == set(["CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    
    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(level_1_override, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(level_1_override, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node_L1(level_1_override, level_1_override)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {linker.name: linker}, compiler_feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == level_1_override
    assert feature_level_1.flags.values == set(["L0_2", "L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == level_1_override
    assert feature_level_1.features.values == set(["L0_F3", "L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.flags.override == level_1_override
    assert feature_level_1.linkers.common_linker.flags.values == set(["CL0_2", "CL1_2"])
    assert feature_level_1.linkers.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert feature_level_1.linkers.common_linker.features.override == level_1_override
    assert feature_level_1.linkers.common_linker.features.values == set(["CL0_F2", "CL1_F2"])
    assert feature_level_1.linkers.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = feature_level_1.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_1_override
    assert ld.flags.values == set(["CL0_3", "LDL0_1", "CL1_2", "CL1_3", "LDL1_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == level_1_override
    assert ld.features.values == set(["CL0_F3", "CL1_F2", "CL1_F3", "LDL1_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(level_2_override, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(level_2_override, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node_L2(level_2_override, level_2_override)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == level_2_override
    assert feature_level_2.flags.values == set( ["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == level_2_override
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.flags.override == level_2_override
    assert feature_level_2.linkers.common_linker.flags.values == set(["CL2_2"])
    assert feature_level_2.linkers.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert feature_level_2.linkers.common_linker.features.override == level_2_override
    assert feature_level_2.linkers.common_linker.features.values == set(["CL2_F2"])
    assert feature_level_2.linkers.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = feature_level_2.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_2_override
    assert ld.flags.values == set(["CL2_3", "LDL2_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == level_2_override
    assert ld.features.values == set(["CL2_F3", "LDL2_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"]) 

def test_extends_linker_override_7():

    level_0_override = False
    level_1_override = True
    level_2_override = True

    compiler_onlyone_rule = create_only_one_rule("one rule", "OnlyOne", ["L0_F2", "L1_F2", "L2_F2"])
    compiler_feature_rule_list = create_feature_rule_node_list([compiler_onlyone_rule])
    linker = LinkerNode("ld")
    ld_compiler_onlyone_rule = create_only_one_rule("one rule LD", "OnlyOne", ["LDL0_F1", "LDL1_F1", "LDL2_F1"])
    ld_compiler_feature_rule_list = create_feature_rule_node_list([ld_compiler_onlyone_rule])
    linker.feature_rule_list = ld_compiler_feature_rule_list
    
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level_0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(level_0_override, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(level_0_override, ["L0_F2", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0(level_0_override, level_0_override)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_0.name == "level_0"
    assert feature_level_0.description == "feature level 0"
    assert feature_level_0.flags.override == level_0_override
    assert feature_level_0.flags.values == set(["L0_2"])
    assert feature_level_0.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert feature_level_0.features.override == level_0_override
    assert feature_level_0.features.values == set(["L0_F2", "L0_F3"])
    assert feature_level_0.features.remove_modifiers.values == set(["L0_F1"])
    assert feature_level_0.linkers.common_linker.flags.override == level_0_override
    assert feature_level_0.linkers.common_linker.flags.values == set(["CL0_2"])
    assert feature_level_0.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert feature_level_0.linkers.common_linker.features.override == level_0_override
    assert feature_level_0.linkers.common_linker.features.values == set(["CL0_F2"])
    assert feature_level_0.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = feature_level_0.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_0_override
    assert ld.flags.values == set(["CL0_2", "CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == level_0_override
    assert ld.features.values == set(["CL0_F2", "CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    
    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(level_1_override, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(level_1_override, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node_L1(level_1_override, level_1_override)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {linker.name: linker}, compiler_feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == level_1_override
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == level_1_override
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.flags.override == level_1_override
    assert feature_level_1.linkers.common_linker.flags.values == set(["CL1_2"])
    assert feature_level_1.linkers.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert feature_level_1.linkers.common_linker.features.override == level_1_override
    assert feature_level_1.linkers.common_linker.features.values == set(["CL1_F2"])
    assert feature_level_1.linkers.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = feature_level_1.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_1_override
    assert ld.flags.values == set(["CL1_3", "LDL1_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == level_1_override
    assert ld.features.values == set(["CL1_F3", "LDL1_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(level_2_override, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(level_2_override, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node_L2(level_2_override, level_2_override)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == level_2_override
    assert feature_level_2.flags.values == set( ["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == level_2_override
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.flags.override == level_2_override
    assert feature_level_2.linkers.common_linker.flags.values == set(["CL2_2"])
    assert feature_level_2.linkers.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert feature_level_2.linkers.common_linker.features.override == level_2_override
    assert feature_level_2.linkers.common_linker.features.values == set(["CL2_F2"])
    assert feature_level_2.linkers.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = feature_level_2.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_2_override
    assert ld.flags.values == set(["CL2_3", "LDL2_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == level_2_override
    assert ld.features.values == set(["CL2_F3", "LDL2_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"])

def test_extends_linker_override_8():

    level_0_override = True
    level_1_override = True
    level_2_override = True

    compiler_onlyone_rule = create_only_one_rule("one rule", "OnlyOne", ["L0_F2", "L1_F2", "L2_F2"])
    compiler_feature_rule_list = create_feature_rule_node_list([compiler_onlyone_rule])
    linker = LinkerNode("ld")
    ld_compiler_onlyone_rule = create_only_one_rule("one rule LD", "OnlyOne", ["LDL0_F1", "LDL1_F1", "LDL2_F1"])
    ld_compiler_feature_rule_list = create_feature_rule_node_list([ld_compiler_onlyone_rule])
    linker.feature_rule_list = ld_compiler_feature_rule_list
    
    # feature level 0
    feature_level_0 = CompilerFeatureNode("level_0")
    feature_level_0.description = "feature level 0"
    feature_level_0.flags = create_str_list(level_0_override, ["L0_1", "L0_2"], ["L0_1", "L0_3"] )
    feature_level_0.features = create_feature_str_list(level_0_override, ["L0_F2", "L0_F2", "L0_F3"], ["L0_F1"] )
    feature_level_0.linkers = create_linker_override_node_L0(level_0_override, level_0_override)

    feature_level_0 = feature_level_0.resolve_extends(CompilerFeatureNode("root"), {linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_0.name == "level_0"
    assert feature_level_0.description == "feature level 0"
    assert feature_level_0.flags.override == level_0_override
    assert feature_level_0.flags.values == set(["L0_2"])
    assert feature_level_0.flags.remove_modifiers.values == set(["L0_1", "L0_3"])
    assert feature_level_0.features.override == level_0_override
    assert feature_level_0.features.values == set(["L0_F2", "L0_F3"])
    assert feature_level_0.features.remove_modifiers.values == set(["L0_F1"])
    assert feature_level_0.linkers.common_linker.flags.override == level_0_override
    assert feature_level_0.linkers.common_linker.flags.values == set(["CL0_2"])
    assert feature_level_0.linkers.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert feature_level_0.linkers.common_linker.features.override == level_0_override
    assert feature_level_0.linkers.common_linker.features.values == set(["CL0_F2"])
    assert feature_level_0.linkers.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = feature_level_0.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_0_override
    assert ld.flags.values == set(["CL0_3", "LDL0_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == level_0_override
    assert ld.features.values == set(["CL0_F3", "LDL0_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    
    # feature level 1
    feature_level_1 = CompilerFeatureNode("level_1")
    feature_level_1.description = "feature level 1"
    feature_level_1.flags = create_str_list(level_1_override, ["L1_1", "L1_2"], ["L1_1", "L1_3"] )
    feature_level_1.features = create_feature_str_list(level_1_override, ["L1_F1", "L1_F2", "L1_F3"], ["L1_F1"] )
    feature_level_1.linkers = create_linker_override_node_L1(level_1_override, level_1_override)
    feature_level_1 = feature_level_1.resolve_extends(feature_level_0, {linker.name: linker}, compiler_feature_rule_list).unwrap()

    assert feature_level_1.name == "level_1"
    assert feature_level_1.description == "feature level 1"
    assert feature_level_1.flags.override == level_1_override
    assert feature_level_1.flags.values == set(["L1_2"])
    assert feature_level_1.flags.remove_modifiers.values == set(["L1_1", "L1_3"])
    assert feature_level_1.features.override == level_1_override
    assert feature_level_1.features.values == set(["L1_F2", "L1_F3"])
    assert feature_level_1.features.remove_modifiers.values == set(["L1_F1"])
    assert feature_level_1.linkers.common_linker.flags.override == level_1_override
    assert feature_level_1.linkers.common_linker.flags.values == set(["CL1_2"])
    assert feature_level_1.linkers.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert feature_level_1.linkers.common_linker.features.override == level_1_override
    assert feature_level_1.linkers.common_linker.features.values == set(["CL1_F2"])
    assert feature_level_1.linkers.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = feature_level_1.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_1_override
    assert ld.flags.values == set(["CL1_3", "LDL1_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == level_1_override
    assert ld.features.values == set(["CL1_F3", "LDL1_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 

    # feature level 2
    feature_level_2 = CompilerFeatureNode("level_2")
    feature_level_2.description = "feature level 2"
    feature_level_2.flags = create_str_list(level_2_override, ["L2_1", "L2_2"], ["L2_1", "L2_3"] )
    feature_level_2.features = create_feature_str_list(level_2_override, ["L2_F1", "L2_F2", "L2_F3"], ["L2_F1"] )
    feature_level_2.linkers = create_linker_override_node_L2(level_2_override, level_2_override)
    feature_level_2 = feature_level_2.resolve_extends(feature_level_1,{linker.name: linker},compiler_feature_rule_list).unwrap()

    assert feature_level_2.name == "level_2"
    assert feature_level_2.description == "feature level 2"
    assert feature_level_2.flags.override == level_2_override
    assert feature_level_2.flags.values == set( ["L2_2"])
    assert feature_level_2.flags.remove_modifiers.values == set(["L2_1", "L2_3"] )
    assert feature_level_2.features.override == level_2_override
    assert feature_level_2.features.values == set(["L2_F2", "L2_F3"])
    assert feature_level_2.features.remove_modifiers.values == set( ["L2_F1"])
    assert feature_level_2.linkers.common_linker.flags.override == level_2_override
    assert feature_level_2.linkers.common_linker.flags.values == set(["CL2_2"])
    assert feature_level_2.linkers.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert feature_level_2.linkers.common_linker.features.override == level_2_override
    assert feature_level_2.linkers.common_linker.features.values == set(["CL2_F2"])
    assert feature_level_2.linkers.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = feature_level_2.linkers.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == level_2_override
    assert ld.flags.values == set(["CL2_3", "LDL2_1"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == level_2_override
    assert ld.features.values == set(["CL2_F3", "LDL2_F1"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"])

def test_extends_compiler_feature_node() :
    
    test_extends_parent_empty_1()
    test_extends_parent_empty_2()

    test_extends_parent_empty_linker_override_1()
    test_extends_parent_empty_linker_override_2()

    test_extends_no_rules_1()
    test_extends_no_rules_2()
    test_extends_no_rules_3()
    test_extends_no_rules_4()

    test_extends_1()
    test_extends_2()
    test_extends_3()
    test_extends_4()
    test_extends_5()
    test_extends_6()
    test_extends_7()
    test_extends_8()

    test_extends_linker_override_1()
    test_extends_linker_override_2()
    test_extends_linker_override_3()
    test_extends_linker_override_4()
    test_extends_linker_override_5()
    test_extends_linker_override_6()
    test_extends_linker_override_7()
    test_extends_linker_override_8()