"""Patcher (S12, agent_J, 2026-09-29): l3_uplift_field_v20 -> v21 -- THE SHEET GEOMETRY THROUGH ONE ADAPTER, so Stage C runs
on Polnaria (the eleventh sheet, on its own fitted south-polar azimuthal-equidistant frame); every other sheet bit-exact.

v20 took the sheet's per-row step lengths from cearoi_native_geom_v1.NativeTransform (rf1/c1/refit_drymatched_20260918/
<slug>/candidate_transform.json), which does not exist for Polnaria: its Stage C died at l.511 (FileNotFoundError, run log
20260929T204728_l3_uplift_field_v20_953663_attempt1). v21 takes them from cearoi_s12_sheet_geom_v1.sheet_geom(slug, H, W):
 - the step lengths (the water distance of the R94 fjord ramp; the island contract's local cell): the ten sheets get v20's
   per-ROW lengths at the centre column, computed with the same floating-point operations (the adapter's affine
   geom_rows is v20's l.512-516, the lengths now kept (H, 1) for broadcasting); Polnaria gets them per CELL from its azeq
   frame ((H, W): the azeq cell varies along a row);
 - the island contract's local cell (v20: the step at the centroid's ROW): the centroid's cell on Polnaria, the row on the
   ten sheets (unchanged);
 - the special-geology island match (v10's gazetteer lat/lon): the adapter's latlon (the ten sheets: NativeTransform.latlon,
   unchanged; Polnaria: the inverse of cearoi_metric_v1.azeq_south_px, as cearoi_sheet_geom_v2).
Everything else was already sheet-agnostic (cearoi_sheet_geom_v2's mean steps / latlon / areas, which carry Polnaria; the
Polnaria polar-flattening branch of the range ceilings, l.408, is v20's and unchanged).
No flag: the ten sheets == v20 bit-for-bit (proved: agent_J NOTES.md).

    python make_uplift_field_v21.py [--src l3_uplift_field_v20.py] [--out l3_uplift_field_v21.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)

HEAD_OLD = '"""' + NL + 'l3_uplift_field_v20.py --'
HEAD_NEW = ('"""' + NL + 'l3_uplift_field_v21.py -- v20 with the sheet geometry through cearoi_s12_sheet_geom_v1 (agent_J, 2026-09-29): Polnaria runs on' + NL
            + 'its fitted azeq frame (per-cell step lengths; the island centroid\'s cell; azeq lat/lon); the ten sheets == v20 bit-for-bit.' + NL + NL
            + 'l3_uplift_field_v20.py --')

REPL = [
    ("import cearoi_metric_v1 as M9" + NL,
     "import cearoi_metric_v1 as M9" + NL
     + "import cearoi_s12_sheet_geom_v1 as SGEO21   # v21: the sheet geometry adapter (Polnaria's azeq frame; the ten sheets' NativeTransform)" + NL),
    ('    nt9 = G9.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")' + NL
     + "    c9, cy9, cx9 = nt9.lat_affine(); WH9, WW9 = nt9.world_shape" + NL
     + "    lat_r9 = c9 + cy9 * np.arange(H, dtype=np.float64) + cx9 * (W / 2.0)" + NL
     + '    g_r9 = E9.geom_from_affine(nt9.jacobian(), (2 * M9.WORLD_LAT_MAX / WH9) * M9.KM_PER_DEG, (360.0 / WW9) * M9.KM_PER_DEG, lat_r9[:, None])' + NL
     + '    gyy9 = np.hypot(np.asarray(g_r9["gyy"], np.float64), np.asarray(g_r9["gxy"], np.float64))[:, 0]' + NL
     + '    gxx9 = np.hypot(np.asarray(g_r9["gyx"], np.float64), np.asarray(g_r9["gxx"], np.float64))[:, 0]' + NL,
     "    # v21: the sheet geometry through the adapter: the ten sheets' per-ROW step lengths at the centre column exactly as v20" + NL
     + "    # computed them (the same operations; kept (H, 1) for broadcasting), Polnaria's per CELL on its azeq frame ((H, W))" + NL
     + "    nt9 = SGEO21.sheet_geom(slug, H, W)" + NL
     + "    g_r9 = nt9.geom_rows(np.arange(H, dtype=np.float64), W / 2.0, np.arange(W, dtype=np.float64))" + NL
     + '    gyy9 = np.hypot(np.asarray(g_r9["gyy"], np.float64), np.asarray(g_r9["gxy"], np.float64))' + NL
     + '    gxx9 = np.hypot(np.asarray(g_r9["gyx"], np.float64), np.asarray(g_r9["gxx"], np.float64))' + NL
     + "    del g_r9" + NL),
    ("    dwat = np.hypot((Yg9 - wy9) * gyy9[:, None], (np.arange(W)[None, :] - wx9) * gxx9[:, None]).astype(np.float32)" + NL,
     "    dwat = np.hypot((Yg9 - wy9) * gyy9, (np.arange(W)[None, :] - wx9) * gxx9).astype(np.float32)   # v21: gyy9 / gxx9 (H, 1) or (H, W)" + NL),
    ("            dyl, dxl = float(gyy9[cy0]), float(gxx9[cy0]); pxl = 0.5 * (dyl + dxl)" + NL,
     '            cx9_ = int(round(ic18["st"][b_]["cx"])) if gyy9.shape[1] > 1 else 0     # v21: the centroid\'s azeq cell (the ten sheets: its row, as v20)' + NL
     + "            dyl, dxl = float(gyy9[cy0, cx9_]), float(gxx9[cy0, cx9_]); pxl = 0.5 * (dyl + dxl)" + NL),
]


def build(p):
    for old, new in REPL:
        n = p.count(old)
        assert n == 1, (n, old[:120])
        p = p.replace(old, new, 1)
    assert p.count(HEAD_OLD) == 1 and p.index(HEAD_OLD) < 40, "head docstring anchor"
    p = p.replace(HEAD_OLD, HEAD_NEW, 1)
    assert "NativeTransform.from_json" not in p, "a NativeTransform read is left"
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(S / "l3_uplift_field_v20.py"))
    ap.add_argument("--out", default=str(S / "l3_uplift_field_v21.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"                     # keep the source's line endings (v20: CRLF)
    text = src.read_text(encoding="utf-8")
    assert "SGEO21" not in text, "the source is already v21"
    p = build(text)
    compile(p, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == p
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(raw).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    assert not out.exists(), f"{out} exists: never regenerate a producer in use"
    out.write_text(p, encoding="utf-8", newline=nl)
    print("wrote", out, "from", src.name)
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
