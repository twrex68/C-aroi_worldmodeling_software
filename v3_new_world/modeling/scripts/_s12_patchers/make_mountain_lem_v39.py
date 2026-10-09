#!/usr/bin/env python3
r"""make_mountain_lem_v39.py -- S1 (R123-4, audit F104): driver v39 = v38 + a LOCAL per-pixel strike for
--erod-bands, so a multi-range sheet (e.g. a 120 km Maris window, which got WORSE under v38's single domain-
averaged strike) can orient the oriented-noise erodibility bands to the LOCAL grain instead of one global mean.

  --erod-bands gains SET keys 'strike=domain|local' (default domain = v38 bit-exact), 'sscale=<km>' (default 60),
  'bins=<n>' (default 12), 'cmin=<0..1>' (default 0.2).
    * strike=domain: UNCHANGED -- main() still calls v38's own erod_band_field (byte-identical function) with the
      3-key cfg dict v38 always built (rel/along/across), so the output AND the tile signature text are v38
      bit-exact.
    * strike=local: main() calls the new erod_band_field_v39_local -- the structure tensor of the SAME low-pass
      start relief, smoothed at sscale_km (NOT averaged over the whole domain): a PER-PIXEL strike and coherence
      c = (l1-l2)/(l1+l2). An oriented band is built once per bin angle (0, 180/bins, ...) from the SAME base
      noise and the SAME along/across sigmas as v38 (rotate -> anisotropic gaussian -> rotate back); each pixel
      blends linearly between its two nearest bins (angles mod 180). Where c < cmin the blend moves toward an
      ISOTROPIC band (sigma = sqrt(along*across), same base noise) with weight (1 - c/cmin). The structure-tensor
      gradient uses the sheet's own per-axis cell size (dy_km, dx_km) from cearoi_s12_sheet_geom's nt.mean_step_km();
      the rotate/filter pipeline (geometric rotation, assumes square pixels, like v38's) uses the scalar step_km
      mean, as v38 does. A sheet over ~40M cells computes the field on a grid coarsened to <= 1.5 km (never coarser
      than across_km/3) and upsamples the final multiplier bilinearly (sscale_km=60 >> 1.5 km, so the tensor is not
      materially affected by the coarsening).

Null proof: this patcher runs with --check (byte-compare + sha256); the integrator/builder asserts np.array_equal
of a v39 (flags off, or --erod-bands with strike=domain) run against v38. Every REPL anchor occurs exactly once
(asserted).

    python make_mountain_lem_v39.py --src scripts/l3_mountain_lem_v38.py --out scripts/l3_mountain_lem_v39.py [--check]
"""
import argparse
import hashlib
from pathlib import Path

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v39 (2026-10-02, Sonnet 5 builder; R123-4, S1, audit F104): --erod-bands gains a LOCAL per-pixel\n"
            "strike (SET key strike=domain|local, default domain = v38 bit-exact). domain keeps v38's\n"
            "erod_band_field call UNCHANGED (one structure-tensor strike averaged over the whole growth domain).\n"
            "local computes a PER-PIXEL strike (erod_band_field_v39_local): the structure tensor of the same\n"
            "low-pass start relief, smoothed at sscale km (default 60, not domain-averaged); coherence\n"
            "c = (l1-l2)/(l1+l2). An oriented band is built for each of bins (default 12) strike angles from the\n"
            "SAME base noise and the SAME along/across sigmas as v38 (rotate -> anisotropic gaussian -> rotate\n"
            "back), blended per pixel between the two nearest bins (angles mod 180); where c < cmin (default 0.2)\n"
            "the blend moves toward an ISOTROPIC band (sigma = sqrt(along*across)) with weight (1 - c/cmin). A\n"
            "sheet over ~40M cells computes the field on a grid coarsened to <= 1.5 km (never coarser than\n"
            "across/3) and upsamples the multiplier bilinearly. Every flag off, or strike=domain, == v38 bit-exact.\n")

# ---- 1. _parse_erod_bands: add strike / sscale / bins / cmin to the SET (defaults reproduce v38 exactly) ----
OLD_PARSE = '''def _parse_erod_bands(spec):
    """v38 (tier-4): the --erod-bands SET 'rel=<kvar>;along=<km>;across=<km>' (defaults = Worker B [PROPOSED])."""
    cfg = dict(rel=0.9, along=28.0, across=4.5)
    for part in (spec or '').split(';'):
        part = part.strip()
        if not part:
            continue
        k, v = part.split('=')
        cfg[k.strip()] = float(v)
    return cfg
'''

NEW_PARSE = '''def _parse_erod_bands(spec):
    """v38 (tier-4): the --erod-bands SET 'rel=<kvar>;along=<km>;across=<km>' (defaults = Worker B [PROPOSED]).
    v39 (R123-4, S1, audit F104): + 'strike=domain|local' (default domain = v38 bit-exact), 'sscale=<km>'
    (default 60), 'bins=<n>' (default 12), 'cmin=<0..1>' (default 0.2) -- strike=local computes a per-pixel
    strike for multi-range sheets instead of the one domain-averaged strike."""
    cfg = dict(rel=0.9, along=28.0, across=4.5, strike='domain', sscale=60.0, bins=12, cmin=0.2)
    for part in (spec or '').split(';'):
        part = part.strip()
        if not part:
            continue
        k, v = part.split('=')
        k = k.strip()
        if k == 'strike':
            cfg[k] = v.strip()
        elif k == 'bins':
            cfg[k] = int(v)
        else:
            cfg[k] = float(v)
    return cfg
'''

# ---- 2. the new function, inserted right after erod_band_field (v38, UNCHANGED), before texture_preserving_fit ----
ERODLOCAL_FUNC = r'''def erod_band_field_v39_local(shape, step_km, dy_km, dx_km, relief, mask, slug, kvar=0.9, along_km=28.0, across_km=4.5,
                               sscale_km=60.0, bins=12, cmin=0.2):
    """v39 (R123-4, S1, audit F104): LOCAL per-pixel strike erodibility bands (ref erod_band_field's irregular
    anisotropic noise, same base noise / same along-across sigmas) -- for multi-range sheets where ONE domain-
    averaged strike (v38's erod_band_field) washes out several grains. The structure tensor of the same low-pass
    start relief is smoothed at sscale_km (NOT averaged over the whole domain): strike_local = per-pixel ridge
    orientation, coherence c = (l1-l2)/(l1+l2) in [0,1]. An oriented noise band is built once per bin angle (0,
    180/bins, ...) from the SAME base noise (rotate -> anisotropic gaussian(along_km, across_km) -> rotate back,
    exactly v38's construction); each pixel blends linearly between its two nearest bins (angles mod 180). Where
    c < cmin the blend moves toward an ISOTROPIC band (sigma = sqrt(along_km*across_km), same base noise) with
    weight (1 - c/cmin). Gradients/sigmas/angles use the sheet's own per-axis cell size (dy_km, dx_km); the
    rotate/filter pipeline (which assumes a square pixel grid, like v38's) uses the scalar step_km mean, as v38
    does. A sheet over ~40M cells computes on a grid coarsened to <= 1.5 km (never coarser than across_km/3) and
    upsamples the final multiplier bilinearly (sscale_km=60 >> 1.5 km, so the tensor is not materially affected).
    Returns (mult float32 HxW, strike_summary_deg (circular mean, a plain float for the tile signature), report);
    mult = 1.0 off `mask`. Debug per-pixel arrays are stashed on erod_band_field_v39_local._last (not JSON-safe,
    read directly by a harness; never placed in `report`)."""
    import hashlib
    import time as _time39
    H, W = shape
    s = float(step_km)
    dy = float(dy_km); dx = float(dx_km)
    t0 = _time39.perf_counter()
    rel_full = np.asarray(relief, np.float64)
    m_full = np.asarray(mask, bool)
    npx = H * W
    cstep_km = min(1.5, across_km / 3.0)
    factor = 1
    if npx > 40_000_000 and cstep_km > s:
        factor = max(1, int(round(cstep_km / s)))
    if factor > 1:
        Hc = max(1, int(round(H / factor))); Wc = max(1, int(round(W / factor)))
        zf = (Hc / H, Wc / W)
        rel = ndimage.zoom(rel_full, zf, order=1)
        m = ndimage.zoom(m_full.astype(np.float64), zf, order=1) > 0.5
        if m.shape != rel.shape:
            m = np.resize(m.astype(np.float64), rel.shape) > 0.5
        Hw, Ww = rel.shape
        dyc, dxc = dy * (H / Hw), dx * (W / Ww)
        sc = s * (H / Hw + W / Ww) / 2.0
    else:
        rel, m, dyc, dxc, sc = rel_full, m_full, dy, dx, s
        Hw, Ww = rel.shape
    t1 = _time39.perf_counter()
    lp = ndimage.gaussian_filter(np.where(m, rel, 0.0), (10.0 / dyc, 10.0 / dxc))
    gy, gx = np.gradient(lp, dyc, dxc)
    w2 = (float(sscale_km) / dyc, float(sscale_km) / dxc)
    jxx = ndimage.gaussian_filter(gx * gx, w2); jyy = ndimage.gaussian_filter(gy * gy, w2)
    jxy = ndimage.gaussian_filter(gx * gy, w2)
    th = 0.5 * np.arctan2(2.0 * jxy, jxx - jyy)
    strike_local = (np.degrees(th) + 90.0) % 180.0
    denom = jxx + jyy
    coh = np.zeros_like(denom)
    pos = denom > 1e-12
    coh[pos] = np.sqrt((jxx[pos] - jyy[pos]) ** 2 + 4.0 * jxy[pos] ** 2) / denom[pos]
    coh = np.clip(coh, 0.0, 1.0)
    del lp, gy, gx, jxx, jyy, jxy, th, denom, pos     # integrator (memory): free the tensor work arrays early
    t2 = _time39.perf_counter()
    seed = int(hashlib.sha256(f"erodband2:{slug}".encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    pad = int(np.ceil(max(along_km, across_km) / sc)) + 4
    base = rng.standard_normal((Hw + 2 * pad, Ww + 2 * pad))
    n_bins = max(2, int(bins))
    angles = [180.0 * i / n_bins for i in range(n_bins)]
    # integrator (memory): ONE bin at a time, accumulated with its per-pixel weight (each pixel uses only its two
    # nearest bins), instead of holding all n_bins full-size bands plus full-size index grids (18-28 GB on ET/LP).
    bin_w = 180.0 / n_bins
    idx_f = strike_local / bin_w
    i0 = (np.floor(idx_f).astype(np.int64) % n_bins).astype(np.int16)
    i1 = ((i0.astype(np.int64) + 1) % n_bins).astype(np.int16)
    frac = idx_f - np.floor(idx_f)
    del idx_f
    band_oriented = np.zeros((Hw, Ww), np.float64)
    for bi, ang in enumerate(angles):
        rot = ndimage.rotate(base, -ang, reshape=True, order=1, mode='reflect')
        rot = ndimage.gaussian_filter(rot, (along_km / sc, across_km / sc))
        back = ndimage.rotate(rot, ang, reshape=True, order=1, mode='reflect')
        del rot
        cy0, cx0 = back.shape[0] // 2, back.shape[1] // 2
        band = back[cy0 - Hw // 2: cy0 - Hw // 2 + Hw, cx0 - Ww // 2: cx0 - Ww // 2 + Ww]
        if band.shape != (Hw, Ww):
            band = np.resize(band, (Hw, Ww))
        sel0 = (i0 == bi); sel1 = (i1 == bi)
        band_oriented[sel0] += band[sel0] * (1.0 - frac[sel0])
        band_oriented[sel1] += band[sel1] * frac[sel1]
        del back, band, sel0, sel1
    del i0, i1, frac
    t3 = _time39.perf_counter()
    iso_sigma = float(np.sqrt(along_km * across_km)) / sc
    iso_full = ndimage.gaussian_filter(base, iso_sigma)
    del base
    cy0, cx0 = iso_full.shape[0] // 2, iso_full.shape[1] // 2
    iso_band = np.array(iso_full[cy0 - Hw // 2: cy0 - Hw // 2 + Hw, cx0 - Ww // 2: cx0 - Ww // 2 + Ww])
    del iso_full
    if iso_band.shape != (Hw, Ww):
        iso_band = np.resize(iso_band, (Hw, Ww))
    w_iso = np.where(coh < cmin, 1.0 - coh / max(cmin, 1e-9), 0.0)
    w_iso = np.clip(w_iso, 0.0, 1.0)
    band = band_oriented * (1.0 - w_iso) + iso_band * w_iso
    t4 = _time39.perf_counter()
    sel = band[m] if m.any() else band.ravel()
    band = (band - float(sel.mean())) / (float(sel.std()) + 1e-9)
    mult_c = np.exp(kvar * np.clip(band, -2.5, 2.5)).astype(np.float32)
    mult_c = np.where(m, mult_c, np.float32(1.0)).astype(np.float32)
    if factor > 1:
        mult = ndimage.zoom(mult_c, (H / Hw, W / Ww), order=1).astype(np.float32)
        if mult.shape != (H, W):
            mult = np.resize(mult, (H, W)).astype(np.float32)
        mult = np.where(m_full, mult, np.float32(1.0)).astype(np.float32)
    else:
        mult = mult_c
    t5 = _time39.perf_counter()
    mm = m if m.any() else np.ones_like(m, bool)
    braster = np.minimum(strike_local % 90.0, 90.0 - (strike_local % 90.0))
    strike_summary = float((np.degrees(np.arctan2(float(np.mean(np.sin(2.0 * np.radians(strike_local[mm])))),
                                                   float(np.mean(np.cos(2.0 * np.radians(strike_local[mm])))))) / 2.0) % 180.0)
    rep = dict(seed=seed, strike_mode='local', sscale_km=float(sscale_km), bins=int(n_bins), cmin=float(cmin),
               kvar=float(kvar), along_km=float(along_km), across_km=float(across_km), step_km=round(s, 4),
               dy_km=round(dy, 4), dx_km=round(dx, 4), coarsened=bool(factor > 1), coarsen_factor=int(factor),
               coarse_shape=[int(Hw), int(Ww)], px=int(m_full.sum()), strike_mean_deg=round(strike_summary, 1),
               strike_from_raster_deg_p10_p50_p90=[round(float(np.percentile(braster[mm], q)), 1) for q in (10, 50, 90)],
               coherence_p10_p50_p90=[round(float(np.percentile(coh[mm], q)), 3) for q in (10, 50, 90)],
               share_mask_c_lt_cmin=round(float((coh[mm] < cmin).mean()), 4),
               mult_p10_p50_p90=[round(float(np.percentile(mult[m_full], q)), 4) for q in (10, 50, 90)] if m_full.any() else None,
               timing_s=dict(setup=round(t1 - t0, 3), tensor=round(t2 - t1, 3), bins=round(t3 - t2, 3),
                             blend=round(t4 - t3, 3), upsample=round(t5 - t4, 3), total=round(t5 - t0, 3)),
               note="[S1/F104] per-pixel local strike (structure tensor smoothed at sscale_km, not domain-averaged); "
                    "bins-interpolated oriented noise blended toward isotropic where coherence < cmin; the "
                    "rotate/filter pipeline uses the scalar mean step for along/across sigmas (v38's own convention); "
                    "the gradient/tensor for strike+coherence uses the sheet's own per-axis dy_km/dx_km")
    erod_band_field_v39_local._last = dict(strike_local=strike_local.astype(np.float32), coherence=coh.astype(np.float32), mask=m, shape=(Hw, Ww),
                                            coarsened=bool(factor > 1), factor=int(factor), dy_km=dyc, dx_km=dxc)
    return mult, strike_summary, rep


'''

OLD_BOUNDARY = '''    return mult, strike, rep


def texture_preserving_fit(z_raw, z_fit, env_km, s):
'''

NEW_BOUNDARY = ('    return mult, strike, rep\n\n\n' + ERODLOCAL_FUNC +
                'def texture_preserving_fit(z_raw, z_fit, env_km, s):\n')

# ---- 3. the --erod-bands CLI help text (documents the new SET keys; no behaviour change) ----
OLD_CLI = '''    ap.add_argument("--erod-bands", nargs="?", const="", default=None, help="v38 (R123-4, tier-4): spatially correlated erodibility bands folded into the native erodibility during growth (K *= exp(kvar*band); band ALONG the domain strike, irregular, seed sha256('erodband2:'+slug)); optional SET 'rel=0.9;along=28;across=4.5' (off = v37)")
'''

NEW_CLI = '''    ap.add_argument("--erod-bands", nargs="?", const="", default=None, help="v38 (R123-4, tier-4): spatially correlated erodibility bands folded into the native erodibility during growth (K *= exp(kvar*band); band ALONG the domain strike, irregular, seed sha256('erodband2:'+slug)); optional SET 'rel=0.9;along=28;across=4.5;strike=domain|local;sscale=60;bins=12;cmin=0.2' (v39, R123-4 S1: strike=local is a per-pixel strike instead of one domain-averaged strike; off = v37; strike=domain == v38 bit-exact)")
'''

# ---- 4. the main() call site: dispatch on eb_cfg['strike'] (domain path calls v38's own erod_band_field,
#      UNCHANGED, with the EXACT 3-key signature cfg v38 always built, so its output and signature text are
#      v38 bit-exact; local path calls the new function and signs with the full 7-key cfg) ----
OLD_CALL = '''    eb_rep = None       # v38 (R123-4, tier-4): erod-bands folded into the native erodibility km (applied during growth)
    if a.erod_bands is not None:
        eb_cfg = _parse_erod_bands(a.erod_bands)
        eb_mask = dom.copy()     # the growth domain (rough country); its strike orients the bands
        eb_mult, eb_strike, eb_rep = erod_band_field(km.shape, step, zs, eb_mask, slug, eb_cfg['rel'], eb_cfg['along'], eb_cfg['across'])
        km = (np.asarray(km, np.float32) * eb_mult).astype(np.float32)
        sig = sig + '|eb38:' + json.dumps(dict(cfg=eb_cfg, strike=round(float(eb_strike), 1)), sort_keys=True)
        print('v38 erod-bands (R123-4):', eb_rep, flush=True)
'''

NEW_CALL = '''    eb_rep = None       # v38 (R123-4, tier-4): erod-bands folded into the native erodibility km (applied during growth)
    if a.erod_bands is not None:
        eb_cfg = _parse_erod_bands(a.erod_bands)
        eb_mask = dom.copy()     # the growth domain (rough country); its strike orients the bands
        if eb_cfg.get('strike', 'domain') == 'local':
            eb_dy_km, eb_dx_km = (float(v_) for v_ in nt.mean_step_km())   # v39 (S1, F104): the sheet's per-axis cell size
            eb_mult, eb_strike, eb_rep = erod_band_field_v39_local(km.shape, step, eb_dy_km, eb_dx_km, zs, eb_mask, slug,
                                                                    eb_cfg['rel'], eb_cfg['along'], eb_cfg['across'],
                                                                    eb_cfg['sscale'], int(eb_cfg['bins']), eb_cfg['cmin'])
            eb_sig_cfg = eb_cfg
        else:
            eb_mult, eb_strike, eb_rep = erod_band_field(km.shape, step, zs, eb_mask, slug, eb_cfg['rel'], eb_cfg['along'], eb_cfg['across'])
            eb_sig_cfg = dict(rel=eb_cfg['rel'], along=eb_cfg['along'], across=eb_cfg['across'])   # v39: domain path's signature text == v38's exactly
        km = (np.asarray(km, np.float32) * eb_mult).astype(np.float32)
        sig = sig + '|eb38:' + json.dumps(dict(cfg=eb_sig_cfg, strike=round(float(eb_strike), 1)), sort_keys=True)
        print('v38 erod-bands (R123-4):', eb_rep, flush=True)
'''

REPL = [
    (OLD_PARSE, NEW_PARSE),
    (OLD_BOUNDARY, NEW_BOUNDARY),
    (OLD_CLI, NEW_CLI),
    (OLD_CALL, NEW_CALL),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    assert text.count("def erod_band_field_v39_local(") == 1, "the new local-strike function is missing or duplicated"
    assert text.count("def erod_band_field(") == 1, "v38's erod_band_field must stay a single, unchanged copy"
    assert text.count("eb_sig_cfg = eb_cfg") == 1, "the local-mode signature dispatch is wrong"
    assert text.count("eb_sig_cfg = dict(rel=eb_cfg['rel'], along=eb_cfg['along'], across=eb_cfg['across'])") == 1, \
        "the domain-mode signature must match v38's exact 3-key cfg"
    assert "strike=domain|local" in text
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\nv38 "), f"unexpected source head: {text[:60]!r}"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(raw).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print(f"wrote {out} from {src}")
    print("src sha256", hashlib.sha256(raw).hexdigest())
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
