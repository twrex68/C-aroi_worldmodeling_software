"""agent_H: what ONE group-wide s does to a region made of two windows' cells (read-only emulation): the KT-1 cells of
W2 (the bulk, thin margin) and of the lone-dome window, each with its own v32 raw model, fitted as ONE group (lambda and
e99' over the union, as the full sheet's KT-1 group is) -- against each window fitted alone, and the local-s variant.
python emu_union.py RUN_A RUN_B GROUP [sloc]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

AG = Path(__file__).resolve().parent
sys.path.insert(0, str(AG))
from emu import fit  # noqa: E402
from measure import load  # noqa: E402

import cearoi_native_geom_v1 as G  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")


def prep(name, grp):
    cmd, slug, fdir, (y0, x0, h, w), run, rep = load(name)
    F = np.load(fdir / f"{slug}_uplift_field.npz"); sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    table = json.loads((fdir / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    clsF = np.load(RF / table["inputs"]["partition"] / f"{slug}_partition.npz")["cls"]; cls = clsF[sw]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json"); dyx = nt.mean_step_km()
    raw = np.load(run / f"{slug}_lem_raw.npy").astype(np.float64); fin = np.load(run / f"{slug}_lem.npy").astype(np.float64)
    dom = np.load(run / f"{slug}_lem_domain.npy")
    sel = dom & (F["upl_type"][sw] == 2) & (F["upl_group"][sw] == grp)
    Hf, Wf = clsF.shape; pad = int(np.ceil(10.0 / min(dyx))) + 2
    ya, yb, xa, xb = max(0, y0 - pad), min(Hf, y0 + h + pad), max(0, x0 - pad), min(Wf, x0 + w + pad)
    ln = clsF[ya:yb, xa:xb] == 5
    dl = ndimage.distance_transform_edt(~ln, sampling=dyx)[y0 - ya:y0 - ya + h, x0 - xa:x0 - xa + w] if ln.any() else np.full((h, w), np.inf)
    yy, xx = np.nonzero(sel)
    return dict(name=name, sel=sel, fin=fin, raw=raw, cls=cls, kept=(dl > 10.0)[sel], zu=raw[sel], zsu=F["z_start"][sw].astype(np.float64)[sel],
                tm=F["upl_mean"][sw].astype(np.float64)[sel], tp=F["upl_peak"][sw].astype(np.float64)[sel], yy=yy + y0, xx=xx + x0, dyx=dyx)


def relief(p, zf):
    z = p["fin"].copy(); z[p["sel"]] = zf
    r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
    pk = np.zeros(z.shape, bool); pk[p["sel"]] = p["kept"]; pk &= ~np.isin(p["cls"], (4, 5, 6, 11))
    return round(float(np.median(r5[pk])), 1)


def main():
    a, b, grp = sys.argv[1], sys.argv[2], int(sys.argv[3])
    sloc = float(sys.argv[4]) if len(sys.argv) > 4 else 30.0
    A, B = prep(a, grp), prep(b, grp)
    for p in (A, B):
        zf, info, _ = fit(p["zu"], p["zsu"], p["tm"], p["tp"], p["kept"])
        print(json.dumps(dict(fit="alone", window=p["name"], px=int(p["sel"].sum()), **info, plain_r5_p50=relief(p, zf))))
    cat = {k: np.concatenate([A[k], B[k]]) for k in ("zu", "zsu", "tm", "tp", "kept", "yy", "xx")}
    n = A["zu"].size
    for lab, kw in (("union, one s (the spec)", {}), (f"union, local s {sloc:g} km", dict(sloc=sloc, yy=cat["yy"], xx=cat["xx"], dyx=A["dyx"]))):
        zf, info, _ = fit(cat["zu"], cat["zsu"], cat["tm"], cat["tp"], cat["kept"], **kw)
        print(json.dumps(dict(fit=lab, px=int(cat["zu"].size), **info, plain_r5_p50_A=relief(A, zf[:n]), plain_r5_p50_B=relief(B, zf[n:]),
                              rel_err_all=round(float(zf.mean() - cat["tm"].mean()) / float(cat["tm"].mean()), 4))))


if __name__ == "__main__":
    main()
