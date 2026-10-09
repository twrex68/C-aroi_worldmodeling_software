"""B1 land-fraction attribution (S9, answers the author's ADQ-23/B1 question:
"identify where the growth came from").

The stitched world reads 31.53% land / 168.95 M sq mi against canon's 28.5% /
152.66 M sq mi. The author asked which of four causes it is: a continent
larger than assumed, new islands, islands larger than estimated, or an
artifact.

Method. `c1_world_stitch_v1.py` decides a world cell's LAND status with

    lm = land[wy0:wy1, wx0:wx1]
    if not lm.any(): continue          # <-- ANY native land pixel => land cell
    landW[gy, gx] = True

i.e. a world cell is fully land if even one native pixel under it is land.
That is correct for the elevation value (a land-only mean) but it DILATES
every coastline by up to half a world cell (~32 km) on each side. This
script re-samples the same windows and records, per sheet:

  * n_any     - cells the stitch rule marks land (reproduces the build)
  * n_major   - cells whose land FRACTION >= 0.5 (a majority rule)
  * area_frac - SUM(land_fraction x cell_area), the area-preserving estimate
                of what the native sheets actually contain

and splits each into MAINLAND vs ISLAND (native connected components) so
"new islands" and "islands bigger than estimated" can be told apart from
"the continent is bigger". Per-continent totals are compared against the
canon_final/02 v3 figures.

MEASUREMENT ONLY. Changes nothing in the build; proposes no correction.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
POLN = RF / "polnaria_world_20260919_v3/report.json"
OUT = RF / "land_attribution_20260921_v1.json"

TEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
       "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia"]
KM2_PER_SQMI = 2.589988

# canon_final/02 "Named terrestrial continents (v3)" — M sq mi
CANON_CONT = {
    "lp": 25.0, "kethara": 20.8, "karas_guran": 26.3,
    "arisca_ulthwain": 16.9, "alturasia": 13.1, "kal_ushar": 7.5,
    "ela_tarem": 13.1, "sironia": 2.2, "maris": 2.2, "kal_torith": 2.2,
    "polnaria": 14.4,
}
CANON_ISLAND_BALANCE = 9.0      # "balance ~9M = island arcs/isles"
CANON_TOTAL = 152.66


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def part_path(slug):
    return RF / ("partition_20260920_v4" if slug == "polnaria"
                 else "partition_20260920_v3") / f"{slug}_partition.npz"


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")

    Hr, Wr = 481, 1024
    lat1, _ = M.world_latlon((Hr, Wr))
    # exact spherical cell area per row
    edges = np.radians(M.WORLD_LAT_MAX
                       - np.arange(Hr + 1) * (2 * M.WORLD_LAT_MAX / Hr))
    row_km2 = ((M.RADIUS_KM ** 2) * np.radians(360.0 / Wr)
               * (np.sin(edges[:-1]) - np.sin(edges[1:])))
    cell_ns_km = (2 * M.WORLD_LAT_MAX / Hr) * M.KM_PER_DEG

    out = {
        "producer": "c1_land_attribution_v1.py",
        "date": str(date.today()),
        "authority": "S9, answering the author's B1 question on the +10.7% "
                     "land gap. MEASUREMENT ONLY - no correction applied.",
        "stitch_rule_quoted": "if not lm.any(): continue  -> a world cell is "
                              "LAND if ANY native pixel in its window is land",
        "provenance": {"radius_km": M.RADIUS_KM,
                       "world_lat_max": M.WORLD_LAT_MAX,
                       "frame": [Hr, Wr]},
        "sheets": {},
    }

    tot = {k: 0.0 for k in ("any", "major", "frac",
                            "any_isl", "major_isl", "frac_isl")}
    claimed = np.zeros((Hr, Wr), bool)      # stitch order: first sheet wins

    for slug in TEN:
        nt = G.NativeTransform.from_json(REFIT / slug /
                                         "candidate_transform.json")
        w00 = np.array(nt.world_yx(0.0, 0.0))
        wy = np.array(nt.world_yx(1.0, 0.0)) - w00
        wx = np.array(nt.world_yx(0.0, 1.0)) - w00
        Ainv = np.linalg.inv(np.array([[wy[0], wx[0]], [wy[1], wx[1]]]))

        land = np.load(part_path(slug), allow_pickle=False)["land_final"] \
            .astype(bool)
        Hn, Wn = land.shape
        lab, ncomp = ndimage.label(land, np.ones((3, 3), bool))
        sizes = np.bincount(lab.ravel())
        sizes[0] = 0
        main_id = int(sizes.argmax())
        isl = land & (lab != main_id)
        # integral images for O(1) window sums
        cs_l = np.pad(land.cumsum(0, dtype=np.int64).cumsum(1), ((1, 0), (1, 0)))
        cs_i = np.pad(isl.cumsum(0, dtype=np.int64).cumsum(1), ((1, 0), (1, 0)))

        def win(cs, y0, y1, x0, x1):
            return int(cs[y1, x1] - cs[y0, x1] - cs[y1, x0] + cs[y0, x0])

        corners = [nt.world_yx(y, x) for y in (0, Hn - 1) for x in (0, Wn - 1)]
        y0b = max(0, int(np.floor(min(c[0] for c in corners))) - 1)
        y1b = min(Hr, int(np.ceil(max(c[0] for c in corners))) + 2)
        x0b = max(0, int(np.floor(min(c[1] for c in corners))) - 1)
        x1b = min(Wr, int(np.ceil(max(c[1] for c in corners))) + 2)
        dyk, dxk = nt.mean_step_km()
        ry = max(1, int(round(0.5 * cell_ns_km / dyk)))
        rx = max(1, int(round(0.5 * cell_ns_km / dxk)))

        s = {k: 0.0 for k in tot}
        n_any = n_major = 0
        for gy in range(y0b, y1b):
            ca = float(row_km2[gy])
            for gx in range(x0b, x1b):
                if claimed[gy, gx]:
                    continue
                ny, nx = Ainv @ (np.array([gy, gx], float) - w00)
                iy, ix = int(round(ny)), int(round(nx))
                if not (0 <= iy < Hn and 0 <= ix < Wn):
                    continue
                wy0, wy1 = max(0, iy - ry), min(Hn, iy + ry + 1)
                wx0, wx1 = max(0, ix - rx), min(Wn, ix + rx + 1)
                npx = (wy1 - wy0) * (wx1 - wx0)
                nl = win(cs_l, wy0, wy1, wx0, wx1)
                if nl == 0:
                    continue
                ni = win(cs_i, wy0, wy1, wx0, wx1)
                f, fi = nl / npx, ni / npx
                claimed[gy, gx] = True          # reproduce stitch ownership
                n_any += 1
                s["any"] += ca
                s["any_isl"] += ca if ni > nl / 2 else 0.0
                s["frac"] += f * ca
                s["frac_isl"] += fi * ca
                if f >= 0.5:
                    n_major += 1
                    s["major"] += ca
                    s["major_isl"] += ca if ni > nl / 2 else 0.0

        for k in tot:
            tot[k] += s[k]
        canon = CANON_CONT[slug]
        out["sheets"][slug] = {
            "cells_any": n_any, "cells_major": n_major,
            "area_any_Msqmi": round(s["any"] / KM2_PER_SQMI / 1e6, 3),
            "area_major_Msqmi": round(s["major"] / KM2_PER_SQMI / 1e6, 3),
            "area_fractional_Msqmi": round(s["frac"] / KM2_PER_SQMI / 1e6, 3),
            "island_share_of_fractional": round(
                s["frac_isl"] / max(s["frac"], 1e-9), 4),
            "canon_Msqmi": canon,
            "any_vs_canon_pct": round((s["any"] / KM2_PER_SQMI / 1e6 / canon
                                       - 1) * 100, 1),
            "fractional_vs_canon_pct": round(
                (s["frac"] / KM2_PER_SQMI / 1e6 / canon - 1) * 100, 1),
        }
        print(f"  {slug:16s} any {s['any']/KM2_PER_SQMI/1e6:6.2f}  "
              f"major {s['major']/KM2_PER_SQMI/1e6:6.2f}  "
              f"frac {s['frac']/KM2_PER_SQMI/1e6:6.2f}  "
              f"canon {canon:5.1f} M sq mi", flush=True)

    # ---- Polnaria: in-frame from the stitch + the off-grid polar third ----
    poln = json.loads(POLN.read_text(encoding="utf-8"))
    poln_total = poln["polnaria_land_area_km2"] / KM2_PER_SQMI / 1e6

    ten_any = tot["any"] / KM2_PER_SQMI / 1e6
    ten_frac = tot["frac"] / KM2_PER_SQMI / 1e6
    ten_major = tot["major"] / KM2_PER_SQMI / 1e6
    canon_ten = sum(v for k, v in CANON_CONT.items() if k != "polnaria")

    out["totals"] = {
        "ten_sheets": {
            "any_Msqmi": round(ten_any, 2),
            "major_Msqmi": round(ten_major, 2),
            "fractional_Msqmi": round(ten_frac, 2),
            "canon_Msqmi": round(canon_ten, 2),
            "any_vs_canon_pct": round((ten_any / canon_ten - 1) * 100, 1),
            "fractional_vs_canon_pct": round(
                (ten_frac / canon_ten - 1) * 100, 1),
        },
        "polnaria_from_v3_handoff_Msqmi": round(poln_total, 2),
        "polnaria_canon_Msqmi": CANON_CONT["polnaria"],
        "island_share_of_fractional_ten_sheets": round(
            tot["frac_isl"] / max(tot["frac"], 1e-9), 4),
        "island_area_fractional_Msqmi": round(
            tot["frac_isl"] / KM2_PER_SQMI / 1e6, 2),
        "canon_island_balance_Msqmi": CANON_ISLAND_BALANCE,
    }

    world_any = ten_any + poln_total
    world_frac = ten_frac + poln_total
    dil = world_any - world_frac
    gap = world_any - CANON_TOTAL
    out["attribution"] = {
        "world_any_Msqmi": round(world_any, 2),
        "world_fractional_Msqmi": round(world_frac, 2),
        "canon_total_Msqmi": CANON_TOTAL,
        "total_gap_Msqmi": round(gap, 2),
        "coastline_dilation_Msqmi": round(dil, 2),
        "dilation_share_of_gap_pct": round(dil / gap * 100, 1) if gap else None,
        "residual_after_dilation_Msqmi": round(world_frac - CANON_TOTAL, 2),
        "residual_pct_of_canon": round(
            (world_frac / CANON_TOTAL - 1) * 100, 1),
        "reading": "the ANY rule inflates every coastal world cell to a full "
                   "land cell; the fractional column is what the native "
                   "sheets actually contain. Whatever the fractional total "
                   "still exceeds canon by is REAL geography (bigger "
                   "continents / more or bigger islands), not an artifact.",
    }

    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                   encoding="utf-8")
    a = out["attribution"]
    print(f"\nwrote {OUT.name}\n")
    print(f"  world as stitched (ANY rule)   {a['world_any_Msqmi']:7.2f} M sq mi")
    print(f"  world area-preserving (frac)   {a['world_fractional_Msqmi']:7.2f}")
    print(f"  canon                          {a['canon_total_Msqmi']:7.2f}")
    print(f"  --> coastline dilation          {a['coastline_dilation_Msqmi']:7.2f} "
          f"({a['dilation_share_of_gap_pct']}% of the gap)")
    print(f"  --> real residual               {a['residual_after_dilation_Msqmi']:7.2f} "
          f"({a['residual_pct_of_canon']:+}% vs canon)")


if __name__ == "__main__":
    main()
