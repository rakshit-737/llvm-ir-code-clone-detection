"""Export all real repository data into website/src/data/projectData.json.

Guarantees 100% numeric and code fidelity between the Python/LLVM pipeline
outputs and the GitHub Pages research website. Run from anywhere:
    python website/scripts/export_data.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = REPO_ROOT / "website" / "src" / "data" / "projectData.json"


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _extract_snippet(path: Path, start_line: int, end_line: int) -> str:
    lines = _read_text(path).splitlines()
    return "\n".join(lines[start_line - 1 : end_line])


def _extract_ir_define_blocks(ir_text: str) -> str:
    """Keep define ... } blocks (skip verbose target/attr boilerplate for compact display)."""
    out: List[str] = []
    inside = False
    for line in ir_text.splitlines():
        if line.startswith("define "):
            inside = True
        if inside:
            out.append(line)
        if inside and line.strip() == "}":
            out.append("")
            inside = False
    return "\n".join(out).strip()


def _extract_core_fn_ir(ir_text: str) -> str:
    """Extract only the first non-main defined function from LLVM IR."""
    out: List[str] = []
    inside = False
    for line in ir_text.splitlines():
        if line.startswith("define ") and "@main(" not in line:
            inside = True
        if inside:
            out.append(line)
        if inside and line.strip() == "}":
            break
    return "\n".join(out).strip()


def _clean_records(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Convert DataFrame rows into JSON-safe dicts (NaN -> None)."""
    records = df.where(pd.notnull(df), None).to_dict(orient="records")
    cleaned: List[Dict[str, Any]] = []
    for rec in records:
        row: Dict[str, Any] = {}
        for k, v in rec.items():
            if isinstance(v, float) and (v != v):
                row[k] = None
            else:
                row[k] = v
        cleaned.append(row)
    return cleaned


def main() -> None:
    cfg = json.loads(_read_text(REPO_ROOT / "config.json"))
    meta_o0 = json.loads(_read_text(REPO_ROOT / "results" / "ir_generation_metadata.json"))
    meta_o2 = json.loads(_read_text(REPO_ROOT / "results" / "ir_generation_metadata_O2.json"))
    val_o0 = json.loads(_read_text(REPO_ROOT / "results" / "parser_validation.json"))
    val_o2 = json.loads(_read_text(REPO_ROOT / "results" / "parser_validation_O2.json"))
    eval_report = json.loads(_read_text(REPO_ROOT / "results" / "model_evaluation_report.json"))
    exp_summary = json.loads(_read_text(REPO_ROOT / "results" / "experiment_summary.json"))
    ext_summary = json.loads(_read_text(REPO_ROOT / "experiments" / "results" / "extended_summary.json"))

    inst_o0 = pd.read_csv(REPO_ROOT / "instruction_features.csv")
    inst_o2 = pd.read_csv(REPO_ROOT / "results" / "instruction_features_O2.csv")
    inst_fn_o0 = pd.read_csv(REPO_ROOT / "results" / "instruction_features_by_function.csv")
    cfg_o0 = pd.read_csv(REPO_ROOT / "cfg_features.csv")
    cfg_o2 = pd.read_csv(REPO_ROOT / "results" / "cfg_features_O2.csv")
    hybrid_o0 = pd.read_csv(REPO_ROOT / "hybrid_features.csv")
    hybrid_o2 = pd.read_csv(REPO_ROOT / "results" / "hybrid_features_O2.csv")
    pairs_o0 = pd.read_csv(REPO_ROOT / "clone_pairs.csv")
    pairs_o2 = pd.read_csv(REPO_ROOT / "results" / "clone_pairs_O2.csv")
    loocv_df = pd.read_csv(REPO_ROOT / "model_comparison.csv")
    disj_df = pd.read_csv(REPO_ROOT / "results" / "program_disjoint_evaluation.csv")
    disj_folds = pd.read_csv(REPO_ROOT / "results" / "program_disjoint_fold_predictions.csv")
    ablation_df = pd.read_csv(REPO_ROOT / "results" / "ablation_feature_views.csv")
    all28_eval = pd.read_csv(REPO_ROOT / "results" / "all_28_pairs_model_eval.csv")
    feat_imp = pd.read_csv(REPO_ROOT / "results" / "feature_importances.csv")
    loocv_preds = pd.read_csv(REPO_ROOT / "results" / "cv_predictions_loocv.csv")

    ext_comp = pd.read_csv(REPO_ROOT / "experiments" / "results" / "extended_model_comparison.csv")
    ext_strict = pd.read_csv(REPO_ROOT / "experiments" / "results" / "extended_strict_unseen_family.csv")
    ext_inst_o0 = pd.read_csv(REPO_ROOT / "experiments" / "results" / "extended_instruction_features_O0.csv")
    ext_inst_o2 = pd.read_csv(REPO_ROOT / "experiments" / "results" / "extended_instruction_features_O2.csv")

    # Programs P1–P8 with real C source, -O0/-O2 IR, and CFG JSONs
    program_meta = {
        "P1": {"label": "Addition (Baseline)", "operation": "Addition", "cloneRole": "Reference", "coreFn": "add_numbers", "sampleOutput": "Sum = 24"},
        "P2": {"label": "Addition (Type-1)", "operation": "Addition", "cloneRole": "Type-1 clone of P1", "coreFn": "add_numbers", "sampleOutput": "Sum = 24"},
        "P3": {"label": "Multiplication (Baseline)", "operation": "Multiplication", "cloneRole": "Reference", "coreFn": "multiply_values", "sampleOutput": "Product = 63"},
        "P4": {"label": "Multiplication (Type-2)", "operation": "Multiplication", "cloneRole": "Type-2 clone of P3", "coreFn": "compute_product", "sampleOutput": "Result = 60"},
        "P5": {"label": "Subtraction (Baseline)", "operation": "Subtraction", "cloneRole": "Reference", "coreFn": "subtract_values", "sampleOutput": "Difference = 14"},
        "P6": {"label": "Subtraction (Type-2)", "operation": "Subtraction", "cloneRole": "Type-2 clone of P5", "coreFn": "find_difference", "sampleOutput": "Output = 23"},
        "P7": {"label": "Maximum (if-else)", "operation": "Maximum", "cloneRole": "Reference (diamond CFG)", "coreFn": "find_maximum", "sampleOutput": "Maximum = 32"},
        "P8": {"label": "Maximum (single if)", "operation": "Maximum", "cloneRole": "Type-3 clone of P7 (triangle CFG)", "coreFn": "get_larger", "sampleOutput": "Largest = 45"},
    }

    programs: List[Dict[str, Any]] = []
    for c_path in sorted((REPO_ROOT / "c_programs").glob("*.c")):
        pid = re.match(r"^(P\d+)", c_path.stem).group(1)
        ll_o0_path = REPO_ROOT / "llvm_ir" / f"{c_path.stem}.ll"
        ll_o2_path = REPO_ROOT / "llvm_ir" / "optimized_O2" / f"{c_path.stem}.ll"
        ir_o0_full = _read_text(ll_o0_path)
        ir_o2_full = _read_text(ll_o2_path)
        cfg_graph_o0 = json.loads(_read_text(REPO_ROOT / "results" / "cfg_graphs" / f"{pid}_cfg.json"))
        cfg_graph_o2 = json.loads(_read_text(REPO_ROOT / "results" / "cfg_graphs_O2" / f"{pid}_cfg.json"))

        programs.append({
            "id": pid,
            "cFile": c_path.name,
            "llFile": ll_o0_path.name,
            **program_meta[pid],
            "cSource": _read_text(c_path).strip(),
            "irO0Core": _extract_core_fn_ir(ir_o0_full),
            "irO0Module": _extract_ir_define_blocks(ir_o0_full),
            "irO2Core": _extract_core_fn_ir(ir_o2_full),
            "irO2Module": _extract_ir_define_blocks(ir_o2_full),
            "cfgO0": cfg_graph_o0,
            "cfgO2": cfg_graph_o2,
        })

    # Collision showcase from real extended benchmark (E10 max, E11 max, E12 max, E13 min, E16 abs_diff)
    collision_ids = [
        ("E10", "maximum", "if-else (icmp sgt)"),
        ("E11", "maximum", "single-if (icmp sgt)"),
        ("E12", "maximum", "ternary (icmp sge)"),
        ("E13", "minimum", "if-else (icmp slt)"),
        ("E16", "abs_diff", "if diff<0 negate"),
    ]
    collisions: List[Dict[str, Any]] = []
    for eid, fam, note in collision_ids:
        r0 = ext_inst_o0[ext_inst_o0["program_id"] == eid].iloc[0]
        r2 = ext_inst_o2[ext_inst_o2["program_id"] == eid].iloc[0]
        ll_o2 = next((REPO_ROOT / "experiments" / "extended_llvm_ir_O2").glob(f"{eid}_*.ll"))
        ll_o0 = next((REPO_ROOT / "experiments" / "extended_llvm_ir_O0").glob(f"{eid}_*.ll"))
        collisions.append({
            "id": eid,
            "family": fam,
            "note": note,
            "o0": {
                "sub": int(r0["sub"]),
                "icmp": int(r0["icmp"]),
                "br": int(r0["br"]),
                "call": int(r0["call"]),
                "ret": int(r0["ret"]),
                "total": int(r0["total_instructions"]),
                "coreIr": _extract_core_fn_ir(_read_text(ll_o0)),
            },
            "o2": {
                "sub": int(r2["sub"]),
                "icmp": int(r2["icmp"]),
                "br": int(r2["br"]),
                "call": int(r2["call"]),
                "ret": int(r2["ret"]),
                "total": int(r2["total_instructions"]),
                "coreIr": _extract_core_fn_ir(_read_text(ll_o2)),
            },
        })

    # Real Python snippets for the interactive 10-stage pipeline
    pipeline_snippets = {
        "generate_ir": _extract_snippet(REPO_ROOT / "generate_ir.py", 50, 74),
        "ir_parser": _extract_snippet(REPO_ROOT / "ir_parser.py", 279, 313),
        "instruction_features": _extract_snippet(REPO_ROOT / "instruction_features.py", 63, 86),
        "cfg_features": _extract_snippet(REPO_ROOT / "cfg_features.py", 35, 76),
        "combine_features": _extract_snippet(REPO_ROOT / "combine_features.py", 54, 73),
        "create_pairs": _extract_snippet(REPO_ROOT / "create_pairs.py", 36, 59),
        "train_model": _extract_snippet(REPO_ROOT / "train_model.py", 122, 160),
        "visualize_results": _extract_snippet(REPO_ROOT / "visualize_results.py", 48, 70),
        "main": _extract_snippet(REPO_ROOT / "main.py", 160, 195),
    }

    payload: Dict[str, Any] = {
        "meta": {
            "repoUrl": "https://github.com/rakshit-737/llvm-ir-code-clone-detection",
            "reportPdf": "24BYB1117_Rakshit_DA1_LLVM_Code_Clone_Detection_Project_Report.pdf",
            "author": "Rakshit Rameshbabu",
            "regNo": "24BYB1117",
            "institution": "Vellore Institute of Technology (VIT) Chennai",
            "course": "BCSE307L – Compiler Design Theory",
            "assignment": "Digital Assignment 1",
            "randomSeed": int(cfg["random_seed"]),
            "clangVersion": meta_o0["clang_version"],
            "pythonVersion": meta_o0["python_version"],
            "compilerFlagsO0": f"-std={meta_o0['c_standard']} -S -emit-llvm {meta_o0['opt_level']} " + " ".join(meta_o0["extra_flags"]),
            "compilerFlagsO2": f"-std={meta_o2['c_standard']} -S -emit-llvm {meta_o2['opt_level']} " + " ".join(meta_o2["extra_flags"]),
            "llvmliteVersion": exp_summary["environment"]["packages"]["llvmlite"],
            "sklearnVersion": exp_summary["environment"]["packages"]["scikit-learn"],
            "networkxVersion": exp_summary["environment"]["packages"]["networkx"],
            "pandasVersion": exp_summary["environment"]["packages"]["pandas"],
            "coreInstructions": cfg["features"]["core_instructions"],
            "extendedInstructions": cfg["features"]["extended_instructions"],
            "semanticInstructions": cfg["features"]["semantic_instructions"],
            "cfgMetrics": cfg["features"]["cfg_metrics"],
            "featureViews": eval_report["primary_dataset"]["feature_views"],
        },
        "parserValidation": {
            "o0": val_o0,
            "o2": val_o2,
        },
        "programs": programs,
        "features": {
            "instructionO0": _clean_records(inst_o0),
            "instructionO2": _clean_records(inst_o2),
            "instructionByFnO0": _clean_records(inst_fn_o0),
            "cfgO0": _clean_records(cfg_o0),
            "cfgO2": _clean_records(cfg_o2),
            "hybridO0": _clean_records(hybrid_o0),
            "hybridO2": _clean_records(hybrid_o2),
        },
        "pairs": {
            "o0": _clean_records(pairs_o0),
            "o2": _clean_records(pairs_o2),
        },
        "ml": {
            "loocv": _clean_records(loocv_df),
            "loocvPredictions": _clean_records(loocv_preds),
            "programDisjoint": _clean_records(disj_df),
            "programDisjointFolds": _clean_records(disj_folds),
            "ablation": _clean_records(ablation_df),
            "all28Diagnostic": _clean_records(all28_eval),
            "featureImportances": _clean_records(feat_imp),
            "methodologicalNote": eval_report["methodological_note"],
        },
        "extended": {
            "summary": ext_summary,
            "modelComparison": _clean_records(ext_comp),
            "strictUnseenFamily": _clean_records(ext_strict),
            "collisions": collisions,
        },
        "pipelineSnippets": pipeline_snippets,
        "irMetadata": {
            "o0": [{"cFile": f["c_file"], "bytes": f["size_bytes"], "lines": f["line_count"], "valid": f["syntax_valid"]} for f in meta_o0["files"]],
            "o2": [{"cFile": f["c_file"], "bytes": f["size_bytes"], "lines": f["line_count"], "valid": f["syntax_valid"]} for f in meta_o2["files"]],
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Exported {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes)")
    print(f"  Programs: {len(programs)} | Pairs: {len(pairs_o0)} | Collisions: {len(collisions)}")
    print(f"  Parser agreed O0={val_o0['all_parsers_agreed']} ({val_o0['num_files']}) | O2={val_o2['all_parsers_agreed']} ({val_o2['num_files']})")


if __name__ == "__main__":
    main()
