"""Detail-stage input freeze (R34-2 / R32-2 step 3: "freeze all inputs,
hashes, no-default loader checks and exception policy before OP-CARVE").

Hashes every input the terrain-detail stage consumes — the current
generations per the manifest (partition v3 + Polnaria v4, heights v13 v3 +
Polnaria v4, districts v7, glacial overlay v1, boundary contracts v1/v2,
declared-input JSONs, the engine and library sources) — into ONE frozen
manifest. `cearoi_districts_loader_v1` verifies what it loads against this
file; any detail-stage producer records this freeze's own sha256 in its
report. A changed input after the freeze is a REFUSAL, not a warning.
"""
import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
OUT = RF / "detail_stage_freeze_20260920_v1.json"
# v2 (same session): reissued after the loader gained the contracts-v2 pair
# gate and freeze verification (v1 hashed the pre-gate loader source; v1 is
# preserved as the record of that state). Freezes are immutable; changes
# mean a NEW freeze via --out.
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
         "kal_ushar", "karas_guran", "kethara", "lp", "maris", "polnaria",
         "sironia"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = Path(a.out) if a.out else OUT
    if out.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    files = {}

    def add(group, path):
        p = Path(path)
        files.setdefault(group, {})[str(p.relative_to(PROJECT))] = \
            sha256_file(p)

    for slug in SLUGS:
        part = RF / ("partition_20260920_v4" if slug == "polnaria"
                     else "partition_20260920_v3")
        hts = RF / ("heights_v13_20260920_v4" if slug == "polnaria"
                    else "heights_v13_20260921_v5" if slug == "ela_tarem"
                    else "heights_v13_20260920_v3")   # R39 ET rebuild
        add("partition", part / f"{slug}_partition.npz")
        add("partition", part / f"{slug}_partition.json")
        add("heights", hts / f"{slug}_elev_v13.npy")
        add("heights", hts / f"{slug}_elev_v13_aux.npz")
        add("heights", hts / f"{slug}_elev_v13.json")
        add("districts_v7", RF / f"districts_20260920_v7/{slug}_districts.npz")
        add("districts_v7", RF / f"districts_20260920_v7/{slug}_districts.json")
        add("districts_v7", RF / f"districts_20260920_v7/{slug}_coverage.npz")
        add("districts_v7",
            RF / f"districts_20260920_v7/{slug}_coverage_components.json")
        add("glacial_overlay",
            RF / f"glacial_overlay_20260920_v1/{slug}_glacial.npz")
    add("glacial_overlay",
        RF / "glacial_overlay_20260920_v1/glacial_overlay_v1.json")
    add("contracts", RF / "boundary_contracts_20260920_v1.json")
    add("contracts", RF / "boundary_contracts_20260920_v2.json")
    add("contracts", RF / "boundary_contracts_20260920_v3.json")
    add("contracts", RF / "boundary_contracts_20260920_v4.json")
    add("districts_v8", RF / "districts_20260920_v8/lp_districts.npz")
    add("districts_v8", RF / "districts_20260920_v8/lp_districts.json")
    add("districts_v9", RF / "districts_20260920_v9/lp_districts.npz")
    add("districts_v9", RF / "districts_20260920_v9/lp_districts.json")
    for slug in SLUGS:
        if slug == "lp":
            continue
        add("districts_v10",
            RF / f"districts_20260920_v10/{slug}_districts.npz")
        add("districts_v10",
            RF / f"districts_20260920_v10/{slug}_districts.json")
    add("declared_inputs", RF / "lp_rift_canyon_20260920_v1.npz")
    add("declared_inputs", RF / "lp_rift_canyon_20260920_v1.json")
    add("declared_inputs", RF / "island_ledger_20260920_v1.json")
    for slug in SLUGS:                                  # Phase 4 products
        add("opstruct", RF / f"opstruct_20260920_v1/{slug}_struct.npz")
        add("opstruct", RF / f"opstruct_20260920_v1/{slug}_struct.json")
        add("drainage_graph",
            RF / f"drainage_graph_20260920_v1/{slug}_graph.json")
    for f in ("district_author_corrections_v1.json",
              "partition_overrides_v1.json",
              "polnaria_graticule_clip_20260920_v1.npz",
              "polnaria_graticule_clip_20260920_v1.json"):
        add("declared_inputs", RF / f)
    add("declared_inputs", RF / "authored_drainage_v1.json")
    add("declared_inputs", RF / "authored_drainage_v2.json")
    add("drainage_graph",
        RF / "drainage_graph_20260921_v2/ela_tarem_graph.json")
    for s in ("cearoi_erosion_v4.py", "cearoi_erosion_v3.py",
              "cearoi_native_geom_v1.py", "cearoi_seeds_v1.py",
              "cearoi_metric_v1.py", "cearoi_districts_loader_v1.py",
              "cearoi_noise_v1.py",
              "l3_districts_v7_v1.py", "l3_glacial_overlay_v1.py",
              "l3_boundary_contracts_v1.py", "l3_boundary_contracts_v2.py",
              "l3_boundary_contracts_v3.py", "l3_opstruct_v1.py",
              "l3_drainage_graph_v1.py", "l3_boundary_contracts_v4.py",
              "l3_districts_v8_v1.py", "c1_rift_canyon_v1.py",
              "l3_island_gazetteer_v1.py"):
        add("sources", SCRIPTS / s)

    n = sum(len(v) for v in files.values())
    doc = dict(producer=Path(__file__).name, date=str(date.today()),
               authority=("R34-2 (Phase 3): frozen detail-stage inputs. Any "
                          "consumer finding a hash mismatch REFUSES. New "
                          "generations get a NEW freeze; this file is "
                          "immutable."),
               notes=["polnaria rides partition v4 / heights v4 (R33-2); "
                      "the other ten sheets ride v3 (inputs untouched)",
                      "known benign artifact: 7 kethara ocean-corner blocks "
                      "carry affine |lat|>90 (no instances, no land there); "
                      "consumers must not read lat/area off non-instanced "
                      "blocks"],
               n_files=n, files=files)
    out.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"FREEZE_OK: {n} files hashed -> {out.name}")


if __name__ == "__main__":
    main()
