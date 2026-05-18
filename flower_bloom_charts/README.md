# Flower Bloom Charts

Recreate the hand-drawn "Bloom Dates at Bannik Knob 2021" chart for every US
state using open citizen-science data from
[iNaturalist](https://www.inaturalist.org/).

For each state we pull the top-N most-observed flowering plants (research-grade
observations with a Plant Phenology = Flowering annotation), bin every
observation by its ISO week-of-year, and color the resulting bloom calendar
with a seasonal palette.

## Sample output

`output/demo_synthetic.png` — rendered from hand-coded bloom windows for ~65
common garden plants. Useful for previewing the chart aesthetic without
hitting the network.

## How it works

```
iNaturalist /v1/observations/species_counts   ──▶  top N flowering species per state
iNaturalist /v1/observations/histogram        ──▶  weekly counts per (state, species)
                                                 │
                          rolling-mean smooth   ▼
                          peak-threshold mask  ──▶  bloom_mask (52 booleans)
                                                 │
                          matplotlib renderer   ▼
                                              output/<State>.png
```

Filters used on the iNaturalist API:

- `term_id=12` (Plant Phenology) × `term_value_id=13` (Flowering)
- `quality_grade=research`
- `iconic_taxa=Plantae`
- `place_id=<state>` (resolved once via `/v1/places/autocomplete`, cached in
  `data/states.json`)

A week is flagged as "blooming" when its smoothed observation count is at
least 20% of the species' peak smoothed count for the year, and the species
has at least 20 total flowering observations in that state. Tune these in
`src/aggregate.py`.

## Layout

```
flower_bloom_charts/
├── requirements.txt
├── src/
│   ├── inat.py        # iNaturalist API client (cache + rate limit + retry)
│   ├── states.py      # discover & cache US state place_ids
│   ├── fetch.py       # top species + weekly phenology histograms
│   ├── aggregate.py   # bloom-week detection
│   ├── render.py      # matplotlib chart
│   ├── pipeline.py    # CLI orchestrator
│   └── demo.py        # offline synthetic demo
├── data/
│   ├── states.json    # generated: state -> iNat place_id
│   ├── cache/         # generated: raw API responses (gitignored)
│   └── by_state/      # generated: aggregated bloom data per state
└── output/            # generated: <State>.png charts
```

## Running

```bash
pip install -r requirements.txt
cd src

# Sanity check the renderer with no network
python3 demo.py

# Build a single state
python3 pipeline.py --state Tennessee --top-n 70

# Build all 50 states (≈1 hr at iNat's courteous rate limit)
python3 pipeline.py --top-n 70
```

Outputs land in `output/<State>.png`. Raw API responses are cached under
`data/cache/`, so re-runs are free.

## Network requirement

The pipeline talks to `api.inaturalist.org`. If you run inside a sandboxed
environment with an allowlist (e.g. Claude Code on the web), add
`api.inaturalist.org` to the allowed hosts. Without network access, only
`demo.py` will work.

## Tuning knobs

| Where                     | Knob                        | Effect                                                |
| ------------------------- | --------------------------- | ----------------------------------------------------- |
| `pipeline.py --top-n`     | species per state           | More species → taller charts, longer fetch            |
| `aggregate.bloom_mask`    | `threshold_pct` (default .20) | Lower → wider bloom windows                          |
| `aggregate.bloom_mask`    | `min_total_obs` (default 20)| Higher → drops species with sparse data               |
| `aggregate.bloom_mask`    | `smooth_window` (default 3) | Larger → smoother but less responsive masks           |
| `render.SEASON_CMAP`      | palette stops               | Adjust seasonal coloring                              |

## Data attribution

iNaturalist observations are contributed by citizen scientists worldwide and
released under their individual licenses; aggregate data via the public API.
Cite as: "iNaturalist. Available from https://www.inaturalist.org. Accessed
[date]." Plant Phenology annotations: see
[iNaturalist documentation](https://forum.inaturalist.org/t/how-to-use-inaturalists-search-urls-wiki/63).
