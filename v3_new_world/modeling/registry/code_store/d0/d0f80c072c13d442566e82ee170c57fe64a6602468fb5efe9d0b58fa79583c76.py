"""agent_A v20 (2026-09-26) -- an OPTION, not in the driver: what a post-fit taper behind the held rim would do on a v20
run. The rim is 1 cell wide; where the range behind it is carved lower than the col it stands as a knife wall (rim_probe).
The option: every free mountain cell within TAPER_KM of a held rim cell (and within the foot distance of the crest) is
raised to at least rim - TAPER_G x distance (a ridge with ~27 deg flanks, never lowering). Post-fit only (the landscape
model's tiles are untouched), so this scratch pass on the saved surface is what a driver change would produce up to the
knee/clamp order. Measured: the cells raised and by how much, the rim's wall after the taper, the proof (the driver's own)
on the tapered surface, and the closed depressions the taper creates (a fill from the window edge before and after).

    python rim_taper_option.py <driver_v20.py> <slug> <field> <run dir> <y0> <x0> <h> <w> <out.json> [taper_km taper_g]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"


def closed_depth(z, land):
    """Depth of closed depressions on land (fill from the window border and from water)."""
    D8 = np.ones((3, 3), bool)
    seed = ~land.copy(); seed[0, :] = seed[-1, :] = seed[:, 0] = seed[:, -1] = True
    mk = np.where(seed, z, z.max() + 1e4)
    for _ in range(5000):
        nw = np.where(seed, z, np.maximum(ndimage.grey_erosion(mk, footprint=D8), z))
        if np.array_equal(nw, mk):
            break
        mk = nw
    return mk - z


def main():
    drv, slug, fld, rd = sys.argv[1:5]
    y0, x0, h, w = (int(v) for v in sys.argv[5:9])
    outp = sys.argv[9]
    TK = float(sys.argv[10]) if len(sys.argv) > 10 else 4.0
    TG = float(sys.argv[11]) if len(sys.argv) > 11 else 0.5
    spec = importlib.util.spec_from_file_location("drv", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz"); cls = P["cls"][sw]; lid = P["lake_id"][sw]
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    rows = D.pass_geometry(cls, F["protect"][sw], F["pass_col"][sw], zr, F["z_start"][sw].astype(np.float32), nt, y0, x0)
    z = np.load(Path(rd) / f"{slug}_lem.npy").astype(np.float64)
    dom = np.load(Path(rd) / f"{slug}_lem_domain.npy")
    zt = z.copy()
    out = dict(taper_km=TK, taper_g=TG, complexes={})
    for r in rows:
        if r["skip"]:
            continue
        bs = r["bs"]; rim = r["rim"] & ~dom[bs]
        if not rim.any():
            continue
        d_, (iy_, ix_) = ndimage.distance_transform_edt(~rim, sampling=(r["dyk"], r["dxk"]), return_indices=True)
        zb = zt[bs]
        floor = zb[iy_, ix_] - TG * d_ * 1000.0
        cand = r["mtn"] & ~r["cx"] & ~rim & dom[bs] & (d_ <= TK) & (r["dcr"] <= D.PASS_FOOT_KM + TK)
        up = cand & (zb < floor)
        rz = (floor - zb)[up]
        zb[up] = floor[up]
        out["complexes"][str(r["id"])] = dict(raised_px=int(up.sum()), raised_m_p50_p90_max=[round(float(np.percentile(rz, q)), 1) for q in (50, 90, 100)] if rz.size else None)
    land = ~(np.isin(cls, (0, 1, 2)) | (lid > 0))
    cd0 = closed_depth(z, land); cd1 = closed_depth(zt, land)
    out["closed_depressions"] = dict(before_px_gt5m=int((cd0 > 5).sum()), after_px_gt5m=int((cd1 > 5).sum()),
                                     new_px_gt5m=int(((cd1 > 5) & ~(cd0 > 5)).sum()), after_max_m=round(float(cd1.max()), 1))
    for r in rows:
        if r["skip"]:
            continue
        pr, _ = D.pass_route_proof(zt, r)
        ent = out["complexes"].setdefault(str(r["id"]), {})
        ent["proof_after"] = {k: pr.get(k) for k in ("ok", "bottleneck_foot_m", "bottleneck_foot30_m", "usable_crest_share")}
        bsr = r["bs"]; rim = r["rim"] & ~dom[bsr]; mt = r["mtn"] & ~r["rim"] & ~r["cx"]; zb = zt[bsr]
        dd = []
        for a, b in zip(*np.nonzero(rim)):
            nb = mt[max(0, a - 1):a + 2, max(0, b - 1):b + 2]
            if nb.any():
                dd.append(float(np.median(zb[max(0, a - 1):a + 2, max(0, b - 1):b + 2][nb]) - zb[a, b]))
        dd = np.array(dd)
        ent["after_wall_share"] = round(float((dd < 0).mean()), 3) if dd.size else None
        ent["after_neighbours_minus_rim_m_p10_p50"] = [round(float(np.percentile(dd, q)), 1) for q in (10, 50)] if dd.size else None
    out["changed_px_total"] = int((zt != z).sum())
    Path(outp).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


main()
