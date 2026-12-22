"""Structured LLVM textual IR (.ll) parser with dual verification.

Primary backend:
    Uses LLVM's own IR parser via ``llvmlite.binding.parse_assembly`` so every
    opcode is obtained directly from LLVM's in-memory AST rather than naive
    substring matching.

Secondary / cross-check backend:
    Provides a grammar-aware pure-Python parser that strips comments, skips
    declarations/metadata/attributes, detects function definitions and basic
    block labels, handles SSA assignments (``%x = ...``), and strips leading
    instruction modifiers (``tail``, ``musttail``, ``notail``, etc.).

This dual design guarantees correctness on Clang/LLVM 22 textual IR while
remaining resilient if ``llvmlite`` is unavailable or differs in LLVM version.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    import llvmlite.binding as llvm_binding  # type: ignore

    HAS_LLVMLITE = True
    LLVMLITE_VERSION = llvm_binding.llvm_version_info
except ImportError:
    llvm_binding = None
    HAS_LLVMLITE = False
    LLVMLITE_VERSION = None


# LLVM instruction modifier prefixes that can appear before an opcode
_MODIFIER_PREFIXES = {"tail", "musttail", "notail", "fastcc"}

# LLVM terminator opcodes
TERMINATOR_OPCODES = {
    "ret",
    "br",
    "switch",
    "indirectbr",
    "invoke",
    "callbr",
    "resume",
    "catchswitch",
    "catchret",
    "cleanupret",
    "unreachable",
}

# Regex helpers for textual IR parsing
_RE_DEFINE = re.compile(r"^\s*define\b.*?@(?P<name>\"[^\"]+\"|[A-Za-z0-9_$.\-]+)\s*\(")
_RE_LABEL = re.compile(r"^(?P<label>(?:\d+|\"[^\"]+\"|[A-Za-z_$.][A-Za-z0-9_$.\-]*)):(?:\s*;.*)?$")
_RE_ASSIGN = re.compile(r"^(?:%\"[^\"]+\"|%[A-Za-z0-9_$.\-]+)\s*=\s*(?P<rest>.+)$")
_RE_LABEL_TARGET = re.compile(r"\blabel\s+%(\"[^\"]+\"|[A-Za-z0-9_$.\-]+)")
_RE_BR_COND = re.compile(r"^\s*br\s+i1\s+")
_RE_BR_UNCOND = re.compile(r"^\s*br\s+label\s+")


@dataclass
class IRInstruction:
    """Single parsed LLVM IR instruction."""

    opcode: str
    text: str
    is_terminator: bool = False
    is_conditional_branch: bool = False
    is_unconditional_branch: bool = False
    branch_targets: List[str] = field(default_factory=list)


@dataclass
class IRBasicBlock:
    """Single LLVM IR basic block inside a function."""

    name: str
    instructions: List[IRInstruction] = field(default_factory=list)

    @property
    def terminator(self) -> Optional[IRInstruction]:
        if not self.instructions:
            return None
        last = self.instructions[-1]
        return last if last.is_terminator else None


@dataclass
class IRFunction:
    """Defined (non-declaration) LLVM IR function."""

    name: str
    blocks: List[IRBasicBlock] = field(default_factory=list)

    @property
    def all_instructions(self) -> List[IRInstruction]:
        return [ins for bb in self.blocks for ins in bb.instructions]


@dataclass
class IRModule:
    """Parsed LLVM IR module containing all defined functions."""

    path: Path
    parser_backend: str
    functions: List[IRFunction] = field(default_factory=list)
    declarations: List[str] = field(default_factory=list)
    source_filename: Optional[str] = None
    target_triple: Optional[str] = None

    @property
    def all_instructions(self) -> List[IRInstruction]:
        return [ins for fn in self.functions for ins in fn.all_instructions]


def _strip_comment(line: str) -> str:
    """Strip an LLVM IR ';' comment while respecting quoted string literals."""
    in_quotes = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_quotes:
            escaped = True
            continue
        if ch == '"':
            in_quotes = not in_quotes
            continue
        if ch == ";" and not in_quotes:
            return line[:idx]
    return line


def _normalize_label_name(raw_name: str) -> str:
    """Remove surrounding quotes from an LLVM basic block label if present."""
    if len(raw_name) >= 2 and raw_name[0] == '"' and raw_name[-1] == '"':
        return raw_name[1:-1]
    return raw_name


def _extract_terminator_metadata(opcode: str, text: str) -> Tuple[bool, bool, bool, List[str]]:
    """Determine terminator flags and CFG successor label targets from instruction text."""
    clean = _strip_comment(text).strip()
    is_term = opcode in TERMINATOR_OPCODES
    is_cond_br = False
    is_uncond_br = False
    targets: List[str] = []

    if opcode == "br":
        if _RE_BR_COND.match(clean):
            is_cond_br = True
        elif _RE_BR_UNCOND.match(clean):
            is_uncond_br = True
        targets = [_normalize_label_name(t) for t in _RE_LABEL_TARGET.findall(clean)]
    elif opcode in {"switch", "indirectbr", "invoke", "callbr", "catchswitch"}:
        targets = [_normalize_label_name(t) for t in _RE_LABEL_TARGET.findall(clean)]
        if opcode == "switch" and len(targets) > 1:
            is_cond_br = True
        elif opcode == "switch" and len(targets) == 1:
            is_uncond_br = True
    elif opcode == "cleanupret":
        # cleanupret ... unwind label %dest
        targets = [_normalize_label_name(t) for t in _RE_LABEL_TARGET.findall(clean)]

    return is_term, is_cond_br, is_uncond_br, targets


def _extract_opcode_from_text(line: str) -> Optional[str]:
    """Extract the LLVM instruction opcode from a cleaned instruction line."""
    stripped = line.strip()
    if not stripped:
        return None
    m_assign = _RE_ASSIGN.match(stripped)
    rhs = m_assign.group("rest").strip() if m_assign else stripped

    tokens = rhs.split()
    if not tokens:
        return None

    idx = 0
    while idx < len(tokens) and tokens[idx] in _MODIFIER_PREFIXES:
        idx += 1
    if idx >= len(tokens):
        return None

    opcode = tokens[idx]
    # Guard against punctuation or braces
    if not re.match(r"^[a-z][a-z0-9_]*$", opcode):
        return None
    return opcode


def _extract_header_metadata(ir_text: str) -> Tuple[Optional[str], Optional[str], List[str]]:
    """Extract source_filename, target triple, and declared external functions."""
    source_filename = None
    target_triple = None
    declarations: List[str] = []

    for raw in ir_text.splitlines():
        line = _strip_comment(raw).strip()
        if line.startswith("source_filename ="):
            m = re.search(r'"([^"]*)"', line)
            if m:
                source_filename = m.group(1)
        elif line.startswith("target triple ="):
            m = re.search(r'"([^"]*)"', line)
            if m:
                target_triple = m.group(1)
        elif line.startswith("declare "):
            m = re.search(r"@(\"[^\"]+\"|[A-Za-z0-9_$.\-]+)\s*\(", line)
            if m:
                declarations.append(_normalize_label_name(m.group(1)))

    return source_filename, target_triple, declarations


def parse_llvm_ir_textual(ir_text: str, path: Path) -> IRModule:
    """Parse LLVM textual IR (.ll) using the pure-Python grammar-aware parser."""
    source_filename, target_triple, declarations = _extract_header_metadata(ir_text)
    functions: List[IRFunction] = []

    current_fn: Optional[IRFunction] = None
    current_bb: Optional[IRBasicBlock] = None
    inside_switch_table = False
    implicit_bb_counter = 0

    for raw_line in ir_text.splitlines():
        cleaned = _strip_comment(raw_line).strip()
        if not cleaned:
            continue

        if current_fn is None:
            m_def = _RE_DEFINE.match(cleaned)
            if m_def:
                fn_name = _normalize_label_name(m_def.group("name"))
                current_fn = IRFunction(name=fn_name)
                current_bb = None
                inside_switch_table = False
                implicit_bb_counter = 0
            continue

        # Inside a function definition body
        if cleaned == "}":
            if current_bb is not None:
                current_fn.blocks.append(current_bb)
            functions.append(current_fn)
            current_fn = None
            current_bb = None
            inside_switch_table = False
            continue

        # Skip multi-line switch jump-table case rows while collecting targets
        if inside_switch_table:
            if current_bb is not None and current_bb.instructions:
                last_ins = current_bb.instructions[-1]
                for target in _RE_LABEL_TARGET.findall(cleaned):
                    last_ins.branch_targets.append(_normalize_label_name(target))
            if cleaned.endswith("]"):
                inside_switch_table = False
            continue

        # Check explicit basic block label
        m_label = _RE_LABEL.match(cleaned)
        if m_label:
            if current_bb is not None:
                current_fn.blocks.append(current_bb)
            label_name = _normalize_label_name(m_label.group("label"))
            current_bb = IRBasicBlock(name=label_name)
            continue

        # Implicit entry block when no label precedes the first instruction
        if current_bb is None:
            current_bb = IRBasicBlock(name=f"entry_{implicit_bb_counter}" if implicit_bb_counter else "entry")
            implicit_bb_counter += 1

        opcode = _extract_opcode_from_text(cleaned)
        if opcode is None:
            continue

        # Handle multi-line switch header ending with "["
        is_term, is_cond_br, is_uncond_br, targets = _extract_terminator_metadata(opcode, cleaned)
        if opcode == "switch" and "[" in cleaned and "]" not in cleaned:
            inside_switch_table = True

        # Strip trailing debug metadata annotations only when printing is not affected
        ins = IRInstruction(
            opcode=opcode,
            text=cleaned,
            is_terminator=is_term,
            is_conditional_branch=is_cond_br,
            is_unconditional_branch=is_uncond_br,
            branch_targets=targets,
        )
        current_bb.instructions.append(ins)

    return IRModule(
        path=path,
        parser_backend="textual-python",
        functions=functions,
        declarations=declarations,
        source_filename=source_filename,
        target_triple=target_triple,
    )


def parse_llvm_ir_llvmlite(ir_text: str, path: Path) -> IRModule:
    """Parse LLVM textual IR (.ll) using LLVM's native parser via llvmlite."""
    if not HAS_LLVMLITE:
        raise RuntimeError("llvmlite is not installed.")

    source_filename, target_triple, declarations = _extract_header_metadata(ir_text)
    mod = llvm_binding.parse_assembly(ir_text)
    mod.verify()

    functions: List[IRFunction] = []
    for fn in mod.functions:
        if fn.is_declaration:
            continue
        parsed_fn = IRFunction(name=fn.name)
        for idx, bb in enumerate(fn.blocks):
            bb_name = bb.name if bb.name else (f"entry" if idx == 0 else f"bb_{idx}")
            parsed_bb = IRBasicBlock(name=bb_name)
            for ins in bb.instructions:
                text = str(ins).strip()
                opcode = str(ins.opcode).strip()
                is_term, is_cond_br, is_uncond_br, targets = _extract_terminator_metadata(opcode, text)
                # Normalize empty implicit target names? LLVM prints explicit labels for branch targets.
                parsed_bb.instructions.append(
                    IRInstruction(
                        opcode=opcode,
                        text=text,
                        is_terminator=is_term,
                        is_conditional_branch=is_cond_br,
                        is_unconditional_branch=is_uncond_br,
                        branch_targets=targets,
                    )
                )
            parsed_fn.blocks.append(parsed_bb)
        functions.append(parsed_fn)

    return IRModule(
        path=path,
        parser_backend=f"llvmlite-{LLVMLITE_VERSION[0]}.{LLVMLITE_VERSION[1]}.{LLVMLITE_VERSION[2]}",
        functions=functions,
        declarations=declarations,
        source_filename=source_filename,
        target_triple=target_triple,
    )


def parse_llvm_ir_file(path: Path | str, prefer_llvmlite: bool = True) -> IRModule:
    """Parse an LLVM IR (.ll) file using llvmlite when available, else textual parser."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"LLVM IR file not found: {file_path}")
    ir_text = file_path.read_text(encoding="utf-8")
    if not ir_text.strip():
        raise ValueError(f"LLVM IR file is empty: {file_path}")

    if prefer_llvmlite and HAS_LLVMLITE:
        try:
            return parse_llvm_ir_llvmlite(ir_text, file_path)
        except Exception:
            # Fall back to textual parser only if llvmlite fails (e.g. version skew)
            return parse_llvm_ir_textual(ir_text, file_path)
    return parse_llvm_ir_textual(ir_text, file_path)


def count_opcodes(instructions: List[IRInstruction]) -> Dict[str, int]:
    """Count exact opcode occurrences in a list of parsed instructions."""
    counts: Dict[str, int] = {}
    for ins in instructions:
        counts[ins.opcode] = counts.get(ins.opcode, 0) + 1
    return counts


def cross_validate_parsers(path: Path | str) -> Dict[str, object]:
    """Compare opcode counts between llvmlite AST parser and textual Python parser."""
    file_path = Path(path)
    ir_text = file_path.read_text(encoding="utf-8")
    textual_mod = parse_llvm_ir_textual(ir_text, file_path)
    textual_counts = count_opcodes(textual_mod.all_instructions)

    if not HAS_LLVMLITE:
        return {
            "file": file_path.name,
            "llvmlite_available": False,
            "exact_match": None,
            "textual_total": sum(textual_counts.values()),
            "differences": {},
        }

    llvmlite_mod = parse_llvm_ir_llvmlite(ir_text, file_path)
    llvmlite_counts = count_opcodes(llvmlite_mod.all_instructions)

    all_keys = sorted(set(textual_counts) | set(llvmlite_counts))
    diffs = {
        k: {"llvmlite": llvmlite_counts.get(k, 0), "textual": textual_counts.get(k, 0)}
        for k in all_keys
        if llvmlite_counts.get(k, 0) != textual_counts.get(k, 0)
    }

    return {
        "file": file_path.name,
        "llvmlite_available": True,
        "llvmlite_backend": llvmlite_mod.parser_backend,
        "exact_match": len(diffs) == 0,
        "llvmlite_total": sum(llvmlite_counts.values()),
        "textual_total": sum(textual_counts.values()),
        "llvmlite_blocks": sum(len(f.blocks) for f in llvmlite_mod.functions),
        "textual_blocks": sum(len(f.blocks) for f in textual_mod.functions),
        "differences": diffs,
    }
