"""Single-command end-to-end orchestrator for the LLVM IR Clone Detection project.

Example usage:
    python main.py --all
    python main.py --all --extended
    python main.py --ir --inst --cfg
    python main.py --check-deps
"""

from __future__ import annotations

import argparse
import importlib
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import cfg_features
import combine_features
import create_pairs
import generate_ir
import instruction_features
import train_model
import visualize_results
from utils import load_config, natural_sort_key, resolve_path, set_global_seed, setup_logger, write_json

REQUIRED_PACKAGES = [
    ("numpy", "numpy"),
    ("pandas", "pandas"),
    ("scipy", "scipy"),
    ("sklearn", "scikit-learn"),
    ("matplotlib", "matplotlib"),
    ("seaborn", "seaborn"),
    ("networkx", "networkx"),
    ("joblib", "joblib"),
]


def check_dependencies(clang_exe: str = "clang", logger=None) -> Dict[str, Any]:
    """Verify Clang/LLVM and required Python libraries are available."""
    if logger is None:
        logger = setup_logger("main")

    missing: List[str] = []
    versions: Dict[str, str] = {}

    for mod_name, pip_name in REQUIRED_PACKAGES:
        try:
            mod = importlib.import_module(mod_name)
            versions[pip_name] = getattr(mod, "__version__", "installed")
        except ImportError:
            missing.append(pip_name)

    # Optional llvmlite (primary parser; textual fallback exists)
    try:
        import llvmlite  # type: ignore

        versions["llvmlite"] = getattr(llvmlite, "__version__", "installed")
    except ImportError:
        versions["llvmlite"] = "NOT INSTALLED (will use textual parser fallback)"

    clang_path = generate_ir.detect_clang(clang_exe)
    clang_ver = generate_ir.get_clang_version(clang_path) if clang_path else None
    if not clang_path:
        missing.append(f"compiler:{clang_exe}")

    if missing:
        raise RuntimeError(f"Missing required dependencies: {', '.join(missing)}")

    logger.info("Dependency check passed | Clang: %s", clang_ver)
    logger.info(
        "Python packages: %s",
        ", ".join(f"{k}={v}" for k, v in versions.items()),
    )
    return {"clang_path": clang_path, "clang_version": clang_ver, "packages": versions}


def write_experiment_summary(cfg: Dict[str, Any], dep_info: Dict[str, Any], step_timings: Dict[str, float], extended_ran: bool) -> Path:
    """Write a concise machine-readable and Markdown experiment summary."""
    paths = cfg["paths"]
    results_dir = resolve_path(paths["results_dir"])
    summary_json = results_dir / "experiment_summary.json"
    summary_md = results_dir / "experiment_summary.md"

    import pandas as pd

    loocv_df = pd.read_csv(resolve_path(paths["model_comparison_csv"]))
    disj_df = pd.read_csv(results_dir / "program_disjoint_evaluation.csv")
    inst_df = pd.read_csv(resolve_path(paths["instruction_features_csv"]))
    cfg_df = pd.read_csv(resolve_path(paths["cfg_features_csv"]))
    pairs_df = pd.read_csv(resolve_path(paths["clone_pairs_csv"]))

    payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "random_seed": cfg.get("random_seed", 42),
        "environment": dep_info,
        "counts": {
            "c_programs": len(inst_df),
            "instruction_feature_cols": len(inst_df.columns),
            "cfg_feature_cols": len(cfg_df.columns),
            "labelled_pairs": len(pairs_df),
            "positive_pairs": int((pairs_df["label"] == 1).sum()),
            "negative_pairs": int((pairs_df["label"] == 0).sum()),
        },
        "best_loocv_accuracy": float(loocv_df["accuracy"].max()),
        "best_loocv_models": loocv_df.loc[loocv_df["accuracy"] == loocv_df["accuracy"].max(), "model"].tolist(),
        "best_disjoint_accuracy": float(disj_df["accuracy"].max()),
        "best_disjoint_models": disj_df.loc[disj_df["accuracy"] == disj_df["accuracy"].max(), "model"].tolist(),
        "extended_benchmark_executed": extended_ran,
        "step_timings_seconds": {k: round(v, 3) for k, v in step_timings.items()},
    }
    write_json(payload, summary_json)

    lines = [
        "# Experiment Summary — LLVM IR Code Clone Detection",
        "",
        f"- **Generated (UTC)**: `{payload['generated_utc']}`",
        f"- **Compiler**: `{dep_info['clang_version']}`",
        f"- **Random Seed**: `{payload['random_seed']}`",
        f"- **Primary Programs**: {payload['counts']['c_programs']} (P1–P8)",
        f"- **Primary Pairs**: {payload['counts']['labelled_pairs']} ({payload['counts']['positive_pairs']} clones, {payload['counts']['negative_pairs']} non-clones)",
        f"- **Best LOOCV Accuracy**: {payload['best_loocv_accuracy']:.4f} ({', '.join(payload['best_loocv_models'])})",
        f"- **Best Program-Disjoint Accuracy**: {payload['best_disjoint_accuracy']:.4f} ({', '.join(payload['best_disjoint_models'])})",
        "",
        "> **Methodological Note**: Primary benchmark metrics are computed on only N=8 pairs (exploratory). "
        "See `results/model_evaluation_report.json` and `experiments/` for full diagnostics.",
        "",
        "## Step Timings",
        "",
        "| Stage | Duration (s) |",
        "| :--- | ---: |",
    ]
    for stage, dur in payload["step_timings_seconds"].items():
        lines.append(f"| {stage} | {dur:.3f} |")
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary_md


def main() -> int:
    parser = argparse.ArgumentParser(
        description="End-to-end pipeline for LLVM IR-Based Code Clone Detection."
    )
    parser.add_argument("--config", default=None, help="Path to config.json")
    parser.add_argument("--all", action="store_true", help="Run the complete pipeline end-to-end.")
    parser.add_argument("--check-deps", action="store_true", help="Validate Clang and Python packages only.")
    parser.add_argument("--ir", action="store_true", help="Step 1: Generate LLVM IR.")
    parser.add_argument("--inst", action="store_true", help="Step 2: Extract instruction features.")
    parser.add_argument("--cfg", action="store_true", help="Step 3: Extract CFG features.")
    parser.add_argument("--combine", action="store_true", help="Step 4: Combine hybrid features.")
    parser.add_argument("--pairs", action="store_true", help="Step 5: Generate labelled pairs.")
    parser.add_argument("--train", action="store_true", help="Step 6: Train & evaluate ML models.")
    parser.add_argument("--viz", action="store_true", help="Step 7: Generate visualizations.")
    parser.add_argument("--extended", action="store_true", help="Also run extended controlled synthetic benchmark.")
    parser.add_argument("--skip-optimized", action="store_true", help="Skip secondary -O2 IR generation.")
    args = parser.parse_args()

    # Default to --all if no step flags are passed
    any_step = any([args.all, args.check_deps, args.ir, args.inst, args.cfg, args.combine, args.pairs, args.train, args.viz, args.extended])
    run_all = args.all or not any_step

    cfg = load_config(args.config)
    set_global_seed(int(cfg.get("random_seed", 42)))
    log_file = resolve_path(cfg["paths"]["logs_dir"]) / "pipeline.log"
    logger = setup_logger("main", log_file=log_file)

    timings: Dict[str, float] = {}
    t_global = time.perf_counter()

    try:
        logger.info("=" * 72)
        logger.info("Starting LLVM IR Code Clone Detection Pipeline")
        logger.info("=" * 72)

        t0 = time.perf_counter()
        dep_info = check_dependencies(cfg["compiler"]["executable"], logger=logger)
        timings["check_deps"] = time.perf_counter() - t0
        if args.check_deps and not run_all:
            return 0

        # Discover C programs early
        c_dir = resolve_path(cfg["paths"]["c_programs_dir"])
        c_files = sorted(c_dir.glob("*.c"), key=natural_sort_key)
        logger.info("Discovered %d C programs: %s", len(c_files), ", ".join(p.name for p in c_files))

        if run_all or args.ir:
            t0 = time.perf_counter()
            logger.info("--- Stage 1: LLVM IR Generation ---")
            generate_ir.run_from_config(args.config, include_optimized=not args.skip_optimized)
            timings["generate_ir"] = time.perf_counter() - t0

        if run_all or args.inst:
            t0 = time.perf_counter()
            logger.info("--- Stage 2: Instruction-Level Feature Extraction ---")
            instruction_features.run_from_config(args.config)
            timings["instruction_features"] = time.perf_counter() - t0

        if run_all or args.cfg:
            t0 = time.perf_counter()
            logger.info("--- Stage 3: CFG Structural Feature Extraction ---")
            cfg_features.run_from_config(args.config)
            timings["cfg_features"] = time.perf_counter() - t0

        if run_all or args.combine:
            t0 = time.perf_counter()
            logger.info("--- Stage 4: Hybrid Feature Engineering ---")
            combine_features.run_from_config(args.config)
            timings["combine_features"] = time.perf_counter() - t0

        if run_all or args.pairs:
            t0 = time.perf_counter()
            logger.info("--- Stage 5: Program Pair Generation ---")
            create_pairs.run_from_config(args.config)
            timings["create_pairs"] = time.perf_counter() - t0

        if run_all or args.train:
            t0 = time.perf_counter()
            logger.info("--- Stage 6: Machine Learning Training & Evaluation ---")
            train_model.run_from_config(args.config)
            timings["train_model"] = time.perf_counter() - t0

        extended_ran = False
        if args.extended:
            t0 = time.perf_counter()
            logger.info("--- Optional Stage: Extended Controlled Synthetic Benchmark ---")
            from experiments import run_extended_experiment

            run_extended_experiment.run(args.config)
            extended_ran = True
            timings["extended_benchmark"] = time.perf_counter() - t0

        if run_all or args.viz:
            t0 = time.perf_counter()
            logger.info("--- Stage 7: Visualization Generation ---")
            visualize_results.run_from_config(args.config)
            timings["visualize_results"] = time.perf_counter() - t0

        if run_all:
            summary_path = write_experiment_summary(cfg, dep_info, timings, extended_ran)
            logger.info("Saved final experiment summary to %s", summary_path)

        total_time = time.perf_counter() - t_global
        logger.info("=" * 72)
        logger.info("Pipeline completed successfully in %.2f seconds.", total_time)
        logger.info("=" * 72)
        return 0
    except Exception as exc:
        logger.exception("Pipeline failed: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
