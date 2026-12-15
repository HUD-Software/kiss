from toolchain.nodes.compiler_nodes import CompilerFeatureNode, CompilerFeatureNodeList, CompilerNode, CompilerSpecificOverrideNode, CompilersOverrideNode
from toolchain.nodes.feature_node import FeatureArgsNode, FeatureNode, FeatureNodeList, FeatureRuleNode, FeatureRuleNodeIncompatible, FeatureRuleNodeList, FeatureRuleNodeOnlyOne, FeatureStrList
from toolchain.nodes.linker_nodes import LinkerNode, LinkerSpecificOverrideNode, LinkersOverrideNode
from toolchain.nodes.profile_nodes import ProfileNode, ProfileSpecificOverrideNode, ProfilesOverrideNode
from toolchain.nodes.project_type_nodes import ProjectTypeSpecificOverrideNode, ProjectTypesOverrideNode
from toolchain.nodes.property import StrList
from toolchain.nodes.target_nodes import TargetNode


def create_str_list(override: bool, values: list[str], remove_modifiers: list[str]) -> StrList:
    str_list = StrList()
    str_list.override = override
    for modifier in values:
        str_list.add_value(modifier)
    for modifier in remove_modifiers:
        str_list.add_modifier_remove(modifier)
    return str_list

def create_linker_node(name: str, features: FeatureNodeList | None, feature_rules: FeatureRuleNodeList | None):
    linker_node = LinkerNode(name)
    if features:
        linker_node.feature_list = features
    if feature_rules:
        linker_node.feature_rule_list = feature_rules
    return linker_node

def create_compiler_node(name: str, features: CompilerFeatureNodeList | None, feature_rules: FeatureRuleNodeList | None):
    compiler_node = CompilerNode(name)
    if features:
        compiler_node.feature_list = features
    if feature_rules:
        compiler_node.feature_rule_list = feature_rules
    return compiler_node

def create_profile_node(name: str, compiler_overrides : CompilersOverrideNode | None, linker_overrides : LinkersOverrideNode | None, project_type_overrides : ProjectTypesOverrideNode | None)-> ProfileNode:
    profile_node = ProfileNode(name)
    if compiler_overrides:
        profile_node.compiler_overrides = compiler_overrides
    if linker_overrides:
        profile_node.linker_overrides = linker_overrides
    if project_type_overrides:
        profile_node.project_type_overrides = project_type_overrides
    return profile_node

def create_target_node(name: str, compiler_overrides : CompilersOverrideNode | None, linker_overrides : LinkersOverrideNode | None, project_type_overrides : ProjectTypesOverrideNode | None, profile_overrides : ProfilesOverrideNode | None):
    target_node = TargetNode(name)
    if compiler_overrides:
        target_node.compiler_overrides = compiler_overrides
    if linker_overrides:
        target_node.linker_overrides = linker_overrides
    if project_type_overrides:
        target_node.project_type_overrides = project_type_overrides
    if profile_overrides:
        target_node.profile_overrides = profile_overrides
    return target_node


def create_profile_specific_override_node(name: str, compiler_overrides : CompilersOverrideNode | None, linker_overrides : LinkersOverrideNode | None, project_type_overrides : ProjectTypesOverrideNode | None) -> ProfileSpecificOverrideNode:
    node  = ProfileSpecificOverrideNode(name)
    if linker_overrides:
        node.linker_overrides = linker_overrides
    if compiler_overrides:
        node.compiler_overrides = compiler_overrides
    if project_type_overrides:
        node.project_types_overrides = project_type_overrides
    return node

def create_profile_override_node(profile_overrides: list[ProfileSpecificOverrideNode]) -> ProfilesOverrideNode:
    node = ProfilesOverrideNode()
    for profile_override in profile_overrides:
        node.profile_overrides[profile_override.name] = profile_override
    return node


def create_specific_linker_override_node(name: str, flags: StrList | None, features: FeatureStrList | None) -> LinkerSpecificOverrideNode:
    linker_node = LinkerSpecificOverrideNode(name)
    if flags:
        linker_node.flags = flags
    if features:
        linker_node.features = features
    return linker_node

def create_linker_override_node(common_flag: StrList | None, common_features: FeatureStrList | None, specificlinker: LinkerSpecificOverrideNode | None) -> LinkersOverrideNode:
    linker_node = LinkersOverrideNode()
    if common_flag:
        linker_node.common_linker.flags = common_flag
    if common_features:
        linker_node.common_linker.features = common_features
    if specificlinker:
        linker_node.linker_overrides[specificlinker.name] = specificlinker
    return linker_node

def create_compiler_specific_override_node(name: str,  flags: StrList | None, features: FeatureStrList | None, defines : StrList | None, linker_specific: LinkersOverrideNode | None):
    node = CompilerSpecificOverrideNode(name)
    if flags:
        node.flags = flags
    if features:
        node.features = features
    if defines:
        node.defines = defines
    if linker_specific:
        node.linker_overrides = linker_specific
    return node

def create_compiler_override_node(common_compiler_specific: CompilerSpecificOverrideNode | None,  compiler_specific: list[CompilerSpecificOverrideNode]):
    node = CompilersOverrideNode()
    if common_compiler_specific:
        node.common_compiler = common_compiler_specific
    for specific in compiler_specific:
        node.compiler_overrides[specific.name] = specific
    return node

def create_feature_rule_node_list(feature_rule_list : list[FeatureRuleNode]):
    feature_node_rule_list = FeatureRuleNodeList()
    for feature_rule in feature_rule_list:
        feature_node_rule_list.add_feature_rule(feature_rule)
    return feature_node_rule_list


def create_feature_node(name: str, description = "", flags = StrList(), features = FeatureStrList(), args = FeatureArgsNode()):
    feature = FeatureNode(name)
    feature.description = description
    feature.flags = flags
    feature.features = features
    feature.args = args
    return feature

def create_feature_node_list(features : list[FeatureNode]):
    feature_list = FeatureNodeList()
    for feature in features:
        feature_list.add_feature(feature)
    return feature_list

def create_only_one_rule(name: str, description: str, feature_names):
    if isinstance(feature_names, StrList):
        return FeatureRuleNodeOnlyOne(name, description, feature_names)
    elif isinstance(feature_names, list):
        l = StrList()
        for feature_name in feature_names:
            l.add_value(feature_name)
        return FeatureRuleNodeOnlyOne(name, description, l)
    raise ValueError("Invalid feature_names type")

def create_incompatible_rule(name: str, description: str, feature: str, feature_names):
    if isinstance(feature_names, StrList):
        return FeatureRuleNodeIncompatible(name, description, feature, feature_names)
    elif isinstance(feature_names, list):
        l = StrList()
        for feature_name in feature_names:
            l.add_value(feature_name)
        return FeatureRuleNodeIncompatible(name, description, feature, l)
    raise ValueError("Invalid feature_names type")

def create_feature_str_list(override: bool, values: list[str], remove_modifiers: list[str]) -> FeatureStrList:
    feature_str_list = FeatureStrList()
    feature_str_list.str_list.override = override
    for modifier in values:
        feature_str_list.str_list.add_value(modifier)
    for modifier in remove_modifiers:
        feature_str_list.str_list.add_modifier_remove(modifier)
    return feature_str_list

def create_compiler_feature_node(name: str, description = "", flags = StrList(), features = FeatureStrList(), linkers = LinkersOverrideNode(), args = FeatureArgsNode()):
    feature = CompilerFeatureNode(name)
    feature.description = description
    feature.flags = flags
    feature.features = features
    feature.args = args
    feature.linkers = linkers
    return feature

def create_compiler_feature_node_list(features : list[CompilerFeatureNode]):
    feature_list = CompilerFeatureNodeList()
    for feature in features:
        feature_list.add_feature(feature)
    return feature_list

def create_project_type_specific_override_node(name: str, linker_overrides : LinkersOverrideNode | None, compiler_overrides : CompilersOverrideNode | None):
    node  = ProjectTypeSpecificOverrideNode(name)
    if linker_overrides:
        node.linker_overrides = linker_overrides
    if compiler_overrides:
        node.compiler_overrides = compiler_overrides
    return node

def create_project_type_override_node(project_overrides: list[ProjectTypeSpecificOverrideNode]) -> ProjectTypesOverrideNode:
    node = ProjectTypesOverrideNode()
    for project_override in project_overrides:
        node.project_type_overrides[project_override.name] = project_override
    return node

def create_linker_override_node_L0(override_common = False, override_ld = False) -> LinkersOverrideNode :
    """  
    linkers:
      flags: [CL0_1, CL0_2] # Override = False
      remove-flags: [CL0_1, CL0_3]
      features: [CL0_F1, CL0_F2] # Override = False
      remove-features: [CL0_F1, CL0_F3]
        ld:
          flags: [LDL0_1, CL0_3, LDL0_2] # Override = False
          remove-flags: [LDL0_2] 
          features: [LDL0_F1, CL0_F3, LDL0_F2] # Override = False
          remove-features: [LDL0_F2] 
    """
    common_flag = create_str_list(override_common, ["CL0_1", "CL0_2"], ["CL0_1", "CL0_3"])
    common_features = create_feature_str_list(override_common, ["CL0_F1", "CL0_F2"], ["CL0_F1", "CL0_F3"])
    ld_flags = create_str_list(override_ld, ["LDL0_1", "CL0_3", "LDL0_2"], ["LDL0_2"])
    ld_features = create_feature_str_list(override_ld, ["LDL0_F1", "CL0_F3", "LDL0_F2"], ["LDL0_F2"])
    ld_linker = create_specific_linker_override_node("ld", ld_flags, ld_features)
    linker_override_node = create_linker_override_node(common_flag, common_features, ld_linker)

    assert linker_override_node.common_linker.flags.override == override_common
    assert linker_override_node.common_linker.flags.values == set(["CL0_1", "CL0_2"])
    assert linker_override_node.common_linker.flags.remove_modifiers.values == set(["CL0_1", "CL0_3"])
    assert linker_override_node.common_linker.features.override == override_common
    assert linker_override_node.common_linker.features.values == set(["CL0_F1", "CL0_F2"])
    assert linker_override_node.common_linker.features.remove_modifiers.values == set(["CL0_F1", "CL0_F3"])
    ld = linker_override_node.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == override_ld
    assert ld.flags.values == set(["LDL0_1", "CL0_3", "LDL0_2"])
    assert ld.flags.remove_modifiers.values == set(["LDL0_2"]) 
    assert ld.features.override == override_ld
    assert ld.features.values == set(["LDL0_F1", "CL0_F3", "LDL0_F2"])
    assert ld.features.remove_modifiers.values == set(["LDL0_F2"]) 
    return linker_override_node

def create_linker_override_node_L1(override_common = False, override_ld = False) -> LinkersOverrideNode :
    """  
    linkers:
      flags: [CL1_1, CL1_2] # Override = False
      remove-flags: [CL1_1, CL1_3]
      features: [CL1_F1, CL1_F2] # Override = False
      remove-features: [CL1_F1, CL1_F3]
        ld:
          flags: [LDL1_1, CL1_3, LDL1_2] # Override = False
          remove-flags: [LDL1_2] 
          features: [LDL1_F1, CL1_F3, LDL1_F2] # Override = False
          remove-features: [LDL1_F2] 
    """
    common_flag = create_str_list(override_common, ["CL1_1", "CL1_2"], ["CL1_1", "CL1_3"])
    common_features = create_feature_str_list(override_common, ["CL1_F1", "CL1_F2"], ["CL1_F1", "CL1_F3"])
    ld_flags = create_str_list(override_ld, ["LDL1_1", "CL1_3", "LDL1_2"], ["LDL1_2"])
    ld_features = create_feature_str_list(override_ld, ["LDL1_F1", "CL1_F3", "LDL1_F2"], ["LDL1_F2"])
    ld_linker = create_specific_linker_override_node("ld", ld_flags, ld_features)
    linker_override_node = create_linker_override_node(common_flag, common_features, ld_linker)

    assert linker_override_node.common_linker.flags.override == override_common
    assert linker_override_node.common_linker.flags.values == set(["CL1_1", "CL1_2"])
    assert linker_override_node.common_linker.flags.remove_modifiers.values == set(["CL1_1", "CL1_3"])
    assert linker_override_node.common_linker.features.override == override_common
    assert linker_override_node.common_linker.features.values == set(["CL1_F1", "CL1_F2"])
    assert linker_override_node.common_linker.features.remove_modifiers.values == set(["CL1_F1", "CL1_F3"])
    ld = linker_override_node.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == override_ld
    assert ld.flags.values == set(["LDL1_1", "CL1_3", "LDL1_2"])
    assert ld.flags.remove_modifiers.values == set(["LDL1_2"]) 
    assert ld.features.override == override_ld
    assert ld.features.values == set(["LDL1_F1", "CL1_F3", "LDL1_F2"])
    assert ld.features.remove_modifiers.values == set(["LDL1_F2"]) 
    return linker_override_node

def create_linker_override_node_L2(override_common = False, override_ld = False) -> LinkersOverrideNode :
    """  
    linkers:
      flags: [CL2_1, CL2_2] # Override = False
      remove-flags: [CL2_1, CL2_3]
      features: [CL2_F1, CL2_F2] # Override = False
      remove-features: [CL2_F1, CL2_F3]
        ld:
          flags: [LDL2_1, CL2_3, LDL2_2] # Override = False
          remove-flags: [LDL2_2] 
          features: [LDL2_F1, CL2_F3, LDL2_F2] # Override = False
          remove-features: [LDL2_F2] 
    """
    common_flag = create_str_list(override_common, ["CL2_1", "CL2_2"], ["CL2_1", "CL2_3"])
    common_features = create_feature_str_list(override_common, ["CL2_F1", "CL2_F2"], ["CL2_F1", "CL2_F3"])
    ld_flags = create_str_list(override_ld, ["LDL2_1", "CL2_3", "LDL2_2"], ["LDL2_2"])
    ld_features = create_feature_str_list(override_ld, ["LDL2_F1", "CL2_F3", "LDL2_F2"], ["LDL2_F2"])
    ld_linker = create_specific_linker_override_node("ld", ld_flags, ld_features)
    linker_override_node = create_linker_override_node(common_flag, common_features, ld_linker)

    assert linker_override_node.common_linker.flags.override == override_common
    assert linker_override_node.common_linker.flags.values == set(["CL2_1", "CL2_2"])
    assert linker_override_node.common_linker.flags.remove_modifiers.values == set(["CL2_1", "CL2_3"])
    assert linker_override_node.common_linker.features.override == override_common
    assert linker_override_node.common_linker.features.values == set(["CL2_F1", "CL2_F2"])
    assert linker_override_node.common_linker.features.remove_modifiers.values == set(["CL2_F1", "CL2_F3"])
    ld = linker_override_node.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == override_ld
    assert ld.flags.values == set(["LDL2_1", "CL2_3", "LDL2_2"])
    assert ld.flags.remove_modifiers.values == set(["LDL2_2"]) 
    assert ld.features.override == override_ld
    assert ld.features.values == set(["LDL2_F1", "CL2_F3", "LDL2_F2"])
    assert ld.features.remove_modifiers.values == set(["LDL2_F2"]) 
    return linker_override_node
    

def create_linker_override_node_a_1() -> LinkersOverrideNode:
    """
    linkers:
      flags: [AC1, AC3, AC4]  # Override = False
      remove-flags: [AC1, ALD1, AC2]
      features: [ACF1, ACF3, ACF4]  # Override = False
      remove-features: [ACF1, ALDF1, ACF2]
        ld:
          flags: [ALD1, ALD2, ALD3]  # Override = False
          remove-flags: [ALD2, AC4]
          features: [ALDF1, ALDF2, ALDF3]  # Override = False
          remove-features: [ALDF2, ACF4]
    """
    common_flags = create_str_list(False, ["AC1", "AC3", "AC4"], ["AC1", "ALD1", "AC2"])
    common_features = create_feature_str_list(False, ["ACF1", "ACF3", "ACF4"], ["ACF1", "ALDF1", "ACF2"])
    ld_flags = create_str_list(False, ["ALD1", "ALD2", "ALD3"], ["ALD2", "AC4"])
    ld_features = create_feature_str_list(False, ["ALDF1", "ALDF2", "ALDF3"], ["ALDF2", "ACF4"])
    ld_linker = create_specific_linker_override_node("ld", ld_flags, ld_features)
    linker_override_node = create_linker_override_node(common_flags, common_features, ld_linker)
    assert linker_override_node.common_linker.flags.override == False
    assert linker_override_node.common_linker.flags.values == set(["AC1", "AC3", "AC4"])
    assert linker_override_node.common_linker.flags.remove_modifiers.values == set(["AC1", "ALD1", "AC2"])
    assert linker_override_node.common_linker.features.override == False
    assert linker_override_node.common_linker.features.values == set(["ACF1", "ACF3", "ACF4"])
    assert linker_override_node.common_linker.features.remove_modifiers.values == set(["ACF1", "ALDF1", "ACF2"])
    ld = linker_override_node.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == False
    assert ld.flags.values == set(["ALD1", "ALD2", "ALD3"])
    assert ld.flags.remove_modifiers.values == set(["ALD2", "AC4"]) 
    assert ld.features.override == False
    assert ld.features.values == set(["ALDF1", "ALDF2", "ALDF3"])
    assert ld.features.remove_modifiers.values == set(["ALDF2", "ACF4"]) 
    return linker_override_node


def create_linker_override_node_b_1() -> LinkersOverrideNode:
    """
    linkers:
      flags: [BC1, BC3, BC4]  # Override = False
      remove-flags: [BC1, BLD1, BC2]
      features: [BCF1, BCF3, BCF4]  # Override = False
      remove-features: [BCF1, BLDF1, BCF2]
        ld:
          flags: [BLD1, BLD2, BLD3]  # Override = False
          remove-flags: [BLD2, BC4]
          features: [BLDF1, BLDF2, BLDF3]  # Override = False
          remove-features: [BLDF2, BCF4]
    """
    common_flags = create_str_list(False, ["BC1", "BC3", "BC4"], ["BC1", "BLD1", "BC2"])
    common_features = create_feature_str_list(False, ["BCF1", "BCF3", "BCF4"], ["BCF1", "BLDF1", "BCF2"])
    ld_flags = create_str_list(False, ["BLD1", "BLD2", "BLD3"], ["BLD2", "BC4"])
    ld_features = create_feature_str_list(False, ["BLDF1", "BLDF2", "BLDF3"], ["BLDF2", "BCF4"])
    ld_linker = create_specific_linker_override_node("ld", ld_flags, ld_features)
    linker_override_node = create_linker_override_node(common_flags, common_features, ld_linker)
    assert linker_override_node.common_linker.flags.override == False
    assert linker_override_node.common_linker.flags.values == set(["BC1", "BC3", "BC4"])
    assert linker_override_node.common_linker.flags.remove_modifiers.values == set(["BC1", "BLD1", "BC2"])
    assert linker_override_node.common_linker.features.override == False
    assert linker_override_node.common_linker.features.values == set(["BCF1", "BCF3", "BCF4"])
    assert linker_override_node.common_linker.features.remove_modifiers.values == set(["BCF1", "BLDF1", "BCF2"])
    ld = linker_override_node.linker_overrides.get("ld")
    assert ld
    assert ld.flags.override == False
    assert ld.flags.values == set(["BLD1", "BLD2", "BLD3"])
    assert ld.flags.remove_modifiers.values == set(["BLD2", "BC4"]) 
    assert ld.features.override == False
    assert ld.features.values == set(["BLDF1", "BLDF2", "BLDF3"])
    assert ld.features.remove_modifiers.values == set(["BLDF2", "BCF4"]) 
    return linker_override_node