"""S12 in-development edit (after the scratch window test, before any tracked run) of l3_glacial_v1 and l3_plains_stage_v1:
E: (1) cirques only at trunk heads at or above CIRQUE_MIN_M (500 m); cirque floors never below min(head, 1 m); (2) the
   created basins are those whose fill depth EXCEEDS the pre-pass fill depth by 0.5 m (pre-existing hollows of the held
   ground are not candidates and are not infilled); (3) touched cells never below min(pre-pass, 1 m).
F: (1) the v13 re-detail FADES to the record over 12 px (~25 km) from the held mountain stage, so the plains meet the
   mountains' base level (the LEM grew the ranges on the record plains); (2) the plains block-mean change is measured on
   plains cells only."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]

E_REP = [
    ('R_C, D_C = 2.5, 110.0  # km, m\n',
     'R_C, D_C = 2.5, 110.0  # km, m\nCIRQUE_MIN_M = 500.0   # cirques only at heads at or above this height (declared)\n'),
    ('    hy, hx = np.nonzero(heads)\n',
     '    hy, hx = np.nonzero(heads & (z >= CIRQUE_MIN_M))\n'),
    ('        h = z[y, x] - dc\n',
     '        h = max(z[y, x] - dc, min(float(z[y, x]), 1.0))\n'),
    ('    changed = z < zD - 1e-6\n'
     '    zfill = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)\n'
     '    basin = changed & (zfill > z + 0.5)\n',
     '    z = np.maximum(z, np.minimum(zD, 1.0))\n'
     '    changed = z < zD - 1e-6\n'
     '    zfill = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)\n'
     '    zfill0 = np.asarray(E5.fill_epsilon(zD, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)\n'
     '    basin = changed & ((zfill - z) > (zfill0 - zD) + 0.5)\n'
     '    del zfill0\n'),
    ('5. CIRQUES at the trunk heads: bowls of radius R_C km,',
     '5. CIRQUES at the trunk heads at or above CIRQUE_MIN_M: bowls of radius R_C km,'),
]

F_REP = [
    ('    from_v13 = (cls == CLS["plain"]) & ~protF & ~rim_band & ~feather_band\n'
     '    zs = np.where(from_v13, z13, zE).astype(np.float32)\n',
     '    from_v13 = (cls == CLS["plain"]) & ~protF & ~rim_band & ~feather_band\n'
     '    # the v13 re-detail fades to the record within V13_FADE_PX of the held mountain stage (the ranges grew on the record plains)\n'
     '    wfade = np.clip(1.0 - ndimage.distance_transform_edt(~(dom | touched)) / V13_FADE_PX, 0.0, 1.0)\n'
     '    zs = np.where(from_v13, z13 + (zE - z13) * wfade, zE).astype(np.float32)\n'
     '    del wfade\n'),
    ('DELTA_SLOPE = 0.12          # m per km across the delta plain\n',
     'DELTA_SLOPE = 0.12          # m per km across the delta plain\nV13_FADE_PX = 12            # ~25 km: the plains meet the mountain stage at the record base level\n'),
    ('    bm = ndimage.uniform_filter(np.where(water, 0.0, dzr), bpx)\n'
     '    rep["block64_mean_change_vs_record_m"] = dict(plains_absmax=round(float(np.abs(bm[qmask]).max()), 1) if qmask.any() else None,\n',
     '    bm = ndimage.uniform_filter(np.where(water, 0.0, dzr), bpx)\n'
     '    qf = qmask.astype(np.float64)\n'
     '    bq = ndimage.uniform_filter(np.where(qmask, dzr, 0.0), bpx) / np.maximum(ndimage.uniform_filter(qf, bpx), 1e-9)\n'
     '    okb = qmask & (ndimage.uniform_filter(qf, bpx) > 0.25)\n'
     '    rep["block64_mean_change_vs_record_m"] = dict(plains_only_absmax=round(float(np.abs(bq[okb]).max()), 1) if okb.any() else None,\n'
     '                                                  plains_only_p99=round(float(np.percentile(np.abs(bq[okb]), 99)), 1) if okb.any() else None,\n'),
]

for name, reps in (("l3_glacial_v1.py", E_REP), ("l3_plains_stage_v1.py", F_REP)):
    p = S / name
    s = p.read_text(encoding="utf-8")
    for a, b in reps:
        assert s.count(a) >= 1, (name, a[:80])
        s = s.replace(a, b, 1)
    p.write_text(s, encoding="utf-8")
    print(name, "edited")
