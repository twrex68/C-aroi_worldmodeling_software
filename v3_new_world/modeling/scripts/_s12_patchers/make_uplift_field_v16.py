"""Patcher (S12, R100-2 / R101-1, 2026-09-26): l3_uplift_field_v15 -> v16.
 BOUND ROUGH-COUNTRY REGIONS (--regions <bindings.json>): the author's answer to ADQ-110 (R100-2: lone-cluster uplands
 fade gradually into the plains and, where they meet another cluster or a nearby range, join into connected, variable
 uplands and hill country) with the regions bound to the locator's provinces (R101-1). Each bound region is one
 continuous MEMBERSHIP field (c1_rough_regions_v1: the provinces' cores recomputed exactly as the locator made them
 (c1_rough_provinces_v1, checked against the ledger's km2), a shoulder, a seeded irregular GEODESIC fade over land
 (never across water), the max over provinces (never a sum), lakes tapered) and one fit group (40000 + index: 30000+
 are v15's canyon plateau groups, l3_uplift_field_v15.py:819). Targets: v15's lone-cluster rule on a lone-AND-hill summit
 envelope (floored at the ground) with the region kind's mean/peak fractions (a PROPOSAL table), the whole rise -- and so
 its relief -- scaled by the membership and by an optional regional tilt from the bindings (the author's "sloping down
 into the western plains"); optional regional summit level (--region-env-sigma-km). A v15 lone-cluster upland inside a region joins
 the region's group, its targets handed over by the membership (convex blend: never above the larger, never a sum); v15
 lone-cluster ground outside every region keeps v15. R100-5 on the region path: a lone touching a region whose
 summit would stand < LONE_PROM_MIN16 above the region's ring peak carries its record relief above it (reported).
 New npz fields (only with --regions): region_m, region_id.
Null path: no --regions (= v15 bit-for-bit)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v15.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_uplift_field_v15.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_uplift_field_v16.py -- v15 + the BOUND ROUGH-COUNTRY REGIONS (--regions; R100-2, R101-1): continuous region' + NL
              + 'memberships (geodesic, seeded irregular fade, max over provinces) as one lone-cluster fit group per region.' + NL + NL
              + 'l3_uplift_field_v15.py --', 1)
R = []
L0 = "GAZ = RF / 'island_gazetteer_authored_v2.json'" + NL
R.append((L0, L0 + "REGION_GROUP0, REGION_LOBE_AMP, REGION_K_SECTOR = 40000, 0.2, 0.2   # v16: region fit groups (30000+ = canyons); 60 km lobe and erodibility-sector variation" + NL
          + "LONE_PROM_MIN16 = 100.0   # v16 (R100-5 on the region path): a lone touching a region stands at least this far above the region's ring peak" + NL))
L1 = '    ap.add_argument("--lc-k", type=float, default=1.5, help="v13: R95 lone-cluster upland erodibility (v11 1.5)")' + NL
R.append((L1, L1
          + '    ap.add_argument("--regions", default=None, help="v16: bound rough-country regions (R100-2, R101-1), a bindings JSON (none = v15)")' + NL
          + '    ap.add_argument("--regions-ledger", default=None, help="v16: the locator ledger the bindings name (default rf1/rough_country_locator_20260926_v1)")' + NL
          + '    ap.add_argument("--region-env-sigma-km", type=float, default=0.0, help="v16: a regional summit level over each region (km; 0 = the local lone-and-hill envelope)")' + NL))
BLOCK = r'''    # ---- v16: the BOUND ROUGH-COUNTRY REGIONS (R100-2, ADQ-110; R101-1) ------------------------------------------------
    # Each bound region is ONE continuous membership field (c1_rough_regions_v1: the provinces' cores, a shoulder, a seeded
    # irregular geodesic fade over land, the max over its provinces, lakes tapered) and ONE fit group (REGION_GROUP0 +
    # index). Targets: v15's lone-cluster rule (the mean and peak a fraction of the way from the plain to the local summit
    # envelope) on a lone-AND-hill envelope, with the region kind's fractions; the whole rise (so its relief) times the
    # membership. A v15 lone-cluster cell inside a region joins the region's group and its targets hand over by the
    # membership (m x region + (1 - m) x v15 where v15 is higher: a convex blend, never a sum). Canyon plateaus (type 4),
    # fjord (1) and island (3) uplands, protected cells, lake buffers, passes and canyon trunks are never region cells.
    region_m = None; region_id = None
    if a.regions:
        import time as _t16
        import c1_rough_provinces_v1 as RP16
        import c1_rough_regions_v1 as RR16
        t16 = _t16.perf_counter()
        RB16 = RR16.load_bindings(a.regions, slug, a.regions_ledger)
        rrep = dict(bindings=RB16["source"], ledger=RB16["ledger"], constants=RR16.constants(), kinds_used={k_: list(v_) for k_, v_ in RB16["kinds"].items()},
                    group0=REGION_GROUP0, lobe_amp=REGION_LOBE_AMP, k_sector=REGION_K_SECTOR, env_sigma_km=a.region_env_sigma_km, regions=[])
        if RB16["regions"]:
            PV16 = RP16.recompute(slug, a.regions_ledger)
            rrep["province_check"] = dict(max_rel_err=PV16["max_rel_err"], same_method=PV16["same_method"], partition=PV16["partition"],
                                          part_arg=part.name, method=PV16["method"])
            if PV16["partition"] != part.name:
                print(f"WARNING v16: the locator partition {PV16['partition']} is not --part {part.name}", flush=True)
            if PV16["max_rel_err"] > 0.005 or not PV16["same_method"]:
                raise SystemExit(f"REFUSED v16: the recomputed provinces do not match the ledger (max rel err {PV16['max_rel_err']})")
            water16 = water_ | (cls == 3)
            region_m = np.zeros((H, W), np.float32); region_id = np.zeros((H, W), np.int16)
            fm16 = np.zeros((H, W), np.float32); fp16 = np.zeros((H, W), np.float32); tf16 = np.ones((H, W), np.float32)
            n_over16 = 0
            for ri, reg in enumerate(RB16["regions"], 1):
                R_ = RR16.membership(slug, PV16, reg, water16, lake_id > 0, RB16["kinds"])
                y0_, y1_, x0_, x1_ = R_["bbox"]
                sub_m = region_m[y0_:y1_, x0_:x1_]; sub_i = region_id[y0_:y1_, x0_:x1_]
                n_over16 += int(((sub_m > RR16.M_MIN) & (R_["m"] > RR16.M_MIN)).sum())
                better = R_["m"] > sub_m
                sub_m[better] = R_["m"][better]; sub_i[better] = ri
                fm16[y0_:y1_, x0_:x1_][better] = R_["fm"][better]; fp16[y0_:y1_, x0_:x1_][better] = R_["fp"][better]
                tf16[y0_:y1_, x0_:x1_][better] = R_["tf"][better]
                rrep["regions"].append(dict(R_["stats"], index=ri, upl_group=REGION_GROUP0 + ri))
                del R_, better, sub_m, sub_i
            supp16 = region_m > RR16.M_MIN
            # the summit envelope: lone AND hill summits within LC_REACH_KM, smoothed 20 km (v15: lone summits only)
            lab_h16, n_h16 = ndimage.label(hill_c, np.ones((3, 3), bool))
            htop16 = ndimage.maximum(z_rec, lab_h16, np.arange(n_h16 + 1)).astype(np.float32) if n_h16 else np.zeros(1, np.float32)
            top16 = np.where(lone_c, lone_top9[lab_l] if n_l else 0.0, np.where(hill_c, htop16[lab_h16], 0.0)).astype(np.float32)
            del lab_h16
            rpx16 = max(3, int(round(LC_REACH_KM / px)) | 1)
            env16 = ndimage.gaussian_filter(ndimage.maximum_filter(top16, size=rpx16), 20.0 / px).astype(np.float32)
            del top16
            env16 = np.maximum(env16, z_rec)   # the ground where no summit is in reach: the local rise is unchanged, the regional option averages ground, not zero
            if a.region_env_sigma_km > 0:
                # option: a REGIONAL summit level (the envelope averaged over the regions' support), so hill-only ground
                # between lone groups rises with its region; the local envelope is kept where it is higher
                sg16 = a.region_env_sigma_km / px
                num16 = ndimage.gaussian_filter(np.where(supp16, env16, 0.0).astype(np.float32), sg16)
                den16 = ndimage.gaussian_filter(supp16.astype(np.float32), sg16)
                env16 = np.where(supp16 & (den16 > 1e-3), np.maximum(env16, num16 / np.maximum(den16, 1e-3)), env16).astype(np.float32)
                del num16, den16
            rel16 = np.maximum(env16 - z_rec, 0.0)
            g16 = np.clip(1.0 + REGION_LOBE_AMP * unit_noise(60.0, "region_lobes"), 0.5, 1.5)
            n216 = unit_noise(18.0, "region_k")
            nsec16 = unit_noise(60.0, "region_sector")
            tm16 = z_rec + region_m * fm16 * rel16 * g16 * tf16          # tf16: the optional regional tilt (bindings)
            tp16 = z_rec + np.maximum(region_m * fp16 * rel16 * g16 * tf16, 30.0 * region_m)
            u16 = np.clip(region_m * (1.0 + 0.3 * n216 + 0.3 * (g16 - 1.0)), 0.0, None)
            k16 = a.lc_k * (1.0 + 0.15 * n216) * np.exp(REGION_K_SECTOR * nsec16)
            RC16 = supp16 & free_ & ~protect & ~canyon_trunk & np.isin(cls, (6, 8, 9, 12)) & np.isin(upl_type, (0, 2))
            ov16 = RC16 & (upl_type == 2)
            v15_groups16 = np.unique(upl_group[ov16]).tolist() if ov16.any() else []
            w15 = np.where(ov16, 1.0 - region_m, 0.0)
            tm16 = tm16 + w15 * np.maximum(upl_mean - tm16, 0.0)
            tp16 = tp16 + w15 * np.maximum(upl_peak - tp16, 0.0)
            u16 = u16 + w15 * np.maximum(u - u16, 0.0)
            k16 = np.where(ov16, region_m * k16 + (1.0 - region_m) * k, k16)
            _, (ly16, lx16) = ndimage.distance_transform_edt(~lone_c, return_indices=True)
            u[RC16] = u16[RC16]; k[RC16] = k16[RC16]; acc[RC16] = LC_ACC; dm[RC16] = 1.0
            family[RC16] = family[ly16[RC16], lx16[RC16]]
            del ly16, lx16
            zs[RC16] = (z_rec + noise5)[RC16]
            new16 = RC16 & (upl_type == 0)
            upl_type[RC16] = 2
            upl_group[RC16] = REGION_GROUP0 + region_id[RC16].astype(np.int32)
            upl_mean[RC16] = tm16[RC16]
            upl_peak[RC16] = np.maximum(np.maximum(tp16, tm16 + 1.0), z_rec + noise5 + 1.0)[RC16]   # never below the start (the knee needs headroom)
            ceiling[RC16] = upl_peak[RC16]
            # R100-5 (ADQ-113), on the region path only: a lone touching a region stands ON and ABOVE it. The default of
            # the ruling: carry the lone's record relief (record summit - the median record height of its edge) above its
            # new local base (the p90 of the region's peak target on a 3-px ring) wherever the record summit would stand
            # less than LONE_PROM_MIN16 above that ring; every raised lone is reported (old / new summit, base, relief).
            lones16 = []
            if n_l:
                near16 = ndimage.binary_dilation(RC16, np.ones((3, 3), bool), 3)
                ids16 = np.unique(lab_l[near16 & lone_c]); ids16 = ids16[ids16 > 0]
                objs16 = ndimage.find_objects(lab_l)
                n_chk16 = 0
                for li in ids16:
                    s0_ = objs16[li - 1]
                    sl_ = (slice(max(0, s0_[0].start - 4), min(H, s0_[0].stop + 4)), slice(max(0, s0_[1].start - 4), min(W, s0_[1].stop + 4)))
                    mm_ = lab_l[sl_] == li
                    ring_ = ndimage.binary_dilation(mm_, np.ones((3, 3), bool), 3) & ~mm_ & RC16[sl_]
                    if not ring_.any():
                        continue
                    n_chk16 += 1
                    pr_ = float(np.percentile(upl_peak[sl_][ring_], 90))
                    T_ = float(lone_target[sl_][mm_].max())
                    ed_ = mm_ & ~ndimage.binary_erosion(mm_)
                    rb_ = float(np.median(z_rec[sl_][ed_])) if ed_.any() else float(z_rec[sl_][mm_].min())
                    rl_ = max(float(z_rec[sl_][mm_].max()) - rb_, 0.0)
                    if T_ < pr_ + LONE_PROM_MIN16:
                        new_ = pr_ + max(rl_, LONE_PROM_MIN16)
                        lt_ = lone_target[sl_]; lt_[mm_] = new_
                        ce_ = ceiling[sl_]; ce_[mm_] = new_
                        cy_, cx_ = ndimage.center_of_mass(mm_)
                        lones16.append(dict(lone=int(li), yx=[int(sl_[0].start + cy_), int(sl_[1].start + cx_)], px=int(mm_.sum()), region=int(np.bincount(region_id[sl_][ring_]).argmax()),
                                            old_summit_m=round(T_, 1), ring_peak_p90_m=round(pr_, 1), record_relief_m=round(rl_, 1), new_summit_m=round(new_, 1),
                                            prominence_over_ring_m=round(new_ - pr_, 1)))
                rrep["lones_R100_5"] = dict(checked=n_chk16, raised=len(lones16), prom_min_m=LONE_PROM_MIN16, list=lones16)
            cell16 = float(dy * dx)
            rise16 = (tm16 - z_rec)[RC16]; prise16 = (tp16 - z_rec)[RC16]
            kept15 = (upl_type == 2) & (upl_group < REGION_GROUP0) & (upl_group >= 10000) & (upl_group < 20000)
            for rr_ in rrep["regions"]:
                mr_ = RC16 & (region_id == rr_["index"])
                rr_["cells"] = int(mr_.sum()); rr_["cells_km2"] = round(float(mr_.sum()) * cell16)
                if mr_.any():
                    rr_["mean_rise_m_p10_50_90"] = [round(float(v_), 1) for v_ in np.percentile((tm16 - z_rec)[mr_], (10, 50, 90))]
                    rr_["peak_rise_m_p10_50_90_max"] = [round(float(v_), 1) for v_ in np.percentile((tp16 - z_rec)[mr_], (10, 50, 90))] + [round(float((tp16 - z_rec)[mr_].max()), 1)]
                    rr_["target_mean_m"] = round(float(tm16[mr_].mean()), 1)
                    rr_["plain_cells"] = int((mr_ & (cls == 12)).sum()); rr_["hill_cells"] = int((mr_ & (cls == 6)).sum())
            rrep.update(cells=int(RC16.sum()), cells_km2=round(float(RC16.sum()) * cell16), new_upland_cells=int(new16.sum()),
                        v15_lone_cluster_cells_taken=int(ov16.sum()), v15_groups_touched=[int(g_) for g_ in v15_groups16],
                        v15_lone_cluster_cells_kept=int(kept15.sum()), region_region_overlap_px=n_over16,
                        mean_rise_m_p10_50_90=[round(float(v_), 1) for v_ in np.percentile(rise16, (10, 50, 90))] if rise16.size else None,
                        peak_rise_m_p10_50_90=[round(float(v_), 1) for v_ in np.percentile(prise16, (10, 50, 90))] if prise16.size else None,
                        seconds=round(_t16.perf_counter() - t16, 1))
            del supp16, env16, rel16, g16, n216, nsec16, tm16, tp16, u16, k16, RC16, ov16, w15, new16, fm16, fp16, tf16, rise16, prise16, kept15
        upl_rep["regions_v16"] = rrep
        print("v16 regions:", {k_: v_ for k_, v_ in rrep.items() if k_ not in ("regions", "constants", "kinds_used")}, flush=True)
        for rr_ in rrep["regions"]:
            print("  ", {k_: v_ for k_, v_ in rr_.items() if k_ not in ("province_km2_ledger", "labels")}, flush=True)
'''
L2 = "    # ---- v10: passes inside raised uplands become plateau cols (R94/R95 consequence; ADQ)" + NL
R.append((L2, BLOCK.replace("\r\n", NL) + L2))
L3 = "    np.savez_compressed(out / f\"{slug}_uplift_field.npz\", u_shape=u, k_mult=k, z_start=zs, ceiling=ceiling, family=family,"
R.append((L3, "    extra16 = dict(region_m=region_m, region_id=region_id) if region_m is not None else {}   # v16: only with --regions" + NL + L3))
L4 = "canyon_trunk=canyon_trunk, canyon_base=canyon_base, canyon_h=canyon_h)" + NL
R.append((L4, "canyon_trunk=canyon_trunk, canyon_base=canyon_base, canyon_h=canyon_h, **extra16)" + NL))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "l3_uplift_field_v16.py"
assert not out.exists(), "v16 exists: never regenerate a producer in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
