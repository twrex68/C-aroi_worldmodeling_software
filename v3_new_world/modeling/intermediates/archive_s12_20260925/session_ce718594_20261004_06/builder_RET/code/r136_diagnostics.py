"""R136 diagnostics (analysis only, NOT wired into geometry/control yet -- see report for why full implementation
is deferred to a follow-up round against a stable depth-rule spec):
1. Branching-vs-length: does generated secondary/tertiary count scale with parent stroke length? (R136-1-3)
2. Shoreline-termination distance diagnostic: how many AUTHORED stroke endpoints already sit within 25 km of a
   shore (sea/lake/channel), vs how many would need extension, vs how many are >25 km (flag candidates)? (R136-1-1)
3. Mouth-width PROPOSED distribution: rank authored trunks by (length + attached network length) within their
   district, compute W = 1 + 14*s^gamma with gamma=1.5 [PROPOSED], report min/median/max -- not yet applied to the
   control's stations.
"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
CONTROLS = RET / "controls"


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


def arc_len_km(poly, step_km):
    pts = np.array([[p["y"], p["x"]] for p in poly])
    return float(np.sum(np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])))) * step_km


def run_district(name, control_path, partition_path, gamma=1.5):
    control = robust_load(control_path)
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    feats = control["features"]
    by_id = {f["id"]: f for f in feats}
    trunks = [f for f in feats if f["kind"] == "trunk_valley"]
    children = {}
    for f in feats:
        p = f.get("joins")
        if p:
            children.setdefault(p, []).append(f)

    # --- 1. branching vs length ---
    rows = []
    for t in trunks:
        L = arc_len_km(t["centreline_native"], step_km)
        kids = children.get(t["id"], [])
        n_sec = sum(1 for k in kids if k.get("tier") == "generated_secondary")
        n_tert_direct = sum(1 for k in kids if k.get("tier") == "generated_tertiary")
        # tertiaries attached further down the tree (to secondaries that trace back to this trunk) -- count via id prefix
        n_tert_all = sum(1 for f in feats if f.get("tier") == "generated_tertiary" and t["id"] in f["id"])
        rows.append((L, n_sec, n_tert_all))
    rows.sort()
    buckets = np.array_split(rows, 4) if len(rows) >= 4 else [rows]
    print(f"\n[{name}] branching vs length (quartiles by trunk length, n={len(rows)} trunks)")
    for b in buckets:
        if len(b) == 0:
            continue
        Ls = [r[0] for r in b]; secs = [r[1] for r in b]; terts = [r[2] for r in b]
        print(f"  length {min(Ls):.1f}-{max(Ls):.1f} km (n={len(b)}): mean secondaries={np.mean(secs):.1f}, mean tertiaries={np.mean(terts):.1f}")
    corr_sec = float(np.corrcoef([r[0] for r in rows], [r[1] for r in rows])[0, 1]) if len(rows) > 1 else float("nan")
    corr_tert = float(np.corrcoef([r[0] for r in rows], [r[2] for r in rows])[0, 1]) if len(rows) > 1 else float("nan")
    print(f"  Pearson r(length, n_secondary)={corr_sec:.3f}  r(length, n_tertiary)={corr_tert:.3f}")

    # --- 2. shoreline-termination diagnostic ---
    part = np.load(partition_path)
    cls = part["cls"]
    H, W = cls.shape
    ocean_dist = ndimage.distance_transform_edt(cls != 0).astype(np.float32)
    water_dist = ndimage.distance_transform_edt(~np.isin(cls, [0, 2, 3])).astype(np.float32)  # any shore: sea/lake/channel
    authored = [f for f in feats if f.get("tier") == "authored_stroke"]
    within25, need_ext_small, beyond25 = 0, 0, []
    for f in authored:
        for which, pt in (("start", f["centreline_native"][0]), ("end", f["centreline_native"][-1])):
            py, px = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
            d_km = float(water_dist[py, px]) * step_km
            if d_km <= 1.0:
                pass  # already on shore
            elif d_km <= 25.0:
                within25 += 1
            else:
                beyond25.append((f["id"], which, round(d_km, 1)))
    print(f"[{name}] shoreline-termination diagnostic ({len(authored)} authored features, {len(authored) * 2} endpoints):")
    print(f"  endpoints 1-25 km from a shore (would snap under R136-1): {within25}")
    print(f"  endpoints >25 km from any shore (flag candidates, NOT extended): {len(beyond25)}")
    if beyond25:
        print("  sample flags:", beyond25[:10])

    # --- 3. mouth-width proposed distribution ---
    sizes = []
    for t in trunks:
        L = arc_len_km(t["centreline_native"], step_km)
        kids = children.get(t["id"], [])
        net = sum(arc_len_km(k["centreline_native"], step_km) for k in kids)
        sizes.append((t["id"], L, net, L + net))
    sizes.sort(key=lambda r: r[3])
    n = len(sizes)
    widths = []
    for rank, (tid, L, net, tot) in enumerate(sizes):
        s = rank / max(n - 1, 1)
        w = 1 + 14 * (s ** gamma)
        widths.append(w)
    print(f"[{name}] PROPOSED mouth-width distribution (W=1+14*s^{gamma}, s=rank by length+network, n={n} trunks): "
          f"min={min(widths):.2f} km, median={float(np.median(widths)):.2f} km, max={max(widths):.2f} km")
    return dict(branching_corr=dict(length_vs_secondary=corr_sec, length_vs_tertiary=corr_tert),
                shoreline=dict(within25=within25, beyond25=len(beyond25), beyond25_sample=beyond25[:30]),
                mouth_width=dict(gamma=gamma, min=min(widths), median=float(np.median(widths)), max=max(widths)))


out = {}
out["LP"] = run_district("LP", CONTROLS / "control_LPF-b1_full.json",
                          RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
out["KT"] = run_district("KT", CONTROLS / "control_KTF-b1_full.json",
                          RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
(RET / "code" / "r136_diagnostics_result.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
