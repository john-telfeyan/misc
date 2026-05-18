"""Detect bloom weeks from weekly observation histograms."""
from __future__ import annotations


def smooth(counts: list[int], window: int = 3) -> list[float]:
    """Centered rolling-mean smoothing."""
    n = len(counts)
    out = [0.0] * n
    half = window // 2
    for i in range(n):
        lo = max(0, i - half)
        hi = min(n, i + half + 1)
        out[i] = sum(counts[lo:hi]) / (hi - lo)
    return out


def bloom_mask(
    counts: list[int],
    threshold_pct: float = 0.20,
    min_total_obs: int = 20,
    smooth_window: int = 3,
) -> list[bool]:
    """Return per-week booleans for likely bloom weeks.

    A week is flagged "blooming" when its smoothed observation count is at least
    `threshold_pct` of the peak smoothed count, provided the species has at least
    `min_total_obs` total flowering observations across the year.
    """
    if sum(counts) < min_total_obs:
        return [False] * len(counts)
    smoothed = smooth(counts, smooth_window)
    peak = max(smoothed)
    if peak <= 0:
        return [False] * len(counts)
    cutoff = peak * threshold_pct
    return [s >= cutoff for s in smoothed]
