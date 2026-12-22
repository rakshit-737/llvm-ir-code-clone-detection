"""Control Flow Graph (CFG) feature extraction from LLVM textual IR (.ll) files.

Constructs a directed CFG for every defined LLVM function using NetworkX,
verifies every edge directly against the basic block's LLVM terminator
instruction, and computes structural graph metrics aggregated per program
(plus per-function breakdowns for the core non-main computation function).

Produces:
    - ``cfg_features.csv`` (primary deliverable)
    - ``results/cfg_features_by_function.csv`` (per-function metrics)
    - ``results/cfg_graphs/<program_id>.json`` (serialized CFG topology for plots)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx
import pandas as pd

from ir_parser import IRFunction, parse_llvm_ir_file
from utils import (
    ensure_dir,
    extract_program_id,
    load_config,
    natural_sort_key,
    resolve_path,
    setup_logger,
    write_json,
)


def build_function_cfg(func: IRFunction) -> Tuple[nx.DiGraph, Dict[str, Any]]:
    """Build and verify a NetworkX DiGraph representing one LLVM function's CFG."""
    graph = nx.DiGraph()
    block_names = {bb.name for bb in func.blocks}

    cond_branches = 0
    uncond_branches = 0
    return_blocks = 0
    unresolved_targets: List[str] = []

    for bb in func.blocks:
        graph.add_node(
            bb.name,
            num_instructions=len(bb.instructions),
            terminator=bb.terminator.opcode if bb.terminator else "none",
        )

    for bb in func.blocks:
        term = bb.terminator
        if term is None:
            continue

        if term.opcode == "ret":
            return_blocks += 1
        if term.is_conditional_branch:
            cond_branches += 1
        elif term.is_unconditional_branch:
            uncond_branches += 1

        # Add unique directed edges corresponding to terminator label targets
        # (Deduplicating preserves simple directed graph semantics; parallel edges
        #  such as `br i1 %c, label %L, label %L` are recorded separately.)
        unique_targets = list(dict.fromkeys(term.branch_targets))
        for tgt in unique_targets:
            if tgt in block_names:
                graph.add_edge(bb.name, tgt, opcode=term.opcode)
            else:
                unresolved_targets.append(f"{bb.name}->{tgt}")

        # Verify that recorded out-degree matches unique valid terminator targets
        valid_unique = [t for t in unique_targets if t in block_names]
        if graph.out_degree(bb.name) != len(valid_unique):
            raise AssertionError(
                f"CFG validation failed in {func.name}:{bb.name}: "
                f"out_degree={graph.out_degree(bb.name)} != targets={len(valid_unique)}"
            )

    if unresolved_targets:
        raise AssertionError(
            f"Unresolved CFG branch targets in function {func.name}: {unresolved_targets}"
        )

    n = graph.number_of_nodes()
    e = graph.number_of_edges()
    # Directed simple graph density: E / (N * (N - 1)) when N > 1, else 0.0
    density = float(e) / float(n * (n - 1)) if n > 1 else 0.0
    out_degrees = [d for _, d in graph.out_degree()]
    in_degrees = [d for _, d in graph.in_degree()]
    # McCabe cyclomatic complexity for a single connected component: M = E - N + 2
    cyclomatic = e - n + 2 if n > 0 else 0

    meta = {
        "function_name": func.name,
        "num_basic_blocks": n,
        "num_cfg_edges": e,
        "num_conditional_branches": cond_branches,
        "num_unconditional_branches": uncond_branches,
        "num_return_blocks": return_blocks,
        "total_predecessors": sum(in_degrees),
        "total_successors": sum(out_degrees),
        "cfg_density": round(density, 6),
        "max_out_degree": max(out_degrees) if out_degrees else 0,
        "max_in_degree": max(in_degrees) if in_degrees else 0,
        "cyclomatic_complexity": cyclomatic,
        "entry_block": func.blocks[0].name if func.blocks else None,
        "nodes": [
            {
                "id": node,
                "num_instructions": graph.nodes[node]["num_instructions"],
                "terminator": graph.nodes[node]["terminator"],
            }
            for node in graph.nodes
        ],
        "edges": [
            {"source": u, "target": v, "opcode": graph.edges[u, v]["opcode"]}
            for u, v in graph.edges
        ],
    }

    # Handshaking lemma verification for directed graphs
    if meta["total_predecessors"] != e or meta["total_successors"] != e:
        raise AssertionError(f"CFG degree sum mismatch in {func.name}.")

    return graph, meta


def extract_cfg_features(
    ir_dir: Path,
    out_csv: Path,
    by_function_csv: Optional[Path] = None,
    graphs_dir: Optional[Path] = None,
    logger=None,
) -> pd.DataFrame:
    """Extract program-level and per-function CFG structural features."""
    if logger is None:
        logger = setup_logger("cfg_features")

    ll_files = sorted(ir_dir.glob("*.ll"), key=natural_sort_key)
    if not ll_files:
        raise FileNotFoundError(f"No .ll files found in {ir_dir}. Run generate_ir.py first.")

    if graphs_dir is not None:
        ensure_dir(graphs_dir)

    rows: List[Dict[str, Any]] = []
    fn_rows: List[Dict[str, Any]] = []

    for ll_file in ll_files:
        module = parse_llvm_ir_file(ll_file, prefer_llvmlite=True)
        program_id = extract_program_id(ll_file.name)

        func_metas: List[Dict[str, Any]] = []
        for fn in module.functions:
            _, meta = build_function_cfg(fn)
            meta["program_id"] = program_id
            meta["is_main"] = int(fn.name == "main")
            func_metas.append(meta)

            fn_rows.append(
                {
                    k: v
                    for k, v in meta.items()
                    if k not in {"nodes", "edges", "entry_block"}
                }
            )

        num_funcs = len(func_metas)
        total_blocks = sum(m["num_basic_blocks"] for m in func_metas)
        total_edges = sum(m["num_cfg_edges"] for m in func_metas)
        total_cond = sum(m["num_conditional_branches"] for m in func_metas)
        total_uncond = sum(m["num_unconditional_branches"] for m in func_metas)
        total_ret_blocks = sum(m["num_return_blocks"] for m in func_metas)
        total_preds = sum(m["total_predecessors"] for m in func_metas)
        total_succs = sum(m["total_successors"] for m in func_metas)
        avg_blocks = float(total_blocks) / float(num_funcs) if num_funcs > 0 else 0.0
        # Program-level intra-procedural CFG density: sum of possible intra-fn directed edges
        possible_edges = sum(
            m["num_basic_blocks"] * (m["num_basic_blocks"] - 1) for m in func_metas
        )
        cfg_density = float(total_edges) / float(possible_edges) if possible_edges > 0 else 0.0
        max_out = max((m["max_out_degree"] for m in func_metas), default=0)
        max_in = max((m["max_in_degree"] for m in func_metas), default=0)
        # McCabe cyclomatic complexity across P disconnected function CFGs: M = E - N + 2P
        cyclomatic = total_edges - total_blocks + 2 * num_funcs if num_funcs > 0 else 0

        core_metas = [m for m in func_metas if m["function_name"] != "main"]
        core_blocks = sum(m["num_basic_blocks"] for m in core_metas)
        core_edges = sum(m["num_cfg_edges"] for m in core_metas)
        core_cyclomatic = (
            core_edges - core_blocks + 2 * len(core_metas) if core_metas else 0
        )

        row: Dict[str, Any] = {
            "program_id": program_id,
            "file_name": ll_file.name,
            "num_functions": int(num_funcs),
            "num_basic_blocks": int(total_blocks),
            "num_cfg_edges": int(total_edges),
            "num_conditional_branches": int(total_cond),
            "num_unconditional_branches": int(total_uncond),
            "num_return_blocks": int(total_ret_blocks),
            "total_predecessors": int(total_preds),
            "total_successors": int(total_succs),
            "avg_blocks_per_function": round(avg_blocks, 4),
            "cfg_density": round(cfg_density, 6),
            "max_out_degree": int(max_out),
            "max_in_degree": int(max_in),
            "cyclomatic_complexity": int(cyclomatic),
            "core_fn_basic_blocks": int(core_blocks),
            "core_fn_cfg_edges": int(core_edges),
            "core_fn_cyclomatic": int(core_cyclomatic),
        }
        rows.append(row)

        if graphs_dir is not None:
            write_json(
                {
                    "program_id": program_id,
                    "file_name": ll_file.name,
                    "functions": func_metas,
                },
                graphs_dir / f"{program_id}_cfg.json",
            )

        logger.info(
            "  [OK] %s: funcs=%d, blocks=%d (core=%d), edges=%d (core=%d), cond_br=%d, uncond_br=%d, density=%.4f, M=%d",
            program_id,
            num_funcs,
            total_blocks,
            core_blocks,
            total_edges,
            core_edges,
            total_cond,
            total_uncond,
            cfg_density,
            cyclomatic,
        )

    df = pd.DataFrame(rows)
    ensure_dir(out_csv.parent)
    df.to_csv(out_csv, index=False)
    logger.info("Saved CFG features (%d rows x %d cols) to %s", len(df), len(df.columns), out_csv)

    if by_function_csv is not None:
        fn_df = pd.DataFrame(fn_rows)
        ensure_dir(by_function_csv.parent)
        fn_df.to_csv(by_function_csv, index=False)
        logger.info("Saved per-function CFG features to %s", by_function_csv)

    return df


def run_from_config(config_path: Optional[str] = None) -> Tuple[pd.DataFrame, Optional[pd.DataFrame]]:
    """Run CFG feature extraction using config.json."""
    cfg = load_config(config_path)
    paths = cfg["paths"]
    results_dir = resolve_path(paths["results_dir"])
    logger = setup_logger("cfg_features", log_file=resolve_path(paths["logs_dir"]) / "pipeline.log")

    df = extract_cfg_features(
        ir_dir=resolve_path(paths["llvm_ir_dir"]),
        out_csv=resolve_path(paths["cfg_features_csv"]),
        by_function_csv=results_dir / "cfg_features_by_function.csv",
        graphs_dir=results_dir / "cfg_graphs",
        logger=logger,
    )

    opt_dir = resolve_path(paths["optimized_ir_dir"])
    opt_df = None
    if opt_dir.exists() and list(opt_dir.glob("*.ll")):
        opt_df = extract_cfg_features(
            ir_dir=opt_dir,
            out_csv=results_dir / "cfg_features_O2.csv",
            by_function_csv=results_dir / "cfg_features_by_function_O2.csv",
            graphs_dir=results_dir / "cfg_graphs_O2",
            logger=logger,
        )

    return df, opt_df


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract CFG structural features from LLVM IR files.")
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
