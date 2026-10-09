"""Patcher (S12, the fidelity specification points 8 and 13): c1_terrain_routing_qa_v1 -> v2.
 (1) The integrity stage's SANCTIONED SINKS (--sinks, l3_drainage_integrity_v2's <slug>_integrity_sinks.npy) join the
     outlets, so a Riftlands aquifer sub-basin or an endorheic terminal basin is routed to its own sink, as the
     integrity stage resolved it. Its basin map (--basins) classes every conditioned cell as SANCTIONED (inside a
     sanctioned basin), UNRESOLVED (a trace the integrity stage abandoned) or OTHER. OTHER must be about nil on a
     finished surface.
 (2) LONG PROFILES: the N largest rivers by discharge (distinct mouths) are traced from the mouth up the largest-area
     tributary to the headwater. The raw and conditioned surfaces are drawn along them, with lake surfaces, terminal
     sinks and conditioned stretches marked (spec 8: both surfaces on long profiles). The profile table goes in the
     report.
Null path: without --sinks / --basins the conditioning is v1's, and the long profiles are added."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "c1_terrain_routing_qa_v1.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'c1_terrain_routing_qa_v1.py --', '"""' + NL + 'c1_terrain_routing_qa_v2.py -- v1 with the integrity stage\'s sanctioned sinks and basin classes (--sinks,' + NL
              + '--basins: conditioning split into sanctioned / unresolved / other) and long profiles of the largest rivers.' + NL + NL
              + 'c1_terrain_routing_qa_v1.py --', 1)
R = []
R.append(('    ap.add_argument("--a0-km2", type=float, default=10.0)' + NL,
          '    ap.add_argument("--a0-km2", type=float, default=10.0)' + NL
          + '    ap.add_argument("--sinks", default=None, help="v2: integrity sanctioned sinks (bool npy)")' + NL
          + '    ap.add_argument("--basins", default=None, help="v2: integrity basin classes (uint8 npy: 1 Riftlands, 2 endorheic, 3 unresolved)")' + NL
          + '    ap.add_argument("--profiles", type=int, default=6, help="v2: long profiles of the N largest rivers")' + NL))
R.append(("    outlets |= term | sinks" + NL,
          "    outlets |= term | sinks" + NL
          + "    isinks = np.load(a.sinks) if a.sinks else None" + NL
          + "    if isinks is not None:" + NL
          + "        outlets |= isinks" + NL
          + "    basins = np.load(a.basins) if a.basins else None" + NL))
R.append(("               conditioning=dict(filled_px=int(filled.sum()), filled_km2=round(float(area[filled].sum())),",
          "               conditioning=dict(filled_px=int(filled.sum()), filled_km2=round(float(area[filled].sum())), by_kind=by_kind,"))
R.append(("    # 3 routing" + NL,
          "    by_kind = None" + NL
          + "    if basins is not None:" + NL
          + "        san_ = filled & np.isin(basins, (1, 2)); unr_ = filled & (basins == 3); oth_ = filled & ~san_ & ~unr_" + NL
          + "        by_kind = dict(sanctioned_km2=round(float(area[san_].sum())), unresolved_km2=round(float(area[unr_].sum()))," + NL
          + "                       other_km2=round(float(area[oth_].sum())), other_share_of_land=round(float(area[oth_].sum()) / max(float(area[land].sum()), 1e-9), 6)," + NL
          + "                       other_depth_max_m=round(float(cond[oth_].max()), 1) if oth_.any() else 0.0)" + NL
          + "    # 3 routing" + NL))
# long profiles, after the network, before the report
R.append(("    rep = dict(producer=Path(__file__).name, slug=a.slug, date=str(date.today()), heights=a.heights, origin=[y0w, x0w],",
          NL.join([
              "    # v2: LONG PROFILES of the largest rivers (mouth -> headwater along the largest-area tributary)",
              "    profiles = []",
              "    rflat_ = recv; accf_ = acc.ravel(); qf_ = qw.ravel()",
              "    mouths = np.nonzero(pot.ravel() & (rflat_ < 0) | (pot.ravel() & (rflat_ >= 0) & ~land.ravel()[np.maximum(rflat_, 0)]))[0]",
              "    mouths = mouths[np.argsort(-qf_[mouths])]",
              "    donors = [[] for _ in range(0)]",
              "    if mouths.size:",
              "        # donor lists for the channel cells only (upstream tracing)",
              "        potf_ = pot.ravel()",
              "        chan_ = np.nonzero(potf_)[0]",
              "        rcv_c = rflat_[chan_]",
              "        okc = rcv_c >= 0",
              "        order_d = np.argsort(rcv_c[okc], kind='stable')",
              "        src_sorted = chan_[okc][order_d]; dst_sorted = rcv_c[okc][order_d]",
              "        taken = np.zeros(H * W, bool)",
              "        for m0 in mouths:",
              "            if len(profiles) >= a.profiles:",
              "                break",
              "            if taken[m0]:",
              "                continue",
              "            path_ = [int(m0)]; c_ = int(m0)",
              "            while True:",
              "                lo_ = np.searchsorted(dst_sorted, c_, 'left'); hi_ = np.searchsorted(dst_sorted, c_, 'right')",
              "                if hi_ <= lo_:",
              "                    break",
              "                cand = src_sorted[lo_:hi_]",
              "                c_ = int(cand[np.argmax(accf_[cand])]); path_.append(c_)",
              "                if len(path_) > 20000:",
              "                    break",
              "            if len(path_) < 20:",
              "                continue",
              "            pa = np.asarray(path_[::-1])",
              "            taken[pa] = True",
              "            py_, px_ = np.divmod(pa, W)",
              "            dkm = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(py_) * gyy[py_[1:], px_[1:]], np.diff(px_) * gxx[py_[1:], px_[1:]]))])",
              "            zr_ = z[py_, px_]; zc_ = zc[py_, px_]",
              "            up_ = np.maximum.accumulate(zr_[::-1])[::-1]",
              "            rise = float(np.max(np.maximum(0.0, zr_[1:] - zr_[:-1]))) if zr_.size > 1 else 0.0",
              "            profiles.append(dict(mouth=[int(py_[-1]) + y0w, int(px_[-1]) + x0w], head=[int(py_[0]) + y0w, int(px_[0]) + x0w],",
              "                                 length_km=round(float(dkm[-1]), 1), q_mouth_m3s=round(float(qf_[pa[-1]]), 1), acc_mouth_km2=round(float(accf_[pa[-1]])),",
              "                                 head_m=round(float(zr_[0]), 1), mouth_m=round(float(zr_[-1]), 1),",
              "                                 conditioned_km=round(float(dkm[-1] * np.mean(zc_ - zr_ > 0.5)), 1), max_raw_rise_m=round(rise, 1),",
              "                                 lake_km=round(float(dkm[-1] * np.mean(lake[py_, px_])), 1)))",
              "            profiles[-1]['_arr'] = (dkm, zr_, zc_, lake[py_, px_], (sinks | (isinks if isinks is not None else sinks))[py_, px_])",
              "    rep = dict(producer=Path(__file__).name, slug=a.slug, date=str(date.today()), heights=a.heights, origin=[y0w, x0w],",
          ])))
R.append(("               agreement=agree, density=dens, strahler=by_order, grid_alignment=align, seams=seams,",
          "               agreement=agree, density=dens, strahler=by_order, grid_alignment=align, seams=seams,"
          + NL + "               long_profiles=[{k_: v_ for k_, v_ in pr.items() if k_ != '_arr'} for pr in profiles],"))
R.append(("    im.save(out / f\"{a.slug}_routing_qa.png\")" + NL,
          "    im.save(out / f\"{a.slug}_routing_qa.png\")" + NL
          + NL.join([
              "    if profiles:",
              "        pw, ph = 640, 230",
              "        cv_ = Image.new('RGB', (2 * pw + 30, ((len(profiles) + 1) // 2) * (ph + 10) + 40), (250, 250, 248)); dd_ = ImageDraw.Draw(cv_)",
              "        dd_.text((8, 8), f'long profiles {a.slug}: black = raw terrain, red = routing-conditioned surface, blue = lake surface, green = sanctioned sink', fill=(10, 10, 10))",
              "        for i_, pr in enumerate(profiles):",
              "            dkm, zr_, zc_, lk_, sk_ = pr['_arr']",
              "            ox_, oy_ = 10 + (i_ % 2) * (pw + 10), 34 + (i_ // 2) * (ph + 10)",
              "            dd_.rectangle([ox_, oy_, ox_ + pw, oy_ + ph], outline=(120, 120, 120), fill=(255, 255, 255))",
              "            zmax = max(float(np.max(zc_)), 10.0); zmin = min(float(np.min(zr_)), 0.0)",
              "            X = ox_ + 30 + (dkm / max(float(dkm[-1]), 1e-6)) * (pw - 40); Y = lambda v: oy_ + ph - 20 - (v - zmin) / (zmax - zmin) * (ph - 40)",
              "            for arr_, col_ in ((zc_, (210, 50, 40)), (zr_, (20, 20, 20))):",
              "                pts = list(zip(X.tolist(), [Y(v) for v in arr_]))",
              "                dd_.line(pts, fill=col_, width=1)",
              "            for j_ in np.nonzero(lk_)[0][::3]:",
              "                dd_.point((float(X[j_]), Y(float(zr_[j_]))), fill=(40, 90, 220))",
              "            for j_ in np.nonzero(sk_)[0]:",
              "                dd_.ellipse([float(X[j_]) - 3, Y(float(zr_[j_])) - 3, float(X[j_]) + 3, Y(float(zr_[j_])) + 3], outline=(0, 150, 0))",
              "            dd_.text((ox_ + 6, oy_ + 4), f\"#{i_ + 1} mouth y{pr['mouth'][0]} x{pr['mouth'][1]}: {pr['length_km']:.0f} km, Q {pr['q_mouth_m3s']:.0f} m3/s, head {pr['head_m']:.0f} m; conditioned {pr['conditioned_km']:.0f} km; max raw rise {pr['max_raw_rise_m']:.0f} m\", fill=(10, 10, 10))",
              "        cv_.save(out / f'{a.slug}_long_profiles.png')",
          ]) + NL))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "c1_terrain_routing_qa_v2.py"
assert not out.exists(), "REFUSED: v2 exists"
out.write_text(p, encoding="utf-8")
print("wrote", out)
