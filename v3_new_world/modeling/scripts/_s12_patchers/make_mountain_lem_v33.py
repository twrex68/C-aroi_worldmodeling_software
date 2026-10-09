#!/usr/bin/env python3
"""
make_mountain_lem_v33.py -- driver v33 = v32 + (1) THE INVERSE ISOTROPIC RESAMPLE (R106-5 follow-up; agent_H2, 2026-09-29) and
(2) the resume paths' .npz handles closed (below). No new flag: the existing --iso-mode now serves both directions. A sheet whose
tiles all have fiso > 1 / ISO_MIN = v32 bit-exact (every array, every report key, every tile signature and ledger row).

Why (R106-5, "lets do that and run the .63 isotropic"; the integrator's report of Maris's giant group tile, 8.5 h without its
first 50-step checkpoint): v32's _tile_job resamples a tile only when its N-S cell is the COARSER axis -- fiso = len_y / len_x
>= ISO_MIN (1.25): 'fine' resamples the rows UP to the E-W cell length (Hc = Ht fiso, v9), 'coarse' the columns DOWN to the
N-S cell length (Wc = Wt / fiso, v8); a tile with fiso < ISO_MIN runs on its native grid and reports fiso 1. Maris's cells are
0.2551 km N-S x 0.6339 km E-W (fiso ~0.40): NEITHER branch fires, so the giant tile (~38 M native cells, 2.5:1 anisotropic)
ran natively under either mode and the author's ordered '--iso-mode coarse' changed nothing. (Kal Ushar, fiso 1.37, took the
coarse branch correctly.)

v33, symmetric with the existing paths, for the tiles whose E-W cell is the coarser axis by >= ISO_MIN (fiso <= ISO_INV =
1 / ISO_MIN):
  'coarse' = the ROWS DOWN to the E-W cell length: Hc = max(8, round(Ht fiso)), fy = Hc / Ht; the fields decimated
      anti-aliased (a Gaussian of 0.5 / fy native rows along axis 0, then linear sampling -- the mirror of v8's column
      decimation `dn`); own / outlets / classes / the held start by the nearest native row; the geometry of the nearest
      native rows with gyy / gxy and the area divided by fy (the model cell is 1 / fy native rows tall); back to the native
      grid by linear interpolation along y. Needs Ht >= 16.
  'fine' = the COLUMNS UP to the N-S cell length: Wc = max(8, round(Wt / fiso)), fx = Wc / Wt; linear sampling (the mirror of
      v9's row upsample `up`); own / outlets / classes / the held start by the nearest native column; the geometry at the
      model columns' own latitudes with gyx / gxx and the area divided by fx; back by a Gaussian of 0.5 fx model columns
      along x and linear interpolation. Needs Wt >= 16 ('fine' on a narrower tile takes the rows-down path, as v32's 'fine'
      on a < 16-row tile takes the columns-down path).
  The own, outlet, class, start, K, D, uplift and acc fields go through the same mapping as v32's branches (own_c, ot_c, zs_c,
  geom_c, then _grow). The decision is PLANNED in the main process (_iso33_plan: the aspect measured exactly as _tile_job
  measures it -- the same latitude affine, geom_from_affine and float32 step lengths in row chunks, element for element) and
  passed to the job (job['iso33']); a tile that takes it gains '|iso33:{axis, mode, fiso, model_hw}' in its signature (a
  native run's checkpoint or partial is never resumed by a resampled run, nor one mode's by the other's); every other tile
  keeps v32's signature and job path byte for byte. The tile ledger's iso_factor is fiso as measured and resampled is true,
  with an 'iso33' record (axis, mode, the planned and the job's own fiso, the native and model shapes); the report gains
  iso_inverse_v33 (only when a tile takes it). Tiles with ISO_INV < fiso < ISO_MIN stay native (fiso reported 1, as v32).

(2) THE RESUME HANDLES CLOSED (found by this build's tests; output-neutral): v32's tile-checkpoint check (np.load(ck) in the
main process) left the last checkpoint it read open for the whole tile run, and _grow's partial read (np.load(part_path)) left
the partial open. On Windows an open .npz blocks os.replace / unlink of that file (WinError 5 / 32): a v33 run seeded with a
native run's checkpoints crashed saving its re-rolled tile, and a tile resumed from a partial (after a host crash) could never
save its next 50-step chunk nor remove the partial (test_partial.py, agent_H2: v32 fails, v33 resumes bit-exact with a fresh
run). Both reads are now `with np.load(...)` blocks; the values read are the same; a fresh run never takes either path.

    python make_mountain_lem_v33.py [--src scripts/l3_mountain_lem_v32.py] [--out scripts/l3_mountain_lem_v33.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v33 (2026-09-29, agent_H2; R106-5 follow-up): THE INVERSE ISOTROPIC RESAMPLE, no new flag. v32 resampled a tile only when\n"
            "its N-S cell was the coarser axis (fiso = len_y / len_x >= ISO_MIN); a tile whose E-W cell is the coarser axis (Maris\n"
            "0.2551 x 0.6339 km, fiso 0.40) ran natively under either --iso-mode. v33 adds the mirror for fiso <= ISO_INV = 1 / ISO_MIN:\n"
            "'coarse' = the ROWS DOWN to the E-W cell length (Hc = round(Ht fiso); a 0.5 / fy Gaussian along y then linear sampling;\n"
            "gyy / gxy and the area / fy; back by linear interpolation along y), 'fine' = the COLUMNS UP to the N-S cell length\n"
            "(Wc = round(Wt / fiso); linear; the geometry at the model columns' latitudes, gyx / gxx and the area / fx; back by a 0.5 fx\n"
            "Gaussian along x and linear interpolation). Planned per tile in the main process (_iso33_plan, the aspect measured as\n"
            "_tile_job measures it); the tile signature gains '|iso33:...'; the ledger's iso_factor / resampled say what was done (+ an\n"
            "iso33 record); the report gains iso_inverse_v33. (2) THE RESUME HANDLES CLOSED: the tile-checkpoint check and _grow's\n"
            "partial read now close the .npz they read (on Windows the open handle made a re-rolled tile's os.replace fail, WinError 5,\n"
            "and a tile resumed from a partial could never save its next chunk nor unlink it, WinError 5 / 32). A fresh run never\n"
            "takes those paths. A sheet whose tiles all have fiso > ISO_INV == v32 bit-exact.\n")

REPL = [
    # 1. the constants (after ISO_MIN)
    ("ISO_MIN = 1.25            # tiles whose cell aspect (N-S / E-W) is >= this run on an isotropic E-W-resampled grid\n",
     "ISO_MIN = 1.25            # tiles whose cell aspect (N-S / E-W) is >= this run on an isotropic E-W-resampled grid\n"
     "ISO_INV = 1.0 / ISO_MIN   # v33: tiles whose cell aspect is <= this (the E-W cell the coarser axis) take the INVERSE resample (rows down / columns up)\n"
     "ISO33_CHUNK_PX = 4000000  # v33: the planner measures a tile's aspect in row chunks of about this many cells (element for element _tile_job's values)\n"),
    # 2. the planner (before the tile job)
    ("def _tile_job(job):\n",
     r'''def _iso33_plan(bbox, origin, lat_affine, J, dl, iso_mode):
    """v33 (R106-5 follow-up): THE INVERSE ISOTROPIC RESAMPLE, planned in the main process so the tile signature carries it.
    The tile's cell aspect fiso = median |col_y| / median |col_x| over its bbox, measured exactly as _tile_job measures it
    (the same latitude affine, geom_from_affine and float32 step lengths, in row chunks: element for element the same
    values, so the same medians). v32's two paths serve fiso >= ISO_MIN (the N-S cell the coarser axis); here, when
    fiso <= ISO_INV (the E-W cell the coarser axis by >= ISO_MIN): 'fine' = the COLUMNS UP to the N-S cell length
    (Wc = round(Wt / fiso), the mirror of v9's row upsample; needs Wt >= 16), 'coarse' (or 'fine' on a tile < 16 columns
    wide) = the ROWS DOWN to the E-W cell length (Hc = round(Ht * fiso), the mirror of v8's column decimation; needs
    Ht >= 16). Returns dict(fiso, axis (None = no inverse resample: v32's paths, bit-exact), native_hw, model_hw, sig)."""
    y0, y1, x0, x1 = (int(v_) for v_ in bbox)
    y0w, x0w = origin
    c0, cy, cx = lat_affine
    dlat_km, dlon_km = dl
    Ht, Wt = y1 - y0, x1 - x0
    ay = cy * np.arange(y0 + y0w, y1 + y0w, dtype=np.float64)
    ax = cx * np.arange(x0 + x0w, x1 + x0w, dtype=np.float64)
    ly = np.empty(Ht * Wt, np.float32); lx = np.empty(Ht * Wt, np.float32)
    rs = max(1, ISO33_CHUNK_PX // max(Wt, 1))
    for r0 in range(0, Ht, rs):
        r1 = min(Ht, r0 + rs)
        g_ = E5.geom_from_affine(J, dlat_km, dlon_km, c0 + np.add.outer(ay[r0:r1], ax))
        ly[r0 * Wt:r1 * Wt] = np.hypot(g_['gyy'], g_['gxy']).ravel()
        lx[r0 * Wt:r1 * Wt] = np.hypot(g_['gyx'], g_['gxx']).ravel()
        del g_
    len_y = float(np.median(ly)); len_x = float(np.median(lx))
    del ly, lx
    fiso = len_y / max(len_x, 1e-9)
    axis = None
    Hc, Wc = Ht, Wt
    if fiso <= ISO_INV:
        if iso_mode == 'fine' and Wt >= 16:
            axis = 'cols_up'; Wc = max(8, int(round(Wt / fiso)))
        elif Ht >= 16:
            axis = 'rows_down'; Hc = max(8, int(round(Ht * fiso)))
    pl = dict(fiso=fiso, len_y_km=len_y, len_x_km=len_x, axis=axis, mode=iso_mode, native_hw=[int(Ht), int(Wt)], model_hw=[int(Hc), int(Wc)])
    pl['sig'] = ('|iso33:' + json.dumps(dict(axis=axis, mode=iso_mode, fiso=round(fiso, 6), model_hw=[int(Hc), int(Wc)]), sort_keys=True)) if axis else ''
    return pl


def _tile_job(job):
'''),
    # 3. the job: the plan it carries (v33), read beside the tile shape
    ("    Ht, Wt = own.shape\n",
     "    Ht, Wt = own.shape\n"
     "    inv33 = job.get('iso33'); fiso33 = None     # v33: the inverse resample planned for this tile (None: v32's paths)\n"
     "    if inv33 is not None:\n"
     "        assert list(inv33['native_hw']) == [Ht, Wt], f\"v33: the plan's native shape {inv33['native_hw']} is not the tile's {[Ht, Wt]}\"\n"),
    # 4. the two inverse branches (before the native path)
    ("    else:\n        zt, rep = _grow(zs_t, geom, pt.astype(np.uint8), ot,",
     r'''    elif inv33 is not None and inv33['axis'] == 'cols_up':
        # ---- v33 (R106-5 follow-up): THE INVERSE 'fine' -- the E-W cell is the coarser axis (fiso <= ISO_INV): the COLUMNS
        # resampled UP to the N-S cell length (the mirror of the rows-up path above: linear sampling; the geometry at the
        # model columns' own latitudes with gyx / gxx and the area / fx; back by a 0.5 fx Gaussian along x and linear
        # interpolation)
        Wc = int(inv33['model_hw'][1]); fx = Wc / Wt
        xc_n = (np.arange(Wc) + 0.5) / fx - 0.5
        i0 = np.clip(np.floor(xc_n).astype(int), 0, Wt - 1); i1 = np.clip(i0 + 1, 0, Wt - 1); wgt = np.clip(xc_n - i0, 0, 1)
        inn = np.clip(np.rint(xc_n).astype(int), 0, Wt - 1)

        def upx(arr):
            b = np.asarray(arr, np.float64)
            return b[:, i0] * (1 - wgt) + b[:, i1] * wgt
        own_c = own[:, inn]
        ot_c = ot[:, inn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True
        ot_c &= ~own_c | np.isin(cls_t[:, inn], (0, 1, 2))
        zs_c = np.where(own_c, upx(zs_t), zs_t[:, inn]).astype(np.float32)
        lat_c = c0 + np.add.outer(cy * np.arange(y0 + y0w, y1 + y0w, dtype=np.float64), cx * (xc_n + x0 + x0w))
        g_c = E5.geom_from_affine(J, dlat_km, dlon_km, lat_c)
        geom_c = dict(gyy=np.ascontiguousarray(g_c['gyy']), gxy=np.ascontiguousarray(g_c['gxy']),
                      gyx=np.ascontiguousarray(g_c['gyx'] / fx), gxx=np.ascontiguousarray(g_c['gxx'] / fx),
                      area_km2=np.ascontiguousarray(np.asarray(g_c['area_km2']) / fx))
        del lat_c, g_c
        ztc, rep = _grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, kalp * upx(km_t), Dd * upx(dmf_t),
                         u0 * np.where(own_c, upx(u_t), 0.0), acc_scale * upx(accf_t), own_c, part, sig, max_steps, dt, no_stop)
        xn_c = (np.arange(Wt) + 0.5) * fx - 0.5
        j0 = np.clip(np.floor(xn_c).astype(int), 0, Wc - 1); j1 = np.clip(j0 + 1, 0, Wc - 1); v = np.clip(xn_c - j0, 0, 1)
        zb = ndimage.gaussian_filter1d(ztc.astype(np.float64), 0.5 * fx, axis=1, mode='nearest')
        zt = (zb[:, j0] * (1 - v) + zb[:, j1] * v).astype(np.float32)
        fiso33 = float(fiso); fiso = float(inv33['fiso'])
    elif inv33 is not None and inv33['axis'] == 'rows_down':
        # ---- v33 (R106-5 follow-up): THE INVERSE 'coarse' -- the E-W cell is the coarser axis (fiso <= ISO_INV): the ROWS
        # resampled DOWN to the E-W cell length (the mirror of the columns-down path above: an anti-aliased decimation, a
        # 0.5 / fy Gaussian along y then linear sampling; the nearest rows' geometry with gyy / gxy and the area / fy; back
        # by linear interpolation along y) -- R106-5's 0.63 km isotropic Maris
        Hc = int(inv33['model_hw'][0]); fy = Hc / Ht
        yc_n = (np.arange(Hc) + 0.5) / fy - 0.5
        r0 = np.clip(np.floor(yc_n).astype(int), 0, Ht - 1); r1 = np.clip(r0 + 1, 0, Ht - 1); wr = np.clip(yc_n - r0, 0, 1)[:, None]
        rnn = np.clip(np.rint(yc_n).astype(int), 0, Ht - 1)

        def dny(arr):
            b = ndimage.gaussian_filter1d(np.asarray(arr, np.float64), 0.5 * (1.0 / fy), axis=0, mode='nearest')
            return b[r0] * (1 - wr) + b[r1] * wr
        own_c = own[rnn]
        ot_c = ot[rnn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True
        ot_c &= ~own_c | np.isin(cls_t[rnn], (0, 1, 2))
        zs_c = np.where(own_c, dny(zs_t), zs_t[rnn]).astype(np.float32)
        geom_c = dict(gyy=np.ascontiguousarray(geom['gyy'][rnn] / fy), gxy=np.ascontiguousarray(geom['gxy'][rnn] / fy),
                      gyx=np.ascontiguousarray(geom['gyx'][rnn]), gxx=np.ascontiguousarray(geom['gxx'][rnn]),
                      area_km2=np.ascontiguousarray(np.asarray(geom['area_km2'])[rnn] / fy))
        ztc, rep = _grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, kalp * dny(km_t), Dd * dny(dmf_t),
                         u0 * np.where(own_c, dny(u_t), 0.0), acc_scale * dny(accf_t), own_c, part, sig, max_steps, dt, no_stop)
        yn_c = (np.arange(Ht) + 0.5) * fy - 0.5
        q0 = np.clip(np.floor(yn_c).astype(int), 0, Hc - 1); q1 = np.clip(q0 + 1, 0, Hc - 1); vq = np.clip(yn_c - q0, 0, 1)[:, None]
        ztc = ztc.astype(np.float64)
        zt = (ztc[q0] * (1 - vq) + ztc[q1] * vq).astype(np.float32)
        fiso33 = float(fiso); fiso = float(inv33['fiso'])
    else:
        zt, rep = _grow(zs_t, geom, pt.astype(np.uint8), ot,'''),
    # 5. the ledger row: iso_factor = fiso as measured, resampled true, + the iso33 record (inverse tiles only; the rest as v32)
    ("sig=sig, no_stop=no_stop, iso_factor=round(fiso, 3), iso_mode=iso_mode, resampled=bool(fiso >= ISO_MIN and min(Ht, Wt) >= 16),\n"
     "                seconds=round(time.perf_counter() - ts, 1), warm_step=rep['seconds_warm_step'], pid=os.getpid())\n",
     "sig=sig, no_stop=no_stop, iso_factor=round(fiso, 3), iso_mode=iso_mode, resampled=bool(fiso >= ISO_MIN and min(Ht, Wt) >= 16) or inv33 is not None,\n"
     "                seconds=round(time.perf_counter() - ts, 1), warm_step=rep['seconds_warm_step'], pid=os.getpid(),\n"
     "                **({'iso33': dict(axis=inv33['axis'], mode=iso_mode, fiso_plan=round(float(inv33['fiso']), 6), fiso_job=round(float(fiso33), 6),\n"
     "                                  native_hw=[int(Ht), int(Wt)], model_hw=[int(v_) for v_ in inv33['model_hw']],\n"
     "                                  model_px=int(inv33['model_hw'][0]) * int(inv33['model_hw'][1]))} if inv33 is not None else {}))\n"),
    # 6. the main process: the plan per tile (before the per-tile signature)
    ("    def sig_of(ti_):\n",
     r'''    # v33 (R106-5 follow-up): THE INVERSE isotropic resample planned per tile (the aspect measured as _tile_job measures it);
    # a tile that takes it gains '|iso33:{axis, mode, fiso, model_hw}' in its signature (a native run's checkpoint or partial is
    # never resumed by a resampled run, nor one mode's by the other's); every other tile keeps v32's signature and path
    iso33_plan = [_iso33_plan(t_['bbox'], (y0w, x0w), (c0, cy, cx), J, (dlat_km, dlon_km), a.iso_mode) for t_ in tiles]
    iso33_inv = [ti_ for ti_, p_ in enumerate(iso33_plan) if p_['axis']]
    fis33 = np.array([p_['fiso'] for p_ in iso33_plan]) if iso33_plan else np.ones(1)
    print(f'v33 isotropic plan: {len(tiles)} tiles, fiso min/p50/max {fis33.min():.3f}/{np.median(fis33):.3f}/{fis33.max():.3f}; '
          f'v32 paths (fiso >= {ISO_MIN}) {int((fis33 >= ISO_MIN).sum())}, native {int(((fis33 < ISO_MIN) & (fis33 > ISO_INV)).sum())}, '
          f'INVERSE (fiso <= {ISO_INV:.3f}) {len(iso33_inv)} (--iso-mode {a.iso_mode})', flush=True)
    iso33_rep = None
    if iso33_inv:
        rows33 = [dict(tile=int(ti_), bbox=[int(v_) for v_ in tiles[ti_]['bbox']], fiso=round(iso33_plan[ti_]['fiso'], 4),
                       len_yx_km=[round(iso33_plan[ti_]['len_y_km'], 4), round(iso33_plan[ti_]['len_x_km'], 4)], axis=iso33_plan[ti_]['axis'],
                       native_hw=iso33_plan[ti_]['native_hw'], model_hw=iso33_plan[ti_]['model_hw'],
                       native_px=int(np.prod(iso33_plan[ti_]['native_hw'])), model_px=int(np.prod(iso33_plan[ti_]['model_hw'])))
                  for ti_ in iso33_inv]
        iso33_rep = dict(rule="v33: a tile whose E-W cell is the coarser axis by >= ISO_MIN (fiso = len_y / len_x <= ISO_INV) takes the inverse "
                              "resample: 'coarse' = the rows down to the E-W cell length (Hc = round(Ht fiso); a 0.5 / fy Gaussian along y then "
                              "linear sampling; back by linear interpolation along y), 'fine' = the columns up to the N-S cell length "
                              "(Wc = round(Wt / fiso); back by a 0.5 fx Gaussian along x and linear interpolation); signature '|iso33:...'",
                         iso_min=ISO_MIN, iso_inv=ISO_INV, mode=a.iso_mode, tiles=len(tiles), tiles_inverse=len(iso33_inv),
                         native_px=int(sum(r_['native_px'] for r_ in rows33)), model_px=int(sum(r_['model_px'] for r_ in rows33)), rows=rows33[:500])
        for r_ in rows33[:20]:
            print('  v33 inverse tile', {k_: r_[k_] for k_ in ('tile', 'fiso', 'axis', 'native_hw', 'model_hw', 'native_px', 'model_px')}, flush=True)

    def sig_of(ti_):
'''),
    # 7. the per-tile signature
    ("            s_ = s_ + hh_sig      # v32 (1): a tile holding a hill-kind cell whose run uplift the widened peak changed re-rolls (the rest resume)\n"
     "        return s_\n",
     "            s_ = s_ + hh_sig      # v32 (1): a tile holding a hill-kind cell whose run uplift the widened peak changed re-rolls (the rest resume)\n"
     "        if iso33_plan[ti_]['axis']:\n"
     "            s_ = s_ + iso33_plan[ti_]['sig']     # v33: the inverse resample (axis, mode, fiso, model shape): never resumes a native or other-mode tile\n"
     "        return s_\n"),
    # 8. the job carries the plan
    ("own=own, sig=sig_of(ti),\n",
     "own=own, sig=sig_of(ti), iso33=(iso33_plan[ti] if iso33_plan[ti]['axis'] else None),\n"),
    # 9. the report key (only when a tile took the inverse resample)
    ("**({'hill_headroom_v32': hh_rep} if hh_rep is not None else {}), gates=g,",
     "**({'hill_headroom_v32': hh_rep} if hh_rep is not None else {}), **({'iso_inverse_v33': iso33_rep} if iso33_rep is not None else {}), gates=g,"),
    # 11. (2) the resume check closes each checkpoint it reads (the main process kept the last one open: on Windows its
    #     re-rolled tile's os.replace then fails, WinError 5 -- found by this build's native -> v33 resume test)
    ("            try:\n"
     "                d_ = np.load(ck)\n"
     "                if tuple(d_['bbox']) == (y0, y1, x0, x1) and json.loads(str(d_['meta'])).get('sig', sig) == sig_of(ti):   # v19: per tile\n"
     "                    continue\n",
     "            try:\n"
     "                with np.load(ck) as d_:     # v33 (2): closed at once (an open handle made a re-rolled tile's os.replace fail on Windows, WinError 5)\n"
     "                    ok33_ = tuple(d_['bbox']) == (y0, y1, x0, x1) and json.loads(str(d_['meta'])).get('sig', sig) == sig_of(ti)   # v19: per tile\n"
     "                if ok33_:\n"
     "                    continue\n"),
    # 12. (2) _grow closes the partial it resumes from (the open partial blocked the next chunk's os.replace and the final
    #     unlink in the same process, WinError 5 / 32: a tile resumed from a partial could never finish)
    ("        try:\n"
     "            pp = np.load(part_path)\n"
     "            if str(pp['sig']) == sig and pp['z'].shape == z_in.shape:\n"
     "                zc = pp['z']; done = int(pp['done']); hist_ = [float(v_) for v_ in pp['hist']]\n",
     "        try:\n"
     "            with np.load(part_path) as pp:     # v33 (2): closed at once (the open partial blocked the next chunk's os.replace and the final unlink on Windows)\n"
     "                if str(pp['sig']) == sig and pp['z'].shape == z_in.shape:\n"
     "                    zc = pp['z']; done = int(pp['done']); hist_ = [float(v_) for v_ in pp['hist']]\n"),
    # 10. the flag's help (behaviour documented; the choices and the default unchanged)
    ("    ap.add_argument(\"--iso-mode\", choices=(\"fine\", \"coarse\"), default=\"fine\")\n",
     "    ap.add_argument(\"--iso-mode\", choices=(\"fine\", \"coarse\"), default=\"fine\", help=\"the isotropic tile resample: fine = to the finer axis, coarse = to the coarser axis; tiles with fiso = len_y / len_x >= ISO_MIN resample the rows up / the columns down (v9 / v8), v33: tiles with fiso <= 1 / ISO_MIN the columns up / the rows down; between them native\")\n"),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:70]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)                       # the head docstring: its opening quotes must be at the head
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    return text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v32.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v33.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "hh_cfg" in text and "iso33" not in text and "ISO_INV" not in text, "the source is not v32 (no hh_cfg, or already v33)"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(src.read_bytes()).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
