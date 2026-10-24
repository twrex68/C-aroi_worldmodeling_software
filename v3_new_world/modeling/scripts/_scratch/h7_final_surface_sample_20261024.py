"""Read-only sample of older LP Stage D and downstream integrity lone shapes.

REUSE CHECK: imports installed v50 lone_checks; retains the existing v17d
partition, 20260929 Stage D domain/report and 20261001 c2 final candidate.
This is a bounded diagnostic, not a new gate or producer.
"""
import json
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

scripts = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(scripts))
import l3_mountain_lem_v50 as model

rf = scripts.parent / "intermediates/rf1"
stage = rf / "mountain_lem_20260929_r1_lp"
final = rf / "drainage_integrity_20261001_c2_lp"
cls = np.load(rf / "partition_20260924_v17d_lp/lp_partition.npz")["cls"]
dom = np.load(stage / "lp_lem_domain.npy", mmap_mode="r")
old = np.load(stage / "lp_lem.npy", mmap_mode="r")
end = np.load(final / "lp_elev_integrity.npy", mmap_mode="r")
lab, n = ndimage.label(cls == 5, model.S8_)
objs = ndimage.find_objects(lab)
report = json.loads((stage / "report.json").read_text(encoding="utf-8"))
by_id = {r["lone"]:r for r in report["lone_prominence_v19"]["all_rows"]}
print("source component count",n,"saved report count",len(by_id),flush=True)
counts = {"stage_bad":0,"final_bad":0,"cleared":0,"new_bad":0,"replay_mismatch":0,
          "final_crater_only":0,"final_moat_only":0,"final_both":0,"final_spike_only":0}
worst = []
crater_depths, moat_depths = [], []
for i in range(1,n+1):
    s = objs[i-1]
    a = model.lone_checks(old,old,cls,lab,i,s,2,2.04,2.04,dom=dom)
    b = model.lone_checks(end,end,cls,lab,i,s,2,2.04,2.04,dom=dom)
    row = by_id[i]
    result = {"lone":i,"px":a["px"],
              "saved_stage":[row["crater_dom_m"],row["moat_dom_m"],row["shape_ok_dom"]],
              "replay_stage":[a["crater_dom_m"],a["moat_dom_m"],a["shape_ok_dom"]],
              "final_integrity":[b["crater_dom_m"],b["moat_dom_m"],b["shape_ok_dom"]]}
    if result["saved_stage"] != result["replay_stage"]:
        counts["replay_mismatch"] += 1
    if not a["shape_ok_dom"]: counts["stage_bad"] += 1
    if not b["shape_ok_dom"]: counts["final_bad"] += 1
    if not a["shape_ok_dom"] and b["shape_ok_dom"]: counts["cleared"] += 1
    if a["shape_ok_dom"] and not b["shape_ok_dom"]: counts["new_bad"] += 1
    if not b["shape_ok_dom"]:
        bad_crater=b["crater_dom_m"]>model.LONE_CRATER_M
        bad_moat=b["moat_dom_m"]>model.LONE_MOAT_M
        bad_spike=b["spike"]
        if bad_crater and bad_moat: counts["final_both"] += 1
        elif bad_crater: counts["final_crater_only"] += 1
        elif bad_moat: counts["final_moat_only"] += 1
        elif bad_spike: counts["final_spike_only"] += 1
        crater_depths.append(b["crater_dom_m"])
        moat_depths.append(b["moat_dom_m"])
        worst.append({"lone":i,"px":a["px"],"stage_crater_m":a["crater_dom_m"],
                      "final_crater_m":b["crater_dom_m"],"stage_moat_m":a["moat_dom_m"],
                      "final_moat_m":b["moat_dom_m"]})
    if i in (1,2,3,95,159,246): print(json.dumps(result),flush=True)
worst.sort(key=lambda row: max(row["final_crater_m"],row["final_moat_m"]),reverse=True)
print(json.dumps({"counts":counts,
                  "bad_crater_p50_p90_max_m":[round(float(np.percentile(crater_depths,q)),1) for q in (50,90,100)],
                  "bad_moat_p50_p90_max_m":[round(float(np.percentile(moat_depths,q)),1) for q in (50,90,100)],
                  "worst_final_failures":worst[:20]},indent=2),flush=True)
