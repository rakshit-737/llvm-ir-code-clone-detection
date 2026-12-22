"""Publication-quality visualization suite for LLVM IR Code Clone Detection.

Generates all figures strictly from actual CSV/JSON pipeline artifacts — zero
fabricated values. Saves ``model_performance.png`` at the project root (as
specified by BCSE307L DA1.docx) and the full figure suite in ``results/figures/``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from utils import ensure_dir, load_config, resolve_path, setup_logger

# Consistent, high-contrast academic color palette (colorblind-friendly)
PALETTE = {
    "navy": "#1B365D",
    "teal": "#008080",
    "blue": "#2E6F9E",
    "sky": "#6BAED6",
    "coral": "#D95F02",
    "amber": "#E6AB02",
    "green": "#2A9D8F",
    "crimson": "#C0392B",
    "slate": "#5C6B73",
    "light_gray": "#F0F3F5",
    "border": "#CBD5E1",
}

OP_COLORS = [
    "#1B365D",
    "#2E6F9E",
    "#008080",
    "#E6AB02",
    "#D95F02",
    "#7570B3",
    "#2A9D8F",
    "#C0392B",
    "#636363",
    "#8C564B",
]


def configure_style() -> None:
    """Apply consistent publication typography and spacing."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.titlesize": 12.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.5,
            "axes.labelweight": "bold",
            "axes.edgecolor": "#94A3B8",
            "axes.linewidth": 0.9,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "legend.fontsize": 9.0,
            "figure.facecolor": "white",
            "axes.facecolor": "#FAFBFD",
            "grid.color": "#E2E8F0",
            "grid.linewidth": 0.7,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.18,
        }
    )


def _short_model_name(name: str) -> str:
    return (
        name.replace("Logistic Regression", "Log. Reg.")
        .replace("Gradient Boosting", "Grad. Boost")
        .replace("Decision Tree", "Dec. Tree")
        .replace("Random Forest", "Rand. Forest")
    )


def plot_instruction_comparison(inst_df: pd.DataFrame, out_path: Path) -> None:
    """Fig 1: Semantic & core LLVM instruction counts across P1–P8."""
    semantic_ops = ["add", "sub", "mul", "icmp", "br", "ret"]
    memory_ops = ["alloca", "load", "store", "call"]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"width_ratios": [1.1, 1.0]})

    x = np.arange(len(inst_df))
    labels = inst_df["program_id"].tolist()

    # Panel A: Semantic & control instructions
    width = 0.13
    for i, op in enumerate(semantic_ops):
        vals = inst_df[op].to_numpy()
        offset = (i - (len(semantic_ops) - 1) / 2) * width
        bars = axes[0].bar(x + offset, vals, width=width, label=op, color=OP_COLORS[i], edgecolor="white", linewidth=0.5)
        for b, v in zip(bars, vals):
            if v > 0:
                axes[0].text(b.get_x() + b.get_width() / 2, v + 0.06, f"{int(v)}", ha="center", va="bottom", fontsize=7.2, color="#1E293B")

    axes[0].set_title("(a) Semantic & Control-Flow Opcodes (-O0 IR)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels)
    axes[0].set_ylabel("Instruction Count")
    axes[0].set_ylim(0, max(3.6, inst_df[semantic_ops].to_numpy().max() + 0.8))
    axes[0].legend(title="LLVM Opcode", ncol=3, loc="upper left", frameon=True)

    # Panel B: Memory & call instructions (stacked bar + total line)
    bottom = np.zeros(len(inst_df))
    mem_colors = [PALETTE["navy"], PALETTE["blue"], PALETTE["teal"], PALETTE["amber"]]
    for op, col in zip(memory_ops, mem_colors):
        vals = inst_df[op].to_numpy()
        axes[1].bar(x, vals, width=0.58, bottom=bottom, label=op, color=col, edgecolor="white", linewidth=0.6)
        for xi, b_val, v in zip(x, bottom, vals):
            if v >= 2:
                axes[1].text(xi, b_val + v / 2, f"{int(v)}", ha="center", va="center", fontsize=8.0, color="white", fontweight="bold")
        bottom += vals

    for xi, tot in zip(x, bottom):
        axes[1].text(xi, tot + 0.35, f"{int(tot)}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])

    axes[1].set_title("(b) Memory & Call Instructions (-O0 IR)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels)
    axes[1].set_ylabel("Stacked Instruction Count")
    axes[1].set_ylim(0, bottom.max() + 3.5)
    axes[1].legend(title="LLVM Opcode", ncol=2, loc="upper left", frameon=True)

    fig.suptitle(
        "LLVM IR Instruction Frequency Comparison Across Programs P1–P8 (Clang -O0)",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    fig.savefig(out_path)
    plt.close(fig)


def plot_instruction_heatmap(inst_df: pd.DataFrame, out_path: Path) -> None:
    """Fig 2: Heatmap of raw counts and normalized frequencies across P1–P8."""
    core_ops = ["add", "sub", "mul", "load", "store", "alloca", "icmp", "br", "ret", "call"]
    freq_cols = [f"freq_{op}" for op in core_ops]

    raw_mat = inst_df.set_index("program_id")[core_ops]
    freq_mat = inst_df.set_index("program_id")[freq_cols].copy()
    freq_mat.columns = core_ops

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    sns.heatmap(
        raw_mat,
        annot=True,
        fmt="d",
        cmap="YlGnBu",
        linewidths=0.6,
        linecolor="white",
        cbar_kws={"label": "Raw Count"},
        ax=axes[0],
    )
    axes[0].set_title("(a) Raw Core Instruction Counts")
    axes[0].set_xlabel("LLVM Opcode")
    axes[0].set_ylabel("Program")

    sns.heatmap(
        freq_mat * 100.0,
        annot=True,
        fmt=".1f",
        cmap="PuBuGn",
        linewidths=0.6,
        linecolor="white",
        annot_kws={"size": 8.0},
        cbar_kws={"label": "Share of Total Instructions (%)"},
        ax=axes[1],
    )
    axes[1].set_title("(b) Normalized Instruction Frequency (%)")
    axes[1].set_xlabel("LLVM Opcode")
    axes[1].set_ylabel("")

    fig.suptitle(
        "Instruction Distribution Matrix Across Benchmark Programs (Clang -O0 IR)",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    fig.savefig(out_path)
    plt.close(fig)


def _draw_cfg_diagram(ax, title: str, blocks: List[tuple], edges: List[tuple], node_color: str) -> None:
    """Render a clean annotated CFG schematic inside a Matplotlib Axes."""
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(title, fontsize=10.8, fontweight="bold", pad=6)

    pos_map = {}
    for name, x, y, sublabel in blocks:
        pos_map[name] = (x, y)
        box = mpatches.FancyBboxPatch(
            (x - 1.55, y - 0.85),
            3.1,
            1.7,
            boxstyle="round,pad=0.18,rounding_size=0.35",
            facecolor=node_color,
            edgecolor=PALETTE["navy"],
            linewidth=1.5,
        )
        ax.add_patch(box)
        ax.text(x, y + 0.18, name, ha="center", va="center", fontsize=9.0, fontweight="bold", color=PALETTE["navy"])
        ax.text(x, y - 0.34, sublabel, ha="center", va="center", fontsize=7.6, color="#334155")

    for src, dst, lbl, rad, lpos in edges:
        x1, y1 = pos_map[src]
        x2, y2 = pos_map[dst]
        ax.annotate(
            "",
            xy=(x2, y2 + 0.92 if y2 < y1 else y2 - 0.92),
            xytext=(x1, y1 - 0.92 if y2 < y1 else y1 + 0.92),
            arrowprops=dict(
                arrowstyle="-|>,head_width=0.35,head_length=0.55",
                color=PALETTE["slate"],
                lw=1.4,
                connectionstyle=f"arc3,rad={rad}",
            ),
        )
        if lbl:
            mx, my = lpos
            ax.text(
                mx,
                my,
                lbl,
                ha="center",
                va="center",
                fontsize=7.8,
                color=PALETTE["coral"],
                fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85),
            )


def plot_cfg_comparison(cfg_df: pd.DataFrame, out_path: Path) -> None:
    """Fig 3: CFG structural metrics across P1–P8 plus actual core-function topologies."""
    fig = plt.figure(figsize=(14, 8.2))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1.0], hspace=0.42, wspace=0.28)

    # Top row spans all 3 columns: structural metric bar chart
    ax_bar = fig.add_subplot(gs[0, :])
    metrics = [
        ("num_basic_blocks", "Basic Blocks"),
        ("num_cfg_edges", "CFG Edges"),
        ("num_conditional_branches", "Cond. Branches"),
        ("num_unconditional_branches", "Uncond. Branches"),
        ("cyclomatic_complexity", "Cyclomatic M"),
    ]
    x = np.arange(len(cfg_df))
    w = 0.155
    colors = [PALETTE["navy"], PALETTE["blue"], PALETTE["coral"], PALETTE["amber"], PALETTE["teal"]]
    for i, (col, label) in enumerate(metrics):
        vals = cfg_df[col].to_numpy()
        offset = (i - (len(metrics) - 1) / 2) * w
        bars = ax_bar.bar(x + offset, vals, width=w, label=label, color=colors[i], edgecolor="white", linewidth=0.5)
        for b, v in zip(bars, vals):
            ax_bar.text(b.get_x() + b.get_width() / 2, v + 0.08, f"{int(v)}", ha="center", va="bottom", fontsize=7.5)

    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels(cfg_df["program_id"].tolist())
    ax_bar.set_ylabel("Count / Complexity")
    ax_bar.set_ylim(0, cfg_df[[m[0] for m in metrics]].to_numpy().max() + 1.4)
    ax_bar.set_title("(a) Program-Level Control Flow Graph (CFG) Structural Metrics — Clang -O0 IR")
    ax_bar.legend(ncol=5, loc="upper left", frameon=True)

    # Bottom row: actual CFG diagrams for P1-P6 core fn, P7 core fn, P8 core fn
    ax_c1 = fig.add_subplot(gs[1, 0])
    _draw_cfg_diagram(
        ax_c1,
        "(b) P1–P6 Core Fn (-O0): Linear CFG\n(N=1 block, E=0 edges, M=1)",
        [("entry", 5.0, 5.0, "alloca/load/op/ret")],
        [],
        "#E6F2F8",
    )

    ax_c2 = fig.add_subplot(gs[1, 1])
    _draw_cfg_diagram(
        ax_c2,
        "(c) P7 find_maximum (-O0): Diamond CFG\n(N=4 blocks, E=4 edges, M=2)",
        [
            ("entry", 5.0, 8.2, "icmp sgt; br i1"),
            ("if.then", 2.1, 4.9, "store first; br"),
            ("if.else", 7.9, 4.9, "store second; br"),
            ("if.end", 5.0, 1.6, "load max; ret"),
        ],
        [
            ("entry", "if.then", "T", 0.0, (2.75, 6.75)),
            ("entry", "if.else", "F", 0.0, (7.25, 6.75)),
            ("if.then", "if.end", "", 0.0, (0, 0)),
            ("if.else", "if.end", "", 0.0, (0, 0)),
        ],
        "#FDF2E9",
    )

    ax_c3 = fig.add_subplot(gs[1, 2])
    _draw_cfg_diagram(
        ax_c3,
        "(d) P8 get_larger (-O0): Triangle CFG\n(N=3 blocks, E=3 edges, M=2)",
        [
            ("entry", 5.0, 8.2, "best=a; icmp; br i1"),
            ("if.then", 2.2, 4.9, "best=b; br"),
            ("if.end", 5.0, 1.6, "load best; ret"),
        ],
        [
            ("entry", "if.then", "T", 0.0, (2.85, 6.75)),
            ("entry", "if.end", "F", -0.25, (6.72, 4.90)),
            ("if.then", "if.end", "", 0.0, (0, 0)),
        ],
        "#E8F6F3",
    )

    fig.suptitle(
        "Control Flow Graph Analysis and Type-3 Structural Divergence (P7 vs P8)",
        fontsize=14.2,
        fontweight="bold",
        y=0.98,
    )
    fig.savefig(out_path)
    plt.close(fig)


def plot_feature_correlation(hybrid_df: pd.DataFrame, out_path: Path) -> None:
    """Fig 4: Lower-triangle correlation heatmap of non-constant hybrid features."""
    candidate_cols = [
        "add",
        "sub",
        "mul",
        "alloca",
        "load",
        "store",
        "icmp",
        "br",
        "total_instructions",
        "num_basic_blocks",
        "num_cfg_edges",
        "num_conditional_branches",
        "num_unconditional_branches",
        "cfg_density",
        "cyclomatic_complexity",
        "arithmetic_ratio",
        "memory_ratio",
        "control_ratio",
    ]
    cols = [c for c in candidate_cols if c in hybrid_df.columns and hybrid_df[c].std() > 0]
    corr = hybrid_df[cols].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))

    short_labels = [
        c.replace("total_instructions", "total_inst")
        .replace("num_basic_blocks", "basic_blocks")
        .replace("num_cfg_edges", "cfg_edges")
        .replace("num_conditional_branches", "cond_br")
        .replace("num_unconditional_branches", "uncond_br")
        .replace("cyclomatic_complexity", "cyclomatic_M")
        .replace("arithmetic_ratio", "arith_ratio")
        .replace("control_ratio", "ctrl_ratio")
        for c in cols
    ]

    fig, ax = plt.subplots(figsize=(10.5, 8.6))
    sns.heatmap(
        corr,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        vmin=-1,
        vmax=1,
        center=0,
        square=True,
        linewidths=0.5,
        annot_kws={"size": 7.8},
        xticklabels=short_labels,
        yticklabels=short_labels,
        cbar_kws={"shrink": 0.8, "label": "Pearson Correlation (r)"},
        ax=ax,
    )
    ax.set_title("Feature Correlation Matrix Across P1–P8 (Non-Constant Hybrid Features, -O0 IR)", pad=12)
    plt.xticks(rotation=38, ha="right")
    plt.yticks(rotation=0)
    fig.savefig(out_path)
    plt.close(fig)


def plot_clone_vs_nonclone_similarity(pairs_df: pd.DataFrame, out_path: Path) -> None:
    """Fig 5: Pairwise similarity & distance comparison for all 8 DA1 pairs."""
    pair_labels = [
        f"{r.program_a}–{r.program_b}\n({r.clone_type})" for r in pairs_df.itertuples()
    ]
    colors = [PALETTE["green"] if y == 1 else PALETTE["crimson"] for y in pairs_df["label"]]

    metrics = [
        ("cosine_sim_semantic", "(a) Semantic Cosine Similarity (Higher = Closer)", (0, 1.15)),
        ("jaccard_sim_semantic", "(b) Semantic Opcode Jaccard Similarity (Higher = Closer)", (0, 1.15)),
        ("cfg_structural_similarity", "(c) CFG Structural Similarity (Higher = Closer)", (0, 1.15)),
        ("euclidean_dist_instructions", "(d) Raw Core Instruction Euclidean Distance (Lower = Closer)", None),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 8.6))
    for ax, (col, title, ylim) in zip(axes.flat, metrics):
        vals = pairs_df[col].to_numpy()
        bars = ax.bar(np.arange(len(vals)), vals, color=colors, width=0.64, edgecolor="white", linewidth=0.7)
        max_v = max(vals) if len(vals) else 1.0
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + (0.025 if ylim else max_v * 0.03), f"{v:.3f}", ha="center", va="bottom", fontsize=8.3, fontweight="bold")
        ax.set_xticks(np.arange(len(vals)))
        ax.set_xticklabels(pair_labels, fontsize=8.2)
        ax.set_title(title, fontsize=11.0)
        if ylim:
            ax.set_ylim(*ylim)
        else:
            ax.set_ylim(0, max(1.0, max_v * 1.24))

    legend_handles = [
        mpatches.Patch(color=PALETTE["green"], label="Clone Pair (label = 1)"),
        mpatches.Patch(color=PALETTE["crimson"], label="Non-Clone Pair (label = 0)"),
    ]
    fig.legend(handles=legend_handles, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.96), frameon=True)
    fig.suptitle(
        "Clone vs. Non-Clone Pairwise Similarity & Distance Analysis (8 DA1 Benchmark Pairs)",
        fontsize=14.0,
        fontweight="bold",
        y=1.01,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out_path)
    plt.close(fig)


def plot_model_performance_primary(loocv_df: pd.DataFrame, out_path: Path) -> None:
    """Primary deliverable: model_performance.png (LOOCV metrics across all classifiers)."""
    models = [_short_model_name(m) for m in loocv_df["model"]]
    x = np.arange(len(models))
    w = 0.19

    fig, ax = plt.subplots(figsize=(13.6, 5.8))
    series = [
        ("accuracy", "Accuracy", PALETTE["navy"]),
        ("precision", "Precision", PALETTE["blue"]),
        ("recall", "Recall", PALETTE["green"]),
        ("f1_score", "F1-Score", PALETTE["coral"]),
    ]
    w = 0.20
    for i, (col, label, color) in enumerate(series):
        vals = loocv_df[col].to_numpy(dtype=float)
        offset = (i - 1.5) * w
        bars = ax.bar(x + offset, vals, width=w * 0.92, label=label, color=color, edgecolor="white", linewidth=0.5)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=7.0, rotation=90)

    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=9.8)
    ax.set_ylabel("Score")
    ax.set_ylim(0, 1.24)
    ax.axhline(0.5, color="#94A3B8", linestyle="--", linewidth=1.0, label="Random Baseline (0.50)")
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.005), frameon=True)
    ax.set_title(
        "Classifier Performance Comparison — LOOCV on 8 DA1 Benchmark Pairs (Exploratory)",
        fontsize=13.0,
        fontweight="bold",
        pad=28,
    )
    fig.text(
        0.5,
        -0.02,
        "Note: N = 8 pairs (4 clones, 4 non-clones); 1 misclassification = ±12.5% accuracy. "
        "StandardScaler fit inside each CV fold. Interpret strictly as exploratory.",
        ha="center",
        fontsize=8.8,
        style="italic",
        color="#475569",
    )
    fig.savefig(out_path)
    plt.close(fig)


def plot_model_protocol_and_ablation(
    loocv_df: pd.DataFrame,
    disjoint_df: pd.DataFrame,
    ablation_df: pd.DataFrame,
    out_path: Path,
) -> None:
    """Fig 6: LOOCV vs Program-Disjoint Holdout and Feature-View Ablation."""
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.4), gridspec_kw={"width_ratios": [1.0, 1.15]})

    # Panel A: LOOCV vs Program-Disjoint Accuracy
    models = [_short_model_name(m) for m in loocv_df["model"]]
    x = np.arange(len(models))
    w = 0.34
    b1 = axes[0].bar(x - w / 2, loocv_df["accuracy"], width=w, color=PALETTE["navy"], label="LOOCV (N=8 pairs)")
    b2 = axes[0].bar(x + w / 2, disjoint_df["accuracy"], width=w, color=PALETTE["coral"], label="Program-Disjoint 4-Fold")
    for bars in (b1, b2):
        for b in bars:
            v = b.get_height()
            axes[0].text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", va="bottom", fontsize=7.6)
    axes[0].axhline(0.5, color="#94A3B8", linestyle="--", linewidth=0.9)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(models, rotation=22, ha="right")
    axes[0].set_ylabel("Accuracy")
    axes[0].set_ylim(0, 1.25)
    axes[0].set_title("(a) Validation Protocol Comparison (Accuracy)")
    axes[0].legend(loc="upper center", ncol=2, frameon=True, fontsize=8.4)

    # Panel B: Feature-View Ablation (F1-Score across Instruction, CFG, Hybrid)
    view_order = ["instruction_only", "cfg_only", "hybrid"]
    view_labels = {"instruction_only": "Instruction-Only", "cfg_only": "CFG-Only", "hybrid": "Hybrid (Inst + CFG)"}
    view_colors = [PALETTE["blue"], PALETTE["amber"], PALETTE["teal"]]
    w2 = 0.25
    for i, view in enumerate(view_order):
        sub = ablation_df[ablation_df["feature_view"] == view].set_index("model").loc[loocv_df["model"]]
        vals = sub["f1_score"].to_numpy(dtype=float)
        bars = axes[1].bar(x + (i - 1) * w2, vals, width=w2, color=view_colors[i], label=view_labels[view])
        for b, v in zip(bars, vals):
            axes[1].text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=6.8, rotation=90)
    axes[1].axhline(0.5, color="#94A3B8", linestyle="--", linewidth=0.9)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(models, rotation=22, ha="right")
    axes[1].set_ylabel("F1-Score (LOOCV)")
    axes[1].set_ylim(0, 1.32)
    axes[1].set_title("(b) Feature-View Ablation Study (LOOCV F1-Score)")
    axes[1].legend(loc="upper center", ncol=3, frameon=True, fontsize=8.2)

    fig.suptitle(
        "Evaluation Rigor: Leakage-Free Validation & Feature-View Ablation (Clang -O0 IR)",
        fontsize=13.8,
        fontweight="bold",
        y=1.02,
    )
    fig.savefig(out_path)
    plt.close(fig)


def plot_confusion_matrices(loocv_df: pd.DataFrame, out_path: Path) -> None:
    """Fig 7: Grid of LOOCV confusion matrices for all classifiers."""
    n_models = len(loocv_df)
    cols = 4
    rows = int(np.ceil(n_models / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(13.2, 3.4 * rows))
    axes_flat = axes.flat

    for idx, row in loocv_df.iterrows():
        ax = axes_flat[idx]
        cm = np.array([[int(row["tn"]), int(row["fp"])], [int(row["fn"]), int(row["tp"])]])
        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap="Blues",
            vmin=0,
            vmax=4,
            cbar=False,
            square=True,
            linewidths=1.0,
            linecolor="white",
            annot_kws={"size": 14, "weight": "bold"},
            xticklabels=["Pred 0\n(Non-clone)", "Pred 1\n(Clone)"],
            yticklabels=["True 0", "True 1"],
            ax=ax,
        )
        ax.set_title(f"{row['model']}\nAcc={row['accuracy']:.2f}, F1={row['f1_score']:.2f}", fontsize=10.0)

    for j in range(n_models, rows * cols):
        axes_flat[j].axis("off")

    fig.suptitle(
        "LOOCV Confusion Matrices — Primary 8 DA1 Benchmark Pairs (4 Clones, 4 Non-Clones)",
        fontsize=13.6,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def plot_roc_curves(eval_report: Dict[str, Any], out_path: Path) -> None:
    """Fig 8: Exploratory LOOCV ROC curves with explicit N=8 caveat."""
    roc_data = eval_report.get("roc_curves_loocv", {})
    fig, ax = plt.subplots(figsize=(8.6, 6.4))

    colors = [
        PALETTE["navy"],
        PALETTE["coral"],
        PALETTE["green"],
        PALETTE["blue"],
        PALETTE["amber"],
        "#7570B3",
        PALETTE["crimson"],
    ]
    linestyles = ["-", "--", "-.", ":", "-", "--", "-."]
    for i, (name, info) in enumerate(roc_data.items()):
        auc = info.get("auc")
        lbl = f"{name} (AUC = {auc:.3f})" if auc is not None else name
        # Tiny vertical jitter avoided; use distinct line styles & widths for overlapping curves
        ax.plot(
            info["fpr"],
            info["tpr"],
            label=lbl,
            color=colors[i % len(colors)],
            linestyle=linestyles[i % len(linestyles)],
            linewidth=2.1,
            alpha=0.92,
        )

    ax.plot([0, 1], [0, 1], color="#64748B", linestyle=":", linewidth=1.3, label="Random Chance (AUC = 0.500)")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.05)
    ax.set_xlabel("False Positive Rate (FPR)")
    ax.set_ylabel("True Positive Rate (TPR / Recall)")
    ax.set_title("Exploratory LOOCV ROC Curves (N = 8 DA1 Benchmark Pairs)", pad=10)
    ax.legend(loc="lower right", frameon=True, fontsize=8.8)
    fig.text(
        0.5,
        -0.02,
        "Caution: With only 4 positive and 4 negative pairs, ROC curves are coarse step functions\n"
        "and serve purely as exploratory diagnostics rather than statistically powered benchmarks.",
        ha="center",
        fontsize=8.6,
        style="italic",
        color="#475569",
    )
    fig.savefig(out_path)
    plt.close(fig)


def plot_feature_importance(imp_df: pd.DataFrame, out_path: Path) -> None:
    """Fig 9: Random Forest importance and Logistic Regression standardized coefficients."""
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.4))

    rf = imp_df[imp_df["model"] == "Random Forest"].sort_values("value", ascending=True)
    if not rf.empty:
        axes[0].barh(rf["feature"], rf["value"], color=PALETTE["teal"], edgecolor="white")
        for i, v in enumerate(rf["value"]):
            axes[0].text(v + 0.004, i, f"{v:.3f}", va="center", fontsize=8.2)
        axes[0].set_xlim(0, max(0.05, rf["value"].max() * 1.2))
    axes[0].set_title("(a) Random Forest Gini Importance (Exploratory, N=8)")
    axes[0].set_xlabel("Mean Decrease in Impurity")

    lr = imp_df[imp_df["model"] == "Logistic Regression"].sort_values("abs_value", ascending=True)
    if not lr.empty:
        bar_cols = [PALETTE["green"] if v >= 0 else PALETTE["crimson"] for v in lr["value"]]
        axes[1].barh(lr["feature"], lr["value"], color=bar_cols, edgecolor="white")
        axes[1].axvline(0, color="#334155", linewidth=0.9)
        span = max(0.1, lr["abs_value"].max() * 1.28)
        axes[1].set_xlim(-span, span)
        for i, v in enumerate(lr["value"]):
            ha = "left" if v >= 0 else "right"
            off = span * 0.02 if v >= 0 else -span * 0.02
            axes[1].text(v + off, i, f"{v:+.3f}", va="center", ha=ha, fontsize=8.0)
    axes[1].set_title("(b) Logistic Regression Standardized Weights (N=8)")
    axes[1].set_xlabel("Coefficient (+ favors Clone, − favors Non-Clone)")

    fig.suptitle(
        "Exploratory Feature Importance & Linear Weight Analysis (Fit on Full Primary Dataset)",
        fontsize=13.4,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def plot_o0_vs_o2_impact(hyb_o0: pd.DataFrame, hyb_o2: pd.DataFrame, out_path: Path) -> None:
    """Fig 10: How Clang -O2 optimization transforms IR size and basic block counts."""
    progs = hyb_o0["program_id"].tolist()
    x = np.arange(len(progs))
    w = 0.36

    fig, axes = plt.subplots(1, 2, figsize=(13.4, 5.0))

    b1 = axes[0].bar(x - w / 2, hyb_o0["total_instructions"], width=w, label="Clang -O0 (Unoptimized)", color=PALETTE["navy"])
    b2 = axes[0].bar(x + w / 2, hyb_o2["total_instructions"], width=w, label="Clang -O2 (Optimized)", color=PALETTE["teal"])
    for bars in (b1, b2):
        for b in bars:
            v = b.get_height()
            axes[0].text(b.get_x() + b.get_width() / 2, v + 0.4, f"{int(v)}", ha="center", va="bottom", fontsize=8.0)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(progs)
    axes[0].set_ylabel("Total LLVM Instructions")
    axes[0].set_ylim(0, hyb_o0["total_instructions"].max() + 5)
    axes[0].set_title("(a) Total LLVM Instructions: -O0 vs. -O2")
    axes[0].legend(frameon=True)

    b3 = axes[1].bar(x - w / 2, hyb_o0["num_basic_blocks"], width=w, label="Clang -O0 (Unoptimized)", color=PALETTE["coral"])
    b4 = axes[1].bar(x + w / 2, hyb_o2["num_basic_blocks"], width=w, label="Clang -O2 (Optimized)", color=PALETTE["amber"])
    for bars in (b3, b4):
        for b in bars:
            v = b.get_height()
            axes[1].text(b.get_x() + b.get_width() / 2, v + 0.08, f"{int(v)}", ha="center", va="bottom", fontsize=8.0)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(progs)
    axes[1].set_ylabel("Total Basic Blocks")
    axes[1].set_ylim(0, hyb_o0["num_basic_blocks"].max() + 1.2)
    axes[1].set_title("(b) Basic Block Count: -O0 vs. -O2\n(P7/P8 Canonicalized to @llvm.smax.i32)", fontsize=11.0)
    axes[1].legend(frameon=True)

    fig.suptitle(
        "Compiler Optimization Impact: Clang -O0 vs. -O2 IR Canonicalization",
        fontsize=13.8,
        fontweight="bold",
        y=1.02,
    )
    fig.savefig(out_path)
    plt.close(fig)


def plot_pipeline_architecture(out_path: Path) -> None:
    """Fig 12: Clean end-to-end system architecture flowchart."""
    fig, ax = plt.subplots(figsize=(13.5, 4.8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    stages = [
        (1.05, 3.3, "1. C Programs", "P1–P8 (.c)\nType-1, 2, 3 &\nNon-clones", "#EBF3FA"),
        (3.35, 3.3, "2. Clang Frontend", "-S -emit-llvm\n-O0 (primary)\n-O2 (optional)", "#E6F4F1"),
        (5.65, 3.3, "3. LLVM IR (.ll)", "SSA form,\nllvmlite + textual\ncross-validation", "#FEF6E6"),
        (7.95, 4.05, "4a. Instruction\nFeatures", "27 opcodes +\nnormalized freqs\n(instruction_features.csv)", "#EBF3FA"),
        (7.95, 2.25, "4b. CFG Features", "NetworkX DiGraph\nBlocks, edges, M\n(cfg_features.csv)", "#E8F6F3"),
        (10.35, 3.15, "5. Hybrid + Pairs", "Merge CSVs ->\n8 DA1 pairs,\nCos/Jac/L2/L1", "#FDF2E9"),
        (12.68, 3.15, "6. ML & Reports", "7 Classifiers,\nLOOCV & Disjoint,\nPlots + DOCX/PDF", "#EFEBF7"),
    ]

    for cx, cy, title, sub, col in stages:
        h = 1.48 if "4" in title else 1.85
        box = mpatches.FancyBboxPatch(
            (cx - 0.92, cy - h / 2),
            1.84,
            h,
            boxstyle="round,pad=0.06,rounding_size=0.16",
            facecolor=col,
            edgecolor=PALETTE["navy"],
            linewidth=1.5,
        )
        ax.add_patch(box)
        ax.text(cx, cy + h * 0.22, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=PALETTE["navy"])
        ax.text(cx, cy - h * 0.20, sub, ha="center", va="center", fontsize=7.2, color="#334155")

    arrow_kw = dict(arrowstyle="-|>,head_width=0.28,head_length=0.45", color=PALETTE["navy"], lw=1.6)
    ax.annotate("", xy=(2.40, 3.3), xytext=(2.00, 3.3), arrowprops=arrow_kw)
    ax.annotate("", xy=(4.70, 3.3), xytext=(4.30, 3.3), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.00, 4.05), xytext=(6.60, 3.55), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.00, 2.25), xytext=(6.60, 3.05), arrowprops=arrow_kw)
    ax.annotate("", xy=(9.40, 3.45), xytext=(8.90, 4.05), arrowprops=arrow_kw)
    ax.annotate("", xy=(9.40, 2.85), xytext=(8.90, 2.25), arrowprops=arrow_kw)
    ax.annotate("", xy=(11.72, 3.15), xytext=(11.30, 3.15), arrowprops=arrow_kw)

    # Bottom governance bar
    gov = mpatches.FancyBboxPatch(
        (0.15, 0.35),
        13.70,
        0.72,
        boxstyle="round,pad=0.05,rounding_size=0.12",
        facecolor="#F8FAFC",
        edgecolor=PALETTE["border"],
        linewidth=1.1,
    )
    ax.add_patch(gov)
    ax.text(
        7.00,
        0.71,
        "End-to-End Orchestration: python main.py --all   |   Config: config.json (seed = 42)   |   "
        "Validation: In-fold StandardScaler, LOOCV, Program-Disjoint 4-Fold, Parser Cross-Check",
        ha="center",
        va="center",
        fontsize=6.9,
        color="#334155",
        fontweight="bold",
    )

    ax.set_title(
        "System Architecture: LLVM IR-Based Code Clone Detection Pipeline",
        fontsize=13.5,
        fontweight="bold",
        y=1.01,
    )
    fig.savefig(out_path)
    plt.close(fig)


def plot_extended_benchmark(ext_dir: Path, out_path: Path) -> bool:
    """Fig 11: Plot extended synthetic benchmark GroupKFold vs StratifiedKFold if available."""
    summary_csv = ext_dir / "extended_model_comparison.csv"
    if not summary_csv.exists():
        return False
    edf = pd.read_csv(summary_csv)
    protocols = edf["protocol"].unique().tolist()
    models = [_short_model_name(m) for m in edf[edf["protocol"] == protocols[0]]["model"]]

    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.2))
    x = np.arange(len(models))
    colors = [PALETTE["teal"], PALETTE["navy"], PALETTE["coral"], PALETTE["amber"]]
    w = 0.8 / max(1, len(protocols))

    for idx, metric in enumerate(["f1_score", "roc_auc"]):
        ax = axes[idx]
        for pi, proto in enumerate(protocols):
            sub = edf[edf["protocol"] == proto]
            vals = sub[metric].fillna(0.0).to_numpy(dtype=float)
            offset = (pi - (len(protocols) - 1) / 2) * w
            bars = ax.bar(x + offset, vals, width=w, label=proto, color=colors[pi % len(colors)], edgecolor="white")
            for b, v in zip(bars, vals):
                ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", va="bottom", fontsize=6.8, rotation=90)
        ax.set_xticks(x)
        ax.set_xticklabels(models, rotation=22, ha="right")
        ax.set_ylim(0, 1.24)
        ax.set_ylabel("F1-Score" if idx == 0 else "ROC-AUC")
        ax.set_title("(a) F1-Score Across Protocols" if idx == 0 else "(b) ROC-AUC Across Protocols")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.945), frameon=True, fontsize=8.8)
    fig.suptitle(
        "Supplementary Extended Controlled Synthetic Benchmark (24 Programs, 8 Families, 276 Pairs)",
        fontsize=13.2,
        fontweight="bold",
        y=1.01,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.90])
    fig.savefig(out_path)
    plt.close(fig)
    return True


def run_from_config(config_path: Optional[str] = None) -> List[Path]:
    """Generate all project figures from actual CSV/JSON results."""
    configure_style()
    cfg = load_config(config_path)
    paths = cfg["paths"]
    results_dir = resolve_path(paths["results_dir"])
    figs_dir = resolve_path(paths["figures_dir"])
    ensure_dir(figs_dir)
    logger = setup_logger("visualize_results", log_file=resolve_path(paths["logs_dir"]) / "pipeline.log")

    inst_df = pd.read_csv(resolve_path(paths["instruction_features_csv"]))
    cfg_df = pd.read_csv(resolve_path(paths["cfg_features_csv"]))
    hybrid_df = pd.read_csv(resolve_path(paths["hybrid_features_csv"]))
    pairs_df = pd.read_csv(resolve_path(paths["clone_pairs_csv"]))
    loocv_df = pd.read_csv(resolve_path(paths["model_comparison_csv"]))
    disjoint_df = pd.read_csv(results_dir / "program_disjoint_evaluation.csv")
    ablation_df = pd.read_csv(results_dir / "ablation_feature_views.csv")
    imp_df = pd.read_csv(results_dir / "feature_importances.csv")
    with (results_dir / "model_evaluation_report.json").open("r", encoding="utf-8") as f:
        eval_report = json.load(f)

    generated: List[Path] = []

    jobs = [
        ("fig01_instruction_frequency_comparison.png", lambda p: plot_instruction_comparison(inst_df, p)),
        ("fig02_instruction_distribution_heatmap.png", lambda p: plot_instruction_heatmap(inst_df, p)),
        ("fig03_cfg_structural_comparison.png", lambda p: plot_cfg_comparison(cfg_df, p)),
        ("fig04_feature_correlation_heatmap.png", lambda p: plot_feature_correlation(hybrid_df, p)),
        ("fig05_clone_vs_nonclone_similarity.png", lambda p: plot_clone_vs_nonclone_similarity(pairs_df, p)),
        ("fig06_model_performance_comparison.png", lambda p: plot_model_protocol_and_ablation(loocv_df, disjoint_df, ablation_df, p)),
        ("fig07_confusion_matrices.png", lambda p: plot_confusion_matrices(loocv_df, p)),
        ("fig08_roc_curves.png", lambda p: plot_roc_curves(eval_report, p)),
        ("fig09_feature_importance.png", lambda p: plot_feature_importance(imp_df, p)),
        ("fig12_pipeline_architecture.png", lambda p: plot_pipeline_architecture(p)),
    ]

    for fname, fn in jobs:
        out_path = figs_dir / fname
        fn(out_path)
        generated.append(out_path)
        logger.info("  [OK] Generated %s", out_path.name)

    # Primary root deliverable required by DA1.docx
    primary_png = resolve_path(paths["model_performance_png"])
    plot_model_performance_primary(loocv_df, primary_png)
    generated.append(primary_png)
    logger.info("  [OK] Generated %s (primary DA1 deliverable)", primary_png.name)

    # Optional -O0 vs -O2 optimization comparison figure
    hyb_o2_path = results_dir / "hybrid_features_O2.csv"
    if hyb_o2_path.exists():
        hyb_o2 = pd.read_csv(hyb_o2_path)
        p_o2 = figs_dir / "fig10_o0_vs_o2_optimization_impact.png"
        plot_o0_vs_o2_impact(hybrid_df, hyb_o2, p_o2)
        generated.append(p_o2)
        logger.info("  [OK] Generated %s", p_o2.name)

    # Optional extended synthetic benchmark figure
    ext_dir = resolve_path(paths["experiments_dir"]) / "results"
    p_ext = figs_dir / "fig11_extended_benchmark_results.png"
    if plot_extended_benchmark(ext_dir, p_ext):
        generated.append(p_ext)
        logger.info("  [OK] Generated %s", p_ext.name)

    logger.info("Visualization complete: %d figure(s) generated.", len(generated))
    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate publication-quality project visualizations.")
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
