# Project Verification & Quality Assurance Report

**Project:** LLVM IR-Based Code Clone Detection Using Machine Learning and Structural Feature Analysis  
**Course:** BCSE307L – Compiler Design Theory (Slot: 43+L44), Digital Assignment 1  
**Verified Date:** 2026-12-22  
**Compiler:** `clang version 22.1.8 (Fedora 22.1.8-4.fc44)`  
**Runtime:** Python `3.12.14` (isolated `.venv`), `llvmlite==0.50.0` (bundled LLVM `22.1.0`), `scikit-learn==1.10.0`, `pandas==3.1.2`, `networkx==3.7`, `matplotlib==3.11.2`, `seaborn==0.13.2`  
**Seed:** `42`

---

## 1. Deliverable Completeness Checklist

| # | Deliverable | Path | Status | Verification Detail |
| :---: | :--- | :--- | :---: | :--- |
| 1 | 8 C11 Source Programs + README | `clone_project/c_programs/P1_addition.c` .. `P8_maximum.c`, `README.md` | PASS | All 8 compile cleanly with `-std=c11 -Wall -Wextra -Werror`. |
| 2 | Generated LLVM IR (`-O0` primary) | `clone_project/llvm_ir/*.ll` | PASS | 8/8 non-empty `.ll` files verified with `clang -x ir -S -emit-llvm -Wno-override-module ... -o os.devnull`. |
| 3 | Secondary Optimized LLVM IR (`-O2`) | `clone_project/llvm_ir/optimized_O2/*.ll` | PASS | 8/8 non-empty `.ll` files verified; P7 & P8 canonicalize to `@llvm.smax.i32`. |
| 4 | Core Python Pipeline | `generate_ir.py`, `instruction_features.py`, `cfg_features.py`, `combine_features.py`, `create_pairs.py`, `train_model.py`, `visualize_results.py`, `ir_parser.py`, `utils.py`, `main.py` | PASS | Executed end-to-end via `python main.py --all` (exit code 0). |
| 5 | Instruction Features CSV | `clone_project/instruction_features.csv` | PASS | `8 rows × 44 cols`, 0 NaNs; 100% dual-parser agreement (`llvmlite-22.1.0` vs. textual parser). |
| 6 | CFG Features CSV | `clone_project/cfg_features.csv` | PASS | `8 rows × 18 cols`, 0 NaNs; terminator & handshaking-lemma assertions passed. |
| 7 | Hybrid Features CSV | `clone_project/hybrid_features.csv` | PASS | `8 rows × 66 cols`, 0 NaNs, 0 duplicate columns, numeric dtypes verified. |
| 8 | Labelled Clone Pairs CSV | `clone_project/clone_pairs.csv` | PASS | `8 rows × 51 cols`, exact 4 positive / 4 negative DA1 labels, 0 NaNs. |
| 9 | Model Comparison CSV | `clone_project/model_comparison.csv` | PASS | `7 rows × 17 cols` (7 classifiers, LOOCV, Wilson 95% CIs), 0 NaNs. |
| 10 | Saved Model Artifacts | `clone_project/models/*.joblib` | PASS | 7 serialized scikit-learn `Pipeline` files (`StandardScaler` + classifier). |
| 11 | Visualizations | `clone_project/model_performance.png` + 12 PNGs in `results/figures/` | PASS | 13 publication-quality 300-DPI PNGs visually inspected after polish pass. |
| 12 | Config, Deps & Docs | `config.json`, `requirements.txt`, `README.md`, `.gitignore` | PASS | Portable Linux/Windows setup documented. |
| 13 | Submission Word Report | `LLVM_Code_Clone_Detection_Project_Report.docx` | PASS | 3.44 MB, 265 paragraphs, 23 tables, 13 embedded figures, 30 LibreOffice-rendered pages; student-specific placeholders only. |
| 14 | Complete Explanation PDF | `LLVM_Code_Clone_Detection_Complete_Explanation.pdf` | PASS | 1.84 MB, 24 pages, 14 chapters, 65 viva Q&As, clean cover/math/tables/figures. |
| 15 | Extended Synthetic Benchmark | `clone_project/experiments/` | PASS | Isolated 24-program, 8-family, 276-pair benchmark; runtime semantic equivalence verified across all 8 families. |

---

## 2. Empirical Validation Checks Executed

1. **Semantic Equivalence of Primary Clone Pairs (`P1–P2`, `P3–P4`, `P5–P6`, `P7–P8`)**: Compiled into a temporary C test harness and executed across 11 integer pairs including zeros, equal values, reversed orderings, and negative integers. All 4 pairs produced byte-identical outputs.
2. **Dual-Parser Cross-Validation**: Every generated `.ll` file (`8/8` at `-O0` and `8/8` at `-O2`) achieved exact opcode and basic-block count agreement between `llvmlite-22.1.0` AST parsing and the pure-Python grammar-aware textual parser (`results/parser_validation.json`).
3. **CFG Graph Verification**: Every function's NetworkX `DiGraph` satisfied both `out_degree(v) == len(unique_valid_terminator_targets(v))` and the directed handshaking lemma (`sum(in_degree) == sum(out_degree) == |E|`).
4. **Reproducibility & Idempotency**: Executed `python main.py --all` twice consecutively and compared SHA-256 checksums across all five primary CSVs (`instruction_features.csv`, `cfg_features.csv`, `hybrid_features.csv`, `clone_pairs.csv`, `model_comparison.csv`). Result: **byte-identical (100% match)**.
5. **Leakage & Methodological Integrity**:
   - `StandardScaler` fit strictly inside each CV training fold via `sklearn.pipeline.Pipeline`.
   - Primary LOOCV (`N = 8`) explicitly reports Wilson 95% CIs (`[0.6756, 1.0000]`) and exploratory disclaimers.
   - Program-Disjoint 4-Fold holdout verified zero shared programs between train and test folds and diagnosed the exact `Addition` fold threshold shift (`P1–P3`, `P1–P5`).
   - Extended 24-program benchmark kept completely isolated in `experiments/`.

---

## 3. Defects Discovered & Fixed During QA

| Defect Found | Resolution | Verification |
| :--- | :--- | :--- |
| `clang -x ir -fsyntax-only` fails on `.ll` files (`cannot apply AST actions`). | Replaced with `clang -x ir -S -emit-llvm -Wno-override-module <ll> -o os.devnull`. | 16/16 IR checks passed (`-O0` & `-O2`). |
| Bar label crowding in `model_performance.png`, arrow label overlap in `fig03`, legend overlap in `fig06`/`fig11`, narrow title spacing in `fig10`, tight text padding in `fig12`. | Adjusted layout geometry, vertical bar labels, shared top legends, and explicit label coordinates. | Visually re-inspected PNGs. |
| PDF math glyphs (`⁻ᶻ`, `ᵢ`, `₂`, `∩`, `∪`, `̃`) rendered missing-glyph boxes in Helvetica. | Replaced with ReportLab `<sub>`/`<sup>` and supported HTML entities (`&Sigma;`, `&cap;`, `&cup;`, `&le;`, `&ge;`, `&minus;`). | Visually re-inspected pages 1, 14–16, 24. |
| Word report header tab collapsed in LibreOffice; TOC spilled 1 line; `Table B.1`/`B.2` wrapped function names mid-word. | Replaced header with borderless 1×2 table, tightened TOC spacing to 1 page, enforced XML `tblLayout=fixed` + `gridCol` widths. | Re-converted with LibreOffice & visually verified. |

---

## 4. Remaining Student-Specific Placeholders (Intentional)

Only the Title Page metadata table in `LLVM_Code_Clone_Detection_Project_Report.docx` contains placeholders requiring personal input prior to submission:
- `[INSTITUTION / UNIVERSITY NAME]`
- `[School / Department of Computer Science and Engineering]`
- `[Enter Full Name]`
- `[Enter Register Number]`
- `[Enter Partner Name & Reg. No. / Individual]`
- `[Enter Faculty Name]`

All technical content, tables, equations, citations, figures, and experimental numbers are 100% populated from real executed outputs.
