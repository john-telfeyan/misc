"""Fetch top flowering species + weekly phenology histograms from iNaturalist."""
from __future__ import annotations

from typing import Any

import inat

# iNaturalist annotation IDs
TERM_PLANT_PHENOLOGY = 12
TERM_VALUE_FLOWERING = 13
ICONIC_PLANTAE = 47126  # Plantae kingdom


def top_flowering_species(place_id: int, n: int = 70) -> list[dict[str, Any]]:
    """Top N species observed flowering (research-grade) in a place."""
    per_page = min(n, 500)
    data = inat.get(
        "observations/species_counts",
        {
            "place_id": place_id,
            "term_id": TERM_PLANT_PHENOLOGY,
            "term_value_id": TERM_VALUE_FLOWERING,
            "iconic_taxa": "Plantae",
            "quality_grade": "research",
            "per_page": per_page,
            "rank": "species",
        },
    )

    species: list[dict[str, Any]] = []
    for entry in data.get("results", []):
        taxon = entry.get("taxon") or {}
        species.append({
            "taxon_id": taxon["id"],
            "scientific_name": taxon["name"],
            "common_name": taxon.get("preferred_common_name") or "",
            "count": entry.get("count", 0),
        })
        if len(species) >= n:
            break
    return species


def flowering_histogram(place_id: int, taxon_id: int) -> list[int]:
    """Counts of flowering observations binned by ISO week-of-year (length 53, index 0..52)."""
    data = inat.get(
        "observations/histogram",
        {
            "place_id": place_id,
            "taxon_id": taxon_id,
            "term_id": TERM_PLANT_PHENOLOGY,
            "term_value_id": TERM_VALUE_FLOWERING,
            "quality_grade": "research",
            "date_field": "observed",
            "interval": "week_of_year",
        },
    )
    weekly = (data.get("results") or {}).get("week_of_year", {}) or {}
    counts = [0] * 53
    for key, val in weekly.items():
        try:
            w = int(key)
        except (TypeError, ValueError):
            continue
        if 1 <= w <= 53:
            counts[w - 1] = int(val)
    return counts
