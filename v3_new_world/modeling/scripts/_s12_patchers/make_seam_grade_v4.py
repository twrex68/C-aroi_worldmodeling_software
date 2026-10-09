#!/usr/bin/env python3
"""
make_seam_grade_v4.py -- l3_seam_grade_v3 -> v4: THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1 (agent_J, 2026-09-29), so the
seam grade runs on Polnaria (the azeq sheet). No flag: every other sheet == v3 bit-exact (every array and the report but its
producer name).

v3 read cearoi_native_geom_v1.NativeTransform (rf1/c1/refit_drymatched_20260918/<slug>/candidate_transform.json; absent for
Polnaria) for (1) the sheet's mean cell steps (the ETOPO calibration at the sheet's cell, the kernels, the crops) and
(2) the engine frame of each ramp zone. v4: nt = cearoi_s12_sheet_geom_v1.sheet_geom(slug) -- nt.mean_step_km() (the ten
sheets: NativeTransform.mean_step_km(); Polnaria: (radial, radial) km, as Stage C) and nt.geom_grid(rows, cols) (the ten
sheets: v3's E5.geom_from_affine(J, dlat, dlon, c0 + np.add.outer(cy * rows, cx * cols)), the same operations; Polnaria:
the azeq per-cell frame).

    python make_seam_grade_v4.py [--src l3_seam_grade_v3.py] [--out l3_seam_grade_v4.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "l3_seam_grade_v4.py (2026-09-29, agent_J) -- v3 with the sheet geometry through cearoi_s12_sheet_geom_v1: the mean cell\n"
            "steps and the ramp zones' engine frame from the adapter, so Polnaria (the azeq sheet) runs; the ten sheets == v3 bit-exact.\n\n")

REPL = [
    ("import cearoi_seeds_v1 as SS\n",
     "import cearoi_seeds_v1 as SS\n"
     "import cearoi_s12_sheet_geom_v1 as SGEO     # v4: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)\n"),
    ("    nt = G9.NativeTransform.from_json(RF / f\"c1/refit_drymatched_20260918/{slug}/candidate_transform.json\")\n",
     "    nt = SGEO.sheet_geom(slug)     # v4: the adapter (the ten sheets: v3's NativeTransform arithmetic)\n"),
    ("        c0, cy, cx = nt.lat_affine()\n"
     "        WH, WW = nt.world_shape\n"
     "        J = nt.jacobian()\n"
     "        dlat_km, dlon_km = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG\n",
     "        # v4: the ramp zones' engine frame from the adapter (nt.geom_grid below)\n"),
    ("            lat = c0 + np.add.outer(cy * np.arange(ya + y0w, yb + y0w, dtype=np.float64), cx * np.arange(xa + x0w, xb + x0w, dtype=np.float64))\n"
     "            geom = E5.geom_from_affine(J, dlat_km, dlon_km, lat)\n"
     "            del lat\n",
     "            geom = nt.geom_grid(np.arange(ya + y0w, yb + y0w, dtype=np.float64), np.arange(xa + x0w, xb + x0w, dtype=np.float64))     # v4: the adapter\n"),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    for pat in ("NativeTransform.from_json", "lat_affine()", "geom_from_affine("):
        assert pat not in text, f"a direct geometry call is left: {pat!r}"
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_seam_grade_v3.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_seam_grade_v4.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    assert "SGEO" not in text, "the source is already v4"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(raw).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print(f"wrote {out} from {src.name}")
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
