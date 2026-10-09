#!/usr/bin/env python3
"""make_world_island_field_v2.py -- l3_world_island_field_v2 = v1 + R111's zones + the seam-unit fix (Agent K, 2026-10-01;
Stage H). On spec v1 / layout v1 every Stage D input array but the upland labels of the held cells is v1's bit for bit.
    python make_world_island_field_v2.py --src scripts/l3_world_island_field_v1.py --out scripts/l3_world_island_field_v2.py [--check]
Changes:
  1. R111 (ADQ-160): the zones of layout v2 -- 17 Titha's second, older shield (k 1.0, channel heads 16 km2, start relief
     12 m, age key "shield2"), 18 a rift ridge beyond the main shield's toe (k 1.0, 30 km2, 6 m, age key "rift": the young
     lava of the rift, on the shield's clock). (The x2 gully weakness stays on the main shield only: on the second shield's
     plan gullies it combed a starburst of straight 1 km-deep cuts on the first R111 window -- the plan gullies alone steer.)
  2. THE SEAM-UNIT FIX: the held cells (Titha's summit and caldera, layout v2's pit craters) and Mon Alar's gorge trunks (not
     in the held lowland) take their island's upland label (type 4, its group, mean = start, peak = start + 60). They stay
     protected (u = 0, outside the driver's domain: the driver reads upl_type only through `dom & ...`, so Stage D is
     unchanged), but seam grade v4 classes a cell by its upland type: as separate "plain" units v1's held summit (16 km of
     seam, 1,672 m drop) graded the young shield into a 58 km ramp (+2,910 m on 17,790 cells) and the gorge trunks' walls
     were graded into dams across Mon Alar's side canyons (the 729 m / 646 km2 closed basin). One unit: no interior seam.
  3. The driver whose strata constants the pre-compensation inverts: v36 first (then v35, v34).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""l3_world_island_field_v1.py -- Stage H (R107)'
HEAD_NEW = ('"""l3_world_island_field_v2.py (Agent K, 2026-10-01; R111 + the seam-unit fix; PROPOSED) -- v1 with (1) layout v2\'s zones\n'
            '17 (Titha\'s second, older shield: age key "shield2") and 18 (a rift ridge beyond the main toe: age key "rift"), (2) the\n'
            'held cells and the gorge trunks labelled with their island\'s upland unit (type 4, its group; still protected, so Stage D\n'
            'is unchanged) so seam grade v4 sees no interior seam around them (v1: the held summit graded the young shield into a\n'
            '58 km ramp, the trunks\' walls dammed Mon Alar\'s side canyons), (3) driver v36\'s strata constants checked first.\n'
            '    python l3_world_island_field_v2.py --part <partition dir> --spec <stageH_layout_spec_v2.json> --out <field dir>\n'
            'On spec v1 / layout v1 every array but upl_type / upl_group / upl_mean / upl_peak on the held and trunk cells is v1\'s.\n'
            '\n'
            'l3_world_island_field_v1.py -- Stage H (R107)')
REPL = [
    ('ZONE_ENC = {10: (1.0, 30.0), 12: (1.0, 10.0), 13: (0.8, 16.0), 14: (1.2, 10.0),            # Titha (11 caldera held; 15 / 16 plains held)\n',
     'ZONE_ENC = {10: (1.0, 30.0), 12: (1.0, 10.0), 13: (0.8, 16.0), 14: (1.2, 10.0),            # Titha (11 caldera held; 15 / 16 plains held)\n'
     '            17: (1.0, 16.0), 18: (1.0, 30.0),                                                 # v2 (R111): the second shield; a rift ridge beyond the toe\n'),
    ('START_REL = {10: 6.0, 12: 25.0, 13: 20.0, 14: 25.0, 20: 40.0,',
     'START_REL = {10: 6.0, 12: 25.0, 13: 20.0, 14: 25.0, 17: 12.0, 18: 6.0, 20: 40.0,'),
    ('AGE_KEY = {10: "shield", 11: "shield", 12: "hills", 13: "plateau", 14: "ramp"}\n',
     'AGE_KEY = {10: "shield", 11: "shield", 12: "hills", 13: "plateau", 14: "ramp", 17: "shield2", 18: "rift"}   # v2: 17 / 18 (R111)\n'),
    ('    for nm in ("l3_mountain_lem_v35.py", "l3_mountain_lem_v34.py"):\n',
     '    for nm in ("l3_mountain_lem_v36.py", "l3_mountain_lem_v35.py", "l3_mountain_lem_v34.py"):   # v2: v36 first\n'),
    ('    upl_type = np.where(dom, 4, 0).astype(np.uint8)\n'
     '    upl_group = np.where(dom, GROUP0 + 10 * isl.astype(np.int32), 0).astype(np.int32)\n'
     '    upl_mean = np.where(dom, zs, 0.0).astype(np.float32)\n'
     '    upl_peak = np.where(dom, zs + PEAK_ABOVE_M, 0.0).astype(np.float32)\n',
     '    # v2 THE SEAM-UNIT FIX: the held cells and the gorge trunks (not those in the held lowland) carry their island\'s upland\n'
     '    # label; they stay protected (u = 0: the driver reads the labels only inside its domain), so seam grade v4 sees one unit\n'
     '    unit = dom | ((held | trunk) & land & (isl > 0) & (zone > 0) & ~np.isin(zone, HELD_ZONES))\n'
     '    upl_type = np.where(unit, 4, 0).astype(np.uint8)\n'
     '    upl_group = np.where(unit, GROUP0 + 10 * isl.astype(np.int32), 0).astype(np.int32)\n'
     '    upl_mean = np.where(unit, zs, 0.0).astype(np.float32)\n'
     '    upl_peak = np.where(unit, zs + PEAK_ABOVE_M, 0.0).astype(np.float32)\n'),
    ('               islands=isl_rep, counts=dict(domain_px=int(dom.sum()), land_px=int(land.sum()), protect_land_px=int((protect & land).sum())))\n',
     '               islands=isl_rep, counts=dict(domain_px=int(dom.sum()), land_px=int(land.sum()), protect_land_px=int((protect & land).sum()),\n'
     '                                            unit_px=int(unit.sum()), unit_held_or_trunk_px=int((unit & ~dom).sum())))   # v2\n'),
    ('    d.text((6, 6), f"l3_world_island_field_v1 {a.slug}: the type-4 encoding (1/{f})", fill=(10, 10, 10))\n',
     '    d.text((6, 6), f"l3_world_island_field_v2 {a.slug}: the type-4 encoding (1/{f})", fill=(10, 10, 10))\n'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""l3_world_island_field_v1.py', forbid=('"l3_world_island_field_v1 {a.slug}',))
