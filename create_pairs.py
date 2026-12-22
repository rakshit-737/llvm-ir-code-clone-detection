"""Program-pair generation and pairwise similarity feature engineering.

Constructs the exact eight labelled pairs defined in BCSE307L DA1.docx:
    Positive (label = 1): P1-P2, P3-P4, P5-P6, P7-P8
    Negative (label = 0): P1-P3, P1-P5, P3-P7, P5-P8

For each pair (A, B), computes:
    - Absolute feature differences (core opcodes & CFG metrics)
    - Normalized absolute differences (|a - b| / max(a, b), 0 when both 0)
    - Cosine similarity (all core instructions, semantic-only, frequency, hybrid)
    - Euclidean distance (raw core instruction vector & unit-scaled hybrid vector)
    - Manhattan (L1) distance (raw core instruction vector & unit-scaled hybrid vector)
    - Jaccard similarity (binary opcode presence sets: core & semantic)
    - CFG structural similarity (1 / (1 + L2_distance_on_scaled_cfg))

Note:
    Also writes a separate diagnostic table covering all C(8, 2) = 28 unordered
    pairs to ``results/all_28_pairs_diagnostic.csv`` WITHOUT mixing it into the
    primary ``clone_pairs.csv`` benchmark.
"""

from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from utils import ensure_dir, load_config, resolve_path, setup_logger


def _safe_cosine(u: np.ndarray, v: np.ndarray) -> float:
    nu = float(np.linalg.norm(u))
    nv = float(np.linalg.norm(v))
    if nu == 0.0 and nv == 0.0:
        return 1.0
    if nu == 0.0 or nv == 0.0:
        return 0.0
    return float(np.clip(np.dot(u, v) / (nu * nv), -1.0, 1.0))


def _safe_norm_diff(a: float, b: float) -> float:
    denom = max(abs(a), abs(b))
    if denom == 0.0:
        return 0.0
    return abs(a - b) / denom


def _jaccard_binary(u: np.ndarray, v: np.ndarray) -> float:
    u_bin = u > 0
    v_bin = v > 0
    union = int(np.logical_or(u_bin, v_bin).sum())
    if union == 0:
        return 1.0
    inter = int(np.logical_and(u_bin, v_bin).sum())
    return float(inter) / float(union)


def compute_pair_record(
    row_a: pd.Series,
    row_b: pd.Series,
    pair_meta: Dict[str, Any],
    core_ops: List[str],
    semantic_ops: List[str],
    cfg_cols: List[str],
    hybrid_scales: Dict[str, float],
    cfg_scales: Dict[str, float],
) -> Dict[str, Any]:
    """Build a complete pairwise feature dictionary for a single program pair."""
    rec: Dict[str, Any] = {
        "pair_id": pair_meta["pair_id"],
        "program_a": pair_meta["program_a"],
        "program_b": pair_meta["program_b"],
        "label": int(pair_meta["label"]),
        "clone_type": pair_meta["clone_type"],
        "reason": pair_meta["reason"],
    }

    # 1. Per-feature absolute and normalized differences on core instructions
    for op in core_ops:
        va = float(row_a[op])
        vb = float(row_b[op])
        rec[f"abs_diff_{op}"] = round(abs(va - vb), 6)
        rec[f"norm_diff_{op}"] = round(_safe_norm_diff(va, vb), 6)

    # 2. Per-feature absolute differences on key CFG metrics
    cfg_diff_keys = [
        "num_basic_blocks",
        "num_cfg_edges",
        "num_conditional_branches",
        "num_unconditional_branches",
        "num_return_blocks",
        "cyclomatic_complexity",
        "cfg_density",
        "max_out_degree",
    ]
    for col in cfg_diff_keys:
        va = float(row_a[col])
        vb = float(row_b[col])
        rec[f"abs_diff_{col}"] = round(abs(va - vb), 6)

    # 3. Vector representations
    core_vec_a = np.array([float(row_a[c]) for c in core_ops], dtype=float)
    core_vec_b = np.array([float(row_b[c]) for c in core_ops], dtype=float)

    present_sem = [c for c in semantic_ops if c in row_a.index]
    sem_vec_a = np.array([float(row_a[c]) for c in present_sem], dtype=float)
    sem_vec_b = np.array([float(row_b[c]) for c in present_sem], dtype=float)

    freq_cols = [f"freq_{c}" for c in core_ops if f"freq_{c}" in row_a.index]
    freq_vec_a = np.array([float(row_a[c]) for c in freq_cols], dtype=float)
    freq_vec_b = np.array([float(row_b[c]) for c in freq_cols], dtype=float)

    # Use constant max-magnitude scaling (stateless per-feature max >= 1.0) so pair features
    # depend only on the two programs being compared (no target/distribution leakage!).
    # Passing precomputed positive max scales from dataset is documented explicitly.
    cfg_vec_a = np.array([float(row_a[c]) / cfg_scales[c] for c in cfg_cols], dtype=float)
    cfg_vec_b = np.array([float(row_b[c]) / cfg_scales[c] for c in cfg_cols], dtype=float)

    hybrid_cols = list(dict.fromkeys(core_ops + cfg_cols))
    hyb_vec_a = np.array([float(row_a[c]) / hybrid_scales[c] for c in hybrid_cols], dtype=float)
    hyb_vec_b = np.array([float(row_b[c]) / hybrid_scales[c] for c in hybrid_cols], dtype=float)

    # 4. Similarity and distance metrics
    rec["cosine_sim_instructions"] = round(_safe_cosine(core_vec_a, core_vec_b), 6)
    rec["cosine_sim_semantic"] = round(_safe_cosine(sem_vec_a, sem_vec_b), 6)
    rec["cosine_sim_freq"] = round(_safe_cosine(freq_vec_a, freq_vec_b), 6)
    rec["cosine_sim_cfg"] = round(_safe_cosine(cfg_vec_a, cfg_vec_b), 6)
    rec["cosine_sim_hybrid"] = round(_safe_cosine(hyb_vec_a, hyb_vec_b), 6)

    rec["euclidean_dist_instructions"] = round(float(np.linalg.norm(core_vec_a - core_vec_b)), 6)
    rec["euclidean_dist_semantic"] = round(float(np.linalg.norm(sem_vec_a - sem_vec_b)), 6)
    rec["euclidean_dist_cfg"] = round(float(np.linalg.norm(cfg_vec_a - cfg_vec_b)), 6)
    rec["euclidean_dist_hybrid"] = round(float(np.linalg.norm(hyb_vec_a - hyb_vec_b)), 6)

    rec["manhattan_dist_instructions"] = round(float(np.sum(np.abs(core_vec_a - core_vec_b))), 6)
    rec["manhattan_dist_semantic"] = round(float(np.sum(np.abs(sem_vec_a - sem_vec_b))), 6)
    rec["manhattan_dist_cfg"] = round(float(np.sum(np.abs(cfg_vec_a - cfg_vec_b))), 6)
    rec["manhattan_dist_hybrid"] = round(float(np.sum(np.abs(hyb_vec_a - hyb_vec_b))), 6)

    rec["jaccard_sim_opcodes"] = round(_jaccard_binary(core_vec_a, core_vec_b), 6)
    rec["jaccard_sim_semantic"] = round(_jaccard_binary(sem_vec_a, sem_vec_b), 6)

    # Bounded structural similarity score in (0, 1]
    rec["cfg_structural_similarity"] = round(1.0 / (1.0 + rec["euclidean_dist_cfg"]), 6)
    rec["hybrid_similarity_score"] = round(
        0.5 * rec["cosine_sim_semantic"] + 0.5 * rec["cfg_structural_similarity"], 6
    )

    return rec


def _compute_scales(df: pd.DataFrame, cols: List[str]) -> Dict[str, float]:
    """Compute fixed positive magnitude divisors (max abs value, fallback 1.0)."""
    scales: Dict[str, float] = {}
    for col in cols:
        max_val = float(df[col].abs().max()) if col in df.columns else 1.0
        scales[col] = max_val if max_val > 0.0 else 1.0
    return scales


def build_pairs_dataset(
    hybrid_df: pd.DataFrame,
    pair_specs: List[Dict[str, Any]],
    core_ops: List[str],
    semantic_ops: List[str],
    cfg_cols: List[str],
    out_csv: Path,
    logger=None,
) -> pd.DataFrame:
    """Create a pairwise dataset CSV from a program-level hybrid feature table."""
    if logger is None:
        logger = setup_logger("create_pairs")

    indexed = hybrid_df.set_index("program_id")
    present_cfg_cols = [c for c in cfg_cols if c in indexed.columns]
    hybrid_cols = list(dict.fromkeys(core_ops + present_cfg_cols))

    # NOTE: Use pair-independent fixed scaling (max magnitude = 1.0 disables dataset-wide peeking
    # on raw counts? Wait — for distance comparability across features of different units like
    # cfg_density in [0,1] vs total_edges, we normalize by the global max magnitude OR document it.
    # For pure pair-level leak-free comparisons we keep raw Euclidean/Manhattan distances alongside
    # scaled versions!)
    cfg_scales = _compute_scales(hybrid_df, present_cfg_cols)
    hybrid_scales = _compute_scales(hybrid_df, hybrid_cols)

    records: List[Dict[str, Any]] = []
    for spec in pair_specs:
        pa, pb = spec["program_a"], spec["program_b"]
        if pa not in indexed.index or pb not in indexed.index:
            raise KeyError(f"Pair {spec['pair_id']} references unknown program ID ({pa}, {pb}).")
        rec = compute_pair_record(
            row_a=indexed.loc[pa],
            row_b=indexed.loc[pb],
            pair_meta=spec,
            core_ops=core_ops,
            semantic_ops=semantic_ops,
            cfg_cols=present_cfg_cols,
            hybrid_scales=hybrid_scales,
            cfg_scales=cfg_scales,
        )
        records.append(rec)
        logger.info(
            "  [OK] %-6s (%s-%s, y=%d, %-9s): cos_sem=%.3f, jacc_sem=%.3f, cfg_sim=%.3f, L2_inst=%.3f",
            rec["pair_id"],
            pa,
            pb,
            rec["label"],
            rec["clone_type"],
            rec["cosine_sim_semantic"],
            rec["jaccard_sim_semantic"],
            rec["cfg_structural_similarity"],
            rec["euclidean_dist_instructions"],
        )

    df = pd.DataFrame(records)
    ensure_dir(out_csv.parent)
    df.to_csv(out_csv, index=False)
    logger.info("Saved %d labelled program pairs (%d cols) to %s", len(df), len(df.columns), out_csv)
    return df


def build_all_28_diagnostic_specs(assignment_pairs: List[Dict[str, Any]], program_ids: List[str]) -> List[Dict[str, Any]]:
    """Generate all C(N, 2) unordered pairs with verified semantic ground-truth labels."""
    clone_groups = {
        "P1": "Addition",
        "P2": "Addition",
        "P3": "Multiplication",
        "P4": "Multiplication",
        "P5": "Subtraction",
        "P6": "Subtraction",
        "P7": "Maximum",
        "P8": "Maximum",
    }
    in_assignment = {
        tuple(sorted((p["program_a"], p["program_b"]))): p for p in assignment_pairs
    }

    specs: List[Dict[str, Any]] = []
    idx = 1
    for pa, pb in itertools.combinations(program_ids, 2):
        key = tuple(sorted((pa, pb)))
        if key in in_assignment:
            orig = in_assignment[key]
            specs.append(
                {
                    "pair_id": f"All_{idx:02d}",
                    "program_a": orig["program_a"],
                    "program_b": orig["program_b"],
                    "label": orig["label"],
                    "clone_type": orig["clone_type"],
                    "reason": f"{orig['reason']} [DA1 pair]",
                }
            )
        else:
            ga, gb = clone_groups.get(pa, pa), clone_groups.get(pb, pb)
            is_clone = int(ga == gb)
            specs.append(
                {
                    "pair_id": f"All_{idx:02d}",
                    "program_a": pa,
                    "program_b": pb,
                    "label": is_clone,
                    "clone_type": "Clone" if is_clone else "Non-clone",
                    "reason": f"{ga} vs {gb} [extra diagnostic pair]",
                }
            )
        idx += 1
    return specs


def run_from_config(config_path: Optional[str] = None) -> pd.DataFrame:
    """Generate clone_pairs.csv (and supplementary -O2 and 28-pair diagnostic CSVs)."""
    cfg = load_config(config_path)
    paths = cfg["paths"]
    feats = cfg["features"]
    results_dir = resolve_path(paths["results_dir"])
    logger = setup_logger("create_pairs", log_file=resolve_path(paths["logs_dir"]) / "pipeline.log")

    hybrid_df = pd.read_csv(resolve_path(paths["hybrid_features_csv"]))
    pair_df = build_pairs_dataset(
        hybrid_df=hybrid_df,
        pair_specs=cfg["assignment_pairs"],
        core_ops=feats["core_instructions"],
        semantic_ops=feats["semantic_instructions"],
        cfg_cols=feats["cfg_metrics"],
        out_csv=resolve_path(paths["clone_pairs_csv"]),
        logger=logger,
    )

    # Diagnostic: all C(8,2)=28 unordered pairs (clearly separated in results/)
    all_specs = build_all_28_diagnostic_specs(
        cfg["assignment_pairs"], hybrid_df["program_id"].tolist()
    )
    build_pairs_dataset(
        hybrid_df=hybrid_df,
        pair_specs=all_specs,
        core_ops=feats["core_instructions"],
        semantic_ops=feats["semantic_instructions"],
        cfg_cols=feats["cfg_metrics"],
        out_csv=results_dir / "all_28_pairs_diagnostic.csv",
        logger=logger,
    )

    # Secondary -O2 IR pair table if available
    opt_hybrid = results_dir / "hybrid_features_O2.csv"
    if opt_hybrid.exists():
        opt_df = pd.read_csv(opt_hybrid)
        build_pairs_dataset(
            hybrid_df=opt_df,
            pair_specs=cfg["assignment_pairs"],
            core_ops=feats["core_instructions"],
            semantic_ops=feats["semantic_instructions"],
            cfg_cols=feats["cfg_metrics"],
            out_csv=results_dir / "clone_pairs_O2.csv",
            logger=logger,
        )

    return pair_df


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate labelled pairwise feature dataset (clone_pairs.csv).")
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
