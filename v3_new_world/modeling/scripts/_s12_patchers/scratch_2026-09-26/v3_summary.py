"""Scratch (2026-09-26): one-page numbers for a candidate set (dossier 13.3): the stage reports, the gates, and the texture
coherence at the review sites against the ETOPO ranges.

    python v3_summary.py <slug> <gen tag, e.g. 20260926_v3> [site=y:x ...]
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import texture_coherence_probe as T  # noqa: E402

RF = HERE.parents[2] / "intermediates/rf1"
slug, tag = sys.argv[1], sys.argv[2]
sites = [(s.split("=")[0], int(s.split("=")[1].split(":")[0]), int(s.split("=")[1].split(":")[1])) for s in sys.argv[3:]]


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


out = {}
D = J(RF / f"mountain_lem_{tag}_{slug}" / "report.json")
out["D"] = dict(domain_px=D["domain_px"], tiles=D["tiles"], seconds=D["seconds"], gates=D["gates"], all_green=D["all_green"],
                range_mean_m=D.get("range_mean_m"), block64=D.get("block64_mean_change_m"), hill_at_cap=D.get("hill_at_cap_share"),
                at_ceiling_max=max((r["at_ceiling_share"] for r in D.get("at_ceiling", [])), default=None),
                soft_ceiling=D.get("soft_ceiling_v13"), family_roughness=D.get("family_roughness_v12"),
                upland_carve=D.get("upland_carve_v12"), uplands=D.get("uplands_v10"), canyons=D.get("canyon_plateaus_v12"),
                transient=D.get("upland_transient_v12"))
E = J(RF / f"glacial_{tag}_{slug}" / "report.json")
out["E"] = dict(trunk_km=E.get("trunk_km"), heads=E.get("heads"), gates=E["gates"], all_green=E["all_green"])
F = J(RF / f"heights_v17_{tag}_{slug}" / f"{slug}_heights_v17.json")
st = F["stage"]
sr = [c for c in st.get("super_rivers_R97", {}).get("chosen", []) if "valley_length_km" in c]
out["F"] = dict(gates=F["gates"], all_green=F["all_green"], cliffs=st.get("cliffs_R96"), meanders=st.get("meander_reaches"),
                oxbows=st.get("oxbows"), fans=st.get("fans"), deltas=len(st.get("deltas", [])), plains_relief=st.get("plains_band_relief_m"),
                antecedent=st.get("antecedent_carve_v4"),
                super_rivers=[dict(mouth=c["mouth_yx"], q=c["q_m3s"], valley_km=c["valley_length_km"], sinuosity=c["sinuosity"],
                                   oxbows=c["oxbow_scars"], delta_km=c["delta_radius_km"]) for c in sr],
                super_skipped=[c for c in st.get("super_rivers_R97", {}).get("chosen", []) if "skipped" in c])
I = J(RF / f"drainage_integrity_{tag}_{slug}" / "integrity.json")
out["I"] = dict(before=I["before"], after={k: I["after"][k] for k in I["after"] if k != "worst"}, worst=I["after"].get("worst", [])[:3],
                cut={k: I["cut"].get(k) for k in ("px_over_1m", "p50", "p99", "max")}, locked=I["locked_bitexact"],
                floors=I["floors_respected"], caps=I["cut_cap_respected"], gorges=I.get("gorges_gt_150m", I["cut"].get("gorges_gt_150m")))
Q = J(RF / f"routing_qa_{tag}_{slug}" / "routing_qa.json")
out["QA"] = dict(alignment=Q["grid_alignment"]["index"], density=Q["density"]["overall_km_per_km2"],
                 in_valley=Q["agreement"]["river"]["in_valley_share"], large_in_valley=Q["agreement"]["large_river"]["in_valley_share"],
                 filled_share=Q["conditioning"]["filled_share_of_land"])
z = np.load(RF / f"drainage_integrity_{tag}_{slug}" / f"{slug}_elev_integrity.npy", mmap_mode="r")
P = np.load(RF / F["inputs"]["partition"] / f"{slug}_partition.npz") if "partition" in F.get("inputs", {}) else None
if sites:
    b, s = T.build_crops(RF / f"drainage_integrity_{tag}_{slug}" / f"{slug}_elev_integrity.npy", slug, sites)
    out["texture"] = {k: dict(coh_p50=v.get("coh_p50"), axis_lock=v.get("axis_lock"), km_px=v["km_px"]) for k, v in b.items()}
print(json.dumps(out, indent=1, default=str))
