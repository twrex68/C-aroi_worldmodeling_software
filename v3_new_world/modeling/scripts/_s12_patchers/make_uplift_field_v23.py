#!/usr/bin/env python3
r"""make_uplift_field_v23.py -- Builder C23 (R123-4, the Cëaroi medium update, S2): l3_uplift_field_v22 -> v23 =
v22 + THREE independent, default-OFF, argument-only flags, so the NULL path (all three off) is v22 BIT-FOR-BIT.

  1. --support-taper <km> (default off; 0 = off): the tier-2 support/taper (runbook sec 3b, R121-1). A bounded
     SDF-smooth taper (ref worker_B/repair_proofs_v1.boundary_normal_lock: signed distance field, gaussian-smoothed,
     re-thresholded at 0) applied to (a) each R99 canyon plateau's support mask (the canyon-outline/caprock support,
     `sub_cells`) right after it is finalised and before the family/acc/d_mult/k_mult/u/z_start fields are drawn from
     it, and (b) each island-plateau-contract body's `core` mask (the plateau/rough support), right after its
     speck-drop regrow loop and before the shoulder/relief fields are built from it. R121-3's plateau-core guard caps
     the EFFECTIVE taper at 40% of the plateau's own local half-width (the median interior distance-transform value of
     the UNTAPERED mask), so a small plateau's core is barely touched; the result is clipped to the plateau's own
     crop/eligible domain and never crosses `protect` / water / another upland (never past an authored feature). No
     Stage-C mask here is flagged a "ruled sharp join" in R106-2's sense (that is a downstream seam-stage concept);
     the R121-3 guard is the operative bound at this stage, reported as such.
  2. --family-warp AMP_KM[,WAVELENGTH_KM] (default off; defaults when given bare: 25,120): D40/F107 -- the family
     label field has straight axis-aligned edges on every sheet because the open-country "family" value, beyond a
     range's LONE_REACH_KM and outside any drawn mountain/lone/hill stamp, is the DISTRICT BLOCK GRID itself
     (`dfam = blocks_to_px(district, H, W)`, nearest-neighbour-upsampled from 96 px blocks) used directly, and the
     margin/hinterland classifier (R91, "circle margins") reads that same raw `dfam` value (`dmf`) at the pixel's own
     location to choose its branch (`hint`), so the SAME raster edge drives a hard switch in z_start/k_mult/d_mult/
     acc_crit_km2 there. The fix warps the LOOKUP into `dfam` (a smooth seeded displacement field, physical km,
     sha256('famwarp:'+slug) seed, correlation length WAVELENGTH_KM, amplitude AMP_KM) into a new `dfam_bg`, used in
     exactly the two places that read the raw background family (the family formula's final non-mountain branch, and
     the margin's `dmf`); `dfam` itself, `fallback`, `fam_rng` and `fam_near` (the ranges' and reached lones/hills'
     TRUE family, an authored/ruled quantity) are untouched, so every drawn range/lone/hill stamp keeps its exact
     family regardless of the warp. Off = v22 bit-for-bit (dfam_bg is dfam, the same object).
  3. --family-blend-km S (default off; 0 = off; default when given bare: 12): D40/F107 -- gaussian-blend (sigma S km)
     the per-cell acc_crit_km2 / d_mult / k_mult / z_start fields, applied ONLY on cells that are not `protect`, not a
     drawn range/lone/hill stamp (`mtn_all`), and not already a designed upland (`upl_type == 0`) -- i.e. the generic
     background and the R91 margin ring, exactly where the family-boundary switch (fixed by --family-warp) still left
     a hard numeric jump in these fields. Every authored/protected/upland cell's OWN value is asserted bit-exact
     before and after (the blend may smear a LITTLE of a neighbour's influence toward a background cell, but never
     changes the authored cell itself); the patcher raises SystemExit if that ever fails. Off = v22 bit-for-bit.

Null proof: this patcher runs with --check (byte-compare + sha256) and the integrator/builder asserts
np.array_equal of a v23 (all three flags off) run against v22 on the same argv (only --out differs). Every REPL
anchor occurs exactly once (asserted in build()).

    python make_uplift_field_v23.py --src l3_uplift_field_v22.py --out l3_uplift_field_v23.py [--check]
"""
import argparse
import hashlib
from pathlib import Path

HEAD_OLD = '"""\nl3_uplift_field_v22.py --'
HEAD_NEW = ('"""\n'
            'l3_uplift_field_v23.py -- v22 + THREE independent default-OFF flags (Builder C23, R123-4, the medium\n'
            'update, S2): --support-taper <km> (tier-2 support/taper, R121-1: a bounded SDF-smooth taper on the R99\n'
            'canyon-plateau support and the island-plateau-contract core, R121-3 plateau-core-guarded at 40%% of the\n'
            "plateau's own local half-width, clipped to its own domain and never past protect/water/another upland);\n"
            '--family-warp AMP_KM[,WAVELENGTH_KM] (D40/F107: a smooth seeded displacement warps the LOOKUP into the\n'
            'district block-grid family fallback `dfam` -> `dfam_bg`, used only in the family formula\'s non-mountain\n'
            "branch and the R91 margin's `dmf`, so that raster-locked edge becomes organic; every drawn range/lone/\n"
            'hill stamp keeps its ruled family exactly); --family-blend-km S (D40/F107: gaussian-blends\n'
            'acc_crit_km2/d_mult/k_mult/z_start across the (warped) boundary, off every protect/stamp/upland cell,\n'
            'which the patcher asserts stays bit-exact). All three off = v22 bit-for-bit.\n'
            '\n'
            'l3_uplift_field_v22.py --')

HELPERS = '''def _parse_support_taper(spec):
    """v23 (R121-1/R121-3): '--support-taper' takes a bare km value (argparse already gives us a float; this
    helper exists only so a 'km=<val>' SET-string spelling also works)."""
    if spec is None:
        return 0.0
    s = str(spec).strip()
    if not s:
        return 8.0
    if "=" in s:
        s = s.split("=", 1)[1]
    return float(s) if s else 8.0


def _sdf_taper_mask(mask, taper_km, dy_km, dx_km, clip=None):
    """v23 (R121-1, tier-2 support/taper; ref worker_B/repair_proofs_v1.boundary_normal_lock): the SDF-smooth proxy
    -- a signed distance field of `mask`, gaussian-smoothed by `taper_km` (km, isotropic in the local sampling),
    re-thresholded at 0. A bounded morphological taper: it does not move the boundary more than ~taper_km, and it
    de-locks an axis-aligned edge without needing to detect the lock first (a flag-off / taper_km<=0 run is a no-op).
    `clip`, if given, bounds the result so it never grows past the plateau's own crop/eligible domain."""
    if taper_km <= 0 or not mask.any():
        return mask.copy(), 0
    d_in = ndimage.distance_transform_edt(mask, sampling=(dy_km, dx_km))
    d_out = ndimage.distance_transform_edt(~mask, sampling=(dy_km, dx_km))
    sdf = d_in - d_out
    s_ = 0.5 * (dy_km + dx_km)
    sdf_s = ndimage.gaussian_filter(sdf, taper_km / max(s_, 1e-6))
    new_mask = sdf_s > 0.0
    if clip is not None:
        new_mask = new_mask & clip
    return new_mask, int((new_mask != mask).sum())


def _plateau_guard_km(mask, dy_km, dx_km, frac=0.4):
    """v23 (R121-3, the plateau-core guard): the taper may use at most `frac` of the plateau's own local
    half-width -- the MEDIAN interior distance-transform value of the untapered mask (so one thin spur does not
    set the bound for the whole plateau, and a small plateau's core is barely touched)."""
    if not mask.any():
        return 0.0, 0.0
    d_in = ndimage.distance_transform_edt(mask, sampling=(dy_km, dx_km))
    half_w = float(np.median(d_in[mask]))
    return frac * half_w, half_w


def _parse_family_warp(spec):
    """v23 (D40/F107): '--family-warp AMP_KM[,WAVELENGTH_KM]' (defaults 25 km amplitude, 120 km correlation
    length, when the flag is given with no value or a partial value)."""
    parts = [p.strip() for p in str(spec or "").split(",") if p.strip()]
    amp = float(parts[0]) if len(parts) > 0 and parts[0] else 25.0
    wl = float(parts[1]) if len(parts) > 1 and parts[1] else 120.0
    return amp, wl


def _family_warp_field(H, W, dy_km, dx_km, amp_km, wl_km, slug):
    """v23 (D40/F107): a smooth random displacement field (DETERMINISTIC geographic seed
    sha256('famwarp:'+slug), never hash()/a tile index; physical km units) used to WARP the family label LOOKUP
    before the per-family parameters are assigned, so a raster/block-grid-exact family boundary (the district
    fallback `dfam`; D40) becomes organic. amp_km: displacement amplitude; wl_km: its correlation length."""
    seed = int(hashlib.sha256(f"famwarp:{slug}".encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    s_ = max(dy_km, dx_km)
    sig_px = max(wl_km / s_ / 2.0, 1.0)
    pad = int(np.ceil(3 * sig_px)) + 8
    by = rng.standard_normal((H + 2 * pad, W + 2 * pad))
    bx = rng.standard_normal((H + 2 * pad, W + 2 * pad))
    by = ndimage.gaussian_filter(by, sig_px)[pad:pad + H, pad:pad + W]
    bx = ndimage.gaussian_filter(bx, sig_px)[pad:pad + H, pad:pad + W]
    by = (by - by.mean()) / max(float(by.std()), 1e-9) * amp_km
    bx = (bx - bx.mean()) / max(float(bx.std()), 1e-9) * amp_km
    return by.astype(np.float32), bx.astype(np.float32)


'''

REPL = [
    # 1. the three new CLI flags, before parse_args (kept distinct from v22's own --island-contract-plain-pin block)
    ('    ap.add_argument("--island-contract-plain-pin", default=None, help="v22 (R108-4): the kept-plain set fixed to a candidate\'s: a Stage C report (<slug>_uplift_table.json) or {slug: [rows]} / {bodies: [rows]} / [rows] with body + gazetteer_id (+ px); needs --island-contract-plain-share > 0 (off = v21)")\n'
     '    a = ap.parse_args()\n',
     '    ap.add_argument("--island-contract-plain-pin", default=None, help="v22 (R108-4): the kept-plain set fixed to a candidate\'s: a Stage C report (<slug>_uplift_table.json) or {slug: [rows]} / {bodies: [rows]} / [rows] with body + gazetteer_id (+ px); needs --island-contract-plain-share > 0 (off = v21)")\n'
     '    ap.add_argument("--support-taper", type=float, default=0.0, help="v23 (R121-1/R121-3, tier-2): a bounded SDF taper (km) on the canyon-outline/caprock support and the plateau/rough (island-contract core) support edges, capped at 40%% of the plateau\'s own local half-width (the R121-3 plateau-core guard); never past protect/water/another upland (0 = off, v22 bit-exact)")\n'
     '    ap.add_argument("--family-warp", default=None, help="v23 (D40/F107): warp the family label LOOKUP (the district block-grid fallback, dfam) by a smooth seeded displacement field before the per-family parameters are assigned, so its raster-locked boundary becomes organic; \'AMP_KM[,WAVELENGTH_KM]\' (default 25,120; off = v22 bit-exact)")\n'
     '    ap.add_argument("--family-blend-km", type=float, default=0.0, help="v23 (D40/F107): gaussian-blend (km) the per-cell acc_crit_km2/d_mult/k_mult/z_start fields across family boundaries, off every drawn stamp/protect cell and every designed upland (asserted bit-exact there); 0 = off, v22 bit-exact")\n'
     '    a = ap.parse_args()\n'),

    # 2. the family/dfam block: warp dfam -> dfam_bg (used ONLY in the two background-reading formulas below/further down)
    ('    dfam = blocks_to_px(dblk, H, W)\n'
     '    fallback = np.where(np.isin(dfam, MOUNTAIN_FAMILY_CODES), dfam, 1).astype(np.uint8)\n'
     '    family = np.where(rng_c, fam_rng, np.where(mtn_all & (d_r <= LONE_REACH_KM), fam_near, np.where(mtn_all, fallback, dfam))).astype(np.uint8)\n',
     '    dfam = blocks_to_px(dblk, H, W)\n'
     '    fw_rep = None; dfam_bg = dfam   # v23 (D40/F107): dfam_bg is dfam unless --family-warp (off = v22 bit-exact)\n'
     '    if a.family_warp:\n'
     '        fw_amp, fw_wl = _parse_family_warp(a.family_warp)\n'
     '        fw_dy_, fw_dx_ = _family_warp_field(H, W, dy, dx, fw_amp, fw_wl, slug)\n'
     '        fw_yy, fw_xx = np.mgrid[0:H, 0:W]\n'
     '        fw_sy = np.clip(np.rint(fw_yy + fw_dy_ / dy), 0, H - 1).astype(np.intp)\n'
     '        fw_sx = np.clip(np.rint(fw_xx + fw_dx_ / dx), 0, W - 1).astype(np.intp)\n'
     '        dfam_bg = dfam[fw_sy, fw_sx]\n'
     '        fw_rep = dict(amp_km=fw_amp, wl_km=fw_wl, changed_px=int((dfam_bg != dfam).sum()),\n'
     '                      changed_share=round(float((dfam_bg != dfam).mean()), 4))\n'
     '        print("v23 family-warp (D40/F107):", fw_rep, flush=True)\n'
     '        del fw_yy, fw_xx, fw_sy, fw_sx, fw_dy_, fw_dx_\n'
     '    fallback = np.where(np.isin(dfam, MOUNTAIN_FAMILY_CODES), dfam, 1).astype(np.uint8)\n'
     '    family = np.where(rng_c, fam_rng, np.where(mtn_all & (d_r <= LONE_REACH_KM), fam_near, np.where(mtn_all, fallback, dfam_bg))).astype(np.uint8)\n'),

    # 3. the R91 margin classifier reads the (possibly warped) background family at its own location too
    ('        dmf = dfam[my, mx]\n',
     '        dmf = dfam_bg[my, mx]   # v23 (D40): the (possibly warped) background family, so the hint switch de-locks too\n'),

    # 4. the shared support-taper report list (read by both the canyon and the island-contract blocks, below)
    ('    canyon_trunk = np.zeros((H, W), bool)\n',
     '    support_taper_reports = []   # v23 (R121-1/R121-3): tier-2 support/taper reports (canyon + island-contract core)\n'
     '    canyon_trunk = np.zeros((H, W), bool)\n'),

    # 5. the canyon-outline/caprock support taper, right after sub_cells is finalised (before family/acc/d/k/u/zs)
    ('            sub_cells = np.zeros((H, W), bool); sub_cells[ya:yb, xa:xb] = cells\n'
     '            sub_cells &= ~canyon_trunk\n'
     '            zpl = np.zeros((H, W), np.float32); zpl[ya:yb, xa:xb] = (base_ + plat).astype(np.float32)\n',
     '            sub_cells = np.zeros((H, W), bool); sub_cells[ya:yb, xa:xb] = cells\n'
     '            sub_cells &= ~canyon_trunk\n'
     '            if a.support_taper > 0:   # v23 (R121-1/R121-3): the canyon-outline/caprock support taper, plateau-core guarded\n'
     '                st_clip = np.zeros((H, W), bool); st_clip[ya:yb, xa:xb] = True\n'
     '                st_guard_km, st_half_w = _plateau_guard_km(sub_cells, dy, dx)\n'
     '                st_eff_km = min(a.support_taper, st_guard_km)\n'
     '                sub_cells, st_chg = _sdf_taper_mask(sub_cells, st_eff_km, dy, dx, clip=st_clip)\n'
     '                sub_cells &= ~canyon_trunk & ~protect & land_ & (upl_type == 0)\n'
     '                support_taper_reports.append(dict(site="canyon", kind=kind, nominal_km=a.support_taper,\n'
     '                                                   half_width_km=round(st_half_w, 2), guard_km=round(st_guard_km, 2),\n'
     '                                                   eff_km=round(st_eff_km, 3), changed_px=st_chg))\n'
     '                del st_clip\n'
     '            zpl = np.zeros((H, W), np.float32); zpl[ya:yb, xa:xb] = (base_ + plat).astype(np.float32)\n'),

    # 6. the island-plateau-contract (the "plateau / rough" support) core taper, right after the speck-drop regrow
    ('            del labc_\n'
     '            n_blk = int(ndimage.label(core, np.ones((3, 3), bool))[1])\n',
     '            del labc_\n'
     '            if a.support_taper > 0:   # v23 (R121-1/R121-3): the plateau/rough support taper, plateau-core guarded\n'
     '                st_guard_km2, st_half_w2 = _plateau_guard_km(core, dyl, dxl)\n'
     '                st_eff_km2 = min(a.support_taper, st_guard_km2)\n'
     '                core, st_chg2 = _sdf_taper_mask(core, st_eff_km2, dyl, dxl, clip=cells)\n'
     '                support_taper_reports.append(dict(site="island_core", body=int(b_), nominal_km=a.support_taper,\n'
     '                                                   half_width_km=round(st_half_w2, 2), guard_km=round(st_guard_km2, 2),\n'
     '                                                   eff_km=round(st_eff_km2, 3), changed_px=st_chg2))\n'
     '            n_blk = int(ndimage.label(core, np.ones((3, 3), bool))[1])\n'),

    # 7. the family-blend, applied once at the end (before the npz save), off every protect/stamp/upland cell -- asserted
    ('    del dwat\n'
     '    out.mkdir(parents=True)\n',
     '    fb_rep = None\n'
     '    if a.family_blend_km > 0:   # v23 (D40/F107): blend the per-cell param fields across the (warped) family\n'
     '        blend_mask = (~protect) & (~mtn_all) & (upl_type == 0)   # never across stamps / lones / lakes / coast / uplands\n'
     '        s_bl = 0.5 * (dy + dx); sg_bl = a.family_blend_km / max(s_bl, 1e-6)\n'
     '        fb_before = dict(acc=acc.copy(), dm=dm.copy(), k=k.copy(), zs=zs.copy())\n'
     '        for fld in (acc, dm, k, zs):\n'
     '            blur = ndimage.gaussian_filter(fld.astype(np.float64), sg_bl)\n'
     '            fld[:] = np.where(blend_mask, blur, fld).astype(fld.dtype)\n'
     '        prot_chk = protect | mtn_all | (upl_type > 0)\n'
     '        if not (np.array_equal(acc[prot_chk], fb_before["acc"][prot_chk]) and np.array_equal(dm[prot_chk], fb_before["dm"][prot_chk])\n'
     '                and np.array_equal(k[prot_chk], fb_before["k"][prot_chk]) and np.array_equal(zs[prot_chk], fb_before["zs"][prot_chk])):\n'
     '            raise SystemExit("REFUSED v23: the family blend touched a protected / authored / upland cell")\n'
     '        fb_rep = dict(km=a.family_blend_km, sigma_px=round(sg_bl, 3), blend_px=int(blend_mask.sum()),\n'
     '                      mean_abs_change=dict(acc_crit_km2=round(float(np.mean(np.abs(acc[blend_mask] - fb_before["acc"][blend_mask]))), 4) if blend_mask.any() else None,\n'
     '                                           d_mult=round(float(np.mean(np.abs(dm[blend_mask] - fb_before["dm"][blend_mask]))), 4) if blend_mask.any() else None,\n'
     '                                           k_mult=round(float(np.mean(np.abs(k[blend_mask] - fb_before["k"][blend_mask]))), 4) if blend_mask.any() else None,\n'
     '                                           z_start_m=round(float(np.mean(np.abs(zs[blend_mask] - fb_before["zs"][blend_mask]))), 3) if blend_mask.any() else None))\n'
     '        print("v23 family-blend (D40/F107):", {k_: v_ for k_, v_ in fb_rep.items()}, flush=True)\n'
     '        del fb_before\n'
     '    del dwat\n'
     '    out.mkdir(parents=True)\n'),

    # 8. record the v23 reports in the uplift_table.json
    ('               ranges=table)\n'
     '    (out / f"{slug}_uplift_table.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")\n',
     '               ranges=table)\n'
     '    rep["support_taper_v23"] = dict(nominal_km=a.support_taper, guard_frac=0.4, list=support_taper_reports) if a.support_taper > 0 else None\n'
     '    rep["family_warp_v23"] = fw_rep\n'
     '    rep["family_blend_v23"] = fb_rep\n'
     '    (out / f"{slug}_uplift_table.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")\n'),

    # 9. import hashlib (used by _family_warp_field's deterministic seed)
    ('import argparse\nimport json\n',
     'import argparse\nimport hashlib\nimport json\n'),

    # 10. the helper functions, immediately before def main()
    ('    return (f - f.mean()) / max(float(f.std()), 1e-9)\n\n\ndef main():\n',
     '    return (f - f.mean()) / max(float(f.std()), 1e-9)\n\n\n' + HELPERS + 'def main():\n'),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:120]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)
    assert 0 <= idx < 40, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    assert text.count("def _sdf_taper_mask(") == 1
    assert text.count("def _family_warp_field(") == 1
    assert text.count("fw_rep = None; dfam_bg = dfam") == 1
    assert "import hashlib" in text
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
    assert text.startswith('#!/usr/bin/env python3\n"""\nl3_uplift_field_v22.py --'), f"unexpected source head: {text[:60]!r}"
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
