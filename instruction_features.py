"""Instruction-level feature extraction from LLVM textual IR (.ll) files.

Uses the structured parser in ``ir_parser.py`` (backed by LLVM 22 via llvmlite
with a pure-Python grammar-aware cross-check) to count actual LLVM opcodes,
ignoring comments, string literals, identifiers, metadata, and declarations.

Produces:
    - ``instruction_features.csv`` (module-level feature vectors, primary deliverable)
    - ``results/instruction_features_by_function.csv`` (per-function breakdown)
    - ``results/parser_validation.json`` (llvmlite vs textual parser cross-check)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from ir_parser import count_opcodes, cross_validate_parsers, parse_llvm_ir_file
from utils import (
    ensure_dir,
    extract_program_id,
    load_config,
    natural_sort_key,
    resolve_path,
    setup_logger,
    write_json,
)


def extract_instruction_features(
    ir_dir: Path,
    core_instructions: List[str],
    extended_instructions: List[str],
    out_csv: Path,
    by_function_csv: Optional[Path] = None,
    validation_json: Optional[Path] = None,
    logger=None,
) -> pd.DataFrame:
    """Extract module-level and optional per-function instruction features."""
    if logger is None:
        logger = setup_logger("instruction_features")

    ll_files = sorted(ir_dir.glob("*.ll"), key=natural_sort_key)
    if not ll_files:
        raise FileNotFoundError(f"No .ll files found in {ir_dir}. Run generate_ir.py first.")

    tracked_ops = list(dict.fromkeys(core_instructions + extended_instructions))
    rows: List[Dict[str, Any]] = []
    fn_rows: List[Dict[str, Any]] = []
    validations: List[Dict[str, Any]] = []

    for ll_file in ll_files:
        module = parse_llvm_ir_file(ll_file, prefer_llvmlite=True)
        program_id = extract_program_id(ll_file.name)
        mod_counts = count_opcodes(module.all_instructions)
        total_instructions = sum(mod_counts.values())
        other_instructions = total_instructions - sum(mod_counts.get(op, 0) for op in tracked_ops)

        row: Dict[str, Any] = {
            "program_id": program_id,
            "file_name": ll_file.name,
            "parser_backend": module.parser_backend,
            "num_defined_functions": len(module.functions),
        }

        # Raw opcode counts (10 required core + extended opcodes)
        for op in tracked_ops:
            row[op] = int(mod_counts.get(op, 0))

        row["other_instructions"] = int(other_instructions)
        row["total_instructions"] = int(total_instructions)
        row["unique_opcodes"] = int(len(mod_counts))

        # Normalized instruction frequencies (proportion of total instructions)
        denom = float(total_instructions) if total_instructions > 0 else 1.0
        for op in core_instructions:
            row[f"freq_{op}"] = round(row[op] / denom, 6)

        rows.append(row)

        # Per-function breakdown (distinguishes core helper function from main())
        for fn in module.functions:
            fn_counts = count_opcodes(fn.all_instructions)
            fn_total = sum(fn_counts.values())
            fn_row: Dict[str, Any] = {
                "program_id": program_id,
                "function_name": fn.name,
                "is_main": int(fn.name == "main"),
            }
            for op in core_instructions:
                fn_row[op] = int(fn_counts.get(op, 0))
            for op in extended_instructions:
                if op in fn_counts:
                    fn_row[op] = int(fn_counts[op])
                else:
                    fn_row[op] = 0
            fn_row["total_instructions"] = int(fn_total)
            fn_rows.append(fn_row)

        # Cross-validate llvmlite parser against pure-Python textual parser
        val = cross_validate_parsers(ll_file)
        val["program_id"] = program_id
        validations.append(val)

        if val["exact_match"] is False:
            logger.warning(
                "Parser mismatch for %s: %s",
                ll_file.name,
                val["differences"],
            )
        else:
            logger.info(
                "  [OK] %s (%s): total=%d, add=%d, sub=%d, mul=%d, icmp=%d, br=%d, ret=%d, load=%d, store=%d, alloca=%d, call=%d",
                program_id,
                module.parser_backend,
                total_instructions,
                row.get("add", 0),
                row.get("sub", 0),
                row.get("mul", 0),
                row.get("icmp", 0),
                row.get("br", 0),
                row.get("ret", 0),
                row.get("load", 0),
                row.get("store", 0),
                row.get("alloca", 0),
                row.get("call", 0),
            )

    df = pd.DataFrame(rows)
    # Sanity invariant: tracked + other == total
    sum_check = df[tracked_ops].sum(axis=1) + df["other_instructions"]
    if not (sum_check == df["total_instructions"]).all():
        raise AssertionError("Instruction count invariant failed: tracked + other != total.")

    ensure_dir(out_csv.parent)
    df.to_csv(out_csv, index=False)
    logger.info("Saved instruction features (%d rows x %d cols) to %s", len(df), len(df.columns), out_csv)

    if by_function_csv is not None:
        fn_df = pd.DataFrame(fn_rows)
        ensure_dir(by_function_csv.parent)
        fn_df.to_csv(by_function_csv, index=False)
        logger.info("Saved per-function instruction features to %s", by_function_csv)

    if validation_json is not None:
        all_matched = all(v["exact_match"] in (True, None) for v in validations)
        write_json(
            {
                "all_parsers_agreed": all_matched,
                "num_files": len(validations),
                "files": validations,
            },
            validation_json,
        )
        logger.info("Saved parser cross-validation report to %s (all_agreed=%s)", validation_json, all_matched)

    return df


def run_from_config(config_path: Optional[str] = None) -> Tuple[pd.DataFrame, Optional[pd.DataFrame]]:
    """Execute instruction feature extraction using config.json."""
    cfg = load_config(config_path)
    paths = cfg["paths"]
    feats = cfg["features"]
    logger = setup_logger("instruction_features", log_file=resolve_path(paths["logs_dir"]) / "pipeline.log")

    results_dir = resolve_path(paths["results_dir"])
    df = extract_instruction_features(
        ir_dir=resolve_path(paths["llvm_ir_dir"]),
        core_instructions=feats["core_instructions"],
        extended_instructions=feats["extended_instructions"],
        out_csv=resolve_path(paths["instruction_features_csv"]),
        by_function_csv=results_dir / "instruction_features_by_function.csv",
        validation_json=results_dir / "parser_validation.json",
        logger=logger,
    )

    # Also extract -O2 features if optimized IR directory exists
    opt_dir = resolve_path(paths["optimized_ir_dir"])
    opt_df = None
    if opt_dir.exists() and list(opt_dir.glob("*.ll")):
        opt_df = extract_instruction_features(
            ir_dir=opt_dir,
            core_instructions=feats["core_instructions"],
            extended_instructions=feats["extended_instructions"],
            out_csv=results_dir / "instruction_features_O2.csv",
            by_function_csv=results_dir / "instruction_features_by_function_O2.csv",
            validation_json=results_dir / "parser_validation_O2.json",
            logger=logger,
        )

    return df, opt_df


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract instruction-level features from LLVM IR files.")
    parser.add_argument("--config", default=None, help="Path to config.json")
    args = parser.parse_args()
    try:
        run_from_config(args.config)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
