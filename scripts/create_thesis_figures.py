#!/usr/bin/env python3
"""Create the English-language statistical figures used in the BRUVs thesis."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "thesis_figures"
FIGURE_SCALE = 1.0
FONT_SCALE = 1.0
SITES = ["milimani", "utumbi", "nursery"]
SITE_LABELS = {
    "milimani": "Milimani",
    "utumbi": "Utumbi",
    "nursery": "Chole Nursery",
}
SITE_COLORS = {
    "milimani": "#4C78A8",
    "utumbi": "#B279A2",
    "nursery": "#F28E2B",
}
CLASS_COLORS = {"algae": "#009E73", "fish": "#0072B2"}
BAIT_ORDER = [
    "control",
    "mackerel",
    "ulva_salad",
    "ulva_gutweed",
    "sargassum",
    "fischmix",
    "algae_strings",
    "algaemix",
]
BAIT_LABELS = {
    "control": "Control",
    "mackerel": "Mackerel",
    "ulva_salad": "Sea\nlettuce",
    "ulva_gutweed": "Gut\nWeed",
    "sargassum": "Sargassum",
    "fischmix": "Fish\nMix",
    "algae_strings": "Algae\nStrings",
    "algaemix": "Algae\nMix",
}
BAIT_COLORS = {
    "mackerel": "#1F77B4",
    "fischmix": "#2F4B7C",
    "sargassum": "#F28E2B",
    "ulva_gutweed": "#76B7B2",
    "ulva_salad": "#B279A2",
    "algae_strings": "#8F63B8",
    "algaemix": "#9C755F",
    "control": "#9D9D9D",
}
BAIT_CLASSES = {
    "control": "control",
    "mackerel": "fish",
    "fischmix": "fish",
    "sargassum": "algae",
    "ulva_gutweed": "algae",
    "ulva_salad": "algae",
    "algae_strings": "algae",
    "algaemix": "algae",
}
CLASS_COLORS_WITH_CONTROL = {
    "control": "#8A8A8A",
    "fish": "#0072B2",
    "algae": "#009E73",
}
OVERVIEW_BAITS = [
    "control",
    "mackerel",
    "fischmix",
    "sargassum",
    "ulva_salad",
    "ulva_gutweed",
    "algae_strings",
    "algaemix",
]
OVERVIEW_BAIT_LABELS = {
    "control": "Control",
    "mackerel": "Mackerel",
    "fischmix": "Fish\nMix",
    "sargassum": "Sargassum",
    "ulva_salad": "Sea\nlettuce",
    "ulva_gutweed": "Gut\nWeed",
    "algae_strings": "Algae\nStrings",
    "algaemix": "Algae\nMix",
}
FAMILIES = [
    ("siganidae", "Rabbitfishes (Siganidae)"),
    ("acanthuridae", "Surgeonfishes (Acanthuridae)"),
    ("scaridae", "Parrotfishes (Scaridae)"),
    ("blenniidae", "Blennies (Blenniidae)"),
]

sys.path.insert(0, str(ROOT / "scripts"))
from herbivore_feeding_responsiveness_cut47min import load_all_videos  # noqa: E402


def _style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": _font_size(9),
            "axes.titlesize": _font_size(10),
            "axes.labelsize": _font_size(9),
            "xtick.labelsize": _font_size(8),
            "ytick.labelsize": _font_size(8),
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def _font_size(size: float) -> float:
    return size * FONT_SCALE


def _figure_size(width: float, height: float) -> tuple[float, float]:
    return width * FIGURE_SCALE, height * FIGURE_SCALE


def _p_label(p: float) -> str:
    return f"{p:.3g}"


def plot_data_coverage() -> None:
    data = pd.read_csv(ROOT / "results" / "interested_feeding" / "interested_feeding_video_level.csv")
    counts = (
        data.groupby(["standort", "koeder"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=SITES, columns=OVERVIEW_BAITS, fill_value=0)
    )
    if int(counts.to_numpy().sum()) != 46:
        raise ValueError("Expected 46 unique BRUVs videos in the data-coverage overview")

    fig, ax = plt.subplots(figsize=_figure_size(13.0, 3.7))
    y_positions = list(reversed(range(len(SITES))))
    for y, site in zip(y_positions, SITES):
        site_total = int(counts.loc[site].sum())
        for x, bait in enumerate(OVERVIEW_BAITS):
            n = int(counts.loc[site, bait])
            if n:
                ax.scatter(
                    x,
                    y,
                    s=95 + 62 * n,
                    color=CLASS_COLORS_WITH_CONTROL[BAIT_CLASSES[bait]],
                    edgecolor="white",
                    linewidth=1.1,
                    zorder=3,
                )
                ax.text(x, y, str(n), ha="center", va="center", color="white", fontsize=_font_size(8), fontweight="bold", zorder=4)
            else:
                ax.text(x, y, "–", ha="center", va="center", color="#C4C4C4", fontsize=_font_size(11))
        ax.text(len(OVERVIEW_BAITS) - 0.12, y, f"n = {site_total}", ha="left", va="center", fontsize=_font_size(9), fontweight="bold")

    ax.set_xlim(-0.55, len(OVERVIEW_BAITS) + 0.55)
    ax.set_ylim(-0.6, len(SITES) - 0.4)
    ax.set_yticks(y_positions, [SITE_LABELS[site] for site in SITES])
    ax.set_xticks(range(len(OVERVIEW_BAITS)), [OVERVIEW_BAIT_LABELS[bait] for bait in OVERVIEW_BAITS])
    ax.tick_params(axis="x", length=0, pad=8)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#EAEAEA", linewidth=0.7)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.set_title("Sampling coverage across sites and bait treatments", loc="left", fontweight="bold", pad=14)
    ax.legend(
        handles=[
            Patch(facecolor=CLASS_COLORS_WITH_CONTROL[key], label=label)
            for key, label in [("control", "Control"), ("fish", "Fish-based"), ("algae", "Macroalgal")]
        ],
        frameon=False,
        ncol=3,
        loc="upper right",
        bbox_to_anchor=(1, 1.19),
    )
    fig.text(0.01, 0.01, "Each circle is a deployed treatment; the number inside is the video count. Circle size also scales with n.", fontsize=_font_size(8), color="#555555")
    fig.tight_layout(rect=(0, 0.07, 1, 0.98))
    fig.savefig(OUT / "figure10_data_coverage.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_behavior_overview() -> None:
    data = pd.read_csv(ROOT / "results" / "interested_feeding" / "interested_feeding_video_level.csv")
    data["bait_class"] = data["koeder"].map(BAIT_CLASSES)
    if data["bait_class"].isna().any():
        raise ValueError("Unmapped bait treatment in behavioural overview")

    panels = [
        ("total_feeding_events", "Feeding events per video"),
        ("total_interested_events", "Interested events per video"),
    ]
    groups = ["control", "algae", "fish"]
    group_labels = {"control": "Control", "algae": "Macroalgal", "fish": "Fish-based"}
    rng = np.random.default_rng(20261217)
    fig, axes = plt.subplots(2, 3, figsize=_figure_size(13.2, 6.8), squeeze=False, sharey="row")

    for row, (metric, ylabel) in enumerate(panels):
        max_value = float(data[metric].max())
        upper = max(3.0, max_value * 1.18)
        for col, site in enumerate(SITES):
            ax = axes[row, col]
            site_data = data[data["standort"] == site]
            tick_labels = []
            for x, group in enumerate(groups):
                values = site_data.loc[site_data["bait_class"] == group, metric].astype(float).to_numpy()
                tick_labels.append(f"{group_labels[group]}\nn={len(values)}")
                jitter = rng.uniform(-0.12, 0.12, size=len(values))
                if len(values):
                    ax.scatter(
                        x + jitter,
                        values,
                        s=34,
                        color=CLASS_COLORS_WITH_CONTROL[group],
                        alpha=0.86,
                        edgecolor="white",
                        linewidth=0.6,
                        zorder=3,
                    )
                    ax.hlines(float(np.median(values)), x - 0.19, x + 0.19, color="#222222", linewidth=1.5, zorder=4)
            ax.set_title(SITE_LABELS[site], color=SITE_COLORS[site], fontweight="bold")
            ax.set_xticks(range(len(groups)), tick_labels)
            ax.tick_params(axis="x", labelsize=_font_size(7), length=0, pad=6)
            ax.set_xlim(-0.5, len(groups) - 0.5)
            ax.set_ylim(-0.5, upper)
            ax.grid(axis="y", color="#E6E6E6", linewidth=0.7)
            if col == 0:
                ax.set_ylabel(ylabel)
            else:
                ax.set_ylabel("")
                ax.tick_params(axis="y", labelleft=False)

    fig.text(
        0.5,
        0.01,
        "Each point is one video; black bars show medians. Bait types are pooled into classes; controls remain separate. No inferential tests are shown.",
        ha="center",
        fontsize=_font_size(8),
        color="#555555",
    )
    fig.tight_layout(rect=(0, 0.045, 1, 1), h_pad=1.25, w_pad=0.8)
    fig.savefig(OUT / "figure11_behaviour_overview.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_herbivore_profile() -> None:
    data = pd.read_csv(ROOT / "results" / "herbivore_analysis" / "herbivore_maxn_by_family.csv")
    summary = (
        data.groupby(["family", "site", "koeder_type"])["maxn"]
        .agg(median="median", n="size")
    )
    matrix = np.zeros((len(FAMILIES), len(SITES) * 2), dtype=float)
    counts = np.zeros_like(matrix, dtype=int)
    for row, (family, _) in enumerate(FAMILIES):
        for site_index, site in enumerate(SITES):
            for bait_index, bait_type in enumerate(["algae", "fish"]):
                col = site_index * 2 + bait_index
                result = summary.loc[(family, site, bait_type)]
                matrix[row, col] = float(result["median"])
                counts[row, col] = int(result["n"])
    if np.isnan(matrix).any() or np.any(counts == 0):
        raise ValueError("Expected observations for every herbivore family, site, and bait class")

    fig, ax = plt.subplots(figsize=_figure_size(12.8, 4.4))
    image = ax.imshow(matrix, cmap="YlGnBu", vmin=0, vmax=float(matrix.max()), aspect="auto")
    family_labels = [label.replace(" (", "\n(") for _, label in FAMILIES]
    tick_labels = [
        f"{SITE_LABELS[site]}\n{bait.title()}"
        for site in SITES
        for bait in ["algae", "fish"]
    ]
    ax.set_yticks(range(len(FAMILIES)), family_labels)
    ax.set_xticks(range(len(tick_labels)), tick_labels)
    ax.tick_params(axis="both", length=0, pad=8)
    ax.set_title("Median herbivore-family MaxN across sites and pooled bait classes", loc="left", fontweight="bold", pad=14)
    for boundary in [1.5, 3.5]:
        ax.axvline(boundary, color="white", linewidth=2.2)
    threshold = float(matrix.max()) * 0.52
    for row in range(matrix.shape[0]):
        for col in range(matrix.shape[1]):
            value = matrix[row, col]
            label = f"{value:g}\nn={counts[row, col]}"
            ax.text(
                col,
                row,
                label,
                ha="center",
                va="center",
                color="white" if value >= threshold else "#24313B",
                fontsize=_font_size(8),
                fontweight="bold",
            )
    colorbar = fig.colorbar(image, ax=ax, fraction=0.025, pad=0.025)
    colorbar.set_label("Median MaxN per video")
    fig.text(0.01, 0.01, "Cells show the median MaxN and number of videos for each a priori herbivore family.", fontsize=_font_size(8), color="#555555")
    fig.tight_layout(rect=(0, 0.06, 0.94, 1))
    fig.savefig(OUT / "figure12_herbivore_profile.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_community_tests() -> None:
    permanova = {}
    for site in SITES:
        path = ROOT / "results" / "artenvergleich_köder" / site / f"{site}_composition_permanova_global.csv"
        permanova[site] = float(pd.read_csv(path).iloc[0]["p_value"])

    dispersion = pd.read_csv(ROOT / "results" / "composition_robustness" / "permdisp_site_anova.csv")
    dispersion_p = dispersion.set_index("standort")["p_value"].to_dict()
    dispersion_q = dispersion.set_index("standort")["q_value_bh"].to_dict()

    fig, axes = plt.subplots(1, 2, figsize=_figure_size(12.8, 4.0), sharey=True)
    panels = [
        ("PERMANOVA", permanova, "Raw p-value"),
        ("PERMDISP", dispersion_p, "Raw p-value"),
    ]
    for ax, (title, values, _) in zip(axes, panels):
        ax.axhline(-np.log10(0.05), color="#666666", linestyle="--", linewidth=1)
        for x, site in enumerate(SITES):
            p = float(values[site])
            y = -np.log10(p)
            ax.scatter(x, y, s=76, color=SITE_COLORS[site], edgecolor="white", linewidth=0.8, zorder=3)
            label = f"p = {_p_label(p)}"
            if title == "PERMDISP":
                label += f"\nqBH = {_p_label(float(dispersion_q[site]))}"
            ax.annotate(label, (x, y), xytext=(0, 9), textcoords="offset points", ha="center", va="bottom", fontsize=_font_size(8))
        ax.set_title(title, fontweight="bold")
        ax.set_xticks(range(len(SITES)), [SITE_LABELS[s] for s in SITES])
        ax.set_ylabel(r"$-\log_{10}(p)$")
        ax.grid(axis="y", color="#E6E6E6", linewidth=0.7)
        ax.set_ylim(0, 3.8)
    axes[0].text(
        0.02,
        0.96,
        "Dashed line: p = 0.05",
        transform=axes[0].transAxes,
        va="top",
        fontsize=_font_size(8),
        color="#555555",
    )
    fig.tight_layout()
    fig.savefig(OUT / "figure13_community_test_evidence.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_herbivore_maxn() -> None:
    data = pd.read_csv(ROOT / "results" / "herbivore_analysis" / "herbivore_maxn_by_family.csv")
    tests = pd.read_csv(ROOT / "results" / "herbivore_analysis" / "herbivore_maxn_apriori_test.csv")
    site_ns = (
        tests.groupby("site")[["algae_n_videos", "fish_n_videos"]]
        .first()
        .to_dict(orient="index")
    )
    rng = np.random.default_rng(20261214)
    fig, axes = plt.subplots(4, 3, figsize=_figure_size(13.2, 8.4), squeeze=False)

    for row, (family, family_label) in enumerate(FAMILIES):
        for col, site in enumerate(SITES):
            ax = axes[row, col]
            subset = data[(data["site"] == site) & (data["family"] == family)]
            for x, bait_type in enumerate(["algae", "fish"]):
                values = subset.loc[subset["koeder_type"] == bait_type, "maxn"].astype(float).to_numpy()
                jitter = rng.uniform(-0.11, 0.11, size=len(values))
                ax.scatter(
                    x + jitter,
                    values,
                    s=28,
                    color=CLASS_COLORS[bait_type],
                    alpha=0.82,
                    edgecolor="white",
                    linewidth=0.5,
                    zorder=3,
                )
                if len(values):
                    median = float(np.median(values))
                    ax.hlines(median, x - 0.18, x + 0.18, color="#222222", linewidth=1.5, zorder=4)
            max_value = float(subset["maxn"].max()) if not subset.empty else 0.0
            ax.set_ylim(-0.5, max(1.0, max_value * 1.2 + 0.5))
            ax.set_xlim(-0.45, 1.45)
            ax.set_xticks(
                [0, 1],
                [
                    f"Algae\nn={int(site_ns[site]['algae_n_videos'])}",
                    f"Fish\nn={int(site_ns[site]['fish_n_videos'])}",
                ],
            )
            ax.grid(axis="y", color="#E6E6E6", linewidth=0.6)
            if col == 0:
                family_name = family_label.rsplit("(", 1)[-1].rstrip(")")
                ax.set_ylabel(family_name, fontsize=_font_size(9))
            else:
                ax.set_ylabel("")
                ax.tick_params(axis="y", labelleft=False)
            if row == 0:
                ax.set_title(SITE_LABELS[site], color=SITE_COLORS[site], fontweight="bold")
            if site == "nursery" and family == "acanthuridae":
                ax.text(
                    0.98,
                    0.95,
                    "Holm p = 0.028",
                    transform=ax.transAxes,
                    ha="right",
                    va="top",
                    fontsize=_font_size(8),
                    fontweight="bold",
                )
    fig.tight_layout(h_pad=1.0, w_pad=0.8)
    fig.savefig(OUT / "figure14_herbivore_maxn.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_feeding_rate() -> None:
    rows = []
    for site in SITES:
        videos = load_all_videos(site)
        if videos.empty:
            continue
        videos = videos[videos["koeder"].isin(["mackerel", "fischmix", "sargassum", "ulva_salad", "ulva_gutweed", "algaemix", "algae_strings"])].copy()
        videos["bait_type"] = videos["koeder"].map(
            {
                "mackerel": "fish",
                "fischmix": "fish",
                "sargassum": "algae",
                "ulva_salad": "algae",
                "ulva_gutweed": "algae",
                "algaemix": "algae",
                "algae_strings": "algae",
            }
        )
        videos["rate"] = videos["feeding_count"] / videos["total_herbivore_entries"]
        rows.extend(videos.assign(site=site).to_dict("records"))
    data = pd.DataFrame(rows)
    summary = pd.read_csv(ROOT / "results" / "herbivore_analysis" / "herbivore_feeding_responsiveness.csv").set_index("site")
    rng = np.random.default_rng(20261215)
    fig, axes = plt.subplots(1, 3, figsize=_figure_size(13.2, 4.2), sharey=True)

    for ax, site in zip(axes, SITES):
        subset = data[data["site"] == site]
        for x, bait_type in enumerate(["algae", "fish"]):
            values = subset.loc[subset["bait_type"] == bait_type, "rate"].astype(float).to_numpy()
            jitter = rng.uniform(-0.11, 0.11, size=len(values))
            ax.scatter(
                x + jitter,
                values,
                s=42,
                color=CLASS_COLORS[bait_type],
                alpha=0.85,
                edgecolor="white",
                linewidth=0.6,
                zorder=3,
            )
            if len(values):
                ax.scatter(
                    x,
                    float(np.mean(values)),
                    marker="D",
                    s=40,
                    color="#222222",
                    edgecolor="white",
                    linewidth=0.5,
                    zorder=4,
                )
        result = summary.loc[site]
        ax.set_title(SITE_LABELS[site], color=SITE_COLORS[site], fontweight="bold")
        ax.set_xticks(
            [0, 1],
            [
                f"Algae\nn={int(result['algae_videos'])}",
                f"Fish\nn={int(result['fish_videos'])}",
            ],
        )
        ax.set_xlim(-0.5, 1.5)
        ax.set_ylim(-0.01, 0.26)
        ax.text(
            0.98,
            0.96,
            f"Holm p = {float(result['p_value_holm']):.3f}",
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=_font_size(8),
        )
        ax.grid(axis="y", color="#E6E6E6", linewidth=0.7)
    axes[0].set_ylabel("Feeding annotations / herbivore entries")
    fig.tight_layout()
    fig.savefig(OUT / "figure15_herbivore_feeding_rate.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_behavior_events() -> None:
    data = pd.read_csv(ROOT / "results" / "interested_feeding" / "interested_feeding_video_level.csv")
    summary = pd.read_csv(ROOT / "results" / "interested_feeding" / "interested_feeding_site_summary.csv").set_index("standort")
    rng = np.random.default_rng(20261216)
    flags = [
        ("total_feeding_events", "Feeding"),
        ("total_interested_events", "Interested"),
    ]
    fig, axes = plt.subplots(3, 2, figsize=_figure_size(13.4, 9.0), squeeze=False)

    for row, site in enumerate(SITES):
        site_data = data[data["standort"] == site]
        for col, (metric, label) in enumerate(flags):
            ax = axes[row, col]
            baits = [bait for bait in BAIT_ORDER if bait in set(site_data["koeder"])]
            for x, bait in enumerate(baits):
                values = site_data.loc[site_data["koeder"] == bait, metric].astype(float).to_numpy()
                jitter = rng.uniform(-0.12, 0.12, size=len(values))
                ax.scatter(
                    x + jitter,
                    values,
                    s=28,
                    color=BAIT_COLORS[bait],
                    alpha=0.82,
                    edgecolor="white",
                    linewidth=0.5,
                    zorder=3,
                )
                if len(values):
                    ax.hlines(float(np.median(values)), x - 0.17, x + 0.17, color="#222222", linewidth=1.2, zorder=4)
            p_col = "feeding_total_events_p" if metric == "total_feeding_events" else "interested_total_events_p"
            p = float(summary.loc[site, p_col])
            upper = max(3.0, float(site_data[metric].max()) * 1.25)
            ax.set_ylim(-0.5, upper)
            ax.text(
                0.02,
                0.96,
                f"Global Kruskal-Wallis p = {_p_label(p)}",
                transform=ax.transAxes,
                ha="left",
                va="top",
                fontsize=_font_size(8),
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 2},
            )
            ax.set_xticks(range(len(baits)), [BAIT_LABELS[b] for b in baits])
            ax.tick_params(axis="x", labelsize=_font_size(7))
            ax.set_xlim(-0.5, len(baits) - 0.5)
            ax.set_ylim(bottom=-0.5)
            ax.grid(axis="y", color="#E6E6E6", linewidth=0.6)
            if col == 0:
                ax.set_ylabel(f"{SITE_LABELS[site]}\nEvents per video")
            else:
                ax.set_ylabel("")
            if row == 0:
                ax.set_title(label, fontweight="bold")
    fig.text(
        0.5,
        0.005,
        "Points are videos; black bars show medians. Raw global p-values are not adjusted across sites or behaviours.",
        ha="center",
        fontsize=_font_size(8),
        color="#555555",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1), h_pad=1.5)
    fig.savefig(OUT / "figure16_feeding_vs_interested.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    global FIGURE_SCALE, FONT_SCALE, OUT

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("A", "B"))
    args = parser.parse_args()
    if args.variant:
        FIGURE_SCALE, FONT_SCALE = {
            "A": (0.70, 1.40),
            "B": (0.63, 1.65),
        }[args.variant]
        OUT = OUT / "readable_versions" / f"version_{args.variant.lower()}"

    OUT.mkdir(parents=True, exist_ok=True)
    _style()
    plot_data_coverage()
    plot_behavior_overview()
    plot_herbivore_profile()
    plot_community_tests()
    plot_herbivore_maxn()
    plot_feeding_rate()
    plot_behavior_events()
    print(f"Created thesis figures in {OUT}")


if __name__ == "__main__":
    main()
