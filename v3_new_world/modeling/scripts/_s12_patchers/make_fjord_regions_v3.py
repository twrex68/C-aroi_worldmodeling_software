"""Patcher (S12, R103-1 implementation, 2026-09-26): c1_fjord_regions_v2 -> v3.
 Two changes to the --extend block, decided by the integrator as implementation inside R103-1:
  (1) the extension gets ITS OWN region id (max existing id + 1), so Stage C gives it its own fit groups
      (region x 64 + t band) instead of sharing the far coast's end band (v2 on LP: group 95 = 89,724 LP-3 cells + 51,096
      coast cells at columns 7,527-8,063); t is still the sign of the nearer end on the nearest region's axis;
  (2) a LAKE-SHORE TAPER on the extension's w (R100-2's LP-3 row: 'fading to a plain in the centre ... the Carrand
      controls preserved'; the centre is the Carrand Sea): w x smoothstep(d_lake / --extend-lake-km (30)), d_lake the
      geodesic distance over land to the nearest LAKE cell (class 2 or lake_id > 0; not the sea) -- 0 at the shore,
      unchanged beyond 30 km. Cells whose w becomes 0 leave the footprint (region stays 0 there).
 Null path: no --extend (= v2 = v1 bit-for-bit)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "c1_fjord_regions_v2.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'c1_fjord_regions_v2.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'c1_fjord_regions_v3.py -- v2 with the extension as ITS OWN region (max id + 1: its own Stage C fit groups) and a' + NL
              + 'lake-shore taper on its w (x smoothstep(geodesic distance to the nearest lake / --extend-lake-km 30)). No --extend = v1.' + NL + NL
              + 'c1_fjord_regions_v2.py --', 1)
R = []
L1 = '    ap.add_argument("--extend-taper-km", type=float, default=150.0, help="v2: the extension\'s taper beyond its cores (km)")' + NL
R.append((L1, L1 + '    ap.add_argument("--extend-lake-km", type=float, default=30.0, help="v3: the extension\'s lake-shore taper (km; geodesic over land to the nearest lake)")' + NL))
R.append(('        rid_x = int(region[yr_[j_], xr_[j_]]); dist_x = float(np.hypot((yr_[j_] - cyx) * dy, (xr_[j_] - cxx) * dx))' + NL,
          '        rid_near = int(region[yr_[j_], xr_[j_]]); dist_x = float(np.hypot((yr_[j_] - cyx) * dy, (xr_[j_] - cxx) * dx))' + NL
          + '        rid_x = int(region.max()) + 1                                # v3: the extension is its own region (its own fit groups)' + NL
          + '        if rid_x > 255:' + NL
          + '            raise SystemExit("REFUSED: no free uint8 region id for the extension")' + NL))
R.append(('        mu_x, e1_x, cen_x, half_x = axes_[rid_x]' + NL, '        mu_x, e1_x, cen_x, half_x = axes_[rid_near]' + NL))
L2 = '        wx_ = np.where(np.isfinite(dgx), 1.0 - smoothstep(dgx / a.extend_taper_km), 0.0)' + NL
R.append((L2, L2
          + '        # v3: the LAKE-SHORE TAPER -- x smoothstep(d_lake / extend_lake_km), d_lake the geodesic distance over land to the' + NL
          + '        # nearest lake cell (class 2 or lake_id > 0; not the sea), measured in a box widened by the lake reach' + NL
          + '        lk_all = (cls == 2) | (lake_id > 0)' + NL
          + '        ml_ = int(np.ceil(a.extend_lake_km / min(dy, dx))) + 3' + NL
          + '        la_, lb_, lc_, ld_ = max(0, ya_ - ml_), min(H, yb_ + ml_), max(0, xa_ - ml_), min(W, xb_ + ml_)' + NL
          + '        lsub_ = (slice(la_, lb_), slice(lc_, ld_))' + NL
          + '        shore_ = land[lsub_] & ndimage.binary_dilation(lk_all[lsub_], np.ones((3, 3), bool))' + NL
          + '        dlk_, itl_ = RRX.geodesic_km(shore_, land[lsub_], dy, dx, a.extend_lake_km)' + NL
          + '        dlk = dlk_[ya_ - la_:yb_ - la_, xa_ - lc_:xb_ - lc_]' + NL
          + '        ltap = np.where(np.isfinite(dlk), smoothstep(dlk / a.extend_lake_km), 1.0)' + NL
          + '        wx0_ = wx_.copy()' + NL
          + '        wx_ = wx_ * ltap' + NL
          + '        del dlk_, shore_' + NL))
L3 = '        E_ = (wx_ > 0.0) & land[sbx] & (before_ == 0)' + NL
R.append((L3, L3
          + '        E0_ = (wx0_ > 0.0) & land[sbx] & (before_ == 0)              # v3: the footprint before the lake taper' + NL
          + '        nearl_ = E0_ & np.isfinite(dlk) & (dlk < a.extend_lake_km)' + NL
          + '        lake_rep = dict(lake_km=a.extend_lake_km, geodesic_iterations=int(itl_), footprint_px_before=int(E0_.sum()), footprint_px_after=int(E_.sum()),' + NL
          + '                        within_lake_km_px=int(nearl_.sum()), removed_px_w0=int((E0_ & ~E_).sum()),' + NL
          + '                        within_w_before_p10_50_90=[round(float(v_), 4) for v_ in np.percentile(wx0_[nearl_], (10, 50, 90))] if nearl_.any() else None,' + NL
          + '                        within_w_after_p10_50_90=[round(float(v_), 4) for v_ in np.percentile(wx_[nearl_], (10, 50, 90))] if nearl_.any() else None,' + NL
          + '                        lowered_px=int((E0_ & (wx_ < wx0_)).sum()))' + NL))
R.append(('        ext_rep = dict(regions_file=str(ext_file), region=ext_id, provinces=regx["provinces"], labels=labx, joins_fjord_region=rid_x,' + NL,
          '        ext_rep = dict(regions_file=str(ext_file), region=ext_id, provinces=regx["provinces"], labels=labx, joins_fjord_region=rid_x, region_id_v3=rid_x, axis_from_region=rid_near, lake_taper_v3=lake_rep,' + NL))
R.append(('        del core_x, dgx, wx_, before_, E_, contact' + NL,
          '        yE_, xE_ = np.nonzero(E_)' + NL
          + '        regs.append(dict(region=rid_x, px=int(E_.sum()), area_km2=round(float(E_.sum() * dy * dx)), axis_bearing_deg=next(r_["axis_bearing_deg"] for r_ in regs if r_["region"] == rid_near),' + NL
          + '                         length_km=round(float((xE_.max() - xE_.min() + 1) * dx)), centre_mode="extension (t = the nearer end of R%d)" % rid_near, centre_offset_km=None,' + NL
          + '                         bbox=[int(yE_.min() + ya_), int(yE_.max() + ya_), int(xE_.min() + xa_), int(xE_.max() + xa_)], extension_of=ext_id))   # v3' + NL
          + '        del core_x, dgx, wx_, wx0_, before_, E_, E0_, nearl_, contact, dlk, ltap' + NL))
R.append(("        d.text((xa_ // f + 3, yb_ // f - 14), f\"ext {ext_rep['region']} -> R{ext_rep['joins_fjord_region']}, t = {ext_rep['t_set']:+.0f}\", fill=(220, 0, 220))" + NL,
          "        d.text((xa_ // f + 3, yb_ // f - 14), f\"ext {ext_rep['region']} = R{ext_rep['region_id_v3']} (axis of R{ext_rep['axis_from_region']}), t = {ext_rep['t_set']:+.0f}\", fill=(220, 0, 220))" + NL))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "c1_fjord_regions_v3.py"
assert not out.exists(), "v3 exists: never regenerate a producer in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
