"""Patcher (S12): l3_uplift_field_v9 -> v10.
 (1) PASSES INSIDE RAISED UPLANDS (an R94/R95 consequence; the alternative is on the author's queue). An authored pass
     (class 7, the P_PASS bit) held at its record height inside a raised upland is a flat pit up to about 1 km below the
     plateau (prototype plates, 2026-09-25). R15-8 makes a pass a route between mountain masses, low relative to its
     surroundings and judged for airships against the base terrain; its absolute height is not the canon. A pass
     component within PASS_NEAR_PX of an upland region (with --release-upland-passes) is therefore released. It takes
     the fields, family and group of the nearest upland cell and is flagged pass_col, and the driver starts it as a col
     below the plateau. Passes elsewhere stay protected, bit-exact.
 (2) AUTHORED ISLANDS KEEP THEIR GEOLOGY (the fidelity specification, point 11; defect D9). An island that carries an
     authored special geology in the island gazetteer (island_gazetteer_authored_v2: the Fain, Anasura and Deep Channel
     volcanic islands; Titha is world-only) is excluded from the generic R98 character recipe. It is matched by its
     centroid within ISL_MATCH_KM (plus its own radius) of the gazetteer position. It is reported, and its drawn stamps
     keep their families.
The new field pass_col is saved; everything else is v9. Null path: without --release-upland-passes, (1) is off; with
no special islands on the sheet, (2) changes nothing."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v9.py").read_text(encoding="utf-8")
assert p.count('"""' + NL + 'l3_uplift_field_v9.py --') == 1
p = p.replace('"""' + NL + 'l3_uplift_field_v9.py --',
              '"""' + NL + 'l3_uplift_field_v10.py -- v9 with authored passes inside raised uplands released as plateau cols' + NL
              + '(--release-upland-passes; field pass_col) and authored special-geology islands excluded from the R98 recipe.' + NL + NL
              + 'l3_uplift_field_v9.py --', 1)
R = []
R.append(("ISL_MAX_KM2, ISL_MIN_PX = 150000.0, 12   # R98",
          "ISL_MAX_KM2, ISL_MIN_PX = 150000.0, 12   # R98" + NL
          + "PASS_NEAR_PX = 6                           # v10: a pass within this many px of an upland is released as a col" + NL
          + "ISL_MATCH_KM = 60.0                         # v10: gazetteer match radius beyond the island's own radius" + NL
          + "GAZ = RF / 'island_gazetteer_authored_v2.json'"))
R.append(('    ap.add_argument("--island-uplands", action="store_true")' + NL,
          '    ap.add_argument("--island-uplands", action="store_true")' + NL
          + '    ap.add_argument("--release-upland-passes", action="store_true", help="v10: passes inside uplands become plateau cols")' + NL))
# (2) the authored-island exclusion inside the island loop
R.append(("        isl = []" + NL,
          "        isl = []" + NL
          + "        isl_authored = []" + NL
          + "        spec_ = []" + NL
          + "        if GAZ.exists():" + NL
          + "            for it_ in json.loads(GAZ.read_text(encoding='utf-8'))['islands']:" + NL
          + "                lg_ = it_.get('ledger') or {}" + NL
          + "                if it_.get('special_geology') and lg_.get('lat') is not None:" + NL
          + "                    spec_.append((float(lg_['lat']), float(lg_['lon']), it_['id'], it_.get('name'), it_['special_geology']))" + NL))
R.append(("            m = lab_land[sl] == i" + NL + "            rng_i = SS.rng(SEED, slug, \"uplift_field_v9\", \"island\", int(sl[0].start), int(sl[1].start))" + NL,
          "            m = lab_land[sl] == i" + NL
          + "            if spec_:" + NL
          + "                cy_i, cx_i = ndimage.center_of_mass(m)" + NL
          + "                la_i, lo_i = nt9.latlon(cy_i + sl[0].start, cx_i + sl[1].start)" + NL
          + "                r_i = float(np.sqrt(sizes[i] / np.pi))" + NL
          + "                hit_ = None" + NL
          + "                for sla, slo, sid, snm, sgeo in spec_:" + NL
          + "                    dkm = 111.2 * float(np.hypot(la_i - sla, ((lo_i - slo + 180.0) % 360.0 - 180.0) * np.cos(np.radians(0.5 * (la_i + sla)))))" + NL
          + "                    if dkm <= r_i + ISL_MATCH_KM:" + NL
          + "                        hit_ = (sid, snm, sgeo, round(dkm, 1)); break" + NL
          + "                if hit_ is not None:" + NL
          + "                    isl_authored.append(dict(island=i, area_km2=round(float(sizes[i]), 1), gazetteer_id=hit_[0], name=hit_[1], geology=hit_[2], match_km=hit_[3]))" + NL
          + "                    continue" + NL
          + "            rng_i = SS.rng(SEED, slug, \"uplift_field_v9\", \"island\", int(sl[0].start), int(sl[1].start))" + NL))
R.append(("                                  max_km2=ISL_MAX_KM2, min_px=ISL_MIN_PX, list=isl[:400])" + NL,
          "                                  max_km2=ISL_MAX_KM2, min_px=ISL_MIN_PX, list=isl[:400], authored_excluded=isl_authored)" + NL))
# (1) the pass release, after the upland regions and before the domain union
R.append(("    upl_all = (upl_type > 0)" + NL,
          "    # ---- v10: passes inside raised uplands become plateau cols (R94/R95 consequence; ADQ)" + NL
          + "    pass_col = np.zeros((H, W), bool)" + NL
          + "    if a.release_upland_passes and (upl_type > 0).any():" + NL
          + "        upm_ = upl_type > 0" + NL
          + "        near_ = ndimage.binary_dilation(upm_, np.ones((3, 3), bool), PASS_NEAR_PX)" + NL
          + "        lab_p, n_p = ndimage.label(cls == 7, np.ones((3, 3), bool))" + NL
          + "        ids_ = np.unique(lab_p[near_ & (lab_p > 0)])" + NL
          + "        ids_ = ids_[ids_ > 0]" + NL
          + "        if ids_.size:" + NL
          + "            pc_ = np.isin(lab_p, ids_)" + NL
          + "            _, (ny_, nx_) = ndimage.distance_transform_edt(~upm_, return_indices=True)" + NL
          + "            for arr_ in (u, k, acc, dm, family, upl_type, upl_group, upl_mean, upl_peak, ceiling):" + NL
          + "                arr_[pc_] = arr_[ny_[pc_], nx_[pc_]]" + NL
          + "            zs[pc_] = (z_rec + noise5)[pc_]" + NL
          + "            protect[pc_] = False" + NL
          + "            outlets[pc_] = False" + NL
          + "            pass_col = pc_" + NL
          + "            del ny_, nx_" + NL
          + "        upl_rep['passes_released_as_cols'] = dict(px=int(pass_col.sum()), components=int(ids_.size), near_px=PASS_NEAR_PX," + NL
          + "                                                  note='R94/R95 consequence: a pass inside a raised upland is a col on the plateau (R15-8); ADQ')" + NL
          + "    upl_all = (upl_type > 0)" + NL))
R.append(("upl_type=upl_type, upl_group=upl_group, upl_mean=upl_mean, upl_peak=upl_peak, lone_target=lone_target)",
          "upl_type=upl_type, upl_group=upl_group, upl_mean=upl_mean, upl_peak=upl_peak, lone_target=lone_target, pass_col=pass_col)"))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "l3_uplift_field_v10.py"
assert not out.exists(), "REFUSED: v10 exists"
out.write_text(p, encoding="utf-8")
print("wrote", out)
