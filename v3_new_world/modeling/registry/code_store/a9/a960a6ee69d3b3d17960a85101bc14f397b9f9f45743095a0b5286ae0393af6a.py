"""l05: what the integrity pass did on the collapsed surface vs what it did on the candidate (Stage F) surface.
F = the candidate Stage F surface, C = the collapsed surface (run A), Ic = the candidate's integrity output (rf1), In = integrity v4 on C.
Edits: eC = Ic - F (the candidate's integrity edits), eN = In - C (the new run's). Z = the collapsed cells; N = Z dilated by 4 cells.
usage: python l05_integrity_compare.py <run> [slugs]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

S = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_L")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
TAG = dict(ela_tarem="20260929_r1", karas_guran="20260929_v1", lp="20260929_r1", kethara="20260929_r1")
PART = dict(ela_tarem="partition_20260925_v17e_ela_tarem", karas_guran="partition_20260924_v17d_karas_guran",
            lp="partition_20260924_v17d_lp", kethara="partition_20260924_v17d_kethara")
run = sys.argv[1]
slugs = sys.argv[2:] or ["ela_tarem", "karas_guran"]
res = {}
for slug in slugs:
    F = np.load(RF / f"heights_v17_{TAG[slug]}_{slug}" / f"{slug}_elev_v17.npy").astype(np.float64)
    Ic = np.load(RF / f"drainage_integrity_{TAG[slug]}_{slug}" / f"{slug}_elev_integrity.npy").astype(np.float64)
    C = np.load(S / "runs" / run / f"collapse_{slug}" / f"{slug}_elev_collapsed.npy").astype(np.float64)
    In = np.load(S / "runs" / run / f"integrity_{slug}" / f"{slug}_elev_integrity.npy").astype(np.float64)
    P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
    cls, lid = P["cls"], P["lake_id"]
    water = np.isin(cls, (0, 1, 2, 3)) | (lid > 0)
    Z = C != F
    N = ndimage.binary_dilation(Z, np.ones((3, 3), bool), iterations=4)
    eC, eN = Ic - F, In - C
    out = {}
    for name, m in (("zone", Z), ("zone+4", N & ~water), ("elsewhere", ~N & ~water)):
        out[name] = dict(
            cells=int(m.sum()),
            new_cut_cells=int(((eN < -1e-6) & m).sum()), new_cut_max_m=round(float(-eN[m].min()), 2) if m.any() else 0.0,
            new_fill_cells=int(((eN > 1e-6) & m).sum()), new_fill_max_m=round(float(eN[m].max()), 2) if m.any() else 0.0,
            cand_cut_cells=int(((eC < -1e-6) & m).sum()), cand_cut_max_m=round(float(-eC[m].min()), 2) if m.any() else 0.0,
            cand_fill_cells=int(((eC > 1e-6) & m).sum()), cand_fill_max_m=round(float(eC[m].max()), 2) if m.any() else 0.0,
            edits_differ_cells=int((np.abs(eN - eC) > 1e-3)[m].sum()),
            final_differs_cells=int((np.abs(In - Ic) > 1e-3)[m].sum()),
        )
    # where outside the zone neighbourhood do the edits differ (the D29 flips)?
    dif = (np.abs(eN - eC) > 1e-3) & ~N & ~water
    lab, n = ndimage.label(dif, np.ones((3, 3), bool))
    sites = []
    if n:
        idx = np.arange(1, n + 1)
        cnt = np.bincount(lab.ravel(), minlength=n + 1)[1:]
        mx = np.asarray(ndimage.maximum(np.abs(eN - eC), lab, idx))
        com = ndimage.center_of_mass(dif, lab, idx)
        # the distance (cells) of each differing component to the nearest collapsed cell
        dZ = ndimage.distance_transform_edt(~Z)
        for j in np.argsort(-cnt)[:12]:
            cy, cx = int(com[j][0]), int(com[j][1])
            sites.append(dict(y=cy, x=cx, cells=int(cnt[j]), max_m=round(float(mx[j]), 2), cells_from_collapse=round(float(dZ[cy, cx]), 1)))
    jc = json.loads((RF / f"drainage_integrity_{TAG[slug]}_{slug}" / "integrity.json").read_text(encoding="utf-8"))
    jn = json.loads((S / "runs" / run / f"integrity_{slug}" / "integrity.json").read_text(encoding="utf-8"))
    keys = ("before", "tiny_pits_filled", "flood", "seal_ring", "locked_bitexact", "floors_respected", "cut_cap_respected")
    out["integrity_json"] = {k: dict(candidate=jc.get(k), collapsed=jn.get(k)) for k in keys}
    out["after_unresolved_km2"] = dict(candidate=jc["after"]["unresolved_km2"], collapsed=jn["after"]["unresolved_km2"],
                                       candidate_resid=jc["after"]["residual_depressions"], collapsed_resid=jn["after"]["residual_depressions"])
    out["cut_fill"] = dict(candidate=dict(cut=jc["cut"]["px"], cut_max=jc["cut"]["max"], fill=jc["fill"]["px"], fill_max=jc["fill"]["max"]),
                           collapsed=dict(cut=jn["cut"]["px"], cut_max=jn["cut"]["max"], fill=jn["fill"]["px"], fill_max=jn["fill"]["max"]))
    out["elsewhere_differing_components"] = int(n)
    out["elsewhere_differing_largest"] = sites
    # the collapsed cells after integrity: still at their collapsed value?
    out["zone_after_integrity"] = dict(unchanged=int((In[Z] == C[Z]).sum()), raised=int((In[Z] > C[Z]).sum()), lowered=int((In[Z] < C[Z]).sum()),
                                       raised_max_m=round(float((In[Z] - C[Z]).max()), 3) if Z.any() else 0.0)
    res[slug] = out
    print(slug, json.dumps(out, indent=1))
(S / "runs" / run / "integrity_compare.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
