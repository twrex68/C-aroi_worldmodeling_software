"""Patcher (S12, R100-3 / R101-3, ADQ-111 a, 2026-09-27): l3_uplift_field_v17 -> v18. Written by a parallel Opus agent
(agent_F); the integrator checks it before any tracked use.

THE ISLAND PLATEAU CONTRACT (--island-contract <inventory.json>; off = v17 bit-for-bit). For every ELIGIBLE body of the
island inventory (c1_island_inventory_v2: eligible = >= 100 km2, >= 12 cells, not an authored exception) on this sheet:
 - MATCHING: the bodies are relabelled with the inventory's own rule (land = not ocean / fjord / lake / channel and
   lake_id 0, 8-connected; c1_island_inventory_v1.py:144-145) on --part; each inventory row is checked against its body
   (id, px, bbox, centroid within 1 px); a row that fails falls back to the body whose bbox holds its centroid with the
   nearest centroid and px within 5 %; unmatched rows and bodies without a row are reported (both ways).
 - EXCLUDED (v17's treatment kept): authored exceptions, islets (not eligible), the LAKE ISLANDS (a body whose 2-cell
   water ring is > 50 % lake; on LP the eleven eligible bodies in lake 1, the Carrand Sea system; the inventory marks
   them processed (R101-3) -- --island-contract-lake-islands includes them) and the world-only islands (no body).
 - The LEVEL L = the inventory's plateau top (class x a seeded factor in [0.85, 1.0], held under 0.6 x a drawn stamp top)
   x a seeded +-3 % (R23-1), mirrored under the class when above it, never above 3,000 m (R100-3).
 - The COVER: the inventory's cover target over the texture's expected survival of the carving (never below the target,
   never above 60 % of the island; physical row areas, as the inventory) is a CORE of the inventory's 1-4 seeded blocks
   (elliptical, along the island's long axis +- 25 deg, warped, kept off the coast), the union thresholded to that area
   (never more than 70 % of the island's contract cells, so a stamp-heavy island keeps a shoulder); pieces under 5 % of the core are dropped and the kept pieces
   regrow to the area (no satellite specks); secondary blocks stand a seeded 0.88-1.0 x L, the block levels blended
   (no straight step between blocks) (R100-3: blocks vary in relative height; the union, not the sum, is the area).
 - A SHOULDER from the core toward the coast: 0.25 x the island's equivalent radius, clipped 6-30 km (the regions' 20 km
   shoulder scaled to the island), varied along the rim by the texture class; a low coastal lowland (a seeded 0.08-0.16
   of the plateau raise, with the R98 variety) and a coastal taper (>= 1.5 cells or 0.35 x the shoulder).
 - Fields: u_shape = the membership (1 on the core, falling over the shoulder) with the texture's one-sided plateau
   undulation; upl_type 3, upl_group 25000 + the inventory body id (v17's island groups are 20000 + its own label);
   upl_mean = the block level on the core and the membership share of it between; upl_peak = the block level
   (>= record + 5 m) and ceiling = upl_peak (as v17); z_start = record + the v1 5 m noise (as v17); family 1 (as v17).
   The drawn range / lone stamps are not island cells: they keep their own ceilings and targets and stand above.
 - The TEXTURE class (busy / medium / low; the inventory's 10/40/50 allocation by count) sets the erodibility -- a
   resistant plateau top (the R99 caprock precedent) and a softer rim and lowland, k = (k_edge + (k_core - k_edge) x the
   membership) x exp(amp x 16/8/4 km noise) x clip((1,800 m / L)^0.35, 0.75, 1.3) (the texture independent of the plateau
   height) -- the channel-initiation area (core / edge), the one-sided plateau
   undulation of u_shape (24/10/4 km; dips and basins, the tops held near the level), the diffusivity, the rim variation
   of the shoulder, the block warp and the expected survival. Calibrated on Stage D v24 windows so that the surviving
   core's 5-cell relief / level is ~0.2 busy, ~0.13 medium, ~0.08 low (ETOPO at ~1.9 km: Colorado Plateau 212-266 m,
   Iceland 281 m); the lone-cluster erodibility (--lc-k 3) the task proposed for busy dissected the plateau away.
 - The retired 150,000 km2 exclusion does not apply to contract bodies (the massive islands take the contract); v17's
   island loop skips every v17 component holding a contract body and keeps v17's treatment for all others.
 - Precedence: a contract island takes its fjord-region (R94, type 1) and lone-cluster (type 2) cells, as v17's island
   loop does for every island it builds (--island-contract-keep-fjord keeps the fjord cells).
 - Report: uplands_v9.island_contract_v18 (matching, exclusions, the sheet's split and level / cover distribution, and a
   per-island table: body, gazetteer id, name, bin, class, level, cover target / designed, blocks, texture, px, cells).
Authority: R100-3 (ADQ-111), R101-3 (ADQ-115; the overrides in the inventory v2), R23-1 (+-3 %), R98 (island variety).

    python make_uplift_field_v18.py [--src l3_uplift_field_v17.py] [--out l3_uplift_field_v18.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written.)
"""
import argparse
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)


def rep(p, old, new):
    assert p.count(old) == 1, (p.count(old), old[:120])
    return p.replace(old, new)


PREP = r'''    # ---- v18: the ISLAND INVENTORY on this partition (--island-contract; R100-3 / R101-3) ----------------------------
    # The inventory's bodies are relabelled with its own rule (channels are water there, land in v17's island loop) and
    # matched row by row (id, px, bbox, centroid); the contract bodies are the eligible, matched, non-lake ones.
    ic18 = None; icm18 = None; lab18 = None; objs18 = None
    if a.island_contract:
        INV18 = json.loads(Path(a.island_contract).read_text(encoding="utf-8"))
        rows18 = [r_ for r_ in INV18["islands"] if r_.get("sheet") == slug and r_.get("body") is not None]
        inv_part18 = ((INV18.get("inputs") or {}).get("partitions") or {}).get(slug)
        geo18 = SG.sheet_geom(slug)
        area_row18 = None if slug == "polnaria" else np.asarray(geo18.area_km2(np.arange(H), np.full(H, W / 2.0)), np.float64)

        def area_sl18(sl_):
            if area_row18 is not None:
                return np.repeat(area_row18[sl_[0]][:, None], sl_[1].stop - sl_[1].start, axis=1)
            yy_, xx_ = np.mgrid[sl_[0], sl_[1]]
            return np.asarray(geo18.area_km2(yy_, xx_), np.float64)
        land18 = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)      # c1_island_inventory_v1.py:144
        lab18, n18 = ndimage.label(land18, np.ones((3, 3), bool))
        objs18 = ndimage.find_objects(lab18)
        st18 = {}
        for j_, sl_ in enumerate(objs18, 1):
            if sl_ is None:
                continue
            mj_ = lab18[sl_] == j_
            rc_ = mj_.sum(1).astype(np.float64); cc_ = mj_.sum(0).astype(np.float64); pj_ = max(float(rc_.sum()), 1.0)
            km2_ = float((rc_ * area_row18[sl_[0]]).sum()) if area_row18 is not None else float(area_sl18(sl_)[mj_].sum())
            st18[j_] = dict(px=int(rc_.sum()), km2=km2_, cy=float((rc_ * np.arange(sl_[0].start, sl_[0].stop)).sum() / pj_),
                            cx=float((cc_ * np.arange(sl_[1].start, sl_[1].stop)).sum() / pj_), bbox=[sl_[0].start, sl_[1].start, sl_[0].stop, sl_[1].stop])
            del mj_, rc_, cc_
        main18 = max(st18, key=lambda j_: st18[j_]["km2"]) if st18 else 0
        matched18 = {}; unm_rows18 = []; fallback18 = []
        for r_ in rows18:
            b_ = int(r_["body"]); s_ = st18.get(b_)
            if (s_ is not None and b_ != main18 and s_["px"] == r_["px"] and s_["bbox"] == list(r_["bbox_yxyx"])
                    and np.hypot(s_["cy"] - r_["centroid_yx"][0], s_["cx"] - r_["centroid_yx"][1]) <= 1.0):
                matched18[b_] = r_; continue
            cyr_, cxr_ = r_["centroid_yx"]; best_ = None
            for j_, s_ in st18.items():
                if j_ == main18 or j_ in matched18:
                    continue
                y0_, x0_, y1_, x1_ = s_["bbox"]
                if not (y0_ <= cyr_ < y1_ and x0_ <= cxr_ < x1_) or abs(s_["px"] - r_["px"]) > 0.05 * max(r_["px"], 1):
                    continue
                d_ = float(np.hypot(s_["cy"] - cyr_, s_["cx"] - cxr_))
                if best_ is None or d_ < best_[1]:
                    best_ = (j_, d_)
            if best_ is None:
                unm_rows18.append(dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), px=r_["px"], eligible=r_.get("eligible")))
            else:
                matched18[best_[0]] = r_; fallback18.append(dict(row_body=b_, body=best_[0], centroid_d_px=round(best_[1], 2)))
        unm_bodies18 = [dict(body=j_, px=s_["px"], km2=round(s_["km2"], 1), cyx=[round(s_["cy"]), round(s_["cx"])]) for j_, s_ in st18.items()
                        if j_ != main18 and j_ not in matched18]
        contract18 = []; lake18 = []; excl18 = dict(not_eligible=0, authored_exception=0, lake_island=0)
        for b_, r_ in sorted(matched18.items()):
            if not r_.get("eligible"):
                excl18["authored_exception" if r_.get("authored_exception") else "not_eligible"] += 1
                continue
            sl_ = objs18[b_ - 1]
            sl2_ = (slice(max(0, sl_[0].start - 3), min(H, sl_[0].stop + 3)), slice(max(0, sl_[1].start - 3), min(W, sl_[1].stop + 3)))
            mb_ = lab18[sl2_] == b_
            ring_ = ndimage.binary_dilation(mb_, np.ones((3, 3), bool), 2) & ~mb_ & ~land18[sl2_]
            lk_ = (lake_id[sl2_][ring_] > 0) | (cls[sl2_][ring_] == 2)
            lsh_ = float(lk_.mean()) if lk_.size else 0.0
            if lsh_ > ISL18_LAKE_SHARE:
                lids_ = np.unique(lake_id[sl2_][ring_][lake_id[sl2_][ring_] > 0]).tolist()
                lake18.append(dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), area_km2=r_.get("area_km2"), lake_ids=[int(v_) for v_ in lids_],
                                   ring_lake_share=round(lsh_, 3), contract=bool(a.island_contract_lake_islands)))
                if not a.island_contract_lake_islands:
                    excl18["lake_island"] += 1
                    continue
            contract18.append((b_, r_))
        icm18 = np.isin(lab18, [b_ for b_, _ in contract18]) if contract18 else np.zeros((H, W), bool)
        ic18 = dict(contract=contract18, st=st18, main=main18, area_sl=area_sl18,
                    rep=dict(inventory=str(a.island_contract), inventory_partition=inv_part18, part=part.name, partition_same=(inv_part18 == part.name),
                             inventory_rows=len(rows18), bodies_on_partition=len(st18) - (1 if st18 else 0), matched=len(matched18),
                             matched_by_fallback=fallback18, unmatched_inventory_rows=unm_rows18, unmatched_partition_bodies=unm_bodies18,
                             excluded=excl18, lake_islands=lake18, contract_bodies=len(contract18),
                             method="relabel with the inventory's rule (c1_island_inventory_v1.py:144-145) on --part; row = body id with equal px, bbox and centroid <= 1 px; fallback: the body whose bbox holds the row centroid, nearest centroid, px within 5%"))
        if inv_part18 != part.name:
            print(f"WARNING v18: the inventory's partition {inv_part18} is not --part {part.name}", flush=True)
        print("v18 island inventory:", {k_: v_ for k_, v_ in ic18["rep"].items() if k_ not in ("lake_islands", "unmatched_partition_bodies")},
              "unmatched partition bodies:", len(unm_bodies18), flush=True)
'''

CONTRACT = r'''    # ---- v18: THE ISLAND PLATEAU CONTRACT (R100-3 / R101-3, ADQ-111 a; --island-contract) --------------------------
    # One fit group per eligible island (upland type 3, ISL18_GROUP0 + the inventory body id): the plateau LEVEL (the
    # inventory's top x a seeded +-3%, under the class and 3,000 m), a CORE of the inventory's blocks covering its cover
    # target of the dry-land area, a SHOULDER to the coast, a coastal lowland; the TEXTURE class sets the carving.
    # The driver (type 3) pre-raises 0.85 upl_peak x u / max(u), carves for its island clock and fits the group p99 to
    # max(upl_peak), each cell under its own upl_peak by the knee.
    if ic18 is not None:
        import time as _t18
        t18 = _t18.perf_counter()

        def isl_noise18(shape_, scales_km, pxl_, *keys):
            acc_ = np.zeros(shape_, np.float64); wt_ = 0.0
            for i_, sc_ in enumerate(scales_km):
                f_ = NZ.value_noise(shape_, max(2.0, sc_ / pxl_), slug, "uplift_field_v18", *keys, i_, octaves=2)
                f_ = (f_ - f_.mean()) / max(float(f_.std()), 1e-9)
                w_ = 0.5 ** i_
                acc_ += w_ * f_; wt_ += w_ * w_
            return np.clip(acc_ / np.sqrt(wt_), -2.5, 2.5)
        ic_rows = []; ic_skip = []
        for b_, r_ in ic18["contract"]:
            sl0 = objs18[b_ - 1]
            sl = (slice(max(0, sl0[0].start - 1), min(H, sl0[0].stop + 1)), slice(max(0, sl0[1].start - 1), min(W, sl0[1].stop + 1)))
            m = lab18[sl] == b_
            ar = ic18["area_sl"](sl)
            A_i = float(ar[m].sum())
            cy0 = int(round(ic18["st"][b_]["cy"]))
            dyl, dxl = float(gyy9[cy0]), float(gxx9[cy0]); pxl = 0.5 * (dyl + dxl)
            cells = m & free_[sl] & np.isin(cls[sl], (6, 8, 9, 11, 12))
            if a.island_contract_keep_fjord:
                cells &= upl_type[sl] != 1
            key_ = [str(k_) for k_ in (r_.get("seed_key") or ["body", b_])]
            if int(cells.sum()) < 3:
                ic_skip.append(dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), px=int(m.sum()),
                                    reason="< 3 contract cells: %d protected, %d range / lone stamp, %d kept fjord (of %d)" % (
                                        int((m & protect[sl]).sum()), int((m & (rng_c[sl] | lone_c[sl])).sum()),
                                        int((m & (upl_type[sl] == 1)).sum()) if a.island_contract_keep_fjord else 0, int(m.sum()))))
                continue
            rng18 = SS.rng(SEED, slug, "uplift_field_v18", "island_contract", *key_)
            cls_m = float(r_["plateau_class_m"]); L0 = float(r_["plateau_top_proposed_m"])
            L = L0 * (1.0 + float(rng18.uniform(-ISL18_JIT, ISL18_JIT)))
            if L > cls_m:
                L = 2.0 * cls_m - L
            L = min(L, ISL18_MAX_M)
            cover = float(r_["plateau_cover_target"]); nb = max(1, int(r_.get("plateau_blocks") or 1))
            tex = r_.get("feature_category") or "medium"
            TX = ISL18_TEX[tex]
            dco = ndimage.distance_transform_edt(np.pad(m, 1), sampling=(dyl, dxl))[1:-1, 1:-1]
            dmax = max(float(dco[m].max()), 1e-3)
            R_i = float(np.sqrt(A_i / np.pi))
            W_s = float(np.clip(ISL18_SH_FRAC * R_i, ISL18_SH_KM[0], ISL18_SH_KM[1]))
            W_off = min(0.5 * W_s, 0.3 * dmax)
            ys_, xs_ = np.nonzero(m)
            cv_ = np.cov(np.vstack([(ys_ - ys_.mean()) * dyl, (xs_ - xs_.mean()) * dxl])) if ys_.size > 2 else np.eye(2)
            ev_, evec_ = np.linalg.eigh(cv_)
            phi0 = float(np.arctan2(evec_[0, np.argmax(ev_)], evec_[1, np.argmax(ev_)]))
            # block centres: the first drawn by interiority, the others far from the placed ones (seeded among the best 10%)
            cand = cells & (dco >= max(W_off, float(np.percentile(dco[cells], 60))))
            if not cand.any():
                cand = cells
            cyx = np.argwhere(cand); dcv = dco[cand].astype(np.float64)
            wts = dcv ** 2 + 1e-9
            centres = [cyx[int(rng18.choice(len(cyx), p=wts / wts.sum()))]]
            for _ in range(1, nb):
                dmin_ = np.min([np.hypot((cyx[:, 0] - c_[0]) * dyl, (cyx[:, 1] - c_[1]) * dxl) for c_ in centres], axis=0)
                sc_ = dmin_ * (dcv / dmax)
                top_ = np.argsort(-sc_, kind="stable")[:max(1, len(sc_) // 10)]
                centres.append(cyx[int(top_[int(rng18.integers(len(top_)))])])
            wb = rng18.uniform(0.6, 1.4, nb); wb = np.sort(wb / wb.sum())[::-1]
            asp = rng18.uniform(1.0, 2.2, nb)
            ang = phi0 + np.radians(rng18.normal(0.0, 25.0, nb))
            hb = np.ones(nb); hb[1:] = rng18.uniform(ISL18_HB[0], ISL18_HB[1], nb - 1)
            A_core = float(np.clip(cover / TX["surv"], cover, ISL18_DESIGN_MAX)) * A_i    # the designed province: the target over the texture's expected survival, <= 60%
            nw = isl_noise18(m.shape, (max(8.0, 0.3 * R_i),), pxl, "warp", *key_)
            Yg = np.arange(m.shape[0], dtype=np.float64)[:, None]; Xg = np.arange(m.shape[1], dtype=np.float64)[None, :]
            de2 = np.zeros((nb,) + m.shape, np.float64)
            for j_ in range(nb):
                rb_ = float(np.sqrt(wb[j_] * A_core * 1.3 / np.pi))
                dyk_ = (Yg - centres[j_][0]) * dyl; dxk_ = (Xg - centres[j_][1]) * dxl
                ey_, ex_ = np.sin(ang[j_]), np.cos(ang[j_])
                al_ = dyk_ * ey_ + dxk_ * ex_; ac_ = -dyk_ * ex_ + dxk_ * ey_
                de2[j_] = (np.hypot(al_ / (rb_ * np.sqrt(asp[j_])), ac_ * np.sqrt(asp[j_]) / rb_) * np.maximum(1.0 + TX["warp"] * nw, 0.3)) ** 2
            dmin2 = de2.min(0)
            score = np.exp(-0.5 * dmin2) * smoothstep(dco / max(2.0 * W_off, 1e-3))
            wbl = np.exp(-ISL18_BLEND * (de2 - dmin2[None]))                     # the block levels blend (no straight step between blocks)
            hcell = (wbl * hb[:, None, None]).sum(0) / wbl.sum(0)
            del de2, dmin2, wbl, nw, Yg, Xg
            A_tgt = min(A_core, ISL18_CORE_MAX * float(ar[cells].sum()))
            sv_ = score[cells]; av_ = ar[cells]
            o_ = np.argsort(-sv_, kind="stable"); cum_ = np.cumsum(av_[o_])
            thr_ = sv_[o_[min(int(np.searchsorted(cum_, A_tgt)), len(o_) - 1)]]
            core = cells & (score >= thr_)
            # no satellite specks: core pieces under ISL18_CORE_MIN of the core area are dropped and the kept pieces grow
            # (the best-scoring ring cells first) until the area is met again
            labc_, nc_ = ndimage.label(core, np.ones((3, 3), bool))
            n_drop = 0
            if nc_ > 1:
                acs_ = np.bincount(labc_[core], weights=ar[core], minlength=nc_ + 1)
                keep_ = acs_ >= ISL18_CORE_MIN * max(float(acs_.sum()), 1e-9); keep_[0] = False
                keep_[int(np.argmax(acs_[1:])) + 1] = True
                n_drop = int(nc_ - keep_.sum())
                if n_drop:
                    core = keep_[labc_] & core
                    for _g in range(400):
                        need_ = A_tgt - float(ar[core].sum())
                        if need_ <= 0:
                            break
                        ring_ = ndimage.binary_dilation(core, np.ones((3, 3), bool)) & cells & ~core
                        if not ring_.any():
                            break
                        ry_, rx_ = np.nonzero(ring_)
                        o2_ = np.argsort(-score[ry_, rx_], kind="stable")
                        c2_ = np.cumsum(ar[ry_, rx_][o2_])
                        n2_ = min(int(np.searchsorted(c2_, need_)) + 1, o2_.size)
                        core[ry_[o2_[:n2_]], rx_[o2_[:n2_]]] = True
            del labc_
            n_blk = int(ndimage.label(core, np.ones((3, 3), bool))[1])
            # the shoulder (varied along the rim), the coastal lowland, the coastal taper
            dcore = ndimage.distance_transform_edt(~core, sampling=(dyl, dxl))
            nr = isl_noise18(m.shape, (max(10.0, 0.4 * R_i),), pxl, "rim", *key_)
            Wsx = W_s * (1.0 - 0.5 * TX["rimv"] + TX["rimv"] * np.clip(0.5 + nr / 5.0, 0.0, 1.0))
            S = 1.0 - smoothstep(dcore / np.maximum(Wsx, 1e-3))
            lowf = float(rng18.uniform(ISL18_LOW[0], ISL18_LOW[1]))
            nl_ = isl_noise18(m.shape, (12.0,), pxl, "lowland", *key_)
            low = lowf * smoothstep(dco / max(2.0 * pxl, 0.5 * W_s)) * (0.8 + 0.2 * nl_)
            Wc = max(ISL18_COAST_PX * pxl, 0.35 * W_s)
            T_ = smoothstep(dco / Wc)
            ub = np.maximum(hcell * S, low) * T_
            nu = isl_noise18(m.shape, (24.0, 10.0, 4.0), pxl, "undulation", *key_)
            u_i = np.clip(ub * (1.0 + TX["u_amp"] * np.minimum(nu, 0.5) * S), 1e-3, None)
            nk = isl_noise18(m.shape, (16.0, 8.0, 4.0), pxl, "lithology", *key_)
            kl_ = float(np.clip((ISL18_LREF / max(L, 1.0)) ** ISL18_LBETA, ISL18_LCLIP[0], ISL18_LCLIP[1]))   # the texture independent of the plateau height (R100-3)
            k_i = kl_ * (TX["k_edge"] + (TX["k_core"] - TX["k_edge"]) * S) * np.exp(TX["k_amp"] * nk)   # a resistant plateau top (the R99 caprock precedent), softer rim and lowland
            acc_i = TX["acc_edge"] + (TX["acc_core"] - TX["acc_edge"]) * S
            Lc = L * hcell
            zr_ = z_rec[sl].astype(np.float64)
            mem_ = np.clip(ub / np.maximum(hcell, 1e-6), 0.0, 1.0)
            tm_ = zr_ + np.maximum(Lc - zr_, 0.0) * mem_
            tp_ = np.maximum(Lc, zr_ + 5.0)
            prev_t = upl_type[sl][cells]
            took = dict(fjord=int((prev_t == 1).sum()), lone_cluster=int((prev_t == 2).sum()), other_upland=int(((prev_t > 2)).sum()))
            su = u[sl]; su[cells] = u_i[cells].astype(np.float32)
            sk = k[sl]; sk[cells] = k_i[cells].astype(np.float32)
            sa = acc[sl]; sa[cells] = acc_i[cells].astype(np.float32)
            sd = dm[sl]; sd[cells] = TX["dm"]
            sf = family[sl]; sf[cells] = 1
            sz = zs[sl]; sz[cells] = (z_rec[sl] + noise5[sl])[cells]
            st_ = upl_type[sl]; st_[cells] = 3
            sg_ = upl_group[sl]; sg_[cells] = ISL18_GROUP0 + b_
            sm_ = upl_mean[sl]; sm_[cells] = tm_[cells].astype(np.float32)
            sp_ = upl_peak[sl]; sp_[cells] = tp_[cells].astype(np.float32)
            sc2 = ceiling[sl]; sc2[cells] = sp_[cells]
            ac_cells = float(ar[cells].sum()); ac_core = float(ar[core].sum())
            stamp_px = int((m & (rng_c[sl] | lone_c[sl])).sum())
            cyc, cxc = [int(round(v_)) for v_ in (ic18["st"][b_]["cy"], ic18["st"][b_]["cx"])]
            ic_rows.append(dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), size_bin=r_.get("size_bin"), area_km2=round(A_i, 1),
                                area_km2_inventory=r_.get("area_km2"), px=int(m.sum()), cells=int(cells.sum()), stamp_px=stamp_px, texture=tex,
                                plateau_class_m=cls_m, top_inventory_m=L0, level_m=round(L, 1), block_levels_m=[round(L * float(h_), 1) for h_ in hb],
                                cover_target=cover, cover_designed=round(ac_core / A_i, 3), cover_designed_of_cells=round(ac_core / max(ac_cells, 1e-9), 3),
                                core_design_share=round(A_core / A_i, 3), core_capped=bool(A_tgt < A_core - 1e-6), blocks=nb, core_components=n_blk, core_specks_dropped=n_drop,
                                centres_yx=[[int(c_[0] + sl[0].start), int(c_[1] + sl[1].start)] for c_ in centres],
                                shoulder_km=round(W_s, 1), off_coast_km=round(W_off, 1), coast_taper_km=round(Wc, 1), lowland_frac=round(lowf, 3),
                                k_core=TX["k_core"], k_edge=TX["k_edge"], k_level_factor=round(kl_, 3), k_amp=TX["k_amp"], u_amp=TX["u_amp"], acc_core_km2=TX["acc_core"], acc_edge_km2=TX["acc_edge"], d_mult=TX["dm"], survival_assumed=TX["surv"],
                                upl_group=ISL18_GROUP0 + b_, took_upland_cells=took, centroid_yx=[cyc, cxc],
                                bbox_yxyx=[sl0[0].start, sl0[1].start, sl0[0].stop, sl0[1].stop], override_note=r_.get("override_note"),
                                seed_keys=[slug, "uplift_field_v18", "island_contract"] + key_))
            del dco, score, core, dcore, nr, Wsx, S, nl_, low, T_, hcell, ub, nu, u_i, nk, k_i, acc_i, Lc, zr_, mem_, tm_, tp_, ar, m, cells
        cnt_ = {t_: sum(1 for r_ in ic_rows if r_["texture"] == t_) for t_ in ("busy", "medium", "low")}
        nn_ = max(len(ic_rows), 1)
        lv_ = np.array([r_["level_m"] for r_ in ic_rows]) if ic_rows else np.zeros(1)
        cvd_ = np.array([r_["cover_designed"] for r_ in ic_rows]) if ic_rows else np.zeros(1)
        lm_ = [r_ for r_ in ic_rows if r_["size_bin"] in ("large", "massive")]
        icon_rep = dict(ic18["rep"], constants=dict(group0=ISL18_GROUP0, max_m=ISL18_MAX_M, jitter=ISL18_JIT, shoulder_frac=ISL18_SH_FRAC, shoulder_km=list(ISL18_SH_KM),
                                                    core_max=ISL18_CORE_MAX, core_min=ISL18_CORE_MIN, design_max=ISL18_DESIGN_MAX, k_level=[ISL18_LREF, ISL18_LBETA, list(ISL18_LCLIP)], block_blend=ISL18_BLEND, block_levels=list(ISL18_HB), lowland=list(ISL18_LOW), coast_px=ISL18_COAST_PX,
                                                    lake_share=ISL18_LAKE_SHARE, texture=ISL18_TEX, lc_k=a.lc_k),
                        keep_fjord=bool(a.island_contract_keep_fjord), lake_islands_included=bool(a.island_contract_lake_islands),
                        built=len(ic_rows), skipped=ic_skip, texture_count=cnt_, texture_share={t_: round(c_ / nn_, 3) for t_, c_ in cnt_.items()},
                        texture_area_share={t_: round(sum(r_["area_km2"] for r_ in ic_rows if r_["texture"] == t_) / max(sum(r_["area_km2"] for r_ in ic_rows), 1e-9), 3) for t_ in cnt_},
                        level_m_min_p50_max=[round(float(lv_.min()), 1), round(float(np.median(lv_)), 1), round(float(lv_.max()), 1)],
                        cover_designed_min_p50_max=[round(float(cvd_.min()), 3), round(float(np.median(cvd_)), 3), round(float(cvd_.max()), 3)],
                        large_massive_by_class={str(int(c_)): sum(1 for r_ in lm_ if r_["plateau_class_m"] == c_) for c_ in sorted({r_["plateau_class_m"] for r_ in lm_})},
                        cells=int(sum(r_["cells"] for r_ in ic_rows)), took_fjord_cells=int(sum(r_["took_upland_cells"]["fjord"] for r_ in ic_rows)),
                        took_lone_cluster_cells=int(sum(r_["took_upland_cells"]["lone_cluster"] for r_ in ic_rows)),
                        v17_components_skipped=ic17_skip, seconds=round(_t18.perf_counter() - t18, 1), list=ic_rows)
        upl_rep["island_contract_v18"] = icon_rep
        print("v18 island contract:", {k_: v_ for k_, v_ in icon_rep.items() if k_ not in ("list", "constants", "lake_islands", "unmatched_partition_bodies", "v17_components_skipped")}, flush=True)
'''


def build(p):
    HEAD = '"""' + NL + 'l3_uplift_field_v17.py --'
    p = rep(p, HEAD, '"""' + NL + 'l3_uplift_field_v18.py -- v17 + THE ISLAND PLATEAU CONTRACT (--island-contract <inventory.json>; R100-3 / R101-3, ADQ-111 a):' + NL
            + 'every eligible inventory island (not an authored exception, islet, lake island or world-only island) is one type-3 fit' + NL
            + 'group with a plateau level (the inventory top +-3%, under its class and 3,000 m), a core of its blocks covering its cover' + NL
            + 'target, a shoulder to the coast and its texture class (busy / medium / low) in the carving fields; the 150,000 km2' + NL
            + 'exclusion retired for them. Off = v17 bit-for-bit.' + NL + NL + 'l3_uplift_field_v17.py --')
    # ---- constants
    OLD = "LONE_PROM_MIN16 = 100.0   # v16 (R100-5 on the region path): a lone touching a region stands at least this far above the region's ring peak" + NL
    NEW = OLD + NL.join([
        "# v18 (R100-3 / R101-3, ADQ-111 a): THE ISLAND PLATEAU CONTRACT (--island-contract); every number a pilot design choice",
        "ISL18_GROUP0 = 25000                        # contract island fit groups = 25000 + the inventory body id (v17's islands: 20000 + its own label)",
        "ISL18_MAX_M, ISL18_JIT = 3000.0, 0.03       # R100-3: the plateau maximum; R23-1: +-3% on the inventory's plateau top, mirrored under the class",
        "ISL18_SH_FRAC, ISL18_SH_KM = 0.25, (6.0, 30.0)   # the shoulder: 0.25 x the island's equivalent radius, clipped (km) (the regions' 20 km shoulder, scaled)",
        "ISL18_CORE_MAX = 0.70                       # the core never takes more than 70% of the island's contract cells: a stamp-heavy island (Odar Set,",
        "                                            # Farin) keeps a shoulder to the coast (at 0.85 the LP-R07 plateau met the sea in a ~2 km cliff all round)",
        "ISL18_CORE_MIN = 0.05                       # core pieces under 5% of the core area are dropped (no satellite specks); the kept pieces grow back to the area",
        "ISL18_BLEND = 2.0                           # block levels blend by exp(-2 x (d2 - d2_min)) of the blocks' elliptical distances (no straight step)",
        "ISL18_HB = (0.88, 1.0)                      # secondary blocks stand a seeded 0.88-1.0 x the level (R100-3: blocks vary in relative height)",
        "ISL18_LOW = (0.08, 0.16)                    # the coastal lowland: a seeded share of the plateau raise (with the R98 variety)",
        "ISL18_COAST_PX = 1.5                        # the coastal taper: >= 1.5 cells or 0.35 x the shoulder",
        "ISL18_LAKE_SHARE = 0.5                      # a body whose 2-cell water ring is > 50% lake is a lake island (v17's treatment unless --island-contract-lake-islands)",
        "# texture class (the inventory's busy / medium / low; R100-3: busy = more coherent landform systems -- plateau breakup, rim",
        "# complexity, canyon branches -- never white noise): k = (k_edge + (k_core - k_edge) x S) x exp(k_amp x n16/8/4km) with S the plateau",
        "# membership (a resistant plateau top as the R99 caprock, a softer rim and lowland); acc likewise (km2); u_amp = the one-sided plateau",
        "# undulation of u_shape (24/10/4 km, crests held at +0.5 sd); dm = diffusivity; rimv = the shoulder width's variation along the rim;",
        "# warp = the block outline warp; surv = the plateau share expected to survive the carving. Calibrated on driver v24 windows (agent_F,",
        "# ET 6 / ET 115 / LP 223, Q6 line): the 5-cell relief of the surviving core / the level ~0.2 busy, ~0.13 medium, ~0.08 low (ETOPO at",
        "# ~1.9 km: Colorado Plateau 212-266 m, Iceland 281 m, Tibet 219 m); the lone-cluster level (--lc-k 3) dissected the plateau away",
        "# the core is designed at the cover target / surv (never below the target, never above ISL18_DESIGN_MAX of the island)",
        "ISL18_TEX = {\"busy\": dict(k_core=1.0, k_edge=1.8, k_amp=0.30, u_amp=0.10, acc_core=10.0, acc_edge=8.0, dm=0.9, rimv=1.0, warp=0.35, surv=0.60),",
        "             \"medium\": dict(k_core=0.85, k_edge=1.4, k_amp=0.20, u_amp=0.06, acc_core=10.0, acc_edge=10.0, dm=1.0, rimv=0.6, warp=0.25, surv=0.72),",
        "             \"low\": dict(k_core=0.6, k_edge=1.1, k_amp=0.10, u_amp=0.04, acc_core=12.0, acc_edge=12.0, dm=1.2, rimv=0.3, warp=0.15, surv=0.82)}",
        "ISL18_DESIGN_MAX = 0.60                     # the designed plateau province never exceeds 60% of the island (R100-3's upper bound)",
        "ISL18_LREF, ISL18_LBETA, ISL18_LCLIP = 1800.0, 0.35, (0.75, 1.3)   # k x clip((1,800 m / level)^0.35): the same texture class carves a 2,357 m",
        "                                            # plateau ~1.3-2x deeper (relative) than a 1,712 m one at equal k (agent_F windows); R100-3: busy / medium / low is",
        "                                            # feature abundance, independent of plateau height",
    ]) + NL
    p = rep(p, OLD, NEW)
    # ---- arguments
    OLD = '    ap.add_argument("--region-env-sigma-km", type=float, default=0.0, help="v16: a regional summit level over each region (km; 0 = the local lone-and-hill envelope)")' + NL
    NEW = OLD + NL.join([
        '    ap.add_argument("--island-contract", default=None, help="v18 (R100-3 / R101-3, ADQ-111 a): the island inventory JSON (c1_island_inventory_v2); every eligible island takes the plateau contract (none = v17)")',
        '    ap.add_argument("--island-contract-lake-islands", action="store_true", help="v18: the lake islands (ring > 50%% lake) take the contract too (default: v17 treatment)")',
        '    ap.add_argument("--island-contract-keep-fjord", action="store_true", help="v18: keep the R94 fjord-region cells (type 1) of a contract island (default: the contract takes them, as v17\'s island loop)")',
    ]) + NL
    p = rep(p, OLD, NEW)
    # ---- the inventory prep, before v17's island block
    OLD = "    # (3) R98 island uplands: a seeded character per island (only a few flat), the peak capped by size" + NL
    p = rep(p, OLD, PREP + OLD)
    # ---- v17's island loop skips the components holding a contract body (reported)
    OLD = ("        main_id = int(np.argmax(sizes[1:]) + 1) if n_land else 0" + NL)
    NEW = OLD + NL.join([
        "        ic_hit18 = (np.bincount(lab_land[icm18], minlength=n_land + 1) > 0) if icm18 is not None else None   # v18",
        "        if ic_hit18 is not None:",
        "            objs17_18 = ndimage.find_objects(lab_land)",
        "            for i18 in np.nonzero(ic_hit18)[0].tolist():",
        "                sl18_ = objs17_18[i18 - 1]",
        "                bs18 = np.unique(lab18[sl18_][lab_land[sl18_] == i18]); bs18 = [int(v_) for v_ in bs18 if v_ > 0]",
        "                ic17_skip.append(dict(v17_component=int(i18), v17_km2=round(float(sizes[i18]), 1), bodies=bs18,",
        "                                      v17_status=('main' if i18 == main_id else ('>= ISL_MAX_KM2 (v17 measure)' if sizes[i18] >= ISL_MAX_KM2 else ('< ISL_MIN_PX' if sizes[i18] < ISL_MIN_PX * cell_km2 else 'v17 island group ' + str(20000 + int(i18)))))))",
    ]) + NL
    p = rep(p, OLD, NEW)
    OLD = ("            if sl is None or i == main_id or sizes[i] >= ISL_MAX_KM2 or sizes[i] < ISL_MIN_PX * cell_km2:" + NL
           + "                continue" + NL)
    NEW = OLD + ("            if ic_hit18 is not None and ic_hit18[i]:   # v18: the island contract builds this island" + NL
                 + "                continue" + NL)
    p = rep(p, OLD, NEW)
    # ic17_skip must exist when the island loop does not run
    OLD = "    lone_top9 = ndimage.maximum(z_rec, lab_l, np.arange(n_l + 1)).astype(np.float32) if n_l else np.zeros(1, np.float32)" + NL
    p = rep(p, OLD, OLD + "    ic17_skip = []   # v18: v17 island components left to the contract" + NL)
    # ---- the contract block, before the canyon plateaus
    OLD = "    # ---- v13: R99 CANYON PLATEAUS (upland type 4), carved by the landscape model around an ANTECEDENT trunk river ------" + NL
    p = rep(p, OLD, CONTRACT + OLD)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(S / "l3_uplift_field_v17.py"))
    ap.add_argument("--out", default=str(S / "l3_uplift_field_v18.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    p = build(Path(a.src).read_text(encoding="utf-8"))
    out = Path(a.out)
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == p
        print("identical" if same else "DIFFERS", out)
        raise SystemExit(0 if same else 1)
    assert not out.exists(), f"{out} exists: never regenerate a producer in use"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(p, encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
