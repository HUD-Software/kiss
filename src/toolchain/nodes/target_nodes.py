from __future__ import annotations

from result import Err, Ok, Result
from toolchain.nodes.compiler_nodes import CompilerNode, CompilerSpecificOverrideNode, CompilersOverrideNode
from toolchain.nodes.feature_node import FeatureRuleNodeList, ValidationError
from toolchain.nodes.linker_nodes import LinkerNode, LinkerSpecificOverrideNode, LinkersOverrideNode
from toolchain.nodes.profile_nodes import ProfilesOverrideNode
from toolchain.nodes.project_type_nodes import ProjectTypesOverrideNode
from .property import StrList

class TargetNode:
    """Represents a build target definition in targets.yaml.

    A target describes a fully-qualified compilation platform using a triple-like
    convention (e.g. 'x86_64-pc-windows-msvc'), combining architecture, vendor,
    OS and ABI. It is the most specific layer in the resolution pipeline:

        linker → compiler → project-type → profile → target

    As such, it can specialize compiler and linker configuration at every level,
    making it the only layer capable of expressing intersections like
    "clangcl + dyn + release on x86_64 only".

    Key attributes:
    - arch: target architecture (x86_64, i686, aarch64, arm)
    - vendor: platform vendor (pc, unknown)
    - os: operating system (windows, linux, macos, none)
    - abi: binary interface (msvc, gnu, musl, none)
    - endianness: little or big
    - supported-compilers: list of compiler names compatible with this target
    - default-compiler: compiler selected when multiple supported compilers are available
    - compilers: compiler-side overrides scoped to this target, optionally
                 specialized per compiler (e.g. clangcl:)
    - linkers: linker-side overrides scoped to this target, optionally
               specialized per linker (e.g. msvc-linker:)
    - project-types: compiler/linker overrides scoped to a specific project type,
                     optionally specialized per compiler and per linker
                     (e.g. project-types.dyn.compilers.clangcl:)
    - profiles: compiler/linker overrides scoped to a specific profile, optionally
                specialized per compiler, per linker and per project-type
                (e.g. profiles.release.project-types.dyn.compilers.clangcl:)
    """
    def __init__(self, name : str):
        self.name = name
        self.is_abstract = False
        self.arch = ""
        self.vendor = ""
        self.os = ""
        self.abi = ""
        self.pointer_width = None
        self.endianness = ""
        self.supported_compilers = StrList()
        self.default_compiler = ""
        self.icon = None
        self.description = ""
        self.extends = None
        self.compiler_overrides = CompilersOverrideNode()
        self.linker_overrides = LinkersOverrideNode()
        self.project_type_overrides = ProjectTypesOverrideNode()
        self.profile_overrides = ProfilesOverrideNode()

    def __eq__(self, other):
        if not isinstance(other, TargetNode):
            return NotImplemented
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)

    def get_linker_specific_override(self, profile_name: str, project_type_name: str, compiler_name: str, linker_name: str, linker_feature_rules : FeatureRuleNodeList, compilers: dict[str, CompilerNode]) -> Result[LinkerSpecificOverrideNode, ValidationError]:
        compiler_override = self.compiler_overrides.get_compiler_specific_override(compiler_name, compilers)
        compiler_linker_override = compiler_override.get_linker_specific_override(linker_name)
        linker_override = self.linker_overrides.get_linker_specific_override(linker_name)
        match compiler_linker_override.resolve_extends(linker_override, linker_feature_rules):
            case Err() as err:
                return err
            case Ok(value):
                compiler_linker_override_ext = value

        match self.project_type_overrides.get_linker_specific_override(project_type_name, compiler_name, linker_name, linker_feature_rules, compilers):
            case Err() as err:
                return err
            case Ok(value):
                project_type_linker = value

        match project_type_linker.resolve_extends(compiler_linker_override_ext, linker_feature_rules):
            case Err() as err:
                return err
            case Ok(value):
                project_type_linker_ext = value
        
        match self.profile_overrides.get_linker_specific_override(profile_name, project_type_name, compiler_name, linker_name, linker_feature_rules, compilers):
            case Err() as err:
                return err
            case Ok(value):
                return value.resolve_extends(project_type_linker_ext, linker_feature_rules)

    def get_compiler_specific_override(self, profile_name: str, project_type_name: str, compiler_name: str, compiler_feature_rules : FeatureRuleNodeList, linkers: dict[str, LinkerNode]) -> Result[CompilerSpecificOverrideNode, ValidationError]:
        compiler_override = self.compiler_overrides.get_compiler_specific_override(compiler_name)
        project_type_compiler = self.project_type_overrides.get_compiler_specific_override(project_type_name, compiler_name)

        match project_type_compiler.resolve_extends(compiler_override, compiler_feature_rules, linkers):
            case Err() as err:
                return err
            case Ok(value):
                project_type_compiler_ext = value
        
        match self.profile_overrides.get_compiler_specific_override(profile_name, project_type_name, compiler_name, compiler_feature_rules, linkers):
            case Err() as err:
                return err
            case Ok(value):
                return value.resolve_extends(project_type_compiler_ext, compiler_feature_rules, linkers)
                
    def resolve_extends(self, parent: TargetNode | None, linkers: dict[str, LinkerNode], compilers: dict[str, CompilerNode]) -> Result[TargetNode, ValidationError]:
        result = TargetNode(self.name)
        result.arch = ""
        result.vendor = ""
        result.os = ""
        result.abi = ""
        result.pointer_width = None
        result.endianness = ""
        result.supported_compilers = StrList()
        result.default_compiler = ""
        result.icon = None
        result.description = ""
        result.extends = None

        # Extends the linker overrides, using the parent if available
        parent_linker_overrides = parent.linker_overrides if parent else None
        match self.linker_overrides.resolve_extends(parent_linker_overrides, linkers):
            case Err() as err:
                return err
            case Ok(value):
                result.linker_overrides = value

        # Extends the compiler overrides, using the parent if available
        parent_compiler_overrides = parent.compiler_overrides if parent else None
        match self.compiler_overrides.resolve_extends(parent_compiler_overrides, compilers, linkers):
            case Err() as err:
                return err
            case Ok(value):
                result.compiler_overrides = value
                
        # Extends the project type overrides, using the parent if available
        parent_project_type_overrides = parent.project_type_overrides if parent else None
        match self.project_type_overrides.resolve_extends(parent_project_type_overrides, linkers, compilers):
            case Err() as err:
                return err
            case Ok(value):
                result.project_type_overrides = value

        # Extends the profile overrides, using the parent if available
        parent_profile_overrides = parent.profile_overrides if parent else None
        match self.profile_overrides.resolve_extends(parent_profile_overrides, linkers, compilers):
            case Err() as err:
                return err
            case Ok(value):
                result.profile_overrides = value

        return Ok(result)
    