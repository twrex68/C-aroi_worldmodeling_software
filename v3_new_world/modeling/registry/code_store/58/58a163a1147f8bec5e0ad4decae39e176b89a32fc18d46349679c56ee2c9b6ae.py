#!/usr/bin/env python3
"""
make_mountain_lem_v36.py -- driver v36 = v35 (agent_M's tile plan, R108-4) + agent_K's Stage H changes (written as v35 on v34; rebased by the integrator 2026-10-01 because agent_M installed its own v35 first) with THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v2, so Stage D runs on
the Stage H world-island frames (R107-10: the `farhold_group` frame; the frame record read by LatLonSheet). No flag: the
eleven sheets == v34 bit-exact (v2 serves them with v1's own AffineSheet / AzeqSheet classes, imported, not copied; proof
test_cearoi_s12_sheet_geom_v2.py T1, and this patcher's null run). Agent K, 2026-10-01, PROPOSED for installation as
`v3_new_world/modeling/_s12_patchers/make_mountain_lem_v36.py` (it writes `scripts/l3_mountain_lem_v36.py`).

Why: v34 builds `nt = cearoi_s12_sheet_geom_v1.sheet_geom(slug, Hf, Wf)`, which knows the ten refit sheets and Polnaria's
azeq frame only; a world-island slug has no `rf1/c1/refit_drymatched_20260918/<slug>/candidate_transform.json` and v1
raises. v2's dispatch is v1's for every slug v1 serves; a slug with a frame record (`rf1/world_island_frames_*/<slug>/
frame.json`, or the env var CEAROI_WORLD_ISLAND_FRAMES) gets a LatLonSheet -- an AffineSheet whose NativeTransform is a
synthetic registration record of the local equirectangular frame (kind 'affine', the same arithmetic in every method), so
every v34 code path (the tile frame, the point / row steps, the gate frame, v33's isotropic plan on the latitude affine)
serves it unchanged.
Changes (three, plus the head):
  1. the import: cearoi_s12_sheet_geom_v1 -> cearoi_s12_sheet_geom_v2 (the same name SGEO);
  2. PROJECT: the env var CEAROI_PROJECT, when set, names the project root (a copy run outside `scripts/`, e.g. an
     untracked proof); unset, v34's `Path(__file__).resolve().parents[3]` (the installed driver's value, unchanged);
  3. the report: a latlon frame adds sheet_geom_v36 (the adapter's description: the frame record, lat_n / lon_w / dlat /
     dlon / phi_c); the eleven sheets' report is v34's;
  4. the canyon-plateau post-pass (v12 strata benches, v13 inner gorge) is entered only when a type-4 cell carries a
     strata height (chgt > 0). Stage C v11-v22 set canyon_h = H_p > 0 on every type-4 cell, so on every existing field
     the branch is the same; Stage H's type-4 shields (l3_world_island_field_v1: explicit surfaces, no strata) made v34
     take np.percentile of an empty array and raise (the first Titha window, 2026-10-01).

    python make_mountain_lem_v36.py --src scripts/l3_mountain_lem_v35.py --out scripts/l3_mountain_lem_v36.py [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v36 (2026-10-01, agent_K; R107-10, Stage H): THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v2 -- the world-island\n"
            "frames run (a slug with a frame record gets a LatLonSheet: an AffineSheet on a synthetic NativeTransform record, the\n"
            "same arithmetic); PROJECT from the env var CEAROI_PROJECT when set (a copy run outside scripts/); a latlon frame's\n"
            "report adds sheet_geom_v36; the strata benches / inner gorge branch taken only when a type-4 cell carries a strata\n"
            "height (Stage C's canyon plateaus always do; the Stage H type-4 shields carry none). The eleven sheets == v34 bit-exact.\n")

REPL = [
    # 1. the import
    ("import cearoi_s12_sheet_geom_v1 as SGEO     # v34: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)\n",
     "import cearoi_s12_sheet_geom_v2 as SGEO     # v36: the adapter v2 (v1's dispatch and classes for the eleven sheets; LatLonSheet for the world-island frames)\n"),
    # 2. the project root
    ("PROJECT = Path(__file__).resolve().parents[3]\n",
     "PROJECT = Path(os.environ[\"CEAROI_PROJECT\"]) if os.environ.get(\"CEAROI_PROJECT\") else Path(__file__).resolve().parents[3]   # v36: env override (a copy run outside scripts/)\n"),
    # 4. the strata benches / inner gorge only where a type-4 cell carries a strata height (Stage C's canyon plateaus
    #    always do, canyon_h = H_p > 0 on every type-4 cell: the same branch; a type-4 field without strata, the Stage H
    #    shields, skipped the empty statistics and crashed on np.percentile of an empty array)
    ("            if cbase is not None and chgt is not None and (U & (upl == 4)).any():\n",
     "            if cbase is not None and chgt is not None and (U & (upl == 4) & (chgt > 0)).any():     # v36: only with strata cells\n"),
    # 3. the report (a latlon frame only)
    ("                  **({'sheet_geom_v34': nt.describe()} if nt.kind != 'affine' else {}),\n",
     "                  **({'sheet_geom_v34': nt.describe()} if nt.kind != 'affine' else {}),\n"
     "                  **({'sheet_geom_v36': nt.describe()} if getattr(nt, 'frame_kind', None) == 'latlon' else {}),\n"),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)                       # the head docstring: its opening quotes must be at the head
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    assert "import cearoi_s12_sheet_geom_v1 as SGEO" not in text, "the v1 import is left"
    assert "\nimport os\n" in text, "os is not imported"
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\nv35 "), "the source is not v35 (agent_M tile plan)"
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
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print(f"wrote {out} from {src}")
    print("src sha256", hashlib.sha256(raw).hexdigest())
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
