#!/usr/bin/env python3
"""
make_hill_cap_check_v4.py -- scratch_2026-09-26/hill_cap_check_v3 -> v4 (agent_J, 2026-09-29): (1) the physical render through
the sheet geometry adapter, so the D27 / D28 check runs on Polnaria (the azeq sheet); (2) a Stage D WINDOW run measured on
its own window. Every full-sheet run of the ten sheets == v3 bit-exact (the JSON and the plate).

(1) v3's render used render_phys.phys (scratch_2026-09-25), which reads cearoi_native_geom_v1.NativeTransform (absent for
    Polnaria). v4's phys: the ten sheets call render_phys.phys unchanged; an azeq sheet resamples the crop to KMPX on the
    adapter's local cell lengths at the crop centre (cearoi_s12_sheet_geom_v1.step_at; the azeq cell is <= 1.4%
    anisotropic on land).
(2) v3 read the field, the partition and the record over the full sheet against the Stage D / integrity arrays, which on a
    window run are the window's: v4 slices the full-sheet arrays to the Stage D report's window when the Stage D arrays are
    not the sheet's shape (a full-sheet run takes v3's arrays untouched), renders at the window's sheet coordinates, and
    reports window_v4 (only on a window run).

    python make_hill_cap_check_v4.py [--src scratch_2026-09-26/hill_cap_check_v3.py] [--out scratch_2026-09-26/hill_cap_check_v4.py] [--check]
"""
from agentj_patchlib_v1 import SCRIPTS, run

SCR = SCRIPTS / "_s12_patchers" / "scratch_2026-09-26"
HEAD_OLD = "\"\"\"hill_cap_check_v3.py (2026-09-26):"
HEAD_NEW = ("\"\"\"hill_cap_check_v4.py (2026-09-29, agent_J): v3 with the physical render through cearoi_s12_sheet_geom_v1 (Polnaria,\n"
            "the azeq sheet, runs) and a Stage D window run measured on its window (window_v4); every full-sheet run of the ten\n"
            "sheets == v3 bit-exact.\n\n"
            "hill_cap_check_v3.py (2026-09-26):")

PHYS = '''from render_phys import phys as phys_v3, tint_shade  # noqa: E402
import cearoi_s12_sheet_geom_v1 as SGEO  # noqa: E402  (v4: the sheet geometry adapter)


def phys(zn, water, slug, y0, x0, kmpx):
    """v4: the ten sheets: render_phys.phys unchanged (its NativeTransform row frame); an azeq sheet (Polnaria): the crop
    resampled to kmpx on the adapter's local cell lengths at the crop centre (y0, x0 = the crop's SHEET coordinates)."""
    g = SGEO.sheet_geom(slug)
    if g.kind == "affine":
        return phys_v3(zn, water, slug, y0, x0, kmpx)
    H, W = zn.shape
    sy, sx = g.step_at(y0 + H / 2.0, x0 + W / 2.0)
    Ho, Wo = max(1, int(H * sy / kmpx)), max(1, int(W * sx / kmpx))
    yo = (np.arange(Ho) + 0.5) * kmpx / sy - 0.5
    xo = (np.arange(Wo) + 0.5) * kmpx / sx - 0.5
    yy, xx = np.meshgrid(yo, xo, indexing="ij")
    inside = (xx >= 0) & (xx <= W - 1) & (yy >= 0) & (yy <= H - 1)
    zp = ndimage.map_coordinates(zn.astype(np.float64), [yy, xx], order=1, mode="nearest")
    wp = ndimage.map_coordinates(water.astype(np.float32), [yy, xx], order=0, mode="nearest") > 0.5
    return zp, wp, inside
'''

REPL = [
    ("from render_phys import phys, tint_shade  # noqa: E402\n", PHYS),
    ("    rep_d = json.loads((lem / \"report.json\").read_text(encoding=\"utf-8\"))\n"
     "    hm = dom & (cls == 6) & np.isfinite(ceil)\n",
     "    rep_d = json.loads((lem / \"report.json\").read_text(encoding=\"utf-8\"))\n"
     "    # v4: a Stage D window run -- the full-sheet field / partition / record sliced to the report's window (a full-sheet run\n"
     "    # keeps v3's arrays untouched)\n"
     "    y0w4, x0w4 = (int(v_) for v_ in (rep_d.get(\"window\") or [0, 0])[:2])\n"
     "    windowed4 = z.shape != cls.shape\n"
     "    if windowed4:\n"
     "        sw4 = (slice(y0w4, y0w4 + z.shape[0]), slice(x0w4, x0w4 + z.shape[1]))\n"
     "        ceil, zst, upl, cls, lid, zr = ceil[sw4], zst[sw4], upl[sw4], cls[sw4], lid[sw4], zr[sw4]\n"
     "    else:\n"
     "        y0w4 = x0w4 = 0\n"
     "    hm = dom & (cls == 6) & np.isfinite(ceil)\n"),
    ("    r = dict(producer=Path(__file__).name, date=str(date.today()), slug=slug,\n",
     "    r = dict(producer=Path(__file__).name, date=str(date.today()), slug=slug, **({\"window_v4\": [y0w4, x0w4, int(z.shape[0]), int(z.shape[1])]} if windowed4 else {}),\n"),
    ("    zp, wp, inside = phys(zc, wat, slug, y0, x0, KMPX)\n",
     "    zp, wp, inside = phys(zc, wat, slug, y0 + y0w4, x0 + x0w4, KMPX)\n"),
    ("    fp, _, _ = phys(ph[y0:y0 + CROP, x0:x0 + CROP].astype(np.float64), wat, slug, y0, x0, KMPX)\n",
     "    fp, _, _ = phys(ph[y0:y0 + CROP, x0:x0 + CROP].astype(np.float64), wat, slug, y0 + y0w4, x0 + x0w4, KMPX)\n"),
    ("    ap_, _, _ = phys((at_lift & ph)[y0:y0 + CROP, x0:x0 + CROP].astype(np.float64), wat, slug, y0, x0, KMPX)\n",
     "    ap_, _, _ = phys((at_lift & ph)[y0:y0 + CROP, x0:x0 + CROP].astype(np.float64), wat, slug, y0 + y0w4, x0 + x0w4, KMPX)\n"),
]

if __name__ == "__main__":
    run(REPL, HEAD_OLD, HEAD_NEW, SCR / "hill_cap_check_v3.py", SCR / "hill_cap_check_v4.py")
