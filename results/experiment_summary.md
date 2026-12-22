# Experiment Summary — LLVM IR Code Clone Detection

- **Generated (UTC)**: `2026-12-22T12:50:14.481268+00:00`
- **Compiler**: `clang version 22.1.8 (Fedora 22.1.8-4.fc44)`
- **Random Seed**: `42`
- **Primary Programs**: 8 (P1–P8)
- **Primary Pairs**: 8 (4 clones, 4 non-clones)
- **Best LOOCV Accuracy**: 1.0000 (Logistic Regression, Decision Tree, Random Forest, SVM (RBF), SVM (Linear), KNN (k=3), Gradient Boosting)
- **Best Program-Disjoint Accuracy**: 0.8333 (Logistic Regression, Decision Tree, Random Forest, SVM (Linear), KNN (k=3), Gradient Boosting)

> **Methodological Note**: Primary benchmark metrics are computed on only N=8 pairs (exploratory). See `results/model_evaluation_report.json` and `experiments/` for full diagnostics.

## Step Timings

| Stage | Duration (s) |
| :--- | ---: |
| check_deps | 0.026 |
| generate_ir | 1.082 |
| instruction_features | 0.099 |
| cfg_features | 0.045 |
| combine_features | 0.072 |
| create_pairs | 0.052 |
| train_model | 13.438 |
| visualize_results | 9.130 |
