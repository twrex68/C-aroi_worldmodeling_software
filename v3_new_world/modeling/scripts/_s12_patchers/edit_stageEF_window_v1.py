"""S12 in-development edit (before any run): window support for Stage E (l3_glacial_v1) and Stage F
(l3_plains_stage_v1), read from the Stage D report's window; delta mouths from an end mask computed on the full grid."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]

F_REP = [
    ('def deltas(z, cls, lake_id, protect, Q, rclass, rcv, step, dy, dx, *keys):',
     'def deltas(z, cls, lake_id, protect, Q, rclass, end_mask, step, dy, dx, *keys):'),
    ('    cand = (rclass >= 4) & near_w & ~water\n'
     '    fy, fx = np.nonzero(cand)\n'
     '    t_ = rcv[np.ravel_multi_index((fy, fx), (H, W))]\n'
     '    end = (t_ < 0) | water.ravel()[np.clip(t_, 0, H * W - 1)]\n'
     '    mouths_m = np.zeros((H, W), bool); mouths_m[fy[end], fx[end]] = True\n',
     '    mouths_m = (rclass >= 4) & near_w & ~water & end_mask\n'),
    ('    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")\n'
     '    protC, outl = F["protect"], F["outlets"]\n'
     '    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))\n'
     '    part = lemrep["partition"]\n'
     '    P = np.load(RF / part / f"{slug}_partition.npz")\n'
     '    cls, lake_id = P["cls"], P["lake_id"]\n'
     '    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy").astype(np.float32)\n',
     '    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")\n'
     '    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))\n'
     '    y0w, x0w, hw, ww = lemrep["window"]\n'
     '    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))\n'
     '    protC, outl = F["protect"][sw], F["outlets"][sw].copy()\n'
     '    part = lemrep["partition"]\n'
     '    P = np.load(RF / part / f"{slug}_partition.npz")\n'
     '    Hf, Wf = P["cls"].shape\n'
     '    if (hw, ww) != (Hf, Wf):\n'
     '        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True\n'
     '    cls, lake_id = P["cls"][sw], P["lake_id"][sw]\n'
     '    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)\n'),
    ('    chan_mask = aux["chan_mask"]; cliff = aux["cliff_arcs"]',
     '    chan_mask = aux["chan_mask"][sw]; cliff = aux["cliff_arcs"][sw]'),
    ('    lat = c0 + np.add.outer(cyl * np.arange(H, dtype=np.float64), cxl * np.arange(W, dtype=np.float64))',
     '    lat = c0 + np.add.outer(cyl * np.arange(y0w, y0w + H, dtype=np.float64), cxl * np.arange(x0w, x0w + W, dtype=np.float64))'),
    ('        canyon = np.unpackbits(cz["canyon"])[: cshape[0] * cshape[1]].reshape(cshape).astype(bool)\n'
     '        crater = np.zeros((H, W), bool)\n'
     '        for c in json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]:\n'
     '            a_, b_, c2, d_ = c["window"]\n'
     '            crater[max(a_ - 6, 0):c2 + 7, max(b_ - 6, 0):d_ + 7] = True',
     '        canyon = np.unpackbits(cz["canyon"])[: cshape[0] * cshape[1]].reshape(cshape).astype(bool)[sw]\n'
     '        crater = np.zeros((H, W), bool)\n'
     '        for c in json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]:\n'
     '            a_, b_, c2, d_ = c["window"]\n'
     '            a_, c2, b_, d_ = a_ - y0w, c2 - y0w, b_ - x0w, d_ - x0w\n'
     '            crater[max(a_ - 6, 0):max(c2 + 7, 0), max(b_ - 6, 0):max(d_ + 7, 0)] = True'),
    ('        rim_band = np.asarray(z15) != np.asarray(z16)',
     '        rim_band = np.asarray(z15[sw]) != np.asarray(z16[sw])'),
    ('    z13 = np.load(h13 / f"{slug}_elev_v13.npy").astype(np.float32)\n'
     '    z_pre = np.load(SG.elev_path(slug), mmap_mode="r")\n'
     '    feather_band = np.asarray(z_pre) != z_rec',
     '    z13 = np.load(h13 / f"{slug}_elev_v13.npy")[sw].astype(np.float32)\n'
     '    z_pre = np.load(SG.elev_path(slug), mmap_mode="r")\n'
     '    feather_band = np.asarray(z_pre[sw]) != z_rec'),
    ('    dist_px = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), H, W)\n'
     '    l8 = np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")\n'
     '    rf = np.asarray(l8["runoff_mm_yr"], np.float64)',
     '    dist_px = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), Hf, Wf)[sw]\n'
     '    l8 = np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")\n'
     '    rf = np.asarray(l8["runoff_mm_yr"][sw], np.float64)'),
    ('            a_, b_, c2, d_ = c["window"]\n'
     '            outlets[a_:c2 + 1, b_:d_ + 1] = True',
     '            a_, b_, c2, d_ = c["window"]\n'
     '            a_, c2, b_, d_ = a_ - y0w, c2 - y0w, b_ - x0w, d_ - x0w\n'
     '            if c2 >= 0 and d_ >= 0 and a_ < H and b_ < W:\n'
     '                outlets[max(a_, 0):c2 + 1, max(b_, 0):d_ + 1] = True'),
    ('    Q = np.nan_to_num(np.asarray(l8["Q_ann_m3s"], np.float32), nan=0.0)\n'
     '    rclass = np.asarray(l8["river_class"])\n'
     '    z, drec = deltas(z, cls, lake_id, protF, Q, rclass, np.asarray(l8["rcv"]), step, dy, dx, *keys)',
     '    Q = np.nan_to_num(np.asarray(l8["Q_ann_m3s"][sw], np.float32), nan=0.0)\n'
     '    rclass = np.asarray(l8["river_class"][sw])\n'
     '    # river ends: class >= 4 cells whose L8 receiver is an outlet code (< 0) or now water (partition v17)\n'
     '    fy, fx = np.nonzero(rclass >= 4)\n'
     '    t_ = np.asarray(l8["rcv"])[np.ravel_multi_index((fy + y0w, fx + x0w), (Hf, Wf))]\n'
     '    ty_, tx_ = np.divmod(np.maximum(t_, 0), Wf)\n'
     '    ty_ -= y0w; tx_ -= x0w\n'
     '    inside = (t_ >= 0) & (ty_ >= 0) & (ty_ < H) & (tx_ >= 0) & (tx_ < W)\n'
     '    endm = t_ < 0\n'
     '    endm[inside] |= water[ty_[inside], tx_[inside]]\n'
     '    end_mask = np.zeros((H, W), bool); end_mask[fy[endm], fx[endm]] = True\n'
     '    z, drec = deltas(z, cls, lake_id, protF, Q, rclass, end_mask, step, dy, dx, *keys)'),
    ('    lb, n_lakes, kinds = lake_beds(lake_id, cls, np.asarray(l8["valley_lake"]), np.asarray(l8["terminal_lake"]),',
     '    lb, n_lakes, kinds = lake_beds(lake_id, cls, np.asarray(l8["valley_lake"][sw]), np.asarray(l8["terminal_lake"][sw]),'),
    ('                  held_px=int(protF.sum()),',
     '                  window=[y0w, x0w, hw, ww], held_px=int(protF.sum()),'),
]

E_REP = [
    ('    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")\n'
     '    prot, outl, fam = F["protect"], F["outlets"], F["family"]\n'
     '    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))\n'
     '    part = lemrep["partition"]\n'
     '    cls = np.load(RF / part / f"{slug}_partition.npz")["cls"]',
     '    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")\n'
     '    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))\n'
     '    y0w, x0w, hw, ww = lemrep["window"]\n'
     '    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))\n'
     '    prot, outl, fam = F["protect"][sw], F["outlets"][sw].copy(), F["family"][sw]\n'
     '    part = lemrep["partition"]\n'
     '    cls_f = np.load(RF / part / f"{slug}_partition.npz")["cls"]\n'
     '    Hf, Wf = cls_f.shape\n'
     '    cls = cls_f[sw]\n'
     '    if (hw, ww) != (Hf, Wf):\n'
     '        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True'),
    ('    lat = c0 + np.add.outer(cy * np.arange(H, dtype=np.float64), cx * np.arange(W, dtype=np.float64))',
     '    lat = c0 + np.add.outer(cy * np.arange(y0w, y0w + H, dtype=np.float64), cx * np.arange(x0w, x0w + W, dtype=np.float64))'),
    ('    dfam = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), H, W)',
     '    dfam = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), Hf, Wf)[sw]'),
    ('    gflag = blocks_to_px(np.load(gpath)["glacial"].astype(np.uint8), H, W).astype(bool) if gpath.exists() else np.zeros((H, W), bool)\n'
     '    swe = np.asarray(np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")["swe_peak_mm"], np.float32)',
     '    gflag = blocks_to_px(np.load(gpath)["glacial"].astype(np.uint8), Hf, Wf)[sw].astype(bool) if gpath.exists() else np.zeros((H, W), bool)\n'
     '    swe = np.asarray(np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")["swe_peak_mm"][sw], np.float32)'),
    ('               inputs=dict(field=Path(a.field).name,',
     '               window=[y0w, x0w, hw, ww], inputs=dict(field=Path(a.field).name,'),
]

for name, reps in (("l3_plains_stage_v1.py", F_REP), ("l3_glacial_v1.py", E_REP)):
    p = S / name
    s = p.read_text(encoding="utf-8")
    for a, b in reps:
        assert s.count(a) == 1, (name, a[:80])
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
    print(name, "edited")
