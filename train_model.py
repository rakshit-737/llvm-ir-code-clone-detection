"""Machine learning classification, ablation, and leakage-aware evaluation.

Evaluates six distinct classifier families (seven model variants with linear
and RBF SVM) strictly inside scikit-learn ``Pipeline`` objects so feature
scaling (``StandardScaler``) is fit ONLY on each training fold:
    1. Logistic Regression
    2. Decision Tree
    3. Random Forest
    4. Support Vector Machine (RBF kernel)
    5. Support Vector Machine (Linear kernel)
    6. K-Nearest Neighbors (k=3)
    7. Gradient Boosting

Evaluation protocols on the 8 primary DA1 pairs (4 clones, 4 non-clones):
    - Leave-One-Out Cross-Validation (LOOCV, 8 folds)
    - Program-Disjoint Family Holdout (4 folds, zero shared programs between
      train and test; pairs bridging two families appear in two test folds,
      which is documented explicitly)
    - Feature-view ablation: Instruction-only vs CFG-only vs Hybrid (LOOCV)

Supplementary diagnostics (clearly separated from the primary benchmark):
    - All C(8,2) = 28 unordered pairs (4 clones, 24 non-clones)
    - Exploratory feature importance (fit on full N=8 dataset for inspection)

NOTE ON SAMPLE SIZE:
    With only N=8 labelled pairs, a single misclassified pair changes accuracy
    by 12.5 percentage points, and ROC-AUC estimates have very high variance.
    All primary metrics therefore include Wilson 95% confidence intervals and
    are reported explicitly as exploratory benchmark results.
"""

from __future__ import annotations

import argparse
import math
import sys
import warnings
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import LeaveOneOut
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from utils import ensure_dir, load_config, resolve_path, set_global_seed, setup_logger, write_json

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning, module="sklearn")

# Feature sets designed to remain compact relative to N=8 while remaining
# pair-local (independent of other pairs in the dataset where possible).
FEATURE_VIEWS: Dict[str, List[str]] = {
    "instruction_only": [
        "cosine_sim_semantic",
        "jaccard_sim_semantic",
        "euclidean_dist_semantic",
        "manhattan_dist_instructions",
        "norm_diff_add",
        "norm_diff_sub",
        "norm_diff_mul",
        "norm_diff_icmp",
    ],
    "cfg_only": [
        "cfg_structural_similarity",
        "cosine_sim_cfg",
        "abs_diff_num_basic_blocks",
        "abs_diff_num_cfg_edges",
        "abs_diff_num_conditional_branches",
        "abs_diff_num_unconditional_branches",
        "abs_diff_cyclomatic_complexity",
        "abs_diff_cfg_density",
    ],
    "hybrid": [
        "cosine_sim_semantic",
        "cosine_sim_instructions",
        "jaccard_sim_semantic",
        "jaccard_sim_opcodes",
        "euclidean_dist_semantic",
        "euclidean_dist_instructions",
        "cfg_structural_similarity",
        "abs_diff_num_basic_blocks",
        "abs_diff_num_conditional_branches",
        "abs_diff_cyclomatic_complexity",
    ],
}

# Program families used for program-disjoint holdout validation
PROGRAM_FAMILIES: List[Tuple[str, set[str]]] = [
    ("Addition (P1,P2)", {"P1", "P2"}),
    ("Multiplication (P3,P4)", {"P3", "P4"}),
    ("Subtraction (P5,P6)", {"P5", "P6"}),
    ("Maximum (P7,P8)", {"P7", "P8"}),
]


def wilson_ci(successes: int, total: int, z: float = 1.959964) -> Tuple[float, float]:
    """Compute Wilson score 95% confidence interval for a binomial proportion."""
    if total == 0:
        return (0.0, 0.0)
    p = successes / total
    denom = 1.0 + (z**2) / total
    center = (p + (z**2) / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z**2) / (4.0 * total)) / total)) / denom
    return (max(0.0, round(center - half, 4)), min(1.0, round(center + half, 4)))


def build_model_factories(ml_cfg: Dict[str, Any], seed: int) -> Dict[str, Callable[[], Pipeline]]:
    """Return constructors for all classifiers wrapped in leakage-free Pipelines."""
    return {
        "Logistic Regression": lambda: Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    LogisticRegression(
                        C=ml_cfg.get("lr_c", 1.0),
                        max_iter=1000,
                        random_state=seed,
                    ),
                ),
            ]
        ),
        "Decision Tree": lambda: Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    DecisionTreeClassifier(
                        max_depth=ml_cfg.get("dt_max_depth", 4),
                        random_state=seed,
                    ),
                ),
            ]
        ),
        "Random Forest": lambda: Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    RandomForestClassifier(
                        n_estimators=ml_cfg.get("rf_estimators", 100),
                        max_depth=ml_cfg.get("rf_max_depth", 4),
                        random_state=seed,
                    ),
                ),
            ]
        ),
        "SVM (RBF)": lambda: Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    SVC(
                        kernel="rbf",
                        C=ml_cfg.get("svm_c", 1.0),
                        probability=True,
                        random_state=seed,
                    ),
                ),
            ]
        ),
        "SVM (Linear)": lambda: Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    SVC(
                        kernel="linear",
                        C=ml_cfg.get("svm_c", 1.0),
                        probability=True,
                        random_state=seed,
                    ),
                ),
            ]
        ),
        "KNN (k=3)": lambda: Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    KNeighborsClassifier(
                        n_neighbors=ml_cfg.get("knn_neighbors", 3),
                        weights="distance",
                    ),
                ),
            ]
        ),
        "Gradient Boosting": lambda: Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    GradientBoostingClassifier(
                        n_estimators=ml_cfg.get("gb_estimators", 50),
                        learning_rate=ml_cfg.get("gb_learning_rate", 0.1),
                        max_depth=ml_cfg.get("gb_max_depth", 2),
                        random_state=seed,
                    ),
                ),
            ]
        ),
    }


def compute_binary_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_prob: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    """Compute comprehensive binary classification metrics with safe edge handling."""
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    n = int(len(y_true))
    correct = int(tp + tn)
    acc = float(accuracy_score(y_true, y_pred))
    prec = float(precision_score(y_true, y_pred, zero_division=0))
    rec = float(recall_score(y_true, y_pred, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, zero_division=0))
    spec = float(tn / (tn + fp)) if (tn + fp) > 0 else float("nan")
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else float("nan")
    fnr = float(fn / (fn + tp)) if (fn + tp) > 0 else float("nan")

    roc_auc = float("nan")
    if y_prob is not None and len(np.unique(y_true)) == 2:
        try:
            roc_auc = float(roc_auc_score(y_true, y_prob))
        except ValueError:
            roc_auc = float("nan")

    ci_low, ci_high = wilson_ci(correct, n)
    return {
        "n_eval": n,
        "tp": int(tp),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "accuracy": round(acc, 4),
        "acc_ci95_low": ci_low,
        "acc_ci95_high": ci_high,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "specificity": round(spec, 4) if not math.isnan(spec) else None,
        "roc_auc": round(roc_auc, 4) if not math.isnan(roc_auc) else None,
        "fpr": round(fpr, 4) if not math.isnan(fpr) else None,
        "fnr": round(fnr, 4) if not math.isnan(fnr) else None,
    }


def _predict_score(pipe: Pipeline, X: np.ndarray) -> np.ndarray:
    """Return continuous positive-class score for ROC-AUC computation."""
    if hasattr(pipe, "predict_proba"):
        probs = pipe.predict_proba(X)
        classes = list(pipe.named_steps["clf"].classes_)
        if 1 in classes:
            return probs[:, classes.index(1)]
        return np.zeros(len(X))
    if hasattr(pipe, "decision_function"):
        return pipe.decision_function(X)
    return pipe.predict(X).astype(float)


def evaluate_loocv(
    df: pd.DataFrame,
    feature_cols: List[str],
    factories: Dict[str, Callable[[], Pipeline]],
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Dict[str, List[float]]]]:
    """Run Leave-One-Out Cross-Validation across all classifiers."""
    X = df[feature_cols].to_numpy(dtype=float)
    y = df["label"].to_numpy(dtype=int)
    loo = LeaveOneOut()

    summary_rows: List[Dict[str, Any]] = []
    pred_rows: List[Dict[str, Any]] = []
    roc_data: Dict[str, Dict[str, List[float]]] = {}

    for model_name, factory in factories.items():
        y_pred = np.zeros(len(y), dtype=int)
        y_prob = np.zeros(len(y), dtype=float)

        for train_idx, test_idx in loo.split(X):
            pipe = factory()
            pipe.fit(X[train_idx], y[train_idx])
            y_pred[test_idx] = pipe.predict(X[test_idx])
            y_prob[test_idx] = _predict_score(pipe, X[test_idx])

            idx = int(test_idx[0])
            pred_rows.append(
                {
                    "model": model_name,
                    "pair_id": df.iloc[idx]["pair_id"],
                    "program_a": df.iloc[idx]["program_a"],
                    "program_b": df.iloc[idx]["program_b"],
                    "clone_type": df.iloc[idx]["clone_type"],
                    "y_true": int(y[idx]),
                    "y_pred": int(y_pred[idx]),
                    "prob_clone": round(float(y_prob[idx]), 4),
                    "correct": int(y_pred[idx] == y[idx]),
                }
            )

        metrics = compute_binary_metrics(y, y_pred, y_prob)
        row = {"model": model_name, "evaluation": "LOOCV (N=8)", **metrics}
        summary_rows.append(row)

        if len(np.unique(y)) == 2:
            fpr_arr, tpr_arr, _ = roc_curve(y, y_prob)
            roc_data[model_name] = {
                "fpr": [round(float(v), 6) for v in fpr_arr],
                "tpr": [round(float(v), 6) for v in tpr_arr],
                "auc": metrics["roc_auc"],
            }

    return pd.DataFrame(summary_rows), pd.DataFrame(pred_rows), roc_data


def evaluate_program_disjoint(
    df: pd.DataFrame,
    feature_cols: List[str],
    factories: Dict[str, Callable[[], Pipeline]],
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Hold out all pairs involving one program family per fold (zero program overlap).

    Because negative pairs connect two different families (e.g. P1-P3 connects
    Addition and Multiplication), each such pair is tested once per endpoint
    family. We report both per-fold records and aggregated test-instance metrics,
    explicitly flagging the multi-fold occurrence of bridge pairs.
    """
    X = df[feature_cols].to_numpy(dtype=float)
    y = df["label"].to_numpy(dtype=int)

    summary_rows: List[Dict[str, Any]] = []
    fold_rows: List[Dict[str, Any]] = []

    for model_name, factory in factories.items():
        all_true: List[int] = []
        all_pred: List[int] = []
        all_prob: List[float] = []

        for fam_name, fam_progs in PROGRAM_FAMILIES:
            test_mask = df["program_a"].isin(fam_progs) | df["program_b"].isin(fam_progs)
            train_mask = ~test_mask
            if test_mask.sum() == 0 or len(np.unique(y[train_mask])) < 2:
                continue

            pipe = factory()
            pipe.fit(X[train_mask], y[train_mask])
            preds = pipe.predict(X[test_mask])
            probs = _predict_score(pipe, X[test_mask])

            # Double-check zero program overlap between train and test folds
            train_progs = set(df.loc[train_mask, "program_a"]) | set(df.loc[train_mask, "program_b"])
            overlap = train_progs & fam_progs
            if overlap:
                raise AssertionError(f"Program leakage detected in fold {fam_name}: {overlap}")

            for (idx, row), pred, prob in zip(df.loc[test_mask].iterrows(), preds, probs):
                all_true.append(int(row["label"]))
                all_pred.append(int(pred))
                all_prob.append(float(prob))
                fold_rows.append(
                    {
                        "model": model_name,
                        "held_out_family": fam_name,
                        "pair_id": row["pair_id"],
                        "program_a": row["program_a"],
                        "program_b": row["program_b"],
                        "train_size": int(train_mask.sum()),
                        "y_true": int(row["label"]),
                        "y_pred": int(pred),
                        "prob_clone": round(float(prob), 4),
                        "correct": int(int(pred) == int(row["label"])),
                    }
                )

        metrics = compute_binary_metrics(
            np.array(all_true, dtype=int),
            np.array(all_pred, dtype=int),
            np.array(all_prob, dtype=float),
        )
        summary_rows.append(
            {
                "model": model_name,
                "evaluation": "Program-Disjoint 4-Fold (12 test obs)",
                **metrics,
            }
        )

    return pd.DataFrame(summary_rows), pd.DataFrame(fold_rows)


def extract_exploratory_importances(
    df: pd.DataFrame,
    feature_cols: List[str],
    factories: Dict[str, Callable[[], Pipeline]],
    models_dir: Path,
) -> pd.DataFrame:
    """Fit models on full N=8 dataset to save artifacts and exploratory importances."""
    ensure_dir(models_dir)
    X = df[feature_cols].to_numpy(dtype=float)
    y = df["label"].to_numpy(dtype=int)

    imp_rows: List[Dict[str, Any]] = []
    for model_name, factory in factories.items():
        pipe = factory()
        pipe.fit(X, y)

        safe_name = (
            model_name.lower()
            .replace(" ", "_")
            .replace("(", "")
            .replace(")", "")
            .replace("=", "")
        )
        joblib.dump(pipe, models_dir / f"{safe_name}.joblib")

        clf = pipe.named_steps["clf"]
        if hasattr(clf, "feature_importances_"):
            for feat, val in zip(feature_cols, clf.feature_importances_):
                imp_rows.append(
                    {
                        "model": model_name,
                        "feature": feat,
                        "importance_type": "gini_or_gain",
                        "value": round(float(val), 6),
                        "abs_value": round(abs(float(val)), 6),
                    }
                )
        elif hasattr(clf, "coef_"):
            coefs = np.ravel(clf.coef_)
            for feat, val in zip(feature_cols, coefs):
                imp_rows.append(
                    {
                        "model": model_name,
                        "feature": feat,
                        "importance_type": "standardized_coef",
                        "value": round(float(val), 6),
                        "abs_value": round(abs(float(val)), 6),
                    }
                )

    return pd.DataFrame(imp_rows)


def run_ablation_study(
    df: pd.DataFrame,
    factories: Dict[str, Callable[[], Pipeline]],
) -> pd.DataFrame:
    """Compare Instruction-only, CFG-only, and Hybrid feature views via LOOCV."""
    rows: List[Dict[str, Any]] = []
    for view_name, cols in FEATURE_VIEWS.items():
        present = [c for c in cols if c in df.columns]
        summary_df, _, _ = evaluate_loocv(df, present, factories)
        summary_df.insert(0, "feature_view", view_name)
        summary_df.insert(1, "num_features", len(present))
        rows.append(summary_df)
    return pd.concat(rows, ignore_index=True)


def run_from_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Execute complete ML training, evaluation, ablation, and artifact saving."""
    cfg = load_config(config_path)
    seed = int(cfg.get("random_seed", 42))
    set_global_seed(seed)

    paths = cfg["paths"]
    ml_cfg = cfg.get("ml", {})
    results_dir = resolve_path(paths["results_dir"])
    models_dir = resolve_path(paths["models_dir"])
    ensure_dir(results_dir)
    ensure_dir(models_dir)

    logger = setup_logger("train_model", log_file=resolve_path(paths["logs_dir"]) / "pipeline.log")

    pairs_csv = resolve_path(paths["clone_pairs_csv"])
    if not pairs_csv.exists():
        raise FileNotFoundError(f"Pairwise dataset not found: {pairs_csv}. Run create_pairs.py first.")
    df = pd.read_csv(pairs_csv)
    logger.info("Loaded primary benchmark: %d pairs (%d clones, %d non-clones)", len(df), int((df["label"] == 1).sum()), int((df["label"] == 0).sum()))

    hybrid_features = [c for c in FEATURE_VIEWS["hybrid"] if c in df.columns]
    factories = build_model_factories(ml_cfg, seed=seed)

    # 1. Primary LOOCV evaluation (Hybrid features)
    logger.info("Running LOOCV on primary 8 DA1 pairs using %d hybrid features...", len(hybrid_features))
    loocv_df, loocv_preds_df, roc_data = evaluate_loocv(df, hybrid_features, factories)
    out_csv = resolve_path(paths["model_comparison_csv"])
    loocv_df.to_csv(out_csv, index=False)
    loocv_preds_df.to_csv(results_dir / "cv_predictions_loocv.csv", index=False)
    for _, r in loocv_df.iterrows():
        logger.info(
            "  [LOOCV] %-20s | Acc=%.4f [%.2f, %.2f] | F1=%.4f | Prec=%.4f | Rec=%.4f | AUC=%s",
            r["model"],
            r["accuracy"],
            r["acc_ci95_low"],
            r["acc_ci95_high"],
            r["f1_score"],
            r["precision"],
            r["recall"],
            r["roc_auc"],
        )

    # 2. Leakage-free Program-Disjoint 4-Fold Holdout
    logger.info("Running Program-Disjoint 4-Fold Holdout (zero shared programs per fold)...")
    pd_df, pd_folds_df = evaluate_program_disjoint(df, hybrid_features, factories)
    pd_df.to_csv(results_dir / "program_disjoint_evaluation.csv", index=False)
    pd_folds_df.to_csv(results_dir / "program_disjoint_fold_predictions.csv", index=False)
    for _, r in pd_df.iterrows():
        logger.info(
            "  [DISJ]  %-20s | Acc=%.4f | F1=%.4f | Prec=%.4f | Rec=%.4f | Spec=%s | AUC=%s",
            r["model"],
            r["accuracy"],
            r["f1_score"],
            r["precision"],
            r["recall"],
            r["specificity"],
            r["roc_auc"],
        )

    # 3. Feature-view ablation study (Instruction vs CFG vs Hybrid)
    logger.info("Running feature-view ablation study (Instruction-only vs CFG-only vs Hybrid)...")
    ablation_df = run_ablation_study(df, factories)
    ablation_df.to_csv(results_dir / "ablation_feature_views.csv", index=False)

    # 4. Fit full models & save exploratory feature importances + joblib artifacts
    logger.info("Fitting final exploratory models on N=8 pairs and saving to %s", models_dir)
    imp_df = extract_exploratory_importances(df, hybrid_features, factories, models_dir)
    imp_df.to_csv(results_dir / "feature_importances.csv", index=False)

    # 5. Supplementary diagnostic: All 28 unordered pairs (4 positives, 24 negatives)
    all28_csv = results_dir / "all_28_pairs_diagnostic.csv"
    all28_summary_list = None
    if all28_csv.exists():
        logger.info("Running supplementary LOOCV diagnostic on all 28 unordered pairs...")
        df28 = pd.read_csv(all28_csv)
        s28, p28, _ = evaluate_loocv(df28, hybrid_features, factories)
        s28["evaluation"] = "Diagnostic All-28 LOOCV (4 pos / 24 neg)"
        s28.to_csv(results_dir / "all_28_pairs_model_eval.csv", index=False)
        p28.to_csv(results_dir / "all_28_pairs_predictions.csv", index=False)
        all28_summary_list = s28.to_dict(orient="records")

    # 6. Secondary -O2 comparison (LOOCV) if available
    o2_csv = results_dir / "clone_pairs_O2.csv"
    o2_summary_list = None
    if o2_csv.exists():
        logger.info("Running secondary -O2 LLVM IR ablation (LOOCV on 8 pairs)...")
        df_o2 = pd.read_csv(o2_csv)
        # Note: -O2 optimizes away arithmetic/branches inside main() and turns max into llvm.smax call!
        o2_cols = [c for c in hybrid_features if c in df_o2.columns]
        s_o2, p_o2, _ = evaluate_loocv(df_o2, o2_cols, factories)
        s_o2["evaluation"] = "LOOCV -O2 IR (N=8)"
        s_o2.to_csv(results_dir / "model_comparison_O2.csv", index=False)
        p_o2.to_csv(results_dir / "cv_predictions_loocv_O2.csv", index=False)
        o2_summary_list = s_o2.to_dict(orient="records")

    report = {
        "random_seed": seed,
        "primary_dataset": {
            "num_pairs": len(df),
            "num_positive": int((df["label"] == 1).sum()),
            "num_negative": int((df["label"] == 0).sum()),
            "hybrid_features_used": hybrid_features,
            "feature_views": FEATURE_VIEWS,
        },
        "methodological_note": (
            "Primary benchmark contains only N=8 labelled pairs (4 clone, 4 non-clone). "
            "Each misclassification alters accuracy by 12.5%. Wilson 95% CIs are wide and "
            "ROC-AUC values must be interpreted strictly as exploratory diagnostics, not "
            "production generalization evidence. StandardScaler is fit inside each fold."
        ),
        "loocv_summary": loocv_df.to_dict(orient="records"),
        "program_disjoint_summary": pd_df.to_dict(orient="records"),
        "roc_curves_loocv": roc_data,
        "all_28_diagnostic_summary": all28_summary_list,
        "o2_loocv_summary": o2_summary_list,
    }
    write_json(report, results_dir / "model_evaluation_report.json")
    logger.info("Saved model evaluation report to %s", results_dir / "model_evaluation_report.json")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Train and evaluate ML classifiers for clone detection.")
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
