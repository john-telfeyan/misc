"""End-to-end pipeline: fetch -> aggregate -> render for one or more states."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from tqdm import tqdm

import aggregate
import fetch
import render
import states

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "output"
DATA_DIR = ROOT / "data"


def build_state(state_name: str, place_id: int, top_n: int) -> dict:
    """Fetch and aggregate bloom data for one state. Returns a record dict."""
    species = fetch.top_flowering_species(place_id, n=top_n)
    enriched = []
    for sp in tqdm(species, desc=f"{state_name} hist", leave=False):
        counts = fetch.flowering_histogram(place_id, sp["taxon_id"])
        mask = aggregate.bloom_mask(counts[:52])
        enriched.append({
            **sp,
            "weekly_counts": counts[:52],
            "bloom_mask": mask,
        })
    return {"state": state_name, "place_id": place_id, "species": enriched}


def write_state_data(record: dict) -> Path:
    """Persist the aggregated per-state data as JSON for later inspection."""
    p = DATA_DIR / "by_state" / f"{record['state'].replace(' ', '_')}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(record, indent=2))
    return p


def run(state_names: list[str], top_n: int) -> None:
    state_ids = states.discover_state_place_ids()
    if not state_names:
        state_names = list(state_ids)

    for name in tqdm(state_names, desc="states"):
        if name not in state_ids:
            print(f"unknown state: {name!r}", file=sys.stderr)
            continue
        record = build_state(name, state_ids[name], top_n)
        write_state_data(record)
        out_png = OUTPUT_DIR / f"{name.replace(' ', '_')}.png"
        render.render_state(name, record["species"], out_png)
        tqdm.write(f"wrote {out_png.relative_to(ROOT)}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build iNaturalist bloom-date charts per US state.")
    p.add_argument("--state", action="append", default=[],
                   help="State name. Repeat for multiple. Omit to run all 50.")
    p.add_argument("--top-n", type=int, default=70,
                   help="Top N most-observed flowering species per state (default 70).")
    args = p.parse_args(argv)
    t0 = time.time()
    run(args.state, args.top_n)
    print(f"done in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
