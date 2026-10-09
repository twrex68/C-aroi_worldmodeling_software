#!/usr/bin/env python3
r"""make_mountain_lem_v38.py -- Builder B (R123-4, the Cëaroi medium update): driver v38 = v37 + THREE independent,
composable, default-OFF flags for the comb/orientation repair, written as argument-only / gated additions so the
NULL path (all three off) is v37 BIT-FOR-BIT.

  1. --routing {d8,dinf}  (default d8): Stage-D growth through cearoi_erosion_v7 (the import swaps v6->v7; v7 with
     routing='d8' delegates to v6 unchanged). dinf = D-infinity (Tarboton) receivers/accumulation/incision/sediment
     -- a less raster-locked drainage skeleton. Threaded to each worker through the job dict + a per-worker global
     (_ROUTING38) read in _grow's erode() call. Active -> the base signature gains '|rt38:dinf' so every grown tile
     re-rolls; off -> no suffix, tiles resume bit-for-bit.
  2. --erod-bands [SET]  (default off): spatially correlated erodibility bands folded into the native erodibility km
     during growth (K *= exp(kvar*band)); the band runs ALONG the domain strike (structure tensor of the start
     relief), irregular, DETERMINISTIC seed sha256('erodband2:'+slug) -- never a tile index / hash(). [PROPOSED] SET
     'rel=0.9;along=28;across=4.5' (Worker B). Folded into km in main() BEFORE the tiles are built, so the band
     resamples seamlessly with km and reaches every tile; active -> '|eb38:...' on the base signature.
  3. --fit-texture-preserve [SET]  (default off): POST-MODEL tier-1 re-fit -- keep the fitted low-pass envelope
     (heights / ruled relief unchanged) but restore the RAW normalised high-pass texture at the fitted amplitude on
     the upland/fjord-upland fitted cells. Applied once in main() just before the gate block (so the gates and the
     final diagnostics see the restored surface) and before the _lem.npy save. It does NOT change growth, so the
     TILE SIGNATURE IS UNCHANGED (grown tiles resume). [PROPOSED] SET 'env=10;types=1,2'.

EXTENSION POINT (C1 mountain-interiors, C2 fjord-district): a documented block is inserted before _grow for their
later, independent flags -- do NOT implement their logic here.

Null proof: this patcher runs with --check (byte-compare + sha256) and the integrator asserts np.array_equal of a
v38 (all flags off) --window run against v37. Every REPL anchor occurs exactly once (asserted).

    python make_mountain_lem_v38.py --src scripts/l3_mountain_lem_v37.py --out scripts/l3_mountain_lem_v38.py [--check]
"""
import argparse
import hashlib
from pathlib import Path

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v38 (2026-10-02, Builder B; R123-4, the medium update -- comb/orientation repair): THREE independent,\n"
            "default-OFF flags, all argument-only / gated so every flag off == v37 bit-exact. --routing {d8,dinf}\n"
            "(Stage-D flow through cearoi_erosion_v7; dinf = D-infinity receivers+accumulation+incision+sediment, a\n"
            "less raster-locked skeleton; threaded per worker via _ROUTING38; '|rt38:dinf' on the base signature when\n"
            "on). --erod-bands (spatially correlated erodibility bands ALONG the domain strike folded into km during\n"
            "growth, deterministic seed sha256('erodband2:'+slug); '|eb38:...' when on). --fit-texture-preserve\n"
            "(post-model: restore the raw high-pass texture at the fitted envelope amplitude on the upland fitted\n"
            "cells; the tile signature is UNCHANGED). A documented C1/C2 extension point precedes _grow.\n")

# the module global + helpers + extension point, inserted immediately before `def _grow(`
HELPERS = r'''_ROUTING38 = 'd8'   # v38 (R123-4): the Stage-D routing for this worker's _grow calls; set per job at the top of _tile_job


# ======================================================================================================================
# v38 EXTENSION POINT (R123-4) -- for the later, INDEPENDENT flags of the mountain-interiors (C1) and fjord-district (C2)
# builders. Follow the pattern of --routing / --erod-bands / --fit-texture-preserve, keeping each flag orthogonal:
#   * a flag that changes GROWTH: fold its field into an existing per-tile input (like --erod-bands into km) in main()
#     BEFORE the tiles are built, OR thread a scalar/mode to each worker through the job dict + a per-worker module
#     global set at the top of _tile_job (like _ROUTING38), then append a distinct '|<tag>:...' suffix to the base
#     `sig` so ONLY the affected tiles re-roll (unaffected tiles resume their checkpoints bit-for-bit);
#   * a POST-MODEL flag (like --fit-texture-preserve): apply it in main() just before the gate block and the _lem.npy
#     save, and DO NOT touch the tile signature.
# Each flag gets its own `if a.flag:` block and its own `--flag` (default off). Do NOT implement C1/C2 logic here.
# ======================================================================================================================


def _parse_erod_bands(spec):
    """v38 (tier-4): the --erod-bands SET 'rel=<kvar>;along=<km>;across=<km>' (defaults = Worker B [PROPOSED])."""
    cfg = dict(rel=0.9, along=28.0, across=4.5)
    for part in (spec or '').split(';'):
        part = part.strip()
        if not part:
            continue
        k, v = part.split('=')
        cfg[k.strip()] = float(v)
    return cfg


def _parse_ftp(spec):
    """v38 (tier-1): the --fit-texture-preserve SET 'env=<km>;types=<a,b,...>' (default env=10 km, upland types 1,2)."""
    cfg = dict(env=10.0, types=(1, 2))
    for part in (spec or '').split(';'):
        part = part.strip()
        if not part:
            continue
        k, v = part.split('=')
        k = k.strip()
        if k == 'types':
            cfg['types'] = tuple(int(x) for x in v.split(',') if x.strip())
        else:
            cfg[k] = float(v)
    return cfg


def erod_band_field(shape, step_km, relief, mask, slug, kvar=0.9, along_km=28.0, across_km=4.5):
    """v38 (tier-4): IRREGULAR correlated resistant/erodible bands with a geological grain (ref
    worker_B/proof_erod_bands_v1.oriented_bands): anisotropic correlated noise, long correlation ALONG the DOMAIN
    strike (structure tensor of the low-pass start relief), short across; K *= exp(kvar*band). Seed = a stable
    geographic hash of the slug (not the tile index, not per-pixel). Returns (mult float32 HxW, strike_deg, report);
    mult = 1.0 off `mask`. [PROPOSED] a single domain strike (valid for a single-range window; the integrator may
    upgrade to a per-group strike before a multi-range full-sheet rollout -- see the report)."""
    import hashlib
    H, W = shape
    s = float(step_km)
    rel = np.asarray(relief, np.float64)
    m = np.asarray(mask, bool)
    lp = ndimage.gaussian_filter(np.where(m, rel, 0.0), 10.0 / s)
    gy, gx = np.gradient(lp)
    w2 = 20.0 / s
    jxx = ndimage.gaussian_filter(gx * gx, w2); jyy = ndimage.gaussian_filter(gy * gy, w2)
    jxy = ndimage.gaussian_filter(gx * gy, w2)
    if m.any():
        th = 0.5 * np.arctan2(2.0 * float(jxy[m].mean()), float(jxx[m].mean()) - float(jyy[m].mean()))
    else:
        th = 0.0
    strike = float((np.degrees(th) + 90.0) % 180.0)        # the ridge runs across the mean gradient
    seed = int(hashlib.sha256(f"erodband2:{slug}".encode()).hexdigest()[:8], 16)   # DETERMINISTIC geographic seed
    rng = np.random.default_rng(seed)
    pad = int(np.ceil(max(along_km, across_km) / s)) + 4
    base = rng.standard_normal((H + 2 * pad, W + 2 * pad))
    rot = ndimage.rotate(base, -strike, reshape=True, order=1, mode='reflect')
    rot = ndimage.gaussian_filter(rot, (along_km / s, across_km / s))
    back = ndimage.rotate(rot, strike, reshape=True, order=1, mode='reflect')
    cy0, cx0 = back.shape[0] // 2, back.shape[1] // 2
    band = back[cy0 - H // 2: cy0 - H // 2 + H, cx0 - W // 2: cx0 - W // 2 + W]
    if band.shape != (H, W):
        band = np.resize(band, (H, W))
    sel = band[m] if m.any() else band.ravel()
    band = (band - float(sel.mean())) / (float(sel.std()) + 1e-9)
    mult = np.exp(kvar * np.clip(band, -2.5, 2.5)).astype(np.float32)
    mult = np.where(m, mult, np.float32(1.0)).astype(np.float32)
    rep = dict(seed=seed, strike_deg=round(strike, 1),
               band_from_raster_deg=round(min(strike % 90.0, 90.0 - (strike % 90.0)), 1),
               kvar=float(kvar), along_km=float(along_km), across_km=float(across_km), step_km=round(s, 4),
               px=int(m.sum()), mult_p10_p50_p90=[round(float(np.percentile(mult[m], q)), 4) for q in (10, 50, 90)] if m.any() else None,
               note="[PROPOSED] single domain strike; a multi-range sheet may need a per-group strike")
    return mult, strike, rep


def texture_preserving_fit(z_raw, z_fit, env_km, s):
    """v38 (tier-1; ref worker_B/repair_proofs_v1.texture_preserving_fit): keep the fitted LOW-pass envelope
    (heights / ruled relief unchanged) but restore the RAW normalised high-pass texture at the fitted local
    amplitude. A FIT-ONLY operation on the saved raw + fitted fields (no re-evolution)."""
    lp_fit = ndimage.gaussian_filter(z_fit, env_km / s)
    lp_raw = ndimage.gaussian_filter(z_raw, env_km / s)
    hp_raw = z_raw - lp_raw
    hp_fit = z_fit - ndimage.gaussian_filter(z_fit, env_km / s)
    aw = max(env_km, 12.0) / s
    amp_raw = np.sqrt(ndimage.gaussian_filter(hp_raw * hp_raw, aw)) + 1e-6
    amp_fit = np.sqrt(ndimage.gaussian_filter(hp_fit * hp_fit, aw)) + 1e-6
    return lp_fit + hp_raw * (amp_fit / amp_raw)


'''

REPL = [
    # 1. the engine import: v6 -> v7 (v7 re-exports v6; routing='d8' delegates to v6 bit-for-bit)
    ("import cearoi_erosion_v6 as E5\n",
     "import cearoi_erosion_v7 as E5     # v38 (R123-4): the engine with the D-infinity option (routing='d8' == v6 bit-exact)\n"),

    # 2. the module global + helpers + the C1/C2 extension point, immediately before _grow
    ("def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False):\n",
     HELPERS + "def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False):\n"),

    # 3. _grow's erode() call gains the routing (the per-worker global; default 'd8' = v6 path)
    ("                            fill_mode='drain', uplift=U_, acc_crit_km2=acc_, stop=None if no_stop else stop_, track_mask=track_)\n",
     "                            fill_mode='drain', uplift=U_, acc_crit_km2=acc_, stop=None if no_stop else stop_, track_mask=track_, routing=_ROUTING38)   # v38 (R123-4)\n"),

    # 4. _tile_job sets the per-worker routing global from the job (spawned workers see it for their _grow calls)
    ("    kalp, Dd, u0, acc_scale, dt, max_steps, iso_mode, sig = (job[k] for k in ('kalp', 'D', 'u0', 'acc_scale', 'dt', 'max_steps', 'iso_mode', 'sig'))\n",
     "    kalp, Dd, u0, acc_scale, dt, max_steps, iso_mode, sig = (job[k] for k in ('kalp', 'D', 'u0', 'acc_scale', 'dt', 'max_steps', 'iso_mode', 'sig'))\n"
     "    global _ROUTING38; _ROUTING38 = job.get('routing', 'd8')   # v38 (R123-4): the routing for this worker's _grow calls\n"),

    # 5. the new CLI flags, before parse_args
    ("    a = ap.parse_args()\n",
     "    ap.add_argument(\"--routing\", choices=(\"d8\", \"dinf\"), default=\"d8\", help=\"v38 (R123-4, tier-3): Stage-D flow through cearoi_erosion_v7; dinf = D-infinity (Tarboton) receivers+accumulation+incision+sediment (less raster-locked drainage); off = d8 == v37 bit-exact\")\n"
     "    ap.add_argument(\"--erod-bands\", nargs=\"?\", const=\"\", default=None, help=\"v38 (R123-4, tier-4): spatially correlated erodibility bands folded into the native erodibility during growth (K *= exp(kvar*band); band ALONG the domain strike, irregular, seed sha256('erodband2:'+slug)); optional SET 'rel=0.9;along=28;across=4.5' (off = v37)\")\n"
     "    ap.add_argument(\"--fit-texture-preserve\", nargs=\"?\", const=\"\", default=None, help=\"v38 (R123-4, tier-1): post-model, restore the raw high-pass texture at the fitted envelope amplitude on the upland/fjord-upland fitted cells (heights/relief envelope unchanged); optional SET 'env=10;types=1,2' (off = v37; the tile signature is unchanged)\")\n"
     "    a = ap.parse_args()\n"),

    # 6. the erod-bands fold into km + the routing / bands signature suffixes (main(), after the uh21 block)
    ("        sig = sig + f'|uh21:{UPL_U_HREF}:{UPL_U_MIN}'     # v21 (D28): the uplift differs, so do the tiles\n    ps_mod =",
     "        sig = sig + f'|uh21:{UPL_U_HREF}:{UPL_U_MIN}'     # v21 (D28): the uplift differs, so do the tiles\n"
     "    eb_rep = None       # v38 (R123-4, tier-4): erod-bands folded into the native erodibility km (applied during growth)\n"
     "    if a.erod_bands is not None:\n"
     "        eb_cfg = _parse_erod_bands(a.erod_bands)\n"
     "        eb_mask = dom.copy()     # the growth domain (rough country); its strike orients the bands\n"
     "        eb_mult, eb_strike, eb_rep = erod_band_field(km.shape, step, zs, eb_mask, slug, eb_cfg['rel'], eb_cfg['along'], eb_cfg['across'])\n"
     "        km = (np.asarray(km, np.float32) * eb_mult).astype(np.float32)\n"
     "        sig = sig + '|eb38:' + json.dumps(dict(cfg=eb_cfg, strike=round(float(eb_strike), 1)), sort_keys=True)\n"
     "        print('v38 erod-bands (R123-4):', eb_rep, flush=True)\n"
     "    if a.routing != 'd8':\n"
     "        sig = sig + f'|rt38:{a.routing}'     # v38: dinf grows a different skeleton -> every grown tile re-rolls\n"
     "    ps_mod ="),

    # 7. the geo_job carries the routing to every worker
    ("                   acc_scale=a.acc_scale, dt=a.dt, max_steps=a.max_steps, iso_mode=a.iso_mode, sig=sig, work=str(work))\n",
     "                   acc_scale=a.acc_scale, dt=a.dt, max_steps=a.max_steps, iso_mode=a.iso_mode, sig=sig, routing=a.routing, work=str(work))   # v38 (R123-4): routing per worker\n"),

    # 8. the fit-texture-preserve re-fit, just before the gate block (so the gates + diagnostics + save see it)
    ("    # ---- gates and metrics\n    g = {}\n",
     "    ftp_rep = None      # v38 (R123-4, tier-1): texture-preserving re-fit (post-model; the tile signature is unchanged)\n"
     "    if a.fit_texture_preserve is not None:\n"
     "        ftp_cfg = _parse_ftp(a.fit_texture_preserve)\n"
     "        ftp_mask = (dom & np.isin(upl, np.array(ftp_cfg['types']))) if upl is not None else dom.copy()\n"
     "        if ftp_mask.any():\n"
     "            s_ftp = float(step)\n"
     "            z_old_ftp = z.copy()\n"
     "            z_tp = texture_preserving_fit(z_raw.astype(np.float64), z.astype(np.float64), float(ftp_cfg['env']), s_ftp)\n"
     "            z = np.where(ftp_mask, z_tp.astype(np.float32), z).astype(np.float32)\n"
     "            lpf = ndimage.gaussian_filter(z_old_ftp.astype(np.float64), float(ftp_cfg['env']) / s_ftp)\n"
     "            lpn = ndimage.gaussian_filter(z.astype(np.float64), float(ftp_cfg['env']) / s_ftp)\n"
     "            ftp_rep = dict(cfg=dict(env=ftp_cfg['env'], types=list(ftp_cfg['types'])), px=int(ftp_mask.sum()),\n"
     "                           envelope_mean_abs_err_m=round(float(np.mean(np.abs((lpf - lpn)[ftp_mask]))), 3),\n"
     "                           mean_abs_change_m=round(float(np.mean(np.abs((z.astype(np.float64) - z_old_ftp.astype(np.float64))[ftp_mask]))), 2))\n"
     "            print('v38 fit-texture-preserve (R123-4):', ftp_rep, flush=True)\n"
     "    # ---- gates and metrics\n    g = {}\n"),

    # 9. the report records the v38 flags
    ("gates=g, all_green=all(g.values()), tile_ledger=ledger)\n",
     "routing_v38=a.routing, **({'erod_bands_v38': eb_rep} if eb_rep is not None else {}), **({'fit_texture_preserve_v38': ftp_rep} if ftp_rep is not None else {}), gates=g, all_green=all(g.values()), tile_ledger=ledger)\n"),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    assert "import cearoi_erosion_v6 as E5" not in text, "the v6 import is left"
    assert "import cearoi_erosion_v7 as E5" in text, "the v7 import is missing"
    assert text.count("_ROUTING38 = 'd8'   # v38") == 1, "the routing module global is wrong"
    assert text.count("_ROUTING38 = job.get('routing', 'd8')") == 1, "the routing setter is wrong"
    assert text.count("routing=_ROUTING38)") == 1, "the routing is not threaded into erode()"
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
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\nv37 "), f"unexpected source head: {text[:60]!r}"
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
