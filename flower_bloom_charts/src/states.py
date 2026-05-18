"""US states -> iNaturalist place_id discovery + cache."""
from __future__ import annotations

import json
from pathlib import Path

import inat

STATE_NAMES = [
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
    "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho",
    "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
    "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi",
    "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire", "New Jersey",
    "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio", "Oklahoma",
    "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
    "West Virginia", "Wisconsin", "Wyoming",
]

CACHE_FILE = Path(__file__).resolve().parent.parent / "data" / "states.json"


def _us_place_id() -> int:
    """Find iNaturalist's place_id for the United States (admin_level 0)."""
    data = inat.get("places/autocomplete", {"q": "United States"})
    for place in data["results"]:
        if place.get("admin_level") == 0 and place.get("name") in {
            "United States", "United States of America"
        }:
            return place["id"]
    raise RuntimeError("Could not locate US place_id in iNaturalist autocomplete results")


def discover_state_place_ids(force: bool = False) -> dict[str, int]:
    """Return {state_name: place_id}. Cached to data/states.json after first run."""
    if CACHE_FILE.exists() and not force:
        return json.loads(CACHE_FILE.read_text())

    us_id = _us_place_id()
    out: dict[str, int] = {}
    for name in STATE_NAMES:
        data = inat.get("places/autocomplete", {"q": name})
        chosen = None
        for place in data["results"]:
            if (
                place.get("admin_level") == 10
                and place.get("name") == name
                and us_id in (place.get("ancestor_place_ids") or [])
            ):
                chosen = place
                break
        if chosen is None:
            # fallback: any admin_level 10 with matching name
            for place in data["results"]:
                if place.get("admin_level") == 10 and place.get("name") == name:
                    chosen = place
                    break
        if chosen is None:
            raise RuntimeError(f"Could not find place_id for state {name!r}")
        out[name] = chosen["id"]

    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    ids = discover_state_place_ids()
    print(json.dumps(ids, indent=2))
