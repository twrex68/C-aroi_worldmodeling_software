#!/usr/bin/env python3
"""
c1_range_types_ruled_v4.py -- v3 with the provisional flag taken ONLY from the source note (v3 flagged every
seaward front provisional, including the ones R90-4 confirmed).

c1_range_types_ruled_v3.py -- v2 + R90-4: LP-R01 Andean front WNW and the KG Andean seaward fronts confirmed (no
longer provisional); Alturasia R01 Andean, R02/R03/R06 volcanic, R05 alpine, R07 the only himalayan (symmetric).

c1_range_types_ruled_v2.py -- v1 + LP-R06 follows LP-E008's REVERSED polarity (R89-1): the proposal made R06 the
suture's southern tail keeping E008's front side, so its front turns west with E008's.

c1_range_types_ruled_v1.py -- the RULED mountain type and front side of every numbered range (R89 on the R88-2
proposal), as data for Stage C v2. Starts from the tracked proposal and applies the author's R89 corrections.
Fronts the author did not state carry the integrator's ADQ-95 recommended default, flagged 'provisional'.

    python c1_range_types_ruled_v1.py --proposal <range_type_proposal dir> --atlas <range_atlas dir> --out <new dir>

Family codes (Stage C): 1 alpine, 3 dissected upland, 4 rift shoulder, 8 fjord coast, 10 himalayan, 11 cordillera
(Andean), 17 alpine (old, glaciated), 18 volcanic arc. Front = the bearing (deg from north) the front faces; None = symmetric.
"""
import argparse
import json
from datetime import date
from pathlib import Path

CODE = {"alpine": 1, "dissected upland (ancient orogen)": 3, "rift shoulder": 4, "fjord coast": 8, "himalayan (collision)": 10,
        "cordillera (Andean arc)": 11, "alpine (old, glaciated)": 17, "volcanic arc": 18}
H, A, C, D = "himalayan (collision)", "alpine", "cordillera (Andean arc)", "dissected upland (ancient orogen)"

# R89 corrections: id -> (type or None to keep, front bearing or 'keep', source note)
R89 = {
    "LP-R01": (C, "seaward", "R89-1 + R90-4: Andean, front west/north-west (its seaward flank)"),
    "LP-R03": (None, 90, "R89-1: front faces EAST"),
    "LP-R04": (None, 270, "R89-1: front faces WEST (Lishan west, subducting east beneath Palantine)"),
    "LP-R05": (None, 270, "R89-1: front faces WEST"),
    "LP-R06": (None, 270, "consequence of R89-1: the E008 tail keeps E008's (now reversed) polarity -> front WEST"),
    "KE-R04": (C, "keep", "R89-2: Andean"), "KE-R03": (C, "keep", "R89-2: Andean"), "KE-R01": (C, "keep", "R89-2: Andean"),
    "KE-R02": (D, None, "R89-2: dissected upland"),
    "KG-R01": (C, "seaward", "R89-3 + R90-4: Andean, front faces the sea"),
    "KG-R03": (C, "seaward", "R89-3 + R90-4: Andean, front faces the sea"),
    "KG-R05": (C, "seaward", "R89-3 + R90-4: Andean, front faces the sea"),
    "KG-R07": (C, "seaward", "R89-3 + R90-4: Andean, front faces the sea"),
    "KG-R02": (H, "away_from:KG-R04", "R89-3: himalayan, front range faces AWAY from KG-R04"),
    "KG-R06": (H, "away_from:KG-R04", "R89-3: himalayan, front range faces AWAY from KG-R04"),
    "AL-R07": (H, None, "R89-4 + R90-4: the only himalayan; front not stated -> symmetric"),
    "AL-R05": (A, None, "R89-4 + R90-4: alpine"),
    "AL-R01": (C, "keep", "R90-4: Andean"),
    "AL-R02": ("volcanic arc", None, "R90-4: volcanic"),
    "AL-R03": ("volcanic arc", None, "R90-4: volcanic"),
    "AL-R06": ("volcanic arc", None, "R90-4: volcanic"),
    "ET-R04": (D, None, "R89-5: dissected upland (Appalachian-like)"),
}


def bearing_to(a, b):
    import math
    dy, dx = b[0] - a[0], b[1] - a[1]          # native y down, x right
    return round((math.degrees(math.atan2(dx, -dy)) + 360) % 360, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proposal", required=True)
    ap.add_argument("--atlas", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    prop = json.loads((Path(a.proposal) / "proposal.json").read_text(encoding="utf-8"))
    atlas = json.loads((Path(a.atlas) / "range_atlas.json").read_text(encoding="utf-8"))
    geo = {r["atlas_id"]: r for v in atlas["sheets"].values() for r in v["ranges"]}
    rows = []
    for r in prop["ranges"]:
        aid = r["atlas_id"]
        typ, front, src = r["proposed"], r["front_bearing_deg"], "R88-2 proposal, not addressed by R89 (stands)"
        prov = False
        if aid in R89:
            t2, f2, src = R89[aid]
            if t2:
                typ = t2
            if f2 == "keep":
                pass
            elif f2 == "seaward":
                front = geo[aid]["seaward_flank_bearing_deg"]
            elif isinstance(f2, str) and f2.startswith("away_from:"):
                other = geo[f2.split(":")[1]]
                front = bearing_to(other["centroid_yx"], geo[aid]["centroid_yx"])
            else:
                front = f2
            if "provisional" in src:
                prov = True
        rows.append(dict(atlas_id=aid, sheet=r["sheet"], range_id=int(aid.split("-R")[1]), type=typ, family_code=CODE[typ],
                         front_bearing_deg=front, provisional=prov, source=src))
    out.mkdir(parents=True)
    rep = dict(producer=Path(__file__).name, date=str(date.today()), authority="R89 (ADQ-91 ruled with corrections) on the R88-2 proposal",
               pending=dict(ADQ_94="the missed ranges (ET crescent, ET square, Polnaria interior) and the Kethara north fjord zone are "
                                   "NOT in this table until confirmed and promoted", ADQ_95="provisional fronts flagged"),
               family_codes=CODE, ranges=rows)
    (out / "range_types_ruled.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    from collections import Counter
    print(Counter(r["type"] for r in rows)); print(sum(r["provisional"] for r in rows), "provisional fronts")


if __name__ == "__main__":
    main()
