"""Render a sample chart using hand-coded bloom windows (no network required).

Used to validate the rendering aesthetic when the iNaturalist API is unreachable.
The bloom windows below are reasonable estimates for a mid-Atlantic / Upland-South
garden (Bannik Knob, the location pictured in the original notebook). They are NOT
derived from iNaturalist data.
"""
from __future__ import annotations

from pathlib import Path

import render

# (common name, scientific name, (start_week, end_week)) inclusive, 1-based.
DEMO_SPECIES = [
    ("Hellebore",        "Helleborus orientalis",   (6, 12)),
    ("Dwarf Iris",       "Iris reticulata",         (8, 13)),
    ("Crocus",           "Crocus vernus",           (8, 13)),
    ("Daffodil",         "Narcissus pseudonarcissus", (10, 16)),
    ("Grape Hyacinth",   "Muscari armeniacum",      (12, 17)),
    ("Fritillaria",      "Fritillaria meleagris",   (13, 18)),
    ("Violet",           "Viola sororia",           (13, 22)),
    ("Phlox",            "Phlox subulata",          (14, 21)),
    ("Tulip",            "Tulipa gesneriana",       (14, 19)),
    ("Moonwort",         "Lunaria annua",           (15, 20)),
    ("Wallflower",       "Erysimum cheiri",         (15, 23)),
    ("Red Clover",       "Trifolium pratense",      (16, 38)),
    ("Bleeding Heart",   "Dicentra spectabilis",    (15, 21)),
    ("Columbine",        "Aquilegia canadensis",    (16, 22)),
    ("Allium",           "Allium giganteum",        (18, 24)),
    ("Dianthus",         "Dianthus barbatus",       (19, 32)),
    ("Foxglove",         "Digitalis purpurea",      (19, 26)),
    ("Rock Primrose",    "Primula auricula",        (15, 20)),
    ("Lavender",         "Lavandula angustifolia",  (22, 32)),
    ("Sage",             "Salvia officinalis",      (20, 28)),
    ("Peony",            "Paeonia lactiflora",      (18, 23)),
    ("Coreopsis",        "Coreopsis grandiflora",   (22, 38)),
    ("Clematis",         "Clematis x jackmanii",    (19, 36)),
    ("Lupine",           "Lupinus polyphyllus",     (19, 27)),
    ("Rose",             "Rosa hybrida",            (19, 42)),
    ("Bearded Iris",     "Iris germanica",          (17, 22)),
    ("Daisy",            "Leucanthemum vulgare",    (20, 34)),
    ("Mountain Laurel",  "Kalmia latifolia",        (20, 25)),
    ("Forget-Me-Not",    "Myosotis sylvatica",      (16, 23)),
    ("Candytuft",        "Iberis sempervirens",     (16, 22)),
    ("Cosmos",           "Cosmos bipinnatus",       (28, 42)),
    ("Daylily",          "Hemerocallis fulva",      (24, 32)),
    ("Blanket Flower",   "Gaillardia x grandiflora", (24, 40)),
    ("Fire Pink",        "Silene virginica",        (18, 24)),
    ("Bowman's Root",    "Gillenia trifoliata",     (20, 25)),
    ("Yarrow",           "Achillea millefolium",    (22, 36)),
    ("Yellow Primrose",  "Oenothera fruticosa",     (22, 30)),
    ("Hollyhock",        "Alcea rosea",             (24, 33)),
    ("Red Hot Poker",    "Kniphofia uvaria",        (24, 32)),
    ("Hydrangea",        "Hydrangea macrophylla",   (24, 38)),
    ("Rudbeckia",        "Rudbeckia hirta",         (26, 40)),
    ("Rocky Rhodo",      "Rhododendron minus",      (19, 24)),
    ("Marigold",         "Tagetes erecta",          (24, 42)),
    ("Wild Anemone",     "Anemone canadensis",      (18, 24)),
    ("Coneflower",       "Echinacea purpurea",      (24, 38)),
    ("Rue",              "Ruta graveolens",         (24, 34)),
    ("Bee Balm",         "Monarda didyma",          (24, 32)),
    ("Zinnia",           "Zinnia elegans",          (26, 42)),
    ("African Daisy",    "Osteospermum ecklonis",   (22, 36)),
    ("Larkspur",         "Consolida ajacis",        (20, 28)),
    ("Verbascum",        "Verbascum thapsus",       (22, 32)),
    ("Gladiolus",        "Gladiolus hortulanus",    (26, 36)),
    ("Passion Flower",   "Passiflora incarnata",    (24, 38)),
    ("Buddleia",         "Buddleia davidii",        (26, 40)),
    ("Sunflower",        "Helianthus annuus",       (28, 40)),
    ("Dahlia",           "Dahlia pinnata",          (28, 42)),
    ("Rose Mallow",      "Hibiscus moscheutos",     (28, 38)),
    ("Morning Glory",    "Ipomoea purpurea",        (28, 42)),
    ("Gayfeather",       "Liatris spicata",         (28, 36)),
    ("Great Blue Lobelia", "Lobelia siphilitica",   (30, 38)),
    ("Turk's Cap",       "Malvaviscus arboreus",    (28, 42)),
    ("Nigella",          "Nigella damascena",       (20, 28)),
    ("Scabiosa",         "Scabiosa caucasica",      (24, 38)),
    ("Goldenrod",        "Solidago canadensis",     (32, 42)),
    ("Partridge Pea",    "Chamaecrista fasciculata", (28, 38)),
    ("Purple Aster",     "Symphyotrichum novae-angliae", (34, 44)),
]


def main() -> None:
    species_data = []
    for common, sci, (start, end) in DEMO_SPECIES:
        mask = [False] * 52
        for w in range(start - 1, min(end, 52)):
            mask[w] = True
        species_data.append({
            "common_name": common,
            "scientific_name": sci,
            "count": 0,
            "bloom_mask": mask,
        })

    out = Path(__file__).resolve().parent.parent / "output" / "demo_synthetic.png"
    render.render_state("Synthetic Demo (Mid-Atlantic / Upland South)", species_data, out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
