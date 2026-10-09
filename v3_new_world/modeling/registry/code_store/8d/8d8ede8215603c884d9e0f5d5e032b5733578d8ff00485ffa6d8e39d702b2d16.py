"""Patcher (S12): l3_uplift_field_v5 -> v6 (R91, ADQ-97): the circle margins (class 11) are FOOTHILLS or HINTERLAND,
characterised by the nearest range and the district, released from protection (the P_MARGIN bit only; cliffs, passes
and the Riftlands still hold). Hinterland = the back side of a one-sided collision range, or a plateau district:
uplift 0.5 x (1 - smoothstep(d / 150 km)), K 0.5, acc 16 km2, D 1.0x, ceiling base + 0.6 (envelope - base).
Foothills otherwise: uplift 0.3 x exp(-d / 25 km), K 2, acc 6, D 1.3x, ceiling base + 0.35 (envelope - base).
Intermontane district blocks: uplift x 0.5. Start = the record (plain base) + 5 m noise."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_uplift_field_v5.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_uplift_field_v5.py --', '"""\nl3_uplift_field_v6.py -- v5 + R91: circle margins (class 11) become foothills / hinterland from the nearest\nrange and the district, released from protection (the margin bit only).\n\nl3_uplift_field_v5.py --', 1)
a = '    protect = (aux["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)\n'
assert p.count(a) == 1
p = p.replace(a, '    protect = ((aux["protect"] & np.uint8(0xBF)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)   # R91: margin bit (64) released\n', 1)
b = '    out.mkdir(parents=True)\n'
assert p.count(b) == 1
blk = '''    # v6: no land start below min(record, 0.5 m) (the v13 base of coastal stamps can sit below sea level after the Stage G feather)
    land_ = ~np.isin(cls, (0, 1, 2)) & (lake_id == 0) & ~protect
    zs = np.where(land_ & (zs < np.minimum(z_rec, 0.5)), np.minimum(z_rec, 0.5), zs).astype(np.float32)
    # ---- R91: circle margins (class 11) = foothills / hinterland from the nearest range + the district.
    # ENCLOSED HOLES (window test 6): small land holes (margin or plain classes, <= HOLE_MAX_KM2) whose ring touches only
    # mountain-stage ground (range/lone/hill) or protected land are brush spacing inside a range ("open ground inside the
    # circles", R91): they continue the range -- 0.85 x its smoothed uplift and erodibility, its carving and ceiling -- and
    # join the Stage D domain (field lem_extra). Held at plain height they became square pits that drainage converged on.
    marg = ((cls == 11) & ~protect) | hole_enc
    lem_extra = hole_enc & (cls == 12)
    n_hint = 0; n_enc = int(hole_enc.sum())
    if marg.any() and rng_c.any():
        d_m, (jy, jx) = ndimage.distance_transform_edt(~rng_c, sampling=(dy, dx), return_indices=True)
        my, mx = np.nonzero(marg)
        ny, nx = jy[my, mx], jx[my, mx]; dd = d_m[my, mx].astype(np.float64)
        del jy, jx, d_m
        n_own = owner[ny, nx]; n_fam = family[ny, nx]; n_ceil = ceiling[ny, nx].astype(np.float64)
        enc = hole_enc[my, mx]
        back = np.zeros(my.shape, bool)
        own_r = np.where(rng_c, owner, 0)
        for rid in np.unique(n_own):
            rr = ruled.get(int(rid), {})
            if rr.get("family_code") != 10 or rr.get("front_bearing_deg") is None:
                continue
            cy_, cx_ = ndimage.center_of_mass(own_r == rid)
            b_ = np.radians(rr["front_bearing_deg"]); fy_, fx_ = -np.cos(b_), np.sin(b_)
            sel = n_own == rid
            back[sel] = ((my[sel] - cy_) * fy_ + (mx[sel] - cx_) * fx_) < 0
        dmf = dfam[my, mx]
        hint = (back | (dmf == 5)) & ~enc
        base_m = z_rec[my, mx].astype(np.float64)
        uu = np.where(hint, 0.5 * (1.0 - smoothstep(dd / 150.0)), 0.3 * np.exp(-dd / 25.0))
        uu = np.where(dmf == 13, 0.5 * uu, uu)
        u[my, mx] = uu.astype(np.float32)
        k[my, mx] = np.where(hint, 0.5, 2.0); acc[my, mx] = np.where(hint, 16.0, 6.0); dm[my, mx] = np.where(hint, 1.0, 1.3)
        frac = np.where(hint, 0.6, 0.35)
        cap = np.where(np.isfinite(n_ceil), base_m + frac * (n_ceil - base_m), base_m + 300.0)
        ceiling[my, mx] = np.maximum(cap, base_m + 50.0).astype(np.float32)
        zs[my, mx] = (base_m + noise5[my, mx]).astype(np.float32)
        family[my, mx] = n_fam
        n_hint = int(hint.sum())
        if enc.any():
            rw = rng_c.astype(np.float32)
            den = ndimage.gaussian_filter(rw, 4.0)
            u_s = ndimage.gaussian_filter(np.where(rng_c, u, 0.0).astype(np.float32), 4.0) / np.maximum(den, 1e-6)
            k_s = ndimage.gaussian_filter(np.where(rng_c, k, 0.0).astype(np.float32), 4.0) / np.maximum(den, 1e-6)
            ey, ex = my[enc], mx[enc]; ry, rx = ny[enc], nx[enc]
            u[ey, ex] = (0.85 * np.where(den[ey, ex] > 1e-3, u_s[ey, ex], u[ry, rx])).astype(np.float32)
            k[ey, ex] = np.where(den[ey, ex] > 1e-3, k_s[ey, ex], k[ry, rx]).astype(np.float32)
            acc[ey, ex] = acc[ry, rx]; dm[ey, ex] = dm[ry, rx]
            ceiling[ey, ex] = np.where(np.isfinite(n_ceil[enc]), n_ceil[enc], ceiling[ey, ex]).astype(np.float32)
            del u_s, k_s, den, rw
            # the v13 range heights dip ~20 px around each brush gap, so the dome prior makes a FUNNEL whose smooth
            # floor D8 draws as straight radiating lines (window test 8). Fill the dip: a 49-px closing of the uplift
            # over range + holes, faded out over FUNNEL_PX from the holes, only ever raising; the hole itself 0.85x.
            FUNNEL_PX = 24
            dh = ndimage.distance_transform_edt(~hole_enc)
            zone = (dh <= FUNNEL_PX) & (rng_c | hole_enc)
            uc = ndimage.grey_closing(np.where(rng_c | hole_enc, u, 0.0).astype(np.float32), size=(2 * FUNNEL_PX + 1, 2 * FUNNEL_PX + 1))
            tgt = np.where(hole_enc, 0.85 * uc, uc)
            wz = np.clip(1.0 - dh / FUNNEL_PX, 0.0, 1.0)
            u[zone] = (u[zone] + wz[zone] * np.maximum(tgt[zone] - u[zone], 0.0)).astype(np.float32)
            del dh, uc, tgt, wz, zone
    margin_rep = dict(margin_px=int(((cls == 11) & ~protect).sum()), enclosed_hole_px=n_enc, enclosed_plain_px=int(lem_extra.sum()),
                      enclosed_holes=int(len(enc_ids)), hole_max_km2=HOLE_MAX_KM2, hinterland_px=n_hint,
                      foothill_px=int(marg.sum()) - n_hint - n_enc)
    print("R91 margins:", margin_rep)
'''
p = p.replace(b, blk + b, 1)
p = p.replace("counts=dict(range_px=int(rng_c.sum()),", "margins_R91=margin_rep, counts=dict(range_px=int(rng_c.sum()),", 1)
o3 = "acc_crit_km2=acc, d_mult=dm, fjord_intensity=fjord_int)"
assert p.count(o3) == 1
p = p.replace(o3, "acc_crit_km2=acc, d_mult=dm, fjord_intensity=fjord_int, lem_extra=lem_extra)", 1)
# (2) lones take their FAMILY's channel-initiation area (R90-1 had lones at 0, "incise freely", against R88's mesas). On
# the high-latitude sheets the native cell is ~2.4:1 (LP north: 0.93 km E-W x 2.25 km N-S) and acc 0 combs every lone into
# E-W stripes (scratch probe 4: comb 0.40 at acc 0, 1.06-1.12 at the family area); with the driver's linear rescale to the
# record summit there is no mesa (top-3% share 0.001, one summit, spread 0 km).
a2 = "        acc[lone_c] = 0.0\n"
assert p.count(a2) == 1
p = p.replace(a2, "        acc[lone_c] = np.array([CARVE.get(int(c), CARVE[1])[0] for c in range(256)], np.float32)[family[lone_c]]   # v6: family area (no combing)\n", 1)
p = p.replace("lone_acc=0.0,", 'lone_acc="family CARVE area (v6)",', 1)
p = p.replace("range and the district, released from protection (the margin bit only).\n",
              "range and the district, released from protection (the margin bit only); lones take their family's channel-initiation\narea (acc 0 combed the lones on the anisotropic high-latitude grid).\n", 1)
# (3) enclosed holes found BEFORE the range domes; the dome prior uses the hole-filled range mask (q) and the v13 heights
# with brush-gap dips closed (p) -- window test 7: each gap was a range "edge", u fell 0.55 -> 0.14 over ~20 px around it.
HOLE = """    # ---- v6 (window tests 6-7): ENCLOSED HOLES found first -- the range dome must not treat brush gaps as range edges
    HOLE_MAX_KM2 = 1000.0
    mstage = np.isin(cls, (4, 5, 6))
    hc = np.isin(cls, (11, 12)) & ~protect & (lake_id == 0)
    labh, nh = ndimage.label(hc, np.ones((3, 3), bool))
    bad = ~(mstage | hc | (protect & ~np.isin(cls, (0, 1, 2)))) | np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    touch_ids = np.unique(labh[ndimage.binary_dilation(bad, np.ones((3, 3), bool)) & hc])
    cell_km2 = float(dy * dx)
    sizes_h = np.bincount(labh.ravel(), minlength=nh + 1)[1:] * cell_km2
    enc_ids = np.setdiff1d(np.arange(1, nh + 1)[sizes_h <= HOLE_MAX_KM2], touch_ids)
    hole_enc = np.isin(labh, enc_ids) & (labh > 0)
    del labh, bad
    z13c = ndimage.grey_closing(z13, size=(9, 9))     # brush-gap dips of the v13 range heights filled for the dome prior
"""
a3 = "    # ---- uplift shapes per range (with fronts), lones, hills\n"
assert p.count(a3) == 1
p = p.replace(a3, HOLE + a3, 1)
a4 = "        ys, xs, p, q, lo = comp_norm(z13, m)\n"
assert p.count(a4) == 1
p = p.replace(a4, "        ys, xs, p, q, lo = comp_norm_filled(z13c, m, hole_enc)   # v6\n", 1)
a5 = "def asym_peak(t, peak, w_back, w_front):\n"
assert p.count(a5) == 1
p = p.replace(a5, """def comp_norm_filled(z13, mask, fill):
    \"\"\"v6: comp_norm with the edge distance q measured on mask | fill (enclosed brush gaps are not range edges).\"\"\"
    ys, xs = np.nonzero(mask)
    lo, hi = float(z13[mask].min()), float(z13[mask].max())
    p = np.clip((z13[mask] - lo) / max(hi - lo, 1.0), 0, 1)
    dt = ndimage.distance_transform_edt(mask | fill)[mask]
    q = np.clip(dt / max(dt.max(), 1.0), 0, 1)
    return ys, xs, p, q, lo


""" + a5, 1)
(S / "l3_uplift_field_v6.py").write_text(p, encoding="utf-8"); print("v6 written")
