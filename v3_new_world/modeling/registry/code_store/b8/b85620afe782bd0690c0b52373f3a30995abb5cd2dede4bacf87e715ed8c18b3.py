"""agent_H: emulate v32's hill-kind fit (part 3, with part 2's exclusion) on a run's RAW model (read-only), with variants.
python emu.py RUN GROUP [variant ...]; variant = key=val,key=val (margin, q, excl, sloc_km, capk)
The fit is post-model: on the bound-region cells zu = the raw model (the range / margin rescales do not touch them),
zsu = the field's z_start (the fit's record start), tm / tp = the field's upl_mean / upl_peak; the knee as the driver's."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

AG = Path(__file__).resolve().parent
sys.path.insert(0, str(AG))
from measure import coherence, load  # noqa: E402

import cearoi_native_geom_v1 as G  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")


def knee(v, zsv, cap):
    k0 = zsv + 0.8 * (cap - zsv)
    span = np.maximum(cap - k0, 1e-3)
    return np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)


def masked_local_p(vals, mask, q, sig):
    """local q-quantile proxy: the local mean + k x local sd of vals over mask (Gaussian sigma sig px)"""
    den = ndimage.gaussian_filter(mask.astype(np.float64), sig, mode="constant")
    m1 = ndimage.gaussian_filter(np.where(mask, vals, 0.0), sig, mode="constant") / np.maximum(den, 1e-9)
    m2 = ndimage.gaussian_filter(np.where(mask, vals * vals, 0.0), sig, mode="constant") / np.maximum(den, 1e-9)
    return m1, np.sqrt(np.maximum(m2 - m1 * m1, 0.0))


def local_s(ratio, ab, yy, xx, By, Bx, q, s_glob, nmin=200):
    """block p-q of ratio over the above-mean kept cells, blocks By x Bx cells (global grid), each block's statistic over
    its 3x3 block neighbourhood; s_b = min(1, 1/e_b); log s smoothed over 1 block and bilinearly sampled at the cells."""
    by = yy // By; bx = xx // Bx
    b0y, b0x = int(by.min()), int(bx.min())
    ny, nx = int(by.max()) - b0y + 1, int(bx.max()) - b0x + 1
    lab = (by - b0y) * nx + (bx - b0x)
    sb = np.full((ny, nx), np.nan)
    order = np.argsort(lab[ab], kind="stable"); la = lab[ab][order]; ra = ratio[ab][order]
    starts = np.searchsorted(la, np.arange(ny * nx)); ends = np.searchsorted(la, np.arange(ny * nx), side="right")
    for iy in range(ny):
        for ix in range(nx):
            parts = []
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    jy, jx = iy + dy, ix + dx
                    if 0 <= jy < ny and 0 <= jx < nx:
                        k = jy * nx + jx
                        if ends[k] > starts[k]:
                            parts.append(ra[starts[k]:ends[k]])
            if parts:
                v = np.concatenate(parts)
                if v.size >= nmin:
                    e = float(np.percentile(v, q)); sb[iy, ix] = min(1.0, 1.0 / e) if e > 0 else 1.0
    sb = np.where(np.isfinite(sb), sb, s_glob)
    ls = ndimage.gaussian_filter(np.log(sb), 1.0, mode="nearest")
    fy = (yy - b0y * By + 0.5) / By - 0.5; fx = (xx - b0x * Bx + 0.5) / Bx - 0.5
    return np.minimum(np.exp(ndimage.map_coordinates(ls, [fy, fx], order=1, mode="nearest")), 1.0), sb


def fit(zu, zsu, tm, tp, kept, margin=150.0, q=99.0, capk=1.4, sloc=None, yy=None, xx=None, dyx=None):
    rise = np.maximum(tm - zsu, 0.0)
    lam = float((tm[kept].mean() - zu[kept].mean()) / max(float(rise[kept].mean()), 1e-6))
    zl = zu + lam * rise
    mw = np.maximum(tp - tm, margin)
    ab = (zl > tm) & kept
    e = float(np.percentile(((zl - tm) / mw)[ab], q)) if ab.any() else 0.0
    s = min(1.0, 1.0 / e) if e > 0 else 1.0
    info = dict(lam=round(lam, 4), e=round(e, 3), s=round(s, 4))
    if sloc:
        By, Bx = max(2, int(round(sloc / dyx[0]))), max(2, int(round(sloc / dyx[1])))
        for it in range(3):
            sc, sb = local_s((zl - tm) / mw, ab, yy, xx, By, Bx, q, s)
            lam = float((sc[kept] * (tm[kept] - zu[kept])).sum() / max(float((sc[kept] * rise[kept]).sum()), 1e-6))
            zl = zu + lam * rise; ab = (zl > tm) & kept
        info.update(lam_loc=round(lam, 4), s_cell_p10_p50_p90=[round(float(np.percentile(sc, qq)), 3) for qq in (10, 50, 90)], blocks=list(sb.shape))
        z = tm + sc * (zl - tm)
    else:
        z = tm + s * (zl - tm)
    cap = tm + capk * mw
    return knee(z, zsu, cap), info, cap


def main():
    name, grp = sys.argv[1], int(sys.argv[2])
    variants = sys.argv[3:] or ["q=99"]
    cmd, slug, fdir, (y0, x0, h, w), run, rep = load(name)
    F = np.load(fdir / f"{slug}_uplift_field.npz")
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    table = json.loads((fdir / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    P = np.load(RF / table["inputs"]["partition"] / f"{slug}_partition.npz"); clsF = P["cls"]; cls = clsF[sw]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    dyk, dxk = (float(v) for v in nt.step_km(float(np.asarray(nt.latlon(y0 + h / 2, x0 + w / 2)[0]))))
    dyx = nt.mean_step_km(); step = float(np.mean(dyx))
    raw = np.load(run / f"{slug}_lem_raw.npy").astype(np.float64); fin = np.load(run / f"{slug}_lem.npy").astype(np.float64)
    dom = np.load(run / f"{slug}_lem_domain.npy")
    upl = F["upl_type"][sw]; ug = F["upl_group"][sw]
    sel = dom & (upl == 2) & (ug == grp)
    zsF = F["z_start"][sw].astype(np.float32).astype(np.float64)
    tm = F["upl_mean"][sw].astype(np.float64); tp = F["upl_peak"][sw].astype(np.float64)
    Hf, Wf = clsF.shape
    pad = int(np.ceil(10.0 / min(dyx))) + 2
    ya, yb, xa, xb = max(0, y0 - pad), min(Hf, y0 + h + pad), max(0, x0 - pad), min(Wf, x0 + w + pad)
    ln = clsF[ya:yb, xa:xb] == 5
    dl = ndimage.distance_transform_edt(~ln, sampling=dyx)[y0 - ya:y0 - ya + h, x0 - xa:x0 - xa + w] if ln.any() else np.full((h, w), np.inf)
    r5f = ndimage.maximum_filter(fin, 5) - ndimage.minimum_filter(fin, 5)
    plain = sel & ~np.isin(cls, (4, 5, 6, 11))
    print(json.dumps(dict(run=name, final_plain_r5_p50=round(float(np.median(r5f[plain & (dl > 10)])), 1)) ))
    for v in variants:
        kw = dict(margin=150.0, q=99.0, capk=1.4, excl=10.0)
        for it in [t for t in v.split(",") if t]:
            k, val = it.split("="); kw[k] = float(val)
        kept = sel & (dl > kw["excl"])
        if kw.get("stamp"):
            stp = np.isin(clsF[ya:yb, xa:xb], (4, 5, 11))
            ds = ndimage.distance_transform_edt(~stp, sampling=dyx)[y0 - ya:y0 - ya + h, x0 - xa:x0 - xa + w] if stp.any() else np.full((h, w), np.inf)
            kept &= ds > kw["stamp"]
        if kw.get("edge"):
            ug_ = F["upl_group"][ya:yb, xa:xb]; ut_ = F["upl_type"][ya:yb, xa:xb]; cl_ = clsF[ya:yb, xa:xb]
            oth = ~((ut_ == 2) & (ug_ == grp)) & ~np.isin(cl_, (0, 1, 2)) & ((cl_ != 12) | (ut_ > 0))
            de = ndimage.distance_transform_edt(~oth, sampling=dyx)[y0 - ya:y0 - ya + h, x0 - xa:x0 - xa + w] if oth.any() else np.full((h, w), np.inf)
            kept &= de > kw["edge"]
        zu = raw[sel]; zsu = zsF[sel]; tmv = tm[sel]; tpv = tp[sel]; kv = kept[sel]
        yy, xx = np.nonzero(sel)
        zf, info, cap = fit(zu, zsu, tmv, tpv, kv, kw["margin"], kw["q"], kw["capk"], sloc=kw.get("sloc"), yy=yy + y0, xx=xx + x0, dyx=dyx)
        z = fin.copy(); z[sel] = zf
        r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
        n9 = max(5, int(round(9.0 / step)) | 1)
        r9 = ndimage.maximum_filter(z, n9) - ndimage.minimum_filter(z, n9)
        pk = plain & kept
        at = zf >= cap - 5.0
        out = dict(variant=v, **info, rel_err_all=round(float(zf.mean() - tmv.mean()) / tmv.mean(), 4),
                   plain_r5_p10_p50_p90=[round(float(np.percentile(r5[pk], qq)), 1) for qq in (10, 50, 90)], plain_r9_p50=round(float(np.median(r9[pk])), 1),
                   smooth=round(float((r5[pk] < 10).mean()), 4), within5_cap=round(float(at.mean()), 4), within5_cap_kept=round(float(at[kv].mean()), 4),
                   within5_cap_excl=round(float(at[~kv].mean()), 4) if (~kv).any() else None,
                   emu_vs_final_maxabs=round(float(np.abs(zf - fin[sel]).max()), 4) if v == "q=99" else None,
                   coh=(coherence(z, pk, dyk, dxk) or {}).get("p50"))
        print(json.dumps(out))


if __name__ == "__main__":
    main()
