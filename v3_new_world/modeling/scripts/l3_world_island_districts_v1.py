#!/usr/bin/env python3
"""l3_world_island_districts_v1.py -- the DISTRICTS of a world-island frame (Agent K, 2026-10-01; Stage H; PROPOSED for
`v3_new_world/modeling/scripts/`), in the districts generation format the loader reads (`<slug>_districts.json` + `.npz`),
for the sparse generation rf1/districts_20261001_v11 (cearoi_districts_loader_v2's v11):

    python l3_world_island_districts_v1.py --slug farhold_group --partition <dir> --out <rf1/districts_20261001_v11>

Stage E reads the district only to let fjord-coast plains (D15) join its sculpt domain; Stage F reads it for the plains
recipes (depth, pre-relief, width, floor share, meanders: cearoi_carve_families_v2.recipe_for). The world islands' districts
come from their AUTHORED layout zones (l3_world_island_layout_v1), not from the continent sheets' S8 district derivation:
  plains (Titha's N/W plains and north lobe, W-ISL-03's isthmus)            -> 6  D09 quiet veined plain
  valley-mouth plains, Mon Alar's embayment lowlands                        -> 15 D17 lowland river-mouth
  Titha's shield, caldera and hill ring (and layout v2's second shield and
  rift ridges, zones 17 / 18); the old shields' central highs and
  cirques; Mon Alar's massifs (the volcanic highs)                          -> 3  D05 rounded dissected uplands
  Titha's plateau and graded edge; the planeze and canyon country; Mon
  Alar's high plateau, benches and margin (the lava plateaus)               -> 5  D08 plateau / escarpment
(no fjord coast, no glacial district: Titha's summit glaciation comes from Stage E's snowline rule on the SWE, R107-12).
Blocks of 96 px (the loader's consumers upsample by np.kron): each block takes the majority district of its island cells
(water-only blocks 0). Instances = 8-connected components of one district on the block grid. Every instance is written
'resolved' with its structure (the layout zones), physical parameters (the family recipe) and boundary contract (none: a
world-island sheet has no S8 inter-district contracts) stated, so the loader's terrain gate passes for what these are:
authored recipe classes. Invariants: every classified block instanced (I1), instances connected (I2), class uniform per
instance (I3), coverage reconciles (I5: every block holding island land carries a district).
"""
import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_carve_families_v2 as FAM  # noqa: E402
import cearoi_s12_sheet_geom_v2 as SG  # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
BLOCK = 96
D_OF = {1: "D01", 2: "D04", 3: "D05", 4: "D07", 5: "D08", 6: "D09", 7: "D13", 8: "D15", 9: "D16", 10: "D02", 11: "D03",
        12: "D11", 13: "D12", 14: "D14", 15: "D17", 16: "D06"}
NAME = {3: "D05 rounded dissected uplands", 5: "D08 plateau / escarpment", 6: "D09 quiet veined plain", 15: "D17 lowland river-mouth"}
ZONE_TO_DISTRICT = {15: 6, 16: 6, 25: 6, 24: 15, 34: 15, 10: 3, 11: 3, 12: 3, 20: 3, 21: 3, 30: 3,
                    13: 5, 14: 5, 22: 5, 23: 5, 31: 5, 32: 5, 33: 5,
                    17: 3, 18: 3}     # layout v2 (R111): Titha's second shield and the rift ridges beyond the toe -> volcanic uplands


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--partition", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    pdir = Path(a.partition) if Path(a.partition).exists() else RF / a.partition
    P = np.load(pdir / f"{a.slug}_partition.npz")
    cls, zone = P["cls"], P["zone"]
    H, W = cls.shape
    land = cls > 0
    unknown = sorted(set(np.unique(zone[land]).tolist()) - set(ZONE_TO_DISTRICT))
    if unknown:
        raise SystemExit(f"REFUSED: layout zones without a district: {unknown}")
    dz = np.zeros(256, np.uint8)
    for z_, d_ in ZONE_TO_DISTRICT.items():
        dz[z_] = d_
    dpx = np.where(land, dz[zone], 0).astype(np.uint8)
    hb, wb = -(-H // BLOCK), -(-W // BLOCK)
    pad = np.zeros((hb * BLOCK, wb * BLOCK), np.uint8); pad[:H, :W] = dpx
    blk = pad.reshape(hb, BLOCK, wb, BLOCK).transpose(0, 2, 1, 3).reshape(hb, wb, BLOCK * BLOCK)
    counts = np.stack([(blk == c).sum(axis=2) for c in range(17)], axis=2)
    counts[..., 0] = 0
    district = np.where(counts.sum(axis=2) > 0, counts.argmax(axis=2), 0).astype(np.uint8)
    g = SG.sheet_geom(a.slug, H, W)
    rows_c = np.minimum((np.arange(hb) + 0.5) * BLOCK, H - 1)
    cols_c = np.minimum((np.arange(wb) + 0.5) * BLOCK, W - 1)
    lat_blk = np.repeat(np.asarray(g.latlon(rows_c, np.full(hb, W / 2.0))[0], np.float32)[:, None], wb, 1)
    area_r = np.asarray(g.area_km2(np.arange(H, dtype=np.float64), np.zeros(H)), np.float64)
    la = np.zeros((hb * BLOCK, wb * BLOCK)); la[:H, :W] = land * area_r[:, None]
    area_blk = la.reshape(hb, BLOCK, wb, BLOCK).sum(axis=(1, 3)).astype(np.float32)
    instance = np.zeros((hb, wb), np.int32)
    recs = []
    n = 0
    for code in sorted(set(np.unique(district).tolist()) - {0}):
        lab, k = ndimage.label(district == code, np.ones((3, 3), bool))
        for i in range(1, k + 1):
            n += 1
            m = lab == i
            instance[m] = n
            ys, xs = np.nonzero(m)
            zs_ = sorted({int(z_) for z_, d_ in ZONE_TO_DISTRICT.items() if d_ == code})
            r = FAM.recipe_for(code)
            recs.append(dict(district_instance_id=f"{a.slug.upper()}-H{n:03d}", class_id=D_OF[code], class_name=NAME.get(code), code=int(code),
                             status="stageH_authored", contract_status="resolved", glacial=False,
                             geometry=dict(block_px=BLOCK, n_blocks=int(m.sum()), bbox_blocks=[int(ys.min()), int(xs.min()), int(ys.max()), int(xs.max())],
                                           area_km2=round(float(area_blk[m].sum()), 1), mean_lat=round(float(lat_blk[m].mean()), 3)),
                             structure=dict(source="Stage H layout zones (R107-4/6/9; l3_world_island_layout_v1)", zones=zs_),
                             physical_parameters=dict(recipe=f"cearoi_carve_families_v2.recipe_for({code})", **{k_: (float(v_) if not isinstance(v_, bool) else v_) for k_, v_ in r.items() if k_ in ("depth", "prerelief", "width", "floor_frac", "meander")}),
                             boundary_contract=dict(generation=None, contract_ids=[], note="a world-island sheet has no S8 inter-district contracts"),
                             water_contract=None, authority="Stage H (R107); the integrator's post-D choice (2026-10-01)"))
    bi, bj = np.arange(H) // BLOCK, np.arange(W) // BLOCK
    covered = bool((district[bi[:, None], bj[None, :]][land] > 0).all())
    conn = all(ndimage.label(instance == i, np.ones((3, 3), bool))[1] == 1 for i in range(1, n + 1))
    uni = all(len(np.unique(district[instance == i])) == 1 for i in range(1, n + 1))
    inv = dict(I1_every_classified_block_instanced=bool(not ((district > 0) & (instance == 0)).any()), I2_all_instances_connected=bool(conn),
               I3_class_uniform_per_instance=bool(uni), I5_coverage_reconciles=covered)
    report = dict(producer=Path(__file__).name, slug=a.slug, date=str(date.today()), generation=out.name,
                  authority="Stage H (R107-4/6/9): the world islands' districts from their authored layout zones; the integrator's post-D choice (2026-10-01)",
                  provenance=dict(partition=str(pdir)), block_px=BLOCK, n_instances=n,
                  class_counts={D_OF[c]: int((district == c).sum()) for c in sorted(set(np.unique(district).tolist()) - {0})},
                  zone_to_district={str(k_): f"{v_} {D_OF[v_]}" for k_, v_ in ZONE_TO_DISTRICT.items()},
                  glacial=dict(directive="none: Titha's summit glaciation is Stage E's snowline rule on the SWE (R107-12)", share=0.0),
                  coverage=dict(native_shape=[H, W], coarse_shape=[hb, wb], block_px=BLOCK, land_px=int(land.sum()),
                                covered_land_px=int(land.sum()) if covered else None,
                                audit_reconciliation=dict(match=covered, rule="every block holding island land carries a district")),
                  adjacency_pairs=[], invariants=inv, instances=recs)
    if not all(inv.values()):
        raise SystemExit(f"REFUSED: invariants {inv}")
    out.mkdir(parents=True, exist_ok=True)
    jp, zp = out / f"{a.slug}_districts.json", out / f"{a.slug}_districts.npz"
    if jp.exists() or zp.exists():
        raise SystemExit(f"REFUSED: {a.slug}'s districts exist in {out}")
    np.savez_compressed(zp, district=district, instance=instance, glacial=np.zeros((hb, wb), bool), lat_blk=lat_blk, area_blk_km2=area_blk,
                        cold_flag_drop=np.zeros((hb, wb), bool), cold_flag_add=np.zeros((hb, wb), bool),
                        _meta=np.array(json.dumps(dict(producer=Path(__file__).name, slug=a.slug, block_px=BLOCK))))
    jp.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(dict(n_instances=n, class_counts=report["class_counts"], invariants=inv)))


if __name__ == "__main__":
    main()
