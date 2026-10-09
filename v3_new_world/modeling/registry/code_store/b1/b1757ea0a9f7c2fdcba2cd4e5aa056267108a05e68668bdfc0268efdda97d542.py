"""Patcher (S12, R93-1 / R93-4): l3_mountain_lem_v8 -> v9.
 (1) MAXIMUM DETAIL (R93-4): the isotropic tiles resample to the FINER axis (--iso-mode fine, the default). The native
     high-latitude cell is ~0.9-1.5 km E-W x 2.25 km N-S; v6-v8 resampled E-W to the N-S length (coarse), which removed
     the E-W combing but discarded native E-W detail. v9 upsamples N-S to the E-W length (linear in, Gaussian-prefiltered
     area average out), so each tile runs isotropic at the fine spacing and returns every native column's own detail.
     --iso-mode coarse reproduces v8's resampling (null path for comparison).
 (2) --family-carve CODE:ACC:DMULT[:KMULT] (repeatable): overrides the channel-initiation area, the diffusion
     multiplier and (optionally) scales the erodibility of the range/lone cells (classes 4, 5) of one family -- the
     fjord-family calibration sweep (R93-1 fix ii) and its production values are passed this way and recorded in the
     report and the tile signature.
Everything else (physics, rescale, ceilings, lone identity, gates) is v8's."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v8.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_mountain_lem_v8.py --',
              '"""' + NL + 'l3_mountain_lem_v9.py -- v8 with the isotropic tiles resampled to the FINER axis (maximum native detail, R93-4;' + NL
              + '--iso-mode coarse = v8) and --family-carve CODE:ACC:DMULT[:KMULT] overrides (the fjord calibration, R93-1).' + NL + NL
              + 'l3_mountain_lem_v8.py --', 1)

a1 = '    ap.add_argument("--tag", default="")' + NL
assert p.count(a1) == 1
p = p.replace(a1, a1 + '    ap.add_argument("--iso-mode", choices=("fine", "coarse"), default="fine")' + NL
              + '    ap.add_argument("--family-carve", nargs="*", default=[], help="CODE:ACC:DMULT[:KMULT]")' + NL, 1)

a2 = '    dom = ~prot & (u > 0) & (np.isin(cls, DOMAIN_CLS) | extra)' + NL
assert p.count(a2) == 1
p = p.replace(a2, a2 + NL.join([
    "    fam_over = []",
    "    if a.family_carve:",
    "        accf = accf.astype(np.float32).copy(); dmf = dmf.astype(np.float32).copy(); km = km.astype(np.float32).copy()",
    "        for spec in a.family_carve:",
    "            parts = [float(v) for v in spec.split(':')]",
    "            code_, acc_, dm_ = int(parts[0]), parts[1], parts[2]",
    "            kmul_ = parts[3] if len(parts) > 3 else 1.0",
    "            sel_ = dom & (fam == code_) & np.isin(cls, (4, 5))",
    "            accf[sel_] = acc_; dmf[sel_] = dm_; km[sel_] = km[sel_] * kmul_",
    "            fam_over.append(dict(family=code_, acc_crit_km2=acc_, d_mult=dm_, k_scale=kmul_, px=int(sel_.sum())))",
    "        print('family-carve overrides:', fam_over, flush=True)",
]) + NL, 1)

a3 = '    sig = f"{Path(a.field).resolve()}|{a.kalp}|{a.u0}|{a.D}|{a.acc_scale}|{a.dt}|{a.max_steps}|{ISO_MIN}|{y0w},{x0w}"' + NL
assert p.count(a3) == 1
p = p.replace(a3, '    sig = f"{Path(a.field).resolve()}|{a.kalp}|{a.u0}|{a.D}|{a.acc_scale}|{a.dt}|{a.max_steps}|{ISO_MIN}|{y0w},{x0w}|{a.iso_mode}|{sorted(a.family_carve)}"' + NL, 1)

i0 = p.index("        if fiso >= ISO_MIN and Wt >= 16:" + NL)
i1 = p.index("        else:" + NL + "            zt, rep = E5.erode(zs[sl], geom=geom, protect=pt.astype(np.uint8), outlets=ot,")
fine = NL.join([
    "        if fiso >= ISO_MIN and Ht >= 16 and a.iso_mode == 'fine':",
    "            # v9 FINE: upsample N-S to the E-W cell length; run isotropic; Gaussian-prefiltered area average back",
    "            Hc = max(8, int(round(Ht * fiso))); fy = Hc / Ht",
    "            yc_n = (np.arange(Hc) + 0.5) / fy - 0.5                       # native row of each fine row",
    "            r0 = np.clip(np.floor(yc_n).astype(int), 0, Ht - 1); r1 = np.clip(r0 + 1, 0, Ht - 1); wr = np.clip(yc_n - r0, 0, 1)[:, None]",
    "            rnn = np.clip(np.rint(yc_n).astype(int), 0, Ht - 1)",
    "",
    "            def up(arr):",
    "                b = np.asarray(arr, np.float64)",
    "                return b[r0] * (1 - wr) + b[r1] * wr",
    "            own_c = own[rnn]",
    "            ot_c = ot[rnn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True",
    "            ot_c &= ~own_c | np.isin(cls[sl][rnn], (0, 1, 2))",
    "            zs_c = np.where(own_c, up(zs[sl]), zs[sl][rnn]).astype(np.float32)",
    "            lat_c = c0 + np.add.outer(cy * (yc_n + y0 + y0w), cx * np.arange(x0 + x0w, x1 + x0w, dtype=np.float64))",
    "            g_c = E5.geom_from_affine(J, dlat_km, dlon_km, lat_c)",
    "            geom_c = dict(gyy=np.ascontiguousarray(g_c['gyy'] / fy), gxy=np.ascontiguousarray(g_c['gxy'] / fy),",
    "                          gyx=np.ascontiguousarray(g_c['gyx']), gxx=np.ascontiguousarray(g_c['gxx']),",
    "                          area_km2=np.ascontiguousarray(np.asarray(g_c['area_km2']) / fy))",
    "            ztc, rep = E5.erode(zs_c, geom=geom_c, protect=(~own_c).astype(np.uint8), outlets=ot_c,",
    "                                params=dict(K=a.kalp * up(km[sl]), D=a.D * up(dmf[sl]), n_steps=a.max_steps, dt=a.dt),",
    "                                fill_mode='drain', uplift=a.u0 * np.where(own_c, up(u[sl]), 0.0),",
    "                                acc_crit_km2=a.acc_scale * up(accf[sl]), stop=stop, track_mask=own_c)",
    "            yn_c = (np.arange(Ht) + 0.5) * fy - 0.5                        # fine row of each native row",
    "            q0 = np.clip(np.floor(yn_c).astype(int), 0, Hc - 1); q1 = np.clip(q0 + 1, 0, Hc - 1); vq = np.clip(yn_c - q0, 0, 1)[:, None]",
    "            zb = ndimage.gaussian_filter1d(ztc.astype(np.float64), 0.5 * fy, axis=0, mode='nearest')",
    "            zt = (zb[q0] * (1 - vq) + zb[q1] * vq).astype(np.float32)",
    "        elif fiso >= ISO_MIN and Wt >= 16:",
]) + NL
body = p[i0:i1]
body = body.replace("        if fiso >= ISO_MIN and Wt >= 16:" + NL, "", 1)
p = p[:i0] + fine + body + p[i1:]
a4 = "                    sig=sig, iso_factor=round(fiso, 3), resampled=bool(fiso >= ISO_MIN and Wt >= 16),"
assert p.count(a4) == 1
p = p.replace(a4, "                    sig=sig, iso_factor=round(fiso, 3), iso_mode=a.iso_mode, resampled=bool(fiso >= ISO_MIN and min(Ht, Wt) >= 16),", 1)
a5 = "                              iso_min=ISO_MIN, hill_clip=HILL_CLIP,"
assert p.count(a5) == 1
p = p.replace(a5, "                              iso_min=ISO_MIN, iso_mode=a.iso_mode, family_carve=fam_over, hill_clip=HILL_CLIP,", 1)
(S / "l3_mountain_lem_v9.py").write_text(p, encoding="utf-8"); print("v9 written")
