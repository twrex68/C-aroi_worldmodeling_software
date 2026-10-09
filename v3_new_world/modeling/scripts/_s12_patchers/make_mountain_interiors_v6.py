r"""make_mountain_interiors_v6.py (Builder I6, 2026-10-03) -- builds l3_mountain_interiors_v6.py from the INSTALLED
l3_mountain_interiors_v5.py (sha256 24f5bfef...54a5).

v6 = v5 + ONE default-off flag, --outlet-sanctioned-mtn (audit F109). v5's basin-outlet candidate list
(`read_basins`) only ever looks at the integrity report's `after.worst` list and, with --outlet-to-sea, the
UNRESOLVED basins raster value 3 -- so a basin the integrity producer SANCTIONED (raster value 2, "lies mostly in
an L8 endorheic catchment") is invisible to pass B and never gets an outlet, even when it is a closed basin over
1,000 km2 IN MOUNTAINS (R117-9: every such basin gets an outlet valley, at most one kept endorheic per continent).
Most sanctioned basins are arid LOWLAND basins the author accepted as built (ADQ-109) -- those must stay untouched.

--outlet-sanctioned-mtn ALSO takes the components of basins-raster value 2 ALONE, 8-connected labelling (never
merged with value 3 -- that merge was tried and produced one 120,075-px blob), area >= --basin-min-km2, that pass
the SAME in-mountain test read_basins already applies to every other candidate (mtn_frac at the component's LOWEST
cell >= --mf-thresh, or the partition class there is RANGE/LONE/VALLEY/PASS_C/MARGIN). They join the existing
candidate list, so the --keep-endorheic choice (endorheic_balance) and the outlet carve / fill-spill in
basin_outlets() apply to them exactly as to every other candidate -- no change needed there. A component over
50,000 km2 is reported under oversize_sanctioned and not processed. A lowland sanctioned basin (fails the
in-mountain test) is left untouched and simply not added as a candidate. Without the flag v6 == v5 bit-exact.

Usage: python make_mountain_interiors_v6.py [--check]
"""
import hashlib, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_mountain_interiors_v5.py")
OUT = HERE / "l3_mountain_interiors_v6.py"
SRC_SHA = "24f5bfef01d0092ef9b864612616da15e44c98670aac2f09a16c3e7adcc154a5"

REPL = [
    ('r"""l3_mountain_interiors_v5.py (the integrator, 2026-10-02) -- v4 + --lake-r12-orig (audit F109): with',
     'r"""l3_mountain_interiors_v6.py (Builder I6, 2026-10-03) -- v5 + --outlet-sanctioned-mtn (audit F109): the\n'
     'integrity producer\'s own SANCTIONED basins (raster value 2) were invisible to the outlet-candidate list (only\n'
     '`after.worst` and the UNRESOLVED value 3 were read) so an in-mountain sanctioned basin never got an outlet\n'
     '(R117-9). The flag takes value-2 components ALONE, 8-connected, area >= basin-min-km2, that pass the same\n'
     'in-mountain test as every other candidate; a component > 50,000 km2 is reported (oversize_sanctioned) and\n'
     'skipped; a lowland sanctioned basin stays untouched (ADQ-109). Off => v5 bit-exact.\n\n'
     'l3_mountain_interiors_v5.py (the integrator, 2026-10-02) -- v4 + --lake-r12-orig (audit F109): with'),

    ('VERSION = "l3_mountain_interiors_v5"', 'VERSION = "l3_mountain_interiors_v6"'),

    ('D_OUTLET_SLOPE_LIMIT_DEG = 0.0                        # [v4] --outlet-slope-limit: lower corridor cells steeper than this (0 = off)\n'
     'SEED = 20260918',
     'D_OUTLET_SLOPE_LIMIT_DEG = 0.0                        # [v4] --outlet-slope-limit: lower corridor cells steeper than this (0 = off)\n'
     'D_OVERSIZE_SANCTIONED_KM2 = 50000.0                   # [v6] --outlet-sanctioned-mtn: a value-2 component over this is reported, not processed\n'
     'SEED = 20260918'),

    ('def read_basins(basin_report_dir, mtn_frac, mf_thresh, exempt, H, W, oy=0, ox=0, min_km2=500.0,\n'
     '                derive_full=False, area_cell=None, Z_for_derive=None, report=None):',
     'def read_basins(basin_report_dir, mtn_frac, mf_thresh, exempt, H, W, oy=0, ox=0, min_km2=500.0,\n'
     '                derive_full=False, area_cell=None, Z_for_derive=None, report=None, cls=None,\n'
     '                derive_sanctioned_mtn=False, oversize_km2=D_OVERSIZE_SANCTIONED_KM2):'),

    ('        if report is not None:\n'
     '            report["basin_list_check"] = dict(worst_list_len=len(worst), worst_list_truncated_at_40=len(worst) >= 40,\n'
     '                                              derived_added=n_derived_added)\n'
     '    return out',
     '        if report is not None:\n'
     '            report["basin_list_check"] = dict(worst_list_len=len(worst), worst_list_truncated_at_40=len(worst) >= 40,\n'
     '                                              derived_added=n_derived_added)\n'
     '    # [v6] --outlet-sanctioned-mtn (audit F109): the integrity producer\'s own SANCTIONED basins (raster value\n'
     '    # 2) are invisible to the two paths above (the `after.worst` list and the UNRESOLVED value-3 derive) so an\n'
     '    # in-mountain sanctioned basin never gets an outlet even though R117-9 asks one for every closed basin over\n'
     '    # 1,000 km2 in mountains (at most one kept endorheic per sheet). This takes the value-2 components ALONE,\n'
     '    # 8-connected (never merged with value 3 -- that merge was tried and produced one 120,075-px blob), area >=\n'
     '    # min_km2, tested in-mountain the SAME way as every other candidate here (mtn_frac at the component\'s\n'
     '    # LOWEST cell >= mf_thresh, or the partition class there is RANGE/LONE/VALLEY/PASS_C/MARGIN). A component\n'
     '    # over oversize_km2 is reported under oversize_sanctioned and skipped. A lowland sanctioned basin (fails\n'
     '    # the in-mountain test) is left untouched (ADQ-109) -- simply not added as a candidate.\n'
     '    n_sanctioned_mtn = 0\n'
     '    n_sanctioned_lowland = 0\n'
     '    oversize_sanctioned = []\n'
     '    sanctioned_yx = []\n'
     '    if derive_sanctioned_mtn:\n'
     '        bpath2 = Path(basin_report_dir).glob("*_integrity_basins.npy")\n'
     '        bfile2 = next(bpath2, None)\n'
     '        if bfile2 is not None and area_cell is not None and Z_for_derive is not None:\n'
     '            braw2 = np.load(bfile2)\n'
     '            if braw2.shape == (H, W):\n'
     '                lab2, n2 = ndimage.label(braw2 == 2, structure=np.ones((3, 3), bool))\n'
     '                if n2:\n'
     '                    areas2 = ndimage.sum(area_cell, lab2, np.arange(1, n2 + 1))\n'
     '                    for i in range(1, n2 + 1):\n'
     '                        a_km2 = float(areas2[i - 1])\n'
     '                        if a_km2 < min_km2:\n'
     '                            continue\n'
     '                        m2 = lab2 == i\n'
     '                        ys2, xs2 = np.where(m2)\n'
     '                        j2 = int(np.argmin(Z_for_derive[m2]))\n'
     '                        y2, x2 = int(ys2[j2]), int(xs2[j2])\n'
     '                        if a_km2 > oversize_km2:\n'
     '                            oversize_sanctioned.append(dict(yx=[y2, x2], area_km2=round(a_km2, 0),\n'
     '                                                            reason="> %d km2, not processed" % int(oversize_km2)))\n'
     '                            continue\n'
     '                        if exempt[y2, x2]:\n'
     '                            continue\n'
     '                        already2 = any(m2[sy_, sx_] for sy_, sx_ in seen_yx if 0 <= sy_ < H and 0 <= sx_ < W)\n'
     '                        if already2:\n'
     '                            continue\n'
     '                        cls_here = int(cls[y2, x2]) if cls is not None else -1\n'
     '                        inmtn2 = (float(mtn_frac[y2, x2]) >= mf_thresh) or (cls_here in (RANGE, LONE, VALLEY, PASS_C, MARGIN))\n'
     '                        if not inmtn2:\n'
     '                            n_sanctioned_lowland += 1\n'
     '                            continue\n'
     '                        out.append(dict(y=y2, x=x2, area_km2=round(a_km2, 0), dest_kind=None, in_mountain=True,\n'
     '                                        sanctioned_mtn=True))\n'
     '                        n_sanctioned_mtn += 1\n'
     '                        sanctioned_yx.append([y2, x2])\n'
     '        if report is not None:\n'
     '            if "basin_list_check" not in report:\n'
     '                report["basin_list_check"] = dict(worst_list_len=len(worst), worst_list_truncated_at_40=len(worst) >= 40,\n'
     '                                                  derived_added=n_derived_added)\n'
     '            report["basin_list_check"]["sanctioned_mtn_candidates"] = n_sanctioned_mtn\n'
     '            report["basin_list_check"]["sanctioned_mtn_lowland_skipped"] = n_sanctioned_lowland\n'
     '            report["basin_list_check"]["sanctioned_mtn_yx"] = sanctioned_yx\n'
     '            report["basin_list_check"]["oversize_sanctioned"] = oversize_sanctioned\n'
     '    return out'),

    ('        basins = read_basins(a.basin_report, mtn_frac, a.mf_thresh, exempt, H, W, oy=y0, ox=x0,\n'
     '                            derive_full=a.outlet_to_sea, area_cell=area, Z_for_derive=Z, report=report)',
     '        basins = read_basins(a.basin_report, mtn_frac, a.mf_thresh, exempt, H, W, oy=y0, ox=x0,\n'
     '                            derive_full=a.outlet_to_sea, area_cell=area, Z_for_derive=Z, report=report,\n'
     '                            cls=cls, derive_sanctioned_mtn=a.outlet_sanctioned_mtn)'),

    ('    ap.add_argument("--basin-report", help="a drainage-integrity dir to read raised closed basins from")',
     '    ap.add_argument("--outlet-sanctioned-mtn", action="store_true",\n'
     '                    help="[v6] ALSO take the integrity producer\'s own SANCTIONED basins (raster value 2, "\n'
     '                         "taken ALONE, 8-connected -- never merged with value 3 unresolved) as outlet "\n'
     '                         "candidates when area >= basin-min-km2 and they pass the same in-mountain test as "\n'
     '                         "every other candidate (R117-9, audit F109); a component > 50,000 km2 is reported "\n'
     '                         "under oversize_sanctioned and skipped; a lowland sanctioned basin stays untouched "\n'
     '                         "(ADQ-109)")\n'
     '    ap.add_argument("--basin-report", help="a drainage-integrity dir to read raised closed basins from")'),
]


def main():
    raw = SRC.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SRC_SHA:
        raise SystemExit(f"REFUSED: source sha {sha} != {SRC_SHA}")
    t = raw.decode("utf-8")
    for old, new in REPL:
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"ANCHOR matched {n} times: {old[:70]!r}")
        t = t.replace(old, new, 1)
    out = t.encode("utf-8")
    osha = hashlib.sha256(out).hexdigest()
    if "--check" in sys.argv:
        cur = OUT.read_bytes() if OUT.exists() else b""
        print("src", sha, "out", osha, "identical" if cur == out else "DIFFERS from on-disk")
        return
    if OUT.exists():
        raise SystemExit(f"REFUSED: {OUT} exists")
    OUT.write_bytes(out)
    print("src", sha, "out", osha)


if __name__ == "__main__":
    main()
