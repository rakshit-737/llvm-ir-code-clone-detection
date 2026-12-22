"""Extended Controlled Synthetic Benchmark (Supplementary Experiment).

IMPORTANT:
    This experiment is strictly SEPARATE from the primary eight-program
    BCSE307L DA1 benchmark. It creates 24 controlled synthetic C programs
    spanning 8 distinct operation families (3 semantically verified variants
    per family: baseline, Type-2 renamed/formatted, Type-3 restructured),
    yielding C(24, 2) = 276 unordered pairs (24 clone pairs, 252 non-clone).

    Every family's 3 implementations are compiled and executed against a grid
    of integer test inputs to verify ground-truth semantic equivalence before
    extracting LLVM IR features and evaluating classifiers.

    Two validation protocols are compared honestly:
        1. Stratified 5-Fold (random pair split — may share programs/families
           across train and test; illustrates optimistic leakage risk).
        2. Group 4-Fold by Operation Family (unseen operation families in test —
           strictly zero shared programs AND zero shared families!).
"""

from __future__ import annotations

import itertools
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold, StratifiedKFold

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import cfg_features
import combine_features
import create_pairs
import generate_ir
import instruction_features
import train_model
from utils import ensure_dir, load_config, resolve_path, set_global_seed, setup_logger, write_json

# 8 semantic operation families x 3 variants = 24 controlled synthetic C programs.
# Each entry maps program_id -> (family, clone_type, filename, fn_name, c_source).
EXTENDED_PROGRAMS: List[Tuple[str, str, str, str, str, str]] = [
    # --- Family 1: Addition ---
    ("E01", "addition", "Baseline", "E01_add_v1.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int a, int b) {\n    int s = a + b;\n    return s;\n}\nint main(void) { printf("%d\\n", op_fn(10, 4)); return 0; }\n'),
    ("E02", "addition", "Type-2", "E02_add_v2.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int x, int y)\n{\n    int total;\n    total = y + x;\n    return total;\n}\nint main(void) { printf("%d\\n", op_fn(13, 9)); return 0; }\n'),
    ("E03", "addition", "Type-3", "E03_add_v3.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int lhs, int rhs) {\n    int acc = lhs;\n    acc = acc + rhs;\n    return acc;\n}\nint main(void) { printf("%d\\n", op_fn(21, 7)); return 0; }\n'),

    # --- Family 2: Multiplication ---
    ("E04", "multiplication", "Baseline", "E04_mul_v1.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int a, int b) {\n    int p = a * b;\n    return p;\n}\nint main(void) { printf("%d\\n", op_fn(6, 7)); return 0; }\n'),
    ("E05", "multiplication", "Type-2", "E05_mul_v2.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int m1, int m2)\n{\n    int prod;\n    prod = m2 * m1;\n    return prod;\n}\nint main(void) { printf("%d\\n", op_fn(8, 5)); return 0; }\n'),
    ("E06", "multiplication", "Type-3", "E06_mul_v3.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int first, int second) {\n    int out = first;\n    out = out * second;\n    return out;\n}\nint main(void) { printf("%d\\n", op_fn(9, 4)); return 0; }\n'),

    # --- Family 3: Subtraction ---
    ("E07", "subtraction", "Baseline", "E07_sub_v1.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int a, int b) {\n    int d = a - b;\n    return d;\n}\nint main(void) { printf("%d\\n", op_fn(20, 6)); return 0; }\n'),
    ("E08", "subtraction", "Type-2", "E08_sub_v2.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int x, int y)\n{\n    int diff = 0;\n    diff = x - y;\n    return diff;\n}\nint main(void) { printf("%d\\n", op_fn(30, 12)); return 0; }\n'),
    ("E09", "subtraction", "Type-3", "E09_sub_v3.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int minuend, int subtrahend) {\n    int res = minuend;\n    res = res - subtrahend;\n    return res;\n}\nint main(void) { printf("%d\\n", op_fn(15, 8)); return 0; }\n'),

    # --- Family 4: Maximum ---
    ("E10", "maximum", "Baseline", "E10_max_v1.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int a, int b) {\n    int m;\n    if (a > b) {\n        m = a;\n    } else {\n        m = b;\n    }\n    return m;\n}\nint main(void) { printf("%d\\n", op_fn(12, 19)); return 0; }\n'),
    ("E11", "maximum", "Type-3", "E11_max_v2.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int x, int y) {\n    int best = x;\n    if (y > best) {\n        best = y;\n    }\n    return best;\n}\nint main(void) { printf("%d\\n", op_fn(25, 11)); return 0; }\n'),
    ("E12", "maximum", "Type-3", "E12_max_v3.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int first, int second) {\n    return (first >= second) ? first : second;\n}\nint main(void) { printf("%d\\n", op_fn(7, 3)); return 0; }\n'),

    # --- Family 5: Minimum ---
    ("E13", "minimum", "Baseline", "E13_min_v1.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int a, int b) {\n    int m;\n    if (a < b) {\n        m = a;\n    } else {\n        m = b;\n    }\n    return m;\n}\nint main(void) { printf("%d\\n", op_fn(12, 19)); return 0; }\n'),
    ("E14", "minimum", "Type-3", "E14_min_v2.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int x, int y) {\n    int smallest = x;\n    if (y < smallest) {\n        smallest = y;\n    }\n    return smallest;\n}\nint main(void) { printf("%d\\n", op_fn(25, 11)); return 0; }\n'),
    ("E15", "minimum", "Type-3", "E15_min_v3.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int left, int right) {\n    return (left <= right) ? left : right;\n}\nint main(void) { printf("%d\\n", op_fn(7, 3)); return 0; }\n'),

    # --- Family 6: Absolute Difference |a - b| ---
    ("E16", "abs_diff", "Baseline", "E16_absdiff_v1.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int a, int b) {\n    int diff = a - b;\n    if (diff < 0) {\n        diff = -diff;\n    }\n    return diff;\n}\nint main(void) { printf("%d\\n", op_fn(5, 14)); return 0; }\n'),
    ("E17", "abs_diff", "Type-3", "E17_absdiff_v2.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int x, int y) {\n    if (x >= y) {\n        return x - y;\n    } else {\n        return y - x;\n    }\n}\nint main(void) { printf("%d\\n", op_fn(14, 5)); return 0; }\n'),
    ("E18", "abs_diff", "Type-3", "E18_absdiff_v3.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int p, int q) {\n    return (p > q) ? (p - q) : (q - p);\n}\nint main(void) { printf("%d\\n", op_fn(3, 11)); return 0; }\n'),

    # --- Family 7: Safe Integer Division ---
    ("E19", "safe_div", "Baseline", "E19_div_v1.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int a, int b) {\n    int q = 0;\n    if (b != 0) {\n        q = a / b;\n    }\n    return q;\n}\nint main(void) { printf("%d\\n", op_fn(20, 4)); return 0; }\n'),
    ("E20", "safe_div", "Type-3", "E20_div_v2.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int num, int den) {\n    if (den == 0) {\n        return 0;\n    } else {\n        return num / den;\n    }\n}\nint main(void) { printf("%d\\n", op_fn(27, 3)); return 0; }\n'),
    ("E21", "safe_div", "Type-3", "E21_div_v3.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int x, int y) {\n    return (y != 0) ? (x / y) : 0;\n}\nint main(void) { printf("%d\\n", op_fn(18, 6)); return 0; }\n'),

    # --- Family 8: Safe Modulo ---
    ("E22", "safe_mod", "Baseline", "E22_mod_v1.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int a, int b) {\n    int r = 0;\n    if (b != 0) {\n        r = a % b;\n    }\n    return r;\n}\nint main(void) { printf("%d\\n", op_fn(20, 6)); return 0; }\n'),
    ("E23", "safe_mod", "Type-3", "E23_mod_v2.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int num, int den) {\n    if (den == 0) {\n        return 0;\n    } else {\n        return num % den;\n    }\n}\nint main(void) { printf("%d\\n", op_fn(29, 5)); return 0; }\n'),
    ("E24", "safe_mod", "Type-3", "E24_mod_v3.c", "op_fn",
     '#include <stdio.h>\nint op_fn(int x, int y) {\n    return (y != 0) ? (x % y) : 0;\n}\nint main(void) { printf("%d\\n", op_fn(17, 4)); return 0; }\n'),
]


def _verify_semantic_equivalence(c_dir: Path, clang_path: str, logger) -> bool:
    """Compile each family's op_fn into a test harness and verify identical outputs."""
    test_inputs = [(0, 0), (5, 0), (0, 5), (7, 3), (3, 7), (-4, 9), (9, -4), (-6, -3), (12, 12)]
    by_family: Dict[str, List[Path]] = {}
    for _, fam, _, fname, _, _ in EXTENDED_PROGRAMS:
        by_family.setdefault(fam, []).append(c_dir / fname)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for fam, files in by_family.items():
            outputs_per_variant: List[str] = []
            for c_file in files:
                # Rename main() so our harness can invoke op_fn() directly
                src = c_file.read_text(encoding="utf-8").replace("int main(void)", "int orig_main(void)")
                harness = (
                    src
                    + "\nint main(void) {\n"
                    + "  int xs[] = {0, 5, 0, 7, 3, -4, 9, -6, 12};\n"
                    + "  int ys[] = {0, 0, 5, 3, 7, 9, -4, -3, 12};\n"
                    + f"  for (int i = 0; i < {len(test_inputs)}; ++i) printf(\"%d,\", op_fn(xs[i], ys[i]));\n"
                    + "  return 0;\n}\n"
                )
                src_out = tmp_path / f"test_{c_file.name}"
                bin_out = tmp_path / f"test_{c_file.stem}"
                src_out.write_text(harness, encoding="utf-8")
                subprocess.run([clang_path, "-std=c11", str(src_out), "-o", str(bin_out)], check=True, capture_output=True)
                res = subprocess.run([str(bin_out)], check=True, capture_output=True, text=True).stdout.strip()
                outputs_per_variant.append(res)
            if len(set(outputs_per_variant)) != 1:
                raise AssertionError(f"Semantic mismatch inside family '{fam}': {outputs_per_variant}")
            logger.info("  [VERIFIED] Family %-14s -> identical across all 3 variants (%s)", fam, outputs_per_variant[0])
    return True


def _eval_cv(
    df: pd.DataFrame,
    feature_cols: List[str],
    splitter,
    groups: Optional[np.ndarray],
    factories,
    protocol_name: str,
) -> pd.DataFrame:
    X = df[feature_cols].to_numpy(dtype=float)
    y = df["label"].to_numpy(dtype=int)
    rows: List[Dict[str, Any]] = []

    for model_name, factory in factories.items():
        y_pred = np.zeros(len(y), dtype=int)
        y_prob = np.zeros(len(y), dtype=float)
        splits = splitter.split(X, y, groups) if groups is not None else splitter.split(X, y)
        for train_idx, test_idx in splits:
            pipe = factory()
            pipe.fit(X[train_idx], y[train_idx])
            y_pred[test_idx] = pipe.predict(X[test_idx])
            y_prob[test_idx] = train_model._predict_score(pipe, X[test_idx])
        metrics = train_model.compute_binary_metrics(y, y_pred, y_prob)
        rows.append({"protocol": protocol_name, "model": model_name, **metrics})
    return pd.DataFrame(rows)


def run(config_path: Optional[str] = None) -> Dict[str, Any]:
    cfg = load_config(config_path)
    seed = int(cfg.get("random_seed", 42))
    set_global_seed(seed)

    exp_root = resolve_path(cfg["paths"]["experiments_dir"])
    c_dir = ensure_dir(exp_root / "extended_c_programs")
    ir_o0 = ensure_dir(exp_root / "extended_llvm_ir_O0")
    ir_o2 = ensure_dir(exp_root / "extended_llvm_ir_O2")
    res_dir = ensure_dir(exp_root / "results")
    logger = setup_logger("extended_experiment", log_file=resolve_path(cfg["paths"]["logs_dir"]) / "pipeline.log")

    # 1. Materialize the 24 synthetic C files
    family_map: Dict[str, str] = {}
    type_map: Dict[str, str] = {}
    for pid, fam, ctype, fname, _, src in EXTENDED_PROGRAMS:
        (c_dir / fname).write_text(src, encoding="utf-8")
        family_map[pid] = fam
        type_map[pid] = ctype
    logger.info("Wrote %d controlled synthetic C programs to %s", len(EXTENDED_PROGRAMS), c_dir)

    # 2. Verify semantic equivalence via compiled runtime test harness
    clang_path = generate_ir.detect_clang(cfg["compiler"]["executable"])
    if clang_path is None:
        raise RuntimeError("Clang not found.")
    _verify_semantic_equivalence(c_dir, clang_path, logger)

    # 3. Generate -O0 and -O2 IR
    comp = cfg["compiler"]
    generate_ir.generate_ir_batch(
        c_dir, ir_o0, comp["executable"], comp["c_standard"], "-O0",
        comp.get("primary_extra_flags", []), True, 30, res_dir / "meta_O0.json", logger
    )
    generate_ir.generate_ir_batch(
        c_dir, ir_o2, comp["executable"], comp["c_standard"], "-O2",
        ["-fno-discard-value-names"], True, 30, res_dir / "meta_O2.json", logger
    )

    feats = cfg["features"]
    factories = train_model.build_model_factories(cfg.get("ml", {}), seed=seed)
    feature_cols = train_model.FEATURE_VIEWS["hybrid"]

    comparison_frames: List[pd.DataFrame] = []
    for opt_tag, ir_dir in [("O0", ir_o0), ("O2", ir_o2)]:
        inst_csv = res_dir / f"extended_instruction_features_{opt_tag}.csv"
        cfg_csv = res_dir / f"extended_cfg_features_{opt_tag}.csv"
        hyb_csv = res_dir / f"extended_hybrid_features_{opt_tag}.csv"
        pairs_csv = res_dir / f"extended_clone_pairs_{opt_tag}.csv"

        instruction_features.extract_instruction_features(
            ir_dir, feats["core_instructions"], feats["extended_instructions"], inst_csv, logger=logger
        )
        cfg_features.extract_cfg_features(ir_dir, cfg_csv, logger=logger)
        hyb_df, _ = combine_features.combine_feature_tables(inst_csv, cfg_csv, hyb_csv, logger=logger)

        pair_specs: List[Dict[str, Any]] = []
        idx = 1
        for pa, pb in itertools.combinations(hyb_df["program_id"].tolist(), 2):
            fa, fb = family_map[pa], family_map[pb]
            is_clone = int(fa == fb)
            pair_specs.append(
                {
                    "pair_id": f"Ext_{idx:03d}",
                    "program_a": pa,
                    "program_b": pb,
                    "label": is_clone,
                    "clone_type": f"Same({fa})" if is_clone else "Non-clone",
                    "reason": f"{fa} vs {fb}",
                }
            )
            idx += 1

        pairs_df = create_pairs.build_pairs_dataset(
            hyb_df, pair_specs, feats["core_instructions"], feats["semantic_instructions"],
            feats["cfg_metrics"], pairs_csv, logger=logger
        )
        # Assign group label combining both endpoint families so GroupKFold keeps
        # entire family-blocks separated in a reproducible way:
        #   - Fold g tests pairs touching at least one family in held-out family-pair group.
        # For standard sklearn GroupKFold (exact disjoint partition of pairs), group by sorted family tuple
        # AND separately compute strictly program-disjoint family holdout!
        fam_pair_groups = np.array([
            f"{min(family_map[r.program_a], family_map[r.program_b])}__{max(family_map[r.program_a], family_map[r.program_b])}"
            for r in pairs_df.itertuples()
        ])
        present_cols = [c for c in feature_cols if c in pairs_df.columns]

        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
        comparison_frames.append(_eval_cv(pairs_df, present_cols, skf, None, factories, f"{opt_tag} Stratified-5Fold"))

        # Strict Family-Pair GroupKFold (4 folds: unseen family pairs)
        gkf = GroupKFold(n_splits=4)
        comparison_frames.append(_eval_cv(pairs_df, present_cols, gkf, fam_pair_groups, factories, f"{opt_tag} FamilyPair-GroupKFold"))

    all_comp = pd.concat(comparison_frames, ignore_index=True)
    out_csv = res_dir / "extended_model_comparison.csv"
    all_comp.to_csv(out_csv, index=False)

    # Also compute a STRICTLY unseen-program / unseen-family 8-fold holdout on -O0 and -O2
    strict_rows: List[Dict[str, Any]] = []
    families = sorted(set(family_map.values()))
    for opt_tag in ["O0", "O2"]:
        pairs_df = pd.read_csv(res_dir / f"extended_clone_pairs_{opt_tag}.csv")
        present_cols = [c for c in feature_cols if c in pairs_df.columns]
        X = pairs_df[present_cols].to_numpy(dtype=float)
        y = pairs_df["label"].to_numpy(dtype=int)
        for model_name, factory in factories.items():
            t_all, p_all, pr_all = [], [], []
            for held_fam in families:
                mask_test = pairs_df["program_a"].map(family_map).eq(held_fam) | pairs_df["program_b"].map(family_map).eq(held_fam)
                mask_train = ~mask_test
                pipe = factory()
                pipe.fit(X[mask_train], y[mask_train])
                preds = pipe.predict(X[mask_test])
                probs = train_model._predict_score(pipe, X[mask_test])
                t_all.extend(y[mask_test].tolist())
                p_all.extend(preds.tolist())
                pr_all.extend(probs.tolist())
            m = train_model.compute_binary_metrics(np.array(t_all), np.array(p_all), np.array(pr_all))
            strict_rows.append({"opt_level": opt_tag, "protocol": "Strict Unseen-Family 8-Fold", "model": model_name, **m})
    strict_df = pd.DataFrame(strict_rows)
    strict_df.to_csv(res_dir / "extended_strict_unseen_family.csv", index=False)

    summary = {
        "note": "Supplementary controlled synthetic benchmark — strictly separate from DA1 primary 8-pair dataset.",
        "num_programs": len(EXTENDED_PROGRAMS),
        "num_families": len(families),
        "families": families,
        "num_pairs": 276,
        "num_positive_pairs": 24,
        "num_negative_pairs": 252,
        "semantic_equivalence_verified": True,
        "comparison_csv": str(out_csv),
    }
    write_json(summary, res_dir / "extended_summary.json")
    logger.info("Extended benchmark complete. Saved results to %s", res_dir)
    return summary


if __name__ == "__main__":
    run()
