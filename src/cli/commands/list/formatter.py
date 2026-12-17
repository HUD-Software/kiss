from __future__ import annotations
from wcwidth import wcswidth
from toolchain.nodes.compiler_nodes import CompilerFeatureNode, CompilerFeatureNodeList, CompilerNode, CompilerSpecificOverrideNode, CompilersOverrideNode
from toolchain.nodes.feature_node import FeatureStrList, FeatureArgsNode, FeatureNode, FeatureNodeList, FeatureRuleNode, FeatureRuleNodeIncompatible, FeatureRuleNodeList, FeatureRuleNodeOnlyOne
from toolchain.nodes.linker_nodes import LinkerNode, LinkerSpecificOverrideNode, LinkersOverrideNode
from toolchain.nodes.profile_nodes import ProfileNode
from toolchain.nodes.project_type_nodes import ProjectTypeNode, ProjectTypeSpecificOverrideNode, ProjectTypesOverrideNode
from toolchain.nodes.property import  PropertyDict, PropertyBool,  PropertyStr, PropertyStrList, StrList
from toolchain.nodes.target_nodes import TargetNode


# PRIVATE ──────────────────────────────────────────────────────────────────────
def _vis_len(s: str) -> int:
    """
    Return the display width of a string as formatted in a terminal.

    This accounts for Unicode characters that occupy multiple columns
    (e.g. East Asian wide characters, emojis) and combining characters,
    unlike len() which counts code points.

    Uses wcwidth/wcswidth rules for monospace terminal formatting.
    """
    return wcswidth(s)

_BOX_CONVERTERS: dict[type, callable] = {}

def register_box(cls):
    def decorator(func):
        _BOX_CONVERTERS[cls] = func
        return func
    return decorator

def to_box(box_name: str, obj, ignore_empty: bool = True, parent_box: Box = None):
    obj_type = type(obj)

    if obj_type in _BOX_CONVERTERS:
        return _BOX_CONVERTERS[obj_type](box_name, obj, ignore_empty, parent_box)

    raise TypeError(f"No box converter for {obj_type}")

def append_bool_to_lines_print(name:str, value:bool, lines):
        lines.append(f"{name}: {value}")

def append_list_str_to_lines_print(name:str, value:list[str], lines):
        lines.append(f"{name}: {value}")

def box_str_list(name: str, str_list: StrList | FeatureStrList, ignore_empty: bool, parent_box: Box, max_line_length: int = 80):
    if str_list.values or not ignore_empty:
        values = list(str_list.values)
        prefix = f"{name}: ["
        
        if not values:
            parent_box.lines.append(f"{name}: []")
            return

        lines = []
        current_line = prefix
        current_is_first = True
        indent = " " * len(prefix)
        for i, item in enumerate(values):
            is_last_item = (i == len(values) - 1)
            piece = item + ("]" if is_last_item else ", ")

            if current_line != (prefix if current_is_first else indent) and \
                len(current_line) + len(piece) > max_line_length:
                lines.append(current_line)
                current_line = indent
                current_is_first = False

            current_line += piece
        lines.append(current_line)
        parent_box.lines.extend(lines)

@register_box(LinkerSpecificOverrideNode)
def _(box_name: str, linker_node: LinkerSpecificOverrideNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    box_str_list("flags",linker_node.flags, ignore_empty, box)
    box_str_list("features", linker_node.features, ignore_empty, box)
    # feature_list_box = to_box("feature-list", linker_node.feature_list, ignore_empty, box)
    # box.inner_boxes.append(feature_list_box)
    # feature_rule_list_box = to_box("feature-rules", linker_node.feature_rule_list, ignore_empty, box)
    # box.inner_boxes.append(feature_rule_list_box)
    return box

@register_box(LinkersOverrideNode)
def _(box_name: str, linkers_node: LinkersOverrideNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    box_str_list("flags",linkers_node.common_linker.flags, ignore_empty, box)
    box_str_list("features",linkers_node.common_linker.features, ignore_empty, box)
    for linker_name, linker in linkers_node.linker_overrides.items():
       box.inner_boxes.append(to_box(linker_name, linker, ignore_empty, box))
    return box

@register_box(FeatureArgsNode)
def _(box_name: str, feature_args_node: FeatureArgsNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    if feature_args_node.min or not ignore_empty:
        box.lines.append(f"min: {feature_args_node.min}")
    if feature_args_node.max or not ignore_empty:
        box.lines.append(f"max: {feature_args_node.max}")
    if feature_args_node.separator or not ignore_empty:
        box.lines.append(f"separator: {feature_args_node.separator}")
  
    return box

@register_box(StrList)
def _(box_name: str, str_list: StrList, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    if str_list.values or not ignore_empty:
        box.lines.append(f"values: {list(str_list.values)}")
    if not str_list.add_modifiers.is_empty() or not ignore_empty:
        box.lines.append(f"add: {list(str_list.add_modifiers.values)}")
    if not str_list.remove_modifiers.is_empty() or not ignore_empty:
        box.lines.append(f"remove: {list(str_list.remove_modifiers.values)}")
    return box

@register_box(FeatureStrList)
def _(box_name: str, feature_str_list: FeatureStrList, ignore_empty: bool, parent_box: Box):
    return to_box(box_name, feature_str_list.str_list, ignore_empty, parent_box)

@register_box(FeatureNode)
def _(box_name: str, feature_node: FeatureNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    if feature_node.description or not ignore_empty:
        box.lines.append(f"description: {feature_node.description}")
    if feature_node.args or not ignore_empty:
        args_box = to_box("args", feature_node.args, ignore_empty, box)
        box.inner_boxes.append(args_box)
    box_str_list("flags", feature_node.flags, ignore_empty, box)
    box_str_list("features", feature_node.features, ignore_empty, box)
    return box

@register_box(CompilerFeatureNode)
def _(box_name: str, feature_node: CompilerFeatureNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    if feature_node.description or not ignore_empty:
        box.lines.append(f"description: {feature_node.description}")
    if feature_node.args or not ignore_empty:
        args_box = to_box("args", feature_node.args, ignore_empty, box)
        box.inner_boxes.append(args_box)
    box_str_list("flags", feature_node.flags, ignore_empty, box)
    box_str_list("features", feature_node.features, ignore_empty, box)
    box_str_list("defines", feature_node.defines, ignore_empty, box)
    linker_box = to_box("linkers", feature_node.linkers, ignore_empty, parent_box)
    box.inner_boxes.append(linker_box)
    return box

@register_box(FeatureNodeList)
def _(box_name: str, feature_list_node: FeatureNodeList, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    for feature in feature_list_node.features:
        feature_box = to_box(feature.name, feature, ignore_empty, box)
        box.inner_boxes.append(feature_box)
    return box

@register_box(CompilerFeatureNodeList)
def _(box_name: str, feature_list_node: CompilerFeatureNodeList, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    for feature in feature_list_node.features:
        feature_box = to_box(feature.name, feature, ignore_empty, box)
        box.inner_boxes.append(feature_box)
    return box

@register_box(FeatureRuleNodeOnlyOne)
def _(box_name: str, feature_rule_node: FeatureRuleNodeOnlyOne, ignore_empty: bool, parent_box: Box):
    box = Box("only one")
    box.lines.append(f"name: {feature_rule_node.name}")
    if feature_rule_node.description or not ignore_empty:
        box.lines.append(f"description: {feature_rule_node.description}")
    box_str_list("features", feature_rule_node.feature_names, ignore_empty, box)
    return box


@register_box(FeatureRuleNodeIncompatible)
def _(box_name: str, feature_rule_node: FeatureRuleNodeIncompatible, ignore_empty: bool, parent_box: Box):
    box = Box("incompatible")
    box.lines.append(f"name: {feature_rule_node.name}")
    if feature_rule_node.description or not ignore_empty:
        box.lines.append(f"description: {feature_rule_node.description}")
    box.lines.append(f"feature: {feature_rule_node.feature}")
    box_str_list("incompatible with", feature_rule_node.incompatible_with, ignore_empty, box)
    return box 

@register_box(FeatureRuleNodeList)
def _(box_name: str, feature_rule_list_node: FeatureRuleNodeList, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    for feature_rule in feature_rule_list_node.feature_rules_only_one:
        feature_rule_box = to_box("only one", feature_rule, ignore_empty, box)
        box.inner_boxes.append(feature_rule_box)
    for feature_rule in feature_rule_list_node.feature_rules_incompatible:
        feature_rule_box = to_box("incompatible", feature_rule, ignore_empty, box)
        box.inner_boxes.append(feature_rule_box)
    return box


@register_box(CompilerSpecificOverrideNode)
def _(box_name: str, compiler_specific_node: CompilerSpecificOverrideNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    box_str_list("flags",compiler_specific_node.flags, ignore_empty, box)
    box_str_list("features", compiler_specific_node.features, ignore_empty, box)
    box_str_list("defines", compiler_specific_node.defines, ignore_empty, box)
    if compiler_specific_node.linker_overrides:
        linker_overrides = to_box("linkers", compiler_specific_node.linker_overrides, ignore_empty, box)
        box.inner_boxes.append(linker_overrides)
    feature_list_box = to_box("feature-list", compiler_specific_node.feature_list, ignore_empty, box)
    box.inner_boxes.append(feature_list_box)
    feature_rule_list_box = to_box("feature-rules", compiler_specific_node.feature_rule_list, ignore_empty, box)
    box.inner_boxes.append(feature_rule_list_box)
    return box

@register_box(CompilersOverrideNode)
def _(box_name: str, compilers_override_node: CompilersOverrideNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    box_str_list("flags",compilers_override_node.common_compiler.flags, ignore_empty, box)
    box_str_list("features",compilers_override_node.common_compiler.features, ignore_empty, box)
    box_str_list("defines",compilers_override_node.common_compiler.defines, ignore_empty, box)
    for compiler_name, compiler in compilers_override_node.compiler_overrides.items():
        box.inner_boxes.append(to_box(compiler_name, compiler, ignore_empty, box))
    return box

@register_box(ProjectTypeSpecificOverrideNode)
def _(box_name: str, project_type_specific_node: ProjectTypeSpecificOverrideNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    linker_overrides = to_box("linkers", project_type_specific_node.linker_overrides, ignore_empty, box)
    box.inner_boxes.append(linker_overrides)
    compiler_overrides = to_box("compilers", project_type_specific_node.compiler_overrides, ignore_empty, box)
    box.inner_boxes.append(compiler_overrides)
    return box

@register_box(ProjectTypesOverrideNode)
def _(box_name: str, project_types_override_node: ProjectTypesOverrideNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    for project_type_name, project_type in project_types_override_node.project_type_overrides.items():
        box.inner_boxes.append(to_box(project_type_name, project_type, ignore_empty, box))
    return box

@register_box(CompilerNode)
def _(box_name: str, compiler_node: CompilerNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    box.lines.append(f"is_abstract: {compiler_node.is_abstract}")
    if compiler_node.extends:
        box.lines.append(f"extends: {compiler_node.extends}")
    if compiler_node.supported_linkers:
        box_str_list("supported-linkers", compiler_node.supported_linkers, ignore_empty, box)
    if compiler_node.default_linker:
        append_list_str_to_lines_print("default-linker", compiler_node.default_linker, box.lines)
    if compiler_node.feature_list:
        feature_list_box = to_box("feature-list", compiler_node.feature_list, ignore_empty, box)
        box.inner_boxes.append(feature_list_box)
    if compiler_node.feature_rule_list:
        feature_rule_list_box = to_box("feature-rules", compiler_node.feature_rule_list, ignore_empty, box)
        box.inner_boxes.append(feature_rule_list_box)
    return box

@register_box(LinkerNode)
def _(box_name: str, linker_node: LinkerNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    box.lines.append(f"is_abstract: {linker_node.is_abstract}")
    if linker_node.extends:
        box.lines.append(f"extends: {linker_node.extends}")
    if linker_node.feature_list:
        feature_list_box = to_box("feature-list", linker_node.feature_list, ignore_empty, box)
        box.inner_boxes.append(feature_list_box)
    if linker_node.feature_rule_list:
        feature_rule_list_box = to_box("feature-rules", linker_node.feature_rule_list, ignore_empty, box)
        box.inner_boxes.append(feature_rule_list_box)
    return box

@register_box(ProfileNode)
def _(box_name: str, profile_node: ProfileNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    box.lines.append(f"is_abstract: {profile_node.is_abstract}")
    if profile_node.icon:
        box.lines.append(f"icon: {profile_node.icon}")
    if profile_node.description:
        box.lines.append(f"description: {profile_node.description}")
    if profile_node.extends:
            box.lines.append(f"extends: {profile_node.extends}")
    if profile_node.linker_overrides:
        linker_overrides_box = to_box("linkers", profile_node.linker_overrides, ignore_empty, box)
        box.inner_boxes.append(linker_overrides_box)
    if profile_node.compiler_overrides:
        compiler_overrides_box = to_box("compilers", profile_node.compiler_overrides, ignore_empty, box)
        box.inner_boxes.append(compiler_overrides_box)
    if profile_node.project_type_overrides:
        project_type_overrides_box = to_box("project types", profile_node.project_type_overrides, ignore_empty, box)
        box.inner_boxes.append(project_type_overrides_box)
    return box

@register_box(ProjectTypeNode)
def _(box_name: str, project_type_node: ProjectTypeNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    box.lines.append(f"is_abstract: {project_type_node.is_abstract}")
    if project_type_node.icon:
        box.lines.append(f"icon: {project_type_node.icon}")
    if project_type_node.description:
        box.lines.append(f"description: {project_type_node.description}")
    if project_type_node.extends:
           box.lines.append(f"extends: {project_type_node.extends}")
    if project_type_node.linker_overrides:
        linker_overrides_box = to_box("linkers", project_type_node.linker_overrides, ignore_empty, box)
        box.inner_boxes.append(linker_overrides_box)
    if project_type_node.compiler_overrides:
        compiler_overrides_box = to_box("compilers", project_type_node.compiler_overrides, ignore_empty, box)
        box.inner_boxes.append(compiler_overrides_box)
    return box

@register_box(TargetNode)
def _(box_name: str, target_node: TargetNode, ignore_empty: bool, parent_box: Box):
    box = Box(box_name)
    for properties in target_node.properties.values():
        properties.append_to_lines_print(box.lines, ignore_empty)
    if target_node.compilers:
        compiler_overrides = to_box("compilers", target_node.compilers, ignore_empty, box)
        box.inner_boxes.append(compiler_overrides)
    if target_node.linkers:
        linker_overrides = to_box("linkers", target_node.linkers, ignore_empty, box)
        box.inner_boxes.append(linker_overrides)
    if target_node.project_types:
        project_type_overrides = to_box("project types", target_node.project_types, ignore_empty, box)
        box.inner_boxes.append(project_type_overrides)
    if target_node.profiles:
        profile_overrides = to_box("profiles", target_node.profiles, ignore_empty, box)
        box.inner_boxes.append(profile_overrides)
    return box

class Box:
    LEFT_BORDER = "│ "
    RIGHT_BORDER = " │"
    TOP_LEFT_ANGLE = "╭"
    TOP_RIGHT_ANGLE = "╮"
    BOTTOM_LEFT_ANGLE = "╰"
    BOTTOM_RIGHT_ANGLE = "╯"
    DASH = "─"

    def __init__(self, title: str):
        self.title = title
        self.lines = list[str]()
        self.inner_boxes = list[Box]()


    @staticmethod
    def _simplify_list(boxes: list[Box]) -> list[Box]:
        result: list[Box] = []
        for box in boxes:
            result.extend(box._collapse())
        return result

    def _collapse(self) -> list[Box]:
        """Simplify self bottom-up, returning the box(es) to place in the parent."""
        children = Box._simplify_list(self.inner_boxes)

        if self.lines:
            # Own content: can't dissolve into anything, keep as-is
            merged = Box(self.title)
            merged.lines = self.lines
            merged.inner_boxes = children
            return [merged]

        if not children:
            # No lines, no children: nothing left
            return []

        if len(children) == 1:
            # Single child: collapse into a dotted chain
            child = children[0]
            merged = Box(f"{self.title}.{child.title}")
            merged.lines = child.lines
            merged.inner_boxes = child.inner_boxes
            return [merged]

        # No lines but several children: keep this level as a container,
        # its title may still get merged upward by *its* parent if that
        # parent also only has this single child.
        container = Box(self.title)
        container.lines = []
        container.inner_boxes = children
        return [container]

    def simplify(self) -> Box:
        # The root box itself is never dissolved/merged, only its descendants.
        self.inner_boxes = Box._simplify_list(self.inner_boxes)
        return self

    @staticmethod
    def _title_str(box: Box) -> str:
        return f"{box.title} "
    
    def is_empty(self) -> bool:
        # Empty if no line or not inner box or inner box are all empty 
        return (
        not self.lines
        and all(box.is_empty() for box in self.inner_boxes)
    )
    
    def to_boxed_strings(self) -> list[str]:
        if self.is_empty():
            return []
        
        # 1. Render all content lines (inner boxes are fully rendered first)
        content_lines: list[str] = []
        for line in self.lines:
            content_lines.append(line)
        for inner_boxes in self.inner_boxes:
            for line in inner_boxes.to_boxed_strings():
                content_lines.append(line)

        # 2. Compute widths
        title = f"{self.title} "
        inner_width = max((_vis_len(line) for line in content_lines), default=0)
        inner_width = max(inner_width, _vis_len(title))
        box_width = inner_width + _vis_len(Box.TOP_LEFT_ANGLE) + _vis_len(Box.TOP_RIGHT_ANGLE)

        # 3. Build top and bottom borders
        dashes = box_width - _vis_len(title)
        top    = f"{Box.TOP_LEFT_ANGLE}{title}" + Box.DASH * dashes + Box.TOP_RIGHT_ANGLE
        bottom = f"{Box.BOTTOM_LEFT_ANGLE}" + Box.DASH * box_width + Box.BOTTOM_RIGHT_ANGLE

        # 4. Assemble with padding
        out = [top]
        for line in content_lines:
            padding = max(0, inner_width - _vis_len(line))
            out.append(f"{Box.LEFT_BORDER}{line}{' ' * padding}{Box.RIGHT_BORDER}")
        out.append(bottom)
        return out


def split_props(properties: PropertyDict):
    """
    Split node properties into two categories:

    - leaf properties: simple scalar or flat values (string, bool, lists of strings)
    - node properties: structured values containing nested nodes or dict-like structures

    This separation is used to control format order, ensuring that
    simple properties are displayed before hierarchical / nested properties.
    """

    leaf = []
    nodes = []

    for prop in properties.values():
        if isinstance(prop, (PropertyStr, PropertyStrList, PropertyBool)):
            leaf.append(prop)
        else:
            nodes.append(prop)

    return leaf, nodes

def format_properties_to_boxed_lines(name: str, node, ignore_empty: bool = True) -> list[str]:
    """
    Format a Node into a hierarchical boxed representation.

    This function builds a full visual layout composed of nested ASCII boxes.

    Properties are split into:
    - leaf properties: scalar values formatted directly inside the box
    - node properties: structured values formatted as nested inner boxes

    Node properties are recursively formatted and embedded as boxed blocks,
    ensuring visual hierarchy is preserved in terminal output.
    """
    box :Box = to_box(name, node, ignore_empty)
    return box.simplify().to_boxed_strings()


def properties_to_lines(lines: list[str], title: str, properties: PropertyDict, indent: int, ignore_empty:bool = True):
    leaf_props, node_props = split_props(properties)
    
    lines.append(f"{' ' * indent}{title}")
    
    for prop in leaf_props:
        inner_lines = list[str]()
        prop.append_to_lines_print(inner_lines, ignore_empty)
        for inner_line in inner_lines:
            lines.append(f"{' ' * (indent+1)}{inner_line}")
    
    for prop in node_props:
        if prop.properties or not ignore_empty:
            inner_lines = list[str]()
            properties_to_lines(lines=inner_lines, title=prop.name, properties=prop.properties, indent=indent+1, ignore_empty=ignore_empty)
            for inner_line in inner_lines:
                lines.append(inner_line)

def format_properties_to_lines(title: str, properties: PropertyDict, ignore_empty:bool = True) -> list[str]:
    """
    Format a Node into a plain indented tree representation.

    This format is designed for debugging and pipeline-friendly output,
    where structure is represented using indentation instead of boxes.

    Properties are split into:
    - leaf properties: displayed inline under the node header
    - node properties: recursively expanded as nested indented sections

    NodeDict and NodeList are formatted as hierarchical branches.
    """
    lines = list[str]()
    properties_to_lines(lines, title, properties, 0, ignore_empty)
    return lines

def properties_to_json(result: dict, title: str, properties: PropertyDict, ignore_empty:bool = True):
    leaf_props, node_props = split_props(properties)

    result_value = {}
    for prop in leaf_props:
        prop.append_to_json_print(result_value, ignore_empty)

    for prop in node_props:
            if prop.properties or not ignore_empty:
                properties_to_json(result_value, prop.name, prop.properties, ignore_empty)
    result[title] = result_value
    return result

def format_properties_to_json(title: str, properties: PropertyDict, ignore_empty:bool = True) -> dict:
    """
    Format a Node into a JSON-compatible dictionary.

    The resulting structure preserves both:
    - scalar properties (stored directly as key/value pairs)
    - hierarchical properties (stored as nested objects or arrays)

    NodeList becomes JSON arrays, while NodeDict becomes JSON objects.

    This function is intended for machine consumption (serialization,
    tooling, configuration exchange) rather than visual formatting.
    """
    result = {}
    properties_to_json(result, title , properties, ignore_empty)
    return result

