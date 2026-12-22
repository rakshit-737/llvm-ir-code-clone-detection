"""Hybrid feature engineering: combine instruction-level and CFG features.

Merges ``instruction_features.csv`` and ``cfg_features.csv`` on ``program_id``,
validates row alignment, duplicate columns, missing values, and numeric types,
and creates a clean normalized copy alongside raw counts for downstream
similarity analysis.

Produces:
    - ``hybrid_features.csv`` (primary deliverable)
    - ``results/hybrid_features_normalized.csv`` (min-max normalized view, safe on zeros)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd

from utils import ensure_dir, load_config, resolve_path, setup_logger


def combine_feature_tables(
    inst_csv: Path,
    cfg_csv: Path,
    out_csv: Path,
    norm_out_csv: Optional[Path] = None,
    feature_cols_to_norm: Optional[List[str]] = None,
    logger=None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Merge instruction and CFG CSVs with strict schema validation."""
    if logger is None:
        logger = setup_logger("combine_features")

    if not inst_csv.exists():
        raise FileNotFoundError(f"Instruction features CSV not found: {inst_csv}")
    if not cfg_csv.exists():
        raise FileNotFoundError(f"CFG features CSV not found: {cfg_csv}")

    inst_df = pd.read_csv(inst_csv)
    cfg_df = pd.read_csv(cfg_csv)

    # Validate consistent program IDs across both tables
    inst_ids = set(inst_df["program_id"])
    cfg_ids = set(cfg_df["program_id"])
    if inst_ids != cfg_ids:
        raise ValueError(
            f"Program ID mismatch: only in instruction={inst_ids - cfg_ids}, "
            f"only in cfg={cfg_ids - inst_ids}"
        )
    if inst_df["program_id"].duplicated().any() or cfg_df["program_id"].duplicated().any():
        raise ValueError("Duplicate program_id detected in input feature tables.")

    # Drop duplicate metadata column (file_name) from cfg_df before merging
    drop_cols = [c for c in cfg_df.columns if c in inst_df.columns and c != "program_id"]
    if drop_cols:
        logger.info("Dropping duplicate column(s) from CFG table before merge: %s", drop_cols)
        cfg_df = cfg_df.drop(columns=drop_cols)

    hybrid_df = pd.merge(inst_df, cfg_df, on="program_id", how="inner", validate="one_to_one")

    # Sort naturally by program_id numeric suffix
    hybrid_df = hybrid_df.assign(
        _sort_key=hybrid_df["program_id"].str.extract(r"(\d+)")[0].astype(int)
    ).sort_values("_sort_key").drop(columns="_sort_key").reset_index(drop=True)

    # Verify zero duplicate columns and zero missing values
    if hybrid_df.columns.duplicated().any():
        raise AssertionError("Duplicate columns found in merged hybrid dataframe.")
    if hybrid_df.isna().any().any():
        na_cols = hybrid_df.columns[hybrid_df.isna().any()].tolist()
        raise ValueError(f"Missing values detected in hybrid features columns: {na_cols}")

    # Verify numeric dtypes for all non-metadata columns
    meta_cols = {"program_id", "file_name", "parser_backend"}
    numeric_cols = [c for c in hybrid_df.columns if c not in meta_cols]
    for col in numeric_cols:
        hybrid_df[col] = pd.to_numeric(hybrid_df[col], errors="raise")

    # Add interpretable derived ratio features (safe division against zero)
    total_safe = hybrid_df["total_instructions"].replace(0, np.nan)
    arith_sum = hybrid_df[["add", "sub", "mul"]].sum(axis=1)
    mem_sum = hybrid_df[["alloca", "load", "store"]].sum(axis=1)
    ctrl_sum = hybrid_df[["icmp", "br", "ret"]].sum(axis=1)

    hybrid_df["arithmetic_instruction_count"] = arith_sum.astype(int)
    hybrid_df["memory_instruction_count"] = mem_sum.astype(int)
    hybrid_df["control_instruction_count"] = ctrl_sum.astype(int)
    hybrid_df["arithmetic_ratio"] = (arith_sum / total_safe).fillna(0.0).round(6)
    hybrid_df["memory_ratio"] = (mem_sum / total_safe).fillna(0.0).round(6)
    hybrid_df["control_ratio"] = (ctrl_sum / total_safe).fillna(0.0).round(6)

    ensure_dir(out_csv.parent)
    hybrid_df.to_csv(out_csv, index=False)
    logger.info(
        "Saved hybrid features (%d rows x %d cols) to %s",
        len(hybrid_df),
        len(hybrid_df.columns),
        out_csv,
    )

    # Create a descriptive min-max normalized table (for visualization/inspection only;
    # ML models perform their own scaling strictly inside CV pipelines to avoid leakage!)
    cols_to_scale = feature_cols_to_norm or [
        c for c in hybrid_df.columns if c not in meta_cols
    ]
    norm_df = hybrid_df[["program_id", "file_name"]].copy()
    for col in cols_to_scale:
        series = hybrid_df[col].astype(float)
        cmin, cmax = series.min(), series.max()
        span = cmax - cmin
        if span == 0.0:
            # Constant / all-zero feature maps cleanly to 0.0 (no division by zero)
            norm_df[col] = 0.0
        else:
            norm_df[col] = ((series - cmin) / span).round(6)

    if norm_out_csv is not None:
        ensure_dir(norm_out_csv.parent)
        norm_df.to_csv(norm_out_csv, index=False)
        logger.info("Saved min-max normalized hybrid features to %s", norm_out_csv)

    return hybrid_df, norm_df


def run_from_config(config_path: Optional[str] = None) -> pd.DataFrame:
    """Combine primary (and optional -O2) feature tables using config.json."""
    cfg = load_config(config_path)
    paths = cfg["paths"]
    results_dir = resolve_path(paths["results_dir"])
    logger = setup_logger("combine_features", log_file=resolve_path(paths["logs_dir"]) / "pipeline.log")

    hybrid_df, _ = combine_feature_tables(
        inst_csv=resolve_path(paths["instruction_features_csv"]),
        cfg_csv=resolve_path(paths["cfg_features_csv"]),
        out_csv=resolve_path(paths["hybrid_features_csv"]),
        norm_out_csv=results_dir / "hybrid_features_normalized.csv",
        logger=logger,
    )

    opt_inst = results_dir / "instruction_features_O2.csv"
    opt_cfg = results_dir / "cfg_features_O2.csv"
    if opt_inst.exists() and opt_cfg.exists():
        combine_feature_tables(
            inst_csv=opt_inst,
            cfg_csv=opt_cfg,
            out_csv=results_dir / "hybrid_features_O2.csv",
            norm_out_csv=results_dir / "hybrid_features_normalized_O2.csv",
            logger=logger,
        )

    return hybrid_df


def main() -> int:
    parser = argparse.ArgumentParser(description="Combine instruction and CFG features into hybrid_features.csv.")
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
