"""Render a bloom-date chart for a state in the style of the hand-drawn original."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle


# Seasonal palette: deep blue (winter) -> violet/magenta (spring) -> pink (summer)
# -> orange (late summer) -> red/burgundy (fall). Mirrors the hand-drawn original.
SEASON_CMAP = LinearSegmentedColormap.from_list(
    "season",
    [
        (0.00, "#3a4a8a"),  # Jan  - deep indigo
        (0.10, "#2e5a96"),  # Feb  - steel blue
        (0.20, "#5b4a9c"),  # Mar  - blue-violet
        (0.30, "#8c3da0"),  # Apr  - violet
        (0.40, "#b03088"),  # May  - magenta-rose
        (0.50, "#c83870"),  # Jun  - pink
        (0.60, "#d24060"),  # Jul  - rose-red
        (0.70, "#d86550"),  # Aug  - coral
        (0.80, "#c85838"),  # Sep  - orange
        (0.90, "#9c2818"),  # Oct  - red
        (1.00, "#5a1a1a"),  # Nov/Dec - burgundy
    ],
)

# Cumulative average days at month boundaries / 7 -> week-of-year boundary.
MONTH_BOUNDARIES = [0, 4.43, 8.43, 12.86, 17.00, 21.57, 25.86, 30.29, 34.71, 39.00, 43.43, 47.71, 52.00]
MONTH_LABELS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
BG_COLOR = "#fbf7ea"  # warm off-white, like the field notebook page
GRID_GREEN = "#9bc26f"
DIVIDER_GREEN = "#2e6f2e"


def render_state(
    state_name: str,
    species_data: list[dict[str, Any]],
    output_path: str | Path,
) -> None:
    """Write a bloom-date chart PNG for one state.

    `species_data` is a list ordered top-to-bottom on the chart. Each entry must
    contain: common_name, scientific_name, count, bloom_mask (length 52 booleans).
    """
    species = [sp for sp in species_data if any(sp["bloom_mask"])]
    n = len(species)
    if n == 0:
        return

    fig_w = 16.0
    fig_h = max(6.0, 2.0 + n * 0.22)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=140)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    header_y = n + 0.2
    header_h = 0.9

    # Light vertical gridlines (one per week, evokes the notebook's green stripes)
    for w in range(53):
        ax.add_patch(Rectangle((w - 0.05, 0), 0.10, n, color=GRID_GREEN, alpha=0.55, lw=0))
    # Heavier month dividers
    for m in MONTH_BOUNDARIES:
        ax.add_patch(Rectangle((m - 0.06, 0), 0.16, n, color=DIVIDER_GREEN, alpha=0.95, lw=0))

    # Bloom cells with seasonal coloring
    for row_idx, sp in enumerate(species):
        y = n - row_idx - 1
        for w, blooming in enumerate(sp["bloom_mask"]):
            if blooming:
                color = SEASON_CMAP(min(w, 51) / 51.0)
                ax.add_patch(Rectangle((w + 0.12, y + 0.08), 0.76, 0.84, color=color, lw=0))

    # Header: month names and seasonal palette bar
    for w in range(52):
        ax.add_patch(Rectangle(
            (w + 0.12, header_y), 0.76, header_h,
            color=SEASON_CMAP(w / 51.0), lw=0,
        ))
    for i, label in enumerate(MONTH_LABELS):
        center = (MONTH_BOUNDARIES[i] + MONTH_BOUNDARIES[i + 1]) / 2
        ax.text(center, header_y + header_h + 0.25, label,
                ha="center", va="bottom", fontsize=11, fontweight="bold",
                family="monospace")

    # Species labels on the left
    for row_idx, sp in enumerate(species):
        y = n - row_idx - 1
        common = sp.get("common_name") or ""
        sci = sp.get("scientific_name") or ""
        label = common if common else sci
        ax.text(-0.6, y + 0.5, label, ha="right", va="center", fontsize=8,
                family="serif")
        if common and sci and common.lower() != sci.lower():
            ax.text(-0.6, y + 0.18, sci, ha="right", va="center",
                    fontsize=5.5, style="italic", color="#555", family="serif")

    ax.set_title(
        f"BLOOM DATES — {state_name.upper()}\n"
        f"iNaturalist research-grade flowering observations  "
        f"({n} most-observed species)",
        fontsize=13, pad=14, family="monospace",
    )

    ax.set_xlim(-12, 53)
    ax.set_ylim(-0.5, header_y + header_h + 0.9)
    ax.set_aspect("auto")
    ax.axis("off")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
