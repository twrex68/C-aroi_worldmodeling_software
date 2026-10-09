#!/usr/bin/env python3
"""
make_mountain_lem_v34.py -- driver v34 = v33 with THE SHEET GEOMETRY THROUGH ONE ADAPTER (cearoi_s12_sheet_geom_v1), so Stage D
runs on Polnaria, the eleventh sheet (its own fitted south-polar azimuthal-equidistant frame). No flag: every other sheet ==
v33 bit-exact (every array and the report; agent_J, 2026-09-29).

Why: v33 (as every driver since v1) read the sheet geometry from cearoi_native_geom_v1.NativeTransform
(rf1/c1/refit_drymatched_20260918/<slug>/candidate_transform.json, the registration refit), which does not exist for
Polnaria (Stage C v20 died on the same read; run log 20260929T204728_l3_uplift_field_v20_953663_attempt1). v34 builds
`nt = cearoi_s12_sheet_geom_v1.sheet_geom(slug, Hf, Wf)` and takes every geometric quantity from it:
  - the tile frame (the engine's per-cell E4 frame): nt.geom_grid(rows, cols) -- the ten sheets: v33's
    E5.geom_from_affine(J, dlat, dlon, c0 + np.add.outer(cy * rows, cx * cols)), the same operations; Polnaria: the azeq
    local (radial, tangential) frame of l3_detail_sheets_v1.geom_from_azeq (the S8 heights v14 build's). The tile job
    carries the adapter (and, for the affine sheets, v33's lat_affine / J / dl, which the isotropic-resample branches
    keep using unchanged). A Polnaria cell is <= 3.9% anisotropic (0.989-1.014 on land), so its tiles never resample;
    an azeq tile outside (1 / ISO_MIN, ISO_MIN) is refused (the resample branches are affine-only); v33's per-tile
    isotropic plan (_iso33_plan, measured on the latitude affine in the main process) is taken on an azeq sheet by
    _iso34_plan_azeq (the same measure on the adapter's frame; axis None always);
  - the local steps at a point (the pass windows, the lone rings, the small-cell tile evidence, the hill-kind coherence
    probe): nt.step_at(y, x) -- the ten sheets: v33's nt.step_km(float(nt.latlon(y, x)[0])), the same operations;
  - the per-row step lengths (the R94 fjord water distance, the fjord-detail lattice steps and water distance):
    nt.geom_rows(rows, xcol, cols) -- the ten sheets: v33's row frame at the same column ((n, 1), broadcast as before);
    azeq: per cell (n, len(cols)); the fjord-detail lattice step there = the mean over the fjord cells (v33: the rows
    weighted by their fjord cells);
  - the window's frame for the network gate: nt.geom_grid; the mean steps: nt.mean_step_km() (azeq: (radial, radial),
    as cearoi_sheet_geom_v2 and Stage C).
Report: an azeq sheet adds sheet_geom_v34 (the adapter's description); the ten sheets' report is v33's.

    python make_mountain_lem_v34.py [--src scripts/l3_mountain_lem_v33.py] [--out scripts/l3_mountain_lem_v34.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
The v32-based fallback (if v33 is not installed): --src scripts/l3_mountain_lem_v32.py --out <elsewhere> (the anchors are the
geometry lines, which v33 does not change).
"""
import argparse
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
NL = "\n"

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v34 (2026-09-29, agent_J): THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1 -- Polnaria (the azeq sheet) runs: the tile\n"
            "frame, the point steps, the row steps and the gate frame come from the adapter (the ten sheets: the NativeTransform\n"
            "arithmetic of v33, the same operations; Polnaria: its azeq per-cell frame, never resampled); report sheet_geom_v34 on an\n"
            "azeq sheet. The ten sheets == v33 bit-exact.\n")

REPL = [
    # 1. the import
    ("import cearoi_seeds_v1 as SS\n",
     "import cearoi_seeds_v1 as SS\n"
     "import cearoi_s12_sheet_geom_v1 as SGEO     # v34: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)\n"),
    # 2. the tile frame (the tile worker)
    ("    lat = c0 + np.add.outer(cy * np.arange(y0 + y0w, y1 + y0w, dtype=np.float64), cx * np.arange(x0 + x0w, x1 + x0w, dtype=np.float64))\n"
     "    geom = E5.geom_from_affine(J, dlat_km, dlon_km, lat)\n",
     "    sg_t = job['sg']       # v34: the sheet geometry (the ten sheets: v33's affine frame, the same operations; Polnaria: azeq)\n"
     "    geom = sg_t.geom_grid(np.arange(y0 + y0w, y1 + y0w, dtype=np.float64), np.arange(x0 + x0w, x1 + x0w, dtype=np.float64))\n"),
    # 3. the azeq guard (the resample branches are affine-only)
    ("    len_y = float(np.median(np.hypot(geom['gyy'], geom['gxy']))); len_x = float(np.median(np.hypot(geom['gyx'], geom['gxx'])))\n"
     "    fiso = len_y / max(len_x, 1e-9)\n",
     "    len_y = float(np.median(np.hypot(geom['gyy'], geom['gxy']))); len_x = float(np.median(np.hypot(geom['gyx'], geom['gxx'])))\n"
     "    fiso = len_y / max(len_x, 1e-9)\n"
     "    if sg_t.kind != 'affine' and not (1.0 / ISO_MIN < fiso < ISO_MIN):\n"
     "        raise RuntimeError(f'v34: an {sg_t.kind} tile with cell aspect {fiso:.3f} would resample; the resample branches are affine-only')\n"),
    # 4. pass_geometry: the pass window's local steps
    ("        lat_ = float(np.asarray(nt.latlon((ya + yb) / 2.0 + y0w, (xa + xb) / 2.0 + x0w)[0]))\n"
     "        dyk, dxk = (float(v) for v in nt.step_km(lat_))\n",
     "        dyk, dxk = nt.step_at((ya + yb) / 2.0 + y0w, (xa + xb) / 2.0 + x0w)     # v34: the adapter (the ten sheets: v33's arithmetic)\n"),
    # 5. main: the geometry
    ("    nt = G.NativeTransform.from_json(RF / f\"c1/refit_drymatched_20260918/{slug}/candidate_transform.json\")\n"
     "    c0, cy, cx = nt.lat_affine()\n"
     "    WH, WW = nt.world_shape\n"
     "    J = nt.jacobian()\n"
     "    dlat_km, dlon_km = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG\n",
     "    # v34: the sheet geometry through the adapter -- `nt` is the adapter from here on (the ten sheets delegate to their\n"
     "    # NativeTransform with v33's arithmetic; c0 / cy / cx / J / dlat / dlon are its values; Polnaria: the azeq frame)\n"
     "    nt = SGEO.sheet_geom(slug, Hf, Wf)\n"
     "    if nt.kind == 'affine':\n"
     "        c0, cy, cx = nt.c0, nt.cy, nt.cx\n"
     "        WH, WW = nt.WH, nt.WW\n"
     "        J = nt.J\n"
     "        dlat_km, dlon_km = nt.dlat_km, nt.dlon_km\n"
     "    else:\n"
     "        c0 = cy = cx = J = dlat_km = dlon_km = WH = WW = None\n"
     "        print('v34 sheet geometry:', nt.describe(), flush=True)\n"),
    # 6. the R94 fjord water distance
    ("                lat_r = c0 + cy * (np.arange(H) + y0w) + cx * (x0w + W / 2.0)\n"
     "                g_r = E5.geom_from_affine(J, dlat_km, dlon_km, lat_r[:, None])\n"
     "                sy_ = np.hypot(np.asarray(g_r['gyy'], np.float64), np.asarray(g_r['gxy'], np.float64))[:, 0]\n"
     "                sx_ = np.hypot(np.asarray(g_r['gyx'], np.float64), np.asarray(g_r['gxx'], np.float64))[:, 0]\n"
     "                Yr = np.arange(H)[:, None]\n"
     "                dw_ = np.hypot((Yr - wy_) * sy_[:, None], (np.arange(W)[None, :] - wx_) * sx_[:, None])\n",
     "                g_r = nt.geom_rows(np.arange(H) + y0w, x0w + W / 2.0, np.arange(x0w, x0w + W, dtype=np.float64))   # v34: (H, 1); azeq (H, W)\n"
     "                sy_ = np.hypot(np.asarray(g_r['gyy'], np.float64), np.asarray(g_r['gxy'], np.float64))\n"
     "                sx_ = np.hypot(np.asarray(g_r['gyx'], np.float64), np.asarray(g_r['gxx'], np.float64))\n"
     "                Yr = np.arange(H)[:, None]\n"
     "                dw_ = np.hypot((Yr - wy_) * sy_, (np.arange(W)[None, :] - wx_) * sx_)\n"),
    # 7. the fjord-detail lattice steps
    ("                    lat28 = c0 + cy * rr28.astype(np.float64) + cx * (Wf / 2.0)\n"
     "                    g28 = E5.geom_from_affine(J, dlat_km, dlon_km, lat28[:, None])\n"
     "                    sy28 = np.hypot(np.asarray(g28['gyy'], np.float64), np.asarray(g28['gxy'], np.float64))[:, 0]\n"
     "                    sx28 = np.hypot(np.asarray(g28['gyx'], np.float64), np.asarray(g28['gxx'], np.float64))[:, 0]\n"
     "                    sy_ref = float(np.average(sy28, weights=nr28[rr28])); sx_ref = float(np.average(sx28, weights=nr28[rr28]))\n"
     "                    del nr28, rr28, lat28, g28, sy28, sx28\n",
     "                    g28 = nt.geom_rows(rr28.astype(np.float64), Wf / 2.0, np.arange(Wf, dtype=np.float64))   # v34: (n, 1); azeq (n, Wf)\n"
     "                    sy28 = np.hypot(np.asarray(g28['gyy'], np.float64), np.asarray(g28['gxy'], np.float64))\n"
     "                    sx28 = np.hypot(np.asarray(g28['gyx'], np.float64), np.asarray(g28['gxx'], np.float64))\n"
     "                    if sy28.shape[1] == 1:     # the ten sheets: v33's rows weighted by their fjord cells\n"
     "                        sy_ref = float(np.average(sy28[:, 0], weights=nr28[rr28])); sx_ref = float(np.average(sx28[:, 0], weights=nr28[rr28]))\n"
     "                    else:                      # azeq: the mean over the fjord cells themselves\n"
     "                        wf28 = F[\"upl_type\"][rr28] == 1\n"
     "                        sy_ref = float(sy28[wf28].mean()); sx_ref = float(sx28[wf28].mean())\n"
     "                        del wf28\n"
     "                    del nr28, rr28, g28, sy28, sx28\n"),
    # 8. the fjord-detail water distance
    ("                    latw28 = c0 + cy * (np.arange(H) + y0w) + cx * (x0w + W / 2.0)\n"
     "                    gw28 = E5.geom_from_affine(J, dlat_km, dlon_km, latw28[:, None])\n"
     "                    syw28 = np.hypot(np.asarray(gw28['gyy'], np.float64), np.asarray(gw28['gxy'], np.float64))[:, 0]\n"
     "                    sxw28 = np.hypot(np.asarray(gw28['gyx'], np.float64), np.asarray(gw28['gxx'], np.float64))[:, 0]\n"
     "                    fjd_dw = np.hypot((np.arange(H)[:, None] - wy28) * syw28[:, None], (np.arange(W)[None, :] - wx28) * sxw28[:, None]).astype(np.float32)\n"
     "                    del wat28, wy28, wx28, latw28, gw28, syw28, sxw28\n",
     "                    gw28 = nt.geom_rows(np.arange(H) + y0w, x0w + W / 2.0, np.arange(x0w, x0w + W, dtype=np.float64))   # v34: (H, 1); azeq (H, W)\n"
     "                    syw28 = np.hypot(np.asarray(gw28['gyy'], np.float64), np.asarray(gw28['gxy'], np.float64))\n"
     "                    sxw28 = np.hypot(np.asarray(gw28['gyx'], np.float64), np.asarray(gw28['gxx'], np.float64))\n"
     "                    fjd_dw = np.hypot((np.arange(H)[:, None] - wy28) * syw28, (np.arange(W)[None, :] - wx28) * sxw28).astype(np.float32)\n"
     "                    del wat28, wy28, wx28, gw28, syw28, sxw28\n"),
    # 9. the tile job carries the adapter
    ("    geo_job = dict(origin=(y0w, x0w), lat_affine=(c0, cy, cx), J=J, dl=(dlat_km, dlon_km), kalp=a.kalp,",
     "    geo_job = dict(origin=(y0w, x0w), lat_affine=(c0, cy, cx), J=J, dl=(dlat_km, dlon_km), sg=nt, kalp=a.kalp,"),
    # 10. the lone ring's local steps
    ("        lat_ = float(np.asarray(nt.latlon((sl_[0].start + sl_[0].stop) / 2.0 + y0w, (sl_[1].start + sl_[1].stop) / 2.0 + x0w)[0]))\n"
     "        return tuple(float(v) for v in nt.step_km(lat_))\n",
     "        return nt.step_at((sl_[0].start + sl_[0].stop) / 2.0 + y0w, (sl_[1].start + sl_[1].stop) / 2.0 + x0w)     # v34: the adapter\n"),
    # 11. the gate frame
    ("    lat_full = c0 + np.add.outer(cy * np.arange(y0w, y1w, dtype=np.float64), cx * np.arange(x0w, x1w, dtype=np.float64))\n"
     "    geom_full = E5.geom_from_affine(J, dlat_km, dlon_km, lat_full)\n"
     "    del lat_full\n",
     "    geom_full = nt.geom_grid(np.arange(y0w, y1w, dtype=np.float64), np.arange(x0w, x1w, dtype=np.float64))     # v34: the adapter\n"),
    # 12. the small-cell tile evidence
    ("            lat_ = float(np.asarray(nt.latlon(yc_, xc_)[0]))\n"
     "            ts31.append(float(np.mean([float(v_) for v_ in nt.step_km(lat_)])))\n",
     "            ts31.append(float(np.mean([float(v_) for v_ in nt.step_at(yc_, xc_)])))     # v34: the adapter\n"),
    # 13. the hill-kind coherence probe's steps
    ("                lat_ = float(np.asarray(nt.latlon((a0_ + a1_) / 2.0 + y0w, (b0_ + b1_) / 2.0 + x0w)[0]))\n"
     "                dyk_, dxk_ = (float(v_) for v_ in nt.step_km(lat_))\n",
     "                dyk_, dxk_ = nt.step_at((a0_ + a1_) / 2.0 + y0w, (b0_ + b1_) / 2.0 + x0w)     # v34: the adapter\n"),
    # 14. the report (an azeq sheet only)
    ("field=Path(a.field).name, partition=part, window=[y0w, x0w, y1w - y0w, x1w - x0w], step_km=round(step, 4),",
     "field=Path(a.field).name, partition=part, window=[y0w, x0w, y1w - y0w, x1w - x0w], step_km=round(step, 4),\n"
     "                  **({'sheet_geom_v34': nt.describe()} if nt.kind != 'affine' else {}),"),
]

# v33 only (its per-tile isotropic plan, measured in the main process on the latitude affine): an azeq sheet is planned
# on the adapter's frame and always runs natively
AZEQ_PLAN = '''def _iso34_plan_azeq(bbox, origin, sg, iso_mode):
    """v34: v33's per-tile isotropic plan on an azeq sheet (Polnaria): the tile's cell aspect fiso = median |col_y| /
    median |col_x| over its bbox, measured on the adapter's per-cell frame as _tile_job measures it (float32 step
    lengths, in row chunks); a Polnaria cell is <= 3.9% anisotropic, so the tile runs natively (axis None: v32's native
    path, no signature suffix); an aspect outside (ISO_INV, ISO_MIN) is refused (the resample branches are affine-only)."""
    y0, y1, x0, x1 = (int(v_) for v_ in bbox)
    y0w, x0w = origin
    Ht, Wt = y1 - y0, x1 - x0
    ys = np.arange(y0 + y0w, y1 + y0w, dtype=np.float64); xs = np.arange(x0 + x0w, x1 + x0w, dtype=np.float64)
    ly = np.empty(Ht * Wt, np.float32); lx = np.empty(Ht * Wt, np.float32)
    rs = max(1, ISO33_CHUNK_PX // max(Wt, 1))
    for r0 in range(0, Ht, rs):
        r1 = min(Ht, r0 + rs)
        g_ = sg.geom_grid(ys[r0:r1], xs)
        ly[r0 * Wt:r1 * Wt] = np.hypot(g_['gyy'], g_['gxy']).ravel()
        lx[r0 * Wt:r1 * Wt] = np.hypot(g_['gyx'], g_['gxx']).ravel()
        del g_
    len_y = float(np.median(ly)); len_x = float(np.median(lx))
    del ly, lx
    fiso = len_y / max(len_x, 1e-9)
    if not (ISO_INV < fiso < ISO_MIN):
        raise RuntimeError(f"v34: an {sg.kind} tile {bbox} has cell aspect {fiso:.3f}: the resample branches are affine-only")
    return dict(fiso=fiso, len_y_km=len_y, len_x_km=len_x, axis=None, mode=iso_mode, native_hw=[int(Ht), int(Wt)], model_hw=[int(Ht), int(Wt)], sig='')


'''
REPL_V33 = [
    ("def _tile_job(job):\n", AZEQ_PLAN + "def _tile_job(job):\n"),
    ("    iso33_plan = [_iso33_plan(t_['bbox'], (y0w, x0w), (c0, cy, cx), J, (dlat_km, dlon_km), a.iso_mode) for t_ in tiles]\n",
     "    iso33_plan = [(_iso33_plan(t_['bbox'], (y0w, x0w), (c0, cy, cx), J, (dlat_km, dlon_km), a.iso_mode) if nt.kind == 'affine'\n"
     "                   else _iso34_plan_azeq(t_['bbox'], (y0w, x0w), nt, a.iso_mode)) for t_ in tiles]     # v34: an azeq sheet plans on the adapter\n"),
]


def build(text):
    repl = REPL + (REPL_V33 if "def _iso33_plan(" in text else [])
    for old, new in repl:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)                       # the head docstring: its opening quotes must be at the head
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    assert "NativeTransform.from_json" not in text, "a NativeTransform read is left"
    for pat in ("nt.latlon(", "nt.step_km(", "E5.geom_from_affine(J, dlat_km, dlon_km, lat)\n", "lat_affine()"):
        assert pat not in text, f"a direct geometry call is left: {pat!r}"
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v33.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v34.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "hh_cfg" in text and "SGEO" not in text, "the source is not v32/v33 (no hh_cfg), or already v34"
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
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
