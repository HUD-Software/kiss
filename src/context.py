"""
context.py
----------
Global Kiss context loaded once from --directory.
Holds all parsed toolchain data + kiss.yaml content.
Passed to every command via typer's context mechanism.
"""

import yaml
from dataclasses import dataclass, field
from pathlib import Path
from result import Err, Ok, Result
from toolchain.nodes.compiler_nodes import CompilerNode, CompilerSpecificOverrideNode
from toolchain.nodes.feature_node import FeatureRuleNodeList, ValidationError
from toolchain.nodes.linker_nodes import LinkerNode, LinkerSpecificOverrideNode
from toolchain.nodes.profile_nodes import ProfileNode
from toolchain.nodes.project_type_nodes import ProjectTypeNode
from toolchain.nodes.target_nodes import TargetNode
from toolchain.parsers.compiler_parser import load_compilers
from toolchain.parsers.linker_parser   import load_linkers
from toolchain.parsers.profile_parser import load_profiles
from toolchain.parsers.project_type_parser  import load_project_types
from resolver.extends_resolver         import ExtendResolver
from toolchain.parsers.target_parser import load_targets

@dataclass
class KissContext:
    directory:     Path
    kiss_data:     dict        = field(default_factory=dict)
    compilers:     dict[str, CompilerNode]  = field(default_factory=dict)
    linkers:       dict[str, LinkerNode]  = field(default_factory=dict)
    profiles:      dict[str, ProfileNode]  = field(default_factory=dict)
    project_types: dict[str, ProjectTypeNode]  = field(default_factory=dict)
    targets:       dict[str, TargetNode]  = field(default_factory=dict)

    # ── helpers ───────────────────────────────────────────────────────

    def has_kiss_yaml(self) -> bool:
        return bool(self.kiss_data)

    # ── Projects ───────────────────────────────────────────────────────

    def known_project(self) -> list[str]:
        """All project names declared in kiss.yaml."""
        return self.kiss_data.get("project-types", [])
    
    def project_names(self, ignore_abstract: bool = False) -> list[str]:
        return [p.name for p in self.known_project_types(ignore_abstract)]
    
    def get_project_type(self, name: str | None) -> ProjectTypeNode | None:
         return next((c for c in self.project_types.values() if c.name == name), None)

    def known_project_types(self, ignore_abstract: bool = False) -> list[ProjectTypeNode]:
        return [p for p in self.project_types.values() if not (p.is_abstract and ignore_abstract)]

    # ── Targets ───────────────────────────────────────────────────────

    def target_names(self, ignore_abstract: bool = False) -> list[str]:
            return [p.name for p in self.known_targets(ignore_abstract)]
    
    def known_targets(self, ignore_abstract: bool = False) -> list[TargetNode]:
        return [t for t in self.targets.values() if not (t.is_abstract and ignore_abstract)]
       
    def default_target(self) -> TargetNode | None:
        return next(iter(self.targets.values()), None)
    
    def get_target(self, name: str) -> TargetNode | None:
        return next((t for t in self.targets.values() if t.name == name), None)
    
    # ── Profiles ───────────────────────────────────────────────────────    

    def profile_names(self, ignore_abstract: bool = False) -> list[str]:
        return [p.name for p in self.known_profiles(ignore_abstract)]

    def known_profiles(self, ignore_abstract: bool = False) -> list[ProfileNode]:    
        return [p for p in self.profiles.values() if not (p.is_abstract and ignore_abstract)]
    
    def default_profile(self) -> ProfileNode | None:
        return next((p for p in self.profiles.values() if p.name == "debug"), None)
    
    def get_profile(self, name: str) -> ProfileNode | None:
        return next((p for p in self.profiles.values() if p.name == name), None)
    
    # ── Compilers ───────────────────────────────────────────────────────

    def compiler_names(self, ignore_abstract: bool = False) -> list[str]:
        return [c.name for c in self.known_compilers(ignore_abstract)]

    def known_compilers(self, ignore_abstract: bool = False) -> list[CompilerNode]:
        return [ c for c in self.compilers.values() if not (c.is_abstract and ignore_abstract)]
    
    def default_compiler(self, target_name: str) -> CompilerNode | None:
        default_compiler = self.default_compiler(target_name)
        if not default_compiler:
            return None
        compiler = next((c for c in self.compilers.values() if c.name == default_compiler), None)
        return compiler

    def get_compiler(self, name: str) -> CompilerNode | None:
        return next((c for c in self.compilers.values() if c.name == name), None)
    
    # ── Linkers ───────────────────────────────────────────────────────
    
    def linker_names(self, ignore_abstract: bool = False) -> list[str]:
        return [l.name for l in self.known_linkers(ignore_abstract)]
    
    def known_linkers(self, ignore_abstract: bool = False) -> list[LinkerNode]:
        return [l for l in self.linkers.values() if not (l.is_abstract and ignore_abstract)]
    
    def default_linker(self, target_name: str) -> LinkerNode | None:
       default_compiler = self.default_compiler(target_name)
       if not default_compiler:
           return None
       compiler = next((c for c in self.compilers.values() if c.name == default_compiler), None)
       if not compiler:
           return None
       default_linker_name = compiler.default_linker
       if not default_linker_name:
           return None
       return next((l for l in self.linkers.values() if l.name ==  default_linker_name), None)
    
    def get_linker(self, name: str) -> LinkerNode | None:
        return next((l for l in self.linkers.values() if l.name == name), None)
    
    # ── Private ───────────────────────────────────────────────────────────────

    # def _all_projects(self) -> list[ProjectTypeNode]:
    #     projects = []
    #     for ptype in self.known_project_types():
    #         for entry in self.kiss_data.get(ptype.name, []):
    #             projects.append({**entry, "_type": ptype})
    #     return projects


# ── Loader ────────────────────────────────────────────────────────────────────
from typing import Callable, TypeVar
T = TypeVar("T")
def load_dir(directory: Path, loader: Callable[[str], dict[str, T]]) -> dict[str, T]:
    """Load and merge all *.yaml/*.yml files found in directory, recursively."""
    items: dict[str, T] = {}
    yaml_files = sorted(
        [*directory.rglob("*.yaml"), *directory.rglob("*.yml")],
        key=lambda p: p.as_posix(),
    )
    for yaml_file in yaml_files:
        for name, node in loader(str(yaml_file)).items():
            items[name] = node
    return items



def load_context(directory: str) -> Result[KissContext, ContextError]:
    project_dir = Path(directory).resolve()
    src_dir     = Path(__file__).parent
    data_dir    = src_dir.parent / "data"

    linkers       = load_dir(data_dir / "linkers", load_linkers)
    compilers     = load_dir(data_dir / "compilers", load_compilers)
    project_types = load_dir(data_dir / "project-types", load_project_types)
    profiles      = load_dir(data_dir / "profiles", load_profiles)
    targets       = load_dir(data_dir / "targets", load_targets)

    # Load kiss.yaml if present
    kiss_yaml = project_dir / "kiss.yaml"
    kiss_data: dict = {}
    if kiss_yaml.exists():
        with open(kiss_yaml, encoding="utf-8") as f:
            kiss_data = yaml.safe_load(f) or {}

    context = KissContext(
        directory     = project_dir,
        kiss_data     = kiss_data,
        linkers       = linkers,
        compilers     = compilers,
        project_types = project_types,
        profiles      = profiles,
        targets       = targets,
    )
    return extend_context(context)

@dataclass(frozen=True, slots=True)
class NotFound:
    name: str

    def __str__(self) -> str:
        return (f"'{self.name}' not found.")
    
@dataclass(frozen=True, slots=True)
class IncompatibleLinker:
    linker_name: str
    compiler_name: str

    def __str__(self) -> str:
        return (f"Linker '{self.linker_name}' is not compatible with compiler '{self.compiler_name}'.")

@dataclass(frozen=True, slots=True)
class Abstract:
    name: str
    possiblities : list[str]

    def __str__(self) -> str:
        return (f"'{self.name}' is abstract. You can use '{self.possiblities}'")
    
type ContextError = ValidationError | NotFound | IncompatibleLinker | Abstract


def extend_context(context: KissContext) -> Result[KissContext, ContextError]:
    match ExtendResolver(context.linkers).resolve_extends(lambda node, parent: node.resolve_extends(parent)):
        case Err() as err:
            return err
        case Ok(value):
            linkers = value

    match ExtendResolver(context.compilers).resolve_extends(lambda node, parent: node.resolve_extends(parent, linkers)):
        case Err() as err:
            return err
        case Ok(value):
            compilers = value
    match ExtendResolver(context.project_types).resolve_extends(lambda node, parent: node.resolve_extends(parent, linkers, compilers)):
        case Err() as err:
            return err
        case Ok(value):
            project_types = value
    match ExtendResolver(context.profiles).resolve_extends(lambda node, parent: node.resolve_extends(parent, linkers, compilers)):
        case Err() as err:
            return err
        case Ok(value):
            profiles = value
    match ExtendResolver(context.targets).resolve_extends(lambda node, parent: node.resolve_extends(parent, linkers, compilers)):
        case Err() as err:
            return err
        case Ok(value):
            targets = value

    return Ok(KissContext(
        directory     = context.directory,
        kiss_data     = context.kiss_data,
        linkers       = linkers,
        compilers     = compilers,
        project_types = project_types,
        profiles      = profiles,
        targets       = targets,
    ))


def find_compiler_and_linker_specific_overrides(context: KissContext, target_name: str, compiler_name: str, linker_name: str, project_type_name: str, profile_name: str) -> Result[tuple[CompilerSpecificOverrideNode, LinkerSpecificOverrideNode], ContextError]:
    # find the linker
    linker = context.get_linker(linker_name)
    linker_feature_rule_list = linker.feature_rule_list if linker else FeatureRuleNodeList()
    if linker.is_abstract:
        return Err(Abstract(linker_name, context.linker_names(True)))
    
    # find the compiler
    compiler = context.get_compiler(compiler_name)
    compiler_feature_rule_list = compiler.feature_rule_list if compiler else FeatureRuleNodeList()
    if compiler.is_abstract:
        return Err(Abstract(compiler_name, context.compiler_names(True)))
    
    # Check that linker is compatible with the compiler
    if linker.name not in compiler.supported_linkers.values:
        return Err(IncompatibleLinker(linker_name, compiler_name))


    # find target node
    target_node = context.get_target(target_name)
    if not target_node:
        return Err(NotFound(f"Target '{target_name}"))
    
    # find linker node
    linker_node = context.get_linker(linker_name)
    if not linker_node:
        return Err(NotFound(f"Linker '{linker_name}'"))
        
    # find compiler node
    compiler_node = context.get_compiler(compiler_name)
    if not compiler_node:
        return Err(NotFound(f"Compiler '{compiler_name}'"))

    # find project type node
    project_type_node = context.get_project_type(project_type_name)
    if not project_type_node:
        return Err(NotFound(f"Project type '{project_type_name}'"))

        
    # find profile node
    profile_node = context.get_profile(profile_name)
    if not profile_node:
        return Err(NotFound(f"Profile '{profile_name}'"))
    
    # We have everyhing
    # We extends the compiler and the linker with the project type node linkers and compilers if any
    # in other words we resolve the following extends: 
    
    # For compiler:
    #    profile ->(extends)-> project_type
    projet_type_compiler_conf = project_type_node.get_compiler_specific_override(compiler_name)
    match profile_node.get_compiler_specific_override(project_type_name, compiler_name, compiler_feature_rule_list, context.compilers, context.linkers):
        case Err() as err:
            return err
        case Ok(value):
            profile_compiler_conf= value
    match profile_compiler_conf.resolve_extends(projet_type_compiler_conf, compiler_feature_rule_list, context.linkers):
        case Err() as err:
            return err
        case Ok(value):
            compiler_conf =value

    # For linker:
    #    profile ->(extends)-> project_type ->(extends)-> linker in compiler specific override
    match project_type_node.get_linker_specific_override(compiler_name, linker_name, linker.feature_rule_list):
        case Err() as err:
            return err
        case Ok(value):
            projet_type_compiler_conf=value
    match profile_node.get_linker_specific_override(project_type_name, compiler_name, linker_name, linker_feature_rule_list):
        case Err() as err:
            return err
        case Ok(value):
            profile_linker_conf= value
    match profile_linker_conf.resolve_extends(projet_type_compiler_conf, linker_feature_rule_list):
        case Err() as err:
            return err
        case Ok(value):
            linker_conf =value

    ## Resolve compiler feature dependencies
    match compiler_conf.resolve_feature_dependencies(compiler):
        case Err() as  err:
            return err
        case Ok(value):
            compiler_conf.features = value
    match linker_conf.resolve_feature_dependencies(linker):
        case Err() as err:
            return err
        case  Ok(value):
            linker_conf.features = value
    
    return Ok((compiler_conf, linker_conf))
