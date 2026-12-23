<div align="center">

# LLVM IR-Based Code Clone Detection
### Using Machine Learning and Structural Feature Analysis

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![LLVM/Clang](https://img.shields.io/badge/Clang%2FLLVM-22.1.8-262D3A?logo=llvm&logoColor=white)](https://llvm.org/)
[![llvmlite](https://img.shields.io/badge/llvmlite-0.50.0-1B365D)](https://llvmlite.readthedocs.io/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.10.0-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![NetworkX](https://img.shields.io/badge/NetworkX-3.7-006D77)](https://networkx.org/)

**Rakshit Rameshbabu (`24BYB1117`)** · Vellore Institute of Technology (VIT) Chennai  
**Course:** BCSE307L – Compiler Design Theory (Digital Assignment 1)  
**Interactive Research Site:** [`rakshit-737.github.io/llvm-ir-code-clone-detection`](https://rakshit-737.github.io/llvm-ir-code-clone-detection/) · **Full Report:** [`24BYB1117_Rakshit_DA1_LLVM_Code_Clone_Detection_Project_Report.pdf`](./24BYB1117_Rakshit_DA1_LLVM_Code_Clone_Detection_Project_Report.pdf)

</div>

---

## Overview

Source-level clone detection breaks easily when formatting, comments, variable names, or branching idioms change. This project tackles clone detection at the **compiler IR level**: it lowers C11 programs into **LLVM textual Intermediate Representation (`.ll`)**, parses actual opcodes and Control Flow Graphs (CFGs) without brittle keyword matching, builds pairwise similarity vectors, and evaluates **seven machine learning classifiers** with leakage-free cross-validation.

![System Architecture](results/figures/fig12_pipeline_architecture.png)

## Why This Pipeline Stands Out

- **Real LLVM 22 AST parsing with dual verification:** [`ir_parser.py`](./ir_parser.py) parses `.ll` files with `llvmlite.binding` (bundled LLVM `22.1.0`) and cross-checks every module against a grammar-aware pure-Python textual parser — **100% opcode and basic-block agreement** across all `8/8` `-O0` and `8/8` `-O2` files.
- **Verified Control Flow Graphs:** [`cfg_features.py`](./cfg_features.py) builds per-function NetworkX `DiGraph`s and asserts both terminator target alignment and the directed handshaking lemma ($\sum \text{in-degree} = \sum \text{out-degree} = |E|$).
- **Clone taxonomy coverage + runtime verification:** Covers **Type-1** (`P1–P2`), **Type-2** (`P3–P4`, `P5–P6`), **Type-3** (`P7–P8`: `if-else` diamond vs. single-`if` triangle CFG), and **4 non-clone pairs**. All four positive pairs were verified byte-identical across 11 integer test inputs (including zero, ties, reversed orders, and negatives).
- **Honest, leakage-free ML evaluation:** Wraps `StandardScaler` inside `sklearn.pipeline.Pipeline`, reports **Wilson 95% confidence intervals**, compares **LOOCV** against **Program-Disjoint 4-Fold Holdout**, runs **feature-view ablation**, and keeps the supplementary **24-program (276-pair) synthetic benchmark** strictly isolated in [`experiments/`](./experiments/).
- **Reproducible end-to-end execution:** Single command `python main.py --all` with pinned seed `42` — consecutive runs produce **byte-identical primary CSVs** (verified via SHA-256).

---

## Key Findings

### 1. Boilerplate Dominates Raw Cosine Similarity
Using all 10 raw instruction counts, non-clone pairs `P1–P3` and `P1–P5` score **`0.993`** cosine similarity — *higher* than true clone `P5–P6` (`0.992`) — because shared stack boilerplate (`alloca`, `load`, `store`, `ret`, `call`) swamps the vector. Filtering to **semantic opcodes** drops every non-clone to **`0.000`** while keeping all clones at **`0.990–1.000`**.

![Clone vs Non-Clone Similarity](results/figures/fig05_clone_vs_nonclone_similarity.png)

### 2. Primary Benchmark Evaluation (`N = 8` DA1 Pairs — Exploratory)

| Evaluation Protocol | Result | Interpretation |
| :--- | :--- | :--- |
| **LOOCV (Hybrid, 10 features)** | All 7 models: **`1.000`** acc (`4 TP, 4 TN`, 95% CI `[0.68, 1.00]`) | Clean linear separability across the 4 operations; wide CI due to `N = 8`. |
| **Program-Disjoint 4-Fold** | 6 models: **`0.833`** acc (`2 FP`); RBF SVM: **`0.667`** (`4 FP`) | Holding out `{P1, P2}` removes all arithmetic-vs-arithmetic negatives, shifting the `0.5` threshold (`LogReg`/`Linear SVM` keep `AUC = 1.000`). |
| **Ablation — Instruction-Only** | All 7 models: **`1.000`** acc / F1 | Semantic opcodes uniquely separate add / mul / sub / max. |
| **Ablation — CFG-Only** | **`0.250–0.750`** acc (`DT/GB = 0.250`, `Linear SVM/KNN = 0.750`) | `P1–P6` share identical linear CFGs (`Sim_CFG = 1.000`), while Type-3 clone `P7–P8` diverges (`0.558`). |
| **All-28 Unordered Pairs** | All 7 models: **`4 TP, 24 TN`** (`FPR = 0.000`) | Internal consistency check across `C(8,2)` pairs from the same 8 programs. |

![Validation Protocol & Ablation](results/figures/fig06_model_performance_comparison.png)

### 3. Compiler Optimization Study (`-O0` vs. `-O2`)
Recompiling `P1–P8` with **Clang `-O2`** runs `mem2reg` (removing 100% of `alloca`/`load`/`store`), shrinks total instructions from **`25–31` → `4`**, and canonicalizes **both `P7` (diamond `if-else`, 4 core blocks) and `P8` (triangle `if`, 3 core blocks)** into a single block calling **`@llvm.smax.i32`**.

![CFG Structure Comparison](results/figures/fig03_cfg_structural_comparison.png)

### 4. Extended Synthetic Benchmark (`24 Programs, 8 Families, 276 Pairs`)
On the isolated synthetic set ([`experiments/`](./experiments/)), **Strict Unseen-Family 8-Fold Holdout** exposes two concrete opcode-only blind spots:
- At **`-O0`**, Linear SVM reaches **`Recall = 1.000, Precision = 0.571, F1 = 0.727, AUC = 0.973`** because `max` (`icmp sgt`) and `min` (`icmp slt`) emit identical opcode histograms.
- At **`-O2`**, precision drops to **`0.308–0.400`** (`FP = 36–54`) because `max`, `min`, and `abs_diff` fold into `@llvm.smax`, `@llvm.smin`, and `@llvm.abs` — all counted identically as `call`.

---

## Primary Benchmark Dataset (`P1`–`P8`)

| Pair ID | Programs | Label | Clone Type | Description |
| :--- | :---: | :---: | :---: | :--- |
| `Pair_1` | `P1–P2` | `1` | Type-1 | Addition — identical logic, altered formatting/braces/comments |
| `Pair_2` | `P3–P4` | `1` | Type-2 | Multiplication — renamed identifiers, commutative `rhs * lhs`, split init |
| `Pair_3` | `P5–P6` | `1` | Type-2 | Subtraction — renamed identifiers, explicit zero-initialization (`+2 store`) |
| `Pair_4` | `P7–P8` | `1` | Type-3 | Maximum — `if-else` diamond CFG vs. single-`if` triangle CFG |
| `Pair_5` | `P1–P3` | `0` | Non-clone | Addition vs. Multiplication |
| `Pair_6` | `P1–P5` | `0` | Non-clone | Addition vs. Subtraction |
| `Pair_7` | `P3–P7` | `0` | Non-clone | Multiplication vs. Maximum |
| `Pair_8` | `P5–P8` | `0` | Non-clone | Subtraction vs. Maximum |

![Model Performance](model_performance.png)

---

## Project Structure

```text
llvm-ir-code-clone-detection/
├── c_programs/                # P1_addition.c .. P8_maximum.c + README.md
├── llvm_ir/                   # Generated Clang -O0 LLVM IR (.ll)
│   └── optimized_O2/          # Secondary Clang -O2 LLVM IR (.ll)
├── experiments/               # Isolated 24-program, 8-family synthetic benchmark
├── models/                    # 7 serialized scikit-learn Pipelines (.joblib)
├── results/                   # Evaluation CSVs, JSON metadata, CFG JSONs & figures/
│   ├── cfg_graphs/
│   ├── cfg_graphs_O2/
│   ├── figures/               # 12 publication-quality 300-DPI PNGs
│   └── VERIFICATION_REPORT.md
├── config.json                # Central compiler, feature, seed & ML configuration
├── utils.py                   # Config loader, logger, natural sorting & seeding
├── ir_parser.py               # Dual LLVM IR parser (llvmlite + textual cross-check)
├── generate_ir.py             # Clang compilation & IR verification
├── instruction_features.py    # 27 opcode counts & normalized frequencies
├── cfg_features.py            # NetworkX CFG construction & structural metrics
├── combine_features.py        # Schema-validated merge -> hybrid_features.csv
├── create_pairs.py            # Pairwise cosine/Jaccard/L2/L1/CFG similarities
├── train_model.py             # 7 classifiers, LOOCV, disjoint CV & ablation
├── visualize_results.py       # Matplotlib/Seaborn figure generator
├── main.py                    # Single-command end-to-end pipeline orchestrator
├── instruction_features.csv   # Module-level opcode counts & frequencies
├── cfg_features.csv           # Program-level & core-function CFG metrics
├── hybrid_features.csv        # Combined instruction + CFG feature table
├── clone_pairs.csv            # 8 DA1 pairs with pairwise similarity features
├── model_comparison.csv       # LOOCV metrics with Wilson 95% confidence intervals
├── model_performance.png      # Primary classifier performance chart
├── requirements.txt
└── 24BYB1117_Rakshit_DA1_LLVM_Code_Clone_Detection_Project_Report.pdf
```

---

## Setup & Reproduction

### 1. Install Clang / LLVM

```bash
# Fedora
sudo dnf install clang

# Ubuntu / Debian
sudo apt update && sudo apt install -y clang
```

```powershell
# Windows (PowerShell)
winget install LLVM.LLVM
```

Verify with `clang --version`.

### 2. Install Python Dependencies

```bash
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

> Python `3.12` is recommended for prebuilt `llvmlite` wheels. If `llvmlite` is unavailable or mismatches your system Clang version, `ir_parser.py` automatically falls back to its pure-Python grammar-aware textual parser.

### 3. Run the Pipeline

```bash
# Full primary pipeline (-O0 + -O2 study, feature extraction, ML & all charts)
python main.py --all

# Include the isolated 24-program synthetic benchmark
python main.py --all --extended

# Run individual stages
python main.py --check-deps
python generate_ir.py
python instruction_features.py
python cfg_features.py
python combine_features.py
python create_pairs.py
python train_model.py
python visualize_results.py
```

---

## Limitations & Next Steps

- **Small primary benchmark (`N = 8` pairs):** Reported strictly as exploratory with wide Wilson 95% CIs (`[0.68, 1.00]`).
- **Opcode-only blind spots:** Add **`icmp` predicates** (`sgt`, `slt`, `eq`) and **LLVM intrinsic callee names** (`@llvm.smax`, `@llvm.smin`, `@llvm.abs`) to eliminate `-O2` collisions.
- **Data-flow & scale:** Extend to Graph Neural Networks over Program Dependence Graphs (CFG + SSA def-use edges), index with MinHash/LSH, and evaluate on larger public benchmarks such as **POJ-104 (OJClone)** or **BigCloneBench**.

---

## Verification

- **Semantic equivalence:** All 4 positive clone pairs passed runtime equivalence tests across 11 diverse inputs.
- **Parser integrity:** `16/16` `.ll` files (`-O0` and `-O2`) verified with both `llvmlite` and textual parser (`0` mismatches).
- **Determinism:** Consecutive `python main.py --all` runs produced byte-identical SHA-256 hashes across all 5 primary CSVs.
- Full QA log: [`results/VERIFICATION_REPORT.md`](./results/VERIFICATION_REPORT.md).
