"""Patcher (S12, the author 2026-09-27, 2026-09-27): l3_uplift_field_v19 -> v20. Written by a parallel Opus agent (agent_F);
the integrator checks it before any tracked use.

THE PLAIN SHARE OF THE ISLAND CONTRACT (--island-contract-plain-share S; 0 = v19 bit-for-bit). The author (verbatim,
relayed by the coordinator): "island contract looks good, but remember to leave 20-25% as lower detail lower relief similar
to v17->stage d v 24 (group[20006]) in et6_kamsanding.png". Per sheet, a SEEDED share S of the contract bodies (the
coordinator runs 0.225) is LEFT OUT of the contract and keeps exactly v17's island recipe: v17's island loop builds them as
before the contract (the 2,000 m no-stamp cap, the seeded highland centres, the gentle relief), so their cells are
bit-identical to a v17 run.
 - count: round-half-up(S x the sheet's contract bodies) (after the v18 exclusions: exceptions, islets, lake islands
   unless included);
 - pool: the contract bodies v17's island loop builds as one island of their own -- a separate v17 component (channels
   are land there) holding no other inventory body, not the v17 mainland, >= ISL_MIN_PX and < ISL_MAX_KM2 by v17's own
   measure, >= 3 island cells (so a v17-excluded massive island is never "plain": it had no v17 island recipe); never a
   body carrying an R101-3 override or note, nor a lake island (the mid mountain islands; the Carrand lake islands,
   which the coordinator ruled into the contract as mid mountain islands); with --island-contract-keep-fjord never a
   body carrying R94 fjord cells (v17's recipe would overwrite them, against R94's precedence); with --regions never a
   body a bound region reaches (the union of the region supports on free class 6 / 8 / 9 / 12 non-fjord cells, computed
   with the region path's own c1_rough_regions_v2.membership: v19 gives those cells to the region, v17's recipe would
   take them first);
 - choice: stratified by (size bin, texture class) -- the count split over the strata by largest remainder in proportion
   to their pool sizes (ties by the stratum name), within a stratum the lowest seeded draws; the draw follows the
   inventory's seed scheme, cearoi_seeds_v1 keyed ("island_contract_plain_v20", *the row's seed_key), so the choice is
   stable across reruns;
 - report: uplands_v9.island_contract_v18.plain_kept (share, target, count, pool, the bodies left out of the pool and why,
   the strata, and the list: body, gazetteer id, name, bin, class, texture, km2, draw, v17 component, and after v17's loop
   the cells it built as a v17 island); the contract table (list) no longer holds them.

THE REGION TAPER (--island-contract-region-taper; off = v19). On an island a bound region shares (v19: the region keeps
its cells), v19's contract keeps its core off the region only through the score, so where the island's remainder is a
narrow strip beside the region the area target forces the core against it and the plateau stands on the region's low
fringe as a wall (agent_F's v19 Enidar plate, Sironia SI-3). With the flag: no core cell within the coast offset of a
region cell, and the contract membership falls to the region over that offset (S x smoothstep(distance / offset)), as
it falls to the coast. The region cells are untouched (they are not contract cells).
Both flags off = v19 bit-for-bit.
Authority: the author's instruction of 2026-09-27 (relayed); R100-3 (the 10/40/50 texture split stays over the contract);
the coordinator's v19 task (the regions keep precedence; the contract covers the rest of the island).

    python make_uplift_field_v20.py [--src l3_uplift_field_v19.py] [--out l3_uplift_field_v20.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written.)
"""
import argparse
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)


def rep(p, old, new):
    assert p.count(old) == 1, (p.count(old), old[:120])
    return p.replace(old, new)


PLAIN = r'''        # ---- v20 (the author 2026-09-27: "leave 20-25% as lower detail lower relief similar to v17"): a seeded share of the
        # contract bodies keeps v17's island recipe (v17's island loop builds them; their cells bit-identical to a v17 run)
        plain20 = set(); plain20_rep = None
        if a.island_contract_plain_share > 0 and contract18:
            water20 = np.isin(cls, (0, 1, 2)) | (lake_id > 0)                       # v17's island labelling (channels are land)
            lab20, n20 = ndimage.label(~water20, np.ones((3, 3), bool))
            cnt20 = np.bincount(lab20.ravel(), minlength=n20 + 1)
            main20 = int(np.argmax(cnt20[1:]) + 1) if n20 else 0
            objs20 = ndimage.find_objects(lab20)
            ckm20 = float(dy * dx)                                                  # v17's measure: px x the mean cell area
            # the bound regions' reach (v19: a region keeps the island cells it takes; a plain-kept island would be v17's type 3
            # before the region path and hold them against it): the union of the region supports, computed as the region path
            # computes them (c1_rough_regions_v2.membership; the region path recomputes the same memberships later)
            sup20 = None
            if a.regions:
                import c1_rough_provinces_v1 as RP20
                import c1_rough_regions_v2 as RR20
                RB20 = RR20.load_bindings(a.regions, slug, a.regions_ledger)
                if RB20["regions"]:
                    PV20 = RP20.recompute(slug, a.regions_ledger)
                    wat20r = water_ | (cls == 3)
                    sup20 = np.zeros((H, W), bool)
                    for reg_ in RB20["regions"]:
                        R_ = RR20.membership(slug, PV20, reg_, wat20r, lake_id > 0, RB20["kinds"])
                        y0_, y1_, x0_, x1_ = R_["bbox"]
                        sup20[y0_:y1_, x0_:x1_] |= R_["m"] > RR20.M_MIN
                        del R_
                    sup20 &= free_ & np.isin(cls, (6, 8, 9, 12)) & (upl_type != 1)
                    del PV20
            lakes20 = {e_["body"] for e_ in lake18}
            pool20 = []; out20 = []
            for b_, r_ in contract18:
                sl_ = objs18[b_ - 1]; mb_ = lab18[sl_] == b_
                comps_ = np.unique(lab20[sl_][mb_]); comps_ = comps_[comps_ > 0]
                why_ = None; c_ = int(comps_[0]) if comps_.size == 1 else None
                if r_.get("override_note") or "R101-3" in str(r_.get("status", "")) or b_ in lakes20:
                    why_ = "R101-3 override / note or a lake island (mid mountain islands; the Carrand lake islands, ruled into the contract)"
                elif c_ is None or c_ == main20:
                    why_ = "not one separate v17 island component"
                elif cnt20[c_] * ckm20 >= ISL_MAX_KM2 or cnt20[c_] * ckm20 < ISL_MIN_PX * ckm20:
                    why_ = "v17's island loop does not build it (>= ISL_MAX_KM2 or < ISL_MIN_PX by v17's measure)"
                else:
                    oc_ = objs20[c_ - 1]
                    bs_ = np.unique(lab18[oc_][lab20[oc_] == c_]); bs_ = bs_[bs_ > 0]
                    if bs_.size != 1:
                        why_ = "its v17 component holds other inventory bodies"
                    elif a.island_contract_keep_fjord and bool((upl_type[sl_][mb_] == 1).any()):
                        why_ = "carries R94 fjord cells (keep-fjord: v17's recipe would overwrite them)"
                    elif sup20 is not None and bool(sup20[sl_][mb_].any()):
                        why_ = "a bound region reaches it (v19: the region keeps those cells; v17's recipe would take them first)"
                    elif int((mb_ & free_[sl_] & np.isin(cls[sl_], (6, 8, 9, 11, 12))).sum()) < 3:
                        why_ = "fewer than 3 island cells (v17's loop builds nothing)"
                dr_ = float(SS.rng(SEED, "island_contract_plain_v20", *[str(k_) for k_ in (r_.get("seed_key") or ["body", b_])]).random())
                ent_ = dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), size_bin=r_.get("size_bin"), plateau_class_m=r_.get("plateau_class_m"),
                            texture=r_.get("feature_category"), area_km2=r_.get("area_km2"), draw=round(dr_, 6), v17_component=c_)
                if why_:
                    out20.append(dict(body=b_, name=r_.get("name"), size_bin=r_.get("size_bin"), why=why_))
                else:
                    pool20.append(ent_)
            N20 = len(contract18)
            nt20 = min(int(np.floor(a.island_contract_plain_share * N20 + 0.5)), len(pool20))
            strata20 = {}
            for e_ in pool20:
                strata20.setdefault((str(e_["size_bin"]), str(e_["texture"])), []).append(e_)
            keys20 = sorted(strata20)
            w20 = np.array([nt20 * len(strata20[k_]) / max(len(pool20), 1) for k_ in keys20], np.float64)
            q20 = np.floor(w20).astype(int)
            for j_ in sorted(range(len(keys20)), key=lambda j_: (-(w20[j_] - q20[j_]), keys20[j_]))[:nt20 - int(q20.sum())]:
                q20[j_] += 1
            kept20 = []
            for k_, q_ in zip(keys20, q20):
                kept20 += sorted(strata20[k_], key=lambda e_: (e_["draw"], e_["body"]))[:int(q_)]
            plain20 = {e_["body"] for e_ in kept20}
            del sup20
            contract18 = [(b_, r_) for b_, r_ in contract18 if b_ not in plain20]
            plain20_rep = dict(share=a.island_contract_plain_share, contract_bodies_before=N20, target=nt20, count=len(kept20),
                               share_kept=round(len(kept20) / max(N20, 1), 4), pool=len(pool20), not_in_pool=out20,
                               strata={"%s/%s" % k_: dict(pool=len(strata20[k_]), kept=int(q_)) for k_, q_ in zip(keys20, q20)},
                               seed_keys=["island_contract_plain_v20", "<the inventory row's seed_key>"],
                               list=sorted(kept20, key=lambda e_: -float(e_["area_km2"] or 0)))
'''

CHECK = r'''        if ic18["rep"].get("plain_kept"):   # v20: the plain-kept bodies as v17's island loop built them
            for e_ in ic18["rep"]["plain_kept"]["list"]:
                sl_ = objs18[e_["body"] - 1]; mb_ = lab18[sl_] == e_["body"]
                e_["v17_island_cells"] = int((mb_ & (upl_type[sl_] == 3) & (upl_group[sl_] == 20000 + int(e_["v17_component"]))).sum())
                e_["px"] = int(mb_.sum())
'''


def build(p):
    HEAD = '"""' + NL + 'l3_uplift_field_v19.py --'
    p = rep(p, HEAD, '"""' + NL + 'l3_uplift_field_v20.py -- v19 + --island-contract-plain-share S: a seeded share of the contract bodies (stratified by size' + NL
            + 'bin and texture, largest remainder) keeps v17\'s island recipe ("leave 20-25% as lower detail lower relief similar to' + NL
            + 'v17", the author 2026-09-27); + --island-contract-region-taper: the contract core keeps the coast offset from a bound' + NL
            + 'region and its membership falls to it (no plateau wall on a region\'s fringe). Both off = v19 bit-for-bit.' + NL + NL + 'l3_uplift_field_v19.py --')
    OLD = '    ap.add_argument("--island-contract-keep-fjord", action="store_true",'
    i0 = p.index(OLD); i1 = p.index(NL, i0) + 1
    assert p.count(OLD) == 1
    line = p[i0:i1]
    p = p[:i1] + ('    ap.add_argument("--island-contract-plain-share", type=float, default=0.0, help="v20: a seeded share of the contract bodies keeps v17\'s island recipe '
                  '(the author 2026-09-27: leave 20-25%% lower detail, lower relief; 0 = v19)")' + NL
                  + '    ap.add_argument("--island-contract-region-taper", action="store_true", help="v20: the contract core keeps the coast offset from a bound region '
                  'and its membership falls to the region over it (off = v19)")' + NL) + p[i1:]
    assert p.count(line) == 1
    # ---- the region taper (v19's region score kept bit-exact; the offset cap and the membership fall behind the flag)
    OLD = ("            if reg19.any():   # v19: the core keeps off the region cells as off the coast (the shoulder falls toward the region)" + NL
           + "                score = score * smoothstep(ndimage.distance_transform_edt(~reg19, sampling=(dyl, dxl)) / max(2.0 * W_off, 1e-3))" + NL)
    NEW = ("            dreg19 = ndimage.distance_transform_edt(~reg19, sampling=(dyl, dxl)) if reg19.any() else None" + NL
           + "            if dreg19 is not None:   # v19: the core keeps off the region cells as off the coast" + NL
           + "                score = score * smoothstep(dreg19 / max(2.0 * W_off, 1e-3))" + NL)
    p = rep(p, OLD, NEW)
    OLD = "            A_tgt = min(A_core, ISL18_CORE_MAX * float(ar[cells].sum()))" + NL
    NEW = (OLD + "            if a.island_contract_region_taper and dreg19 is not None:   # v20: no core within the coast offset of a region" + NL
           + "                A_tgt = min(A_tgt, float(ar[cells & (dreg19 >= W_off)].sum()))" + NL)
    p = rep(p, OLD, NEW)
    OLD = "            S = 1.0 - smoothstep(dcore / np.maximum(Wsx, 1e-3))" + NL
    NEW = (OLD + "            if a.island_contract_region_taper and dreg19 is not None:   # v20: the plateau falls to a region as to the coast" + NL
           + "                S = S * smoothstep(dreg19 / max(W_off, 1e-3))" + NL)
    p = rep(p, OLD, NEW)
    OLD = "                        v17_components_skipped=ic17_skip,"
    p = rep(p, OLD, "                        region_taper_v20=bool(a.island_contract_region_taper), v17_components_skipped=ic17_skip,")
    OLD = "        icm18 = np.isin(lab18, [b_ for b_, _ in contract18]) if contract18 else np.zeros((H, W), bool)" + NL
    p = rep(p, OLD, PLAIN + OLD)
    OLD = "        if inv_part18 != part.name:" + NL
    p = rep(p, OLD, "        if plain20_rep is not None:" + NL + "            ic18[\"rep\"][\"plain_kept\"] = plain20_rep" + NL + OLD)
    OLD = "        icon_rep = dict(ic18[\"rep\"], constants=dict(group0=ISL18_GROUP0,"
    p = rep(p, OLD, CHECK + OLD)
    OLD = '        print("v18 island contract:", {k_: v_ for k_, v_ in icon_rep.items() if k_ not in ("list", "constants", "lake_islands", "unmatched_partition_bodies", "v17_components_skipped")}, flush=True)'
    NEW = '        print("v18 island contract:", {k_: v_ for k_, v_ in icon_rep.items() if k_ not in ("list", "constants", "lake_islands", "unmatched_partition_bodies", "v17_components_skipped", "plain_kept")}, flush=True)'
    p = rep(p, OLD, NEW + NL + '        if icon_rep.get("plain_kept"):' + NL
            + '            print("v20 plain kept:", {k_: v_ for k_, v_ in icon_rep["plain_kept"].items() if k_ not in ("list", "not_in_pool")}, flush=True)')
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(S / "l3_uplift_field_v19.py"))
    ap.add_argument("--out", default=str(S / "l3_uplift_field_v20.py"))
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
