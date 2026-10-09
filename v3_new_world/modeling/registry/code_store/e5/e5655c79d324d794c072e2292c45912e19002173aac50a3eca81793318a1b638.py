from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l8_route_sheet_v5.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l8_route_sheet_v5.py -- v4 + RESERVOIRS AS NODES.',
  '"""\nc1_l8_route_sheet_v6.py -- v5 + R75-1 SEEDED MEANDER NOISE and R75-3 AUTHOR-SUSTAINED LAKES.\n'
  '  * Physical reservoirs (depressions >= 100 km2, ruled lakes) are identified on the UN-NOISED\n'
  '    conditioned copy, exactly as v5. Then seeded smooth noise (cearoi_seeds_v1, project seed\n'
  '    20260918; octaves 6/15/40 km, weights .25/.5/.25) is added to a SECOND copy, outside\n'
  '    reservoirs (+3 px), lakes, ports, rings and burned courses. Its amplitude is scaled to the local\n'
  '    regional gradient (A = 0.5 x g x 15 km, capped at 25 m), so it diverts flow without reversing\n'
  '    it. Directions come from the noised flood. Every pointer still goes to an earlier-visited pixel,\n'
  '    so the network is acyclic. Noise pits are passed through, never reservoirs: noise creates no\n'
  '    lakes and no endorheic basins.\n'
  '  * AUTHOR_SUSTAINED ruled lakes (R75-3: ela_tarem lake 2) report their deficit as a declared\n'
  '    spring/aquifer inflow, not a flag.\n'
  '  * Diagnostic: reach sinuosity (100-km reaches) along the 10 largest rivers (R26 target 1.15-1.24).\n'
  '  Approved heights are never modified.\n\n'
  'c1_l8_route_sheet_v5.py -- v4 + RESERVOIRS AS NODES.')
R('GEN = RF / f"l8_routing_20260923_v5_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v6_{a.tag}"')
R('A_SIG_KM2 = 100.0', 'A_SIG_KM2 = 100.0\nSEED = 20260918                                   # project seed (l3_heights_v13_v1)\n'
  'NOISE_OCT_KM = ((6.0, 0.25), (15.0, 0.5), (40.0, 0.25))\nNOISE_C, NOISE_L_KM, NOISE_CAP_M = 0.5, 15.0, 25.0\n'
  'AUTHOR_SUSTAINED = {("ela_tarem", 2): "R75-3: freshwater; spring/aquifer-fed inflow declared"}')
R('import cearoi_route_v2 as RT', 'import cearoi_route_v2 as RT\nimport cearoi_seeds_v1 as SS')
# ---- noised second flood, inserted after labf = lab.ravel()
R('''    labf = lab.ravel()
    nres = ndep''', '''    labf = lab.ravel()
    nres = ndep

    # ---- R75-1: seeded meander noise on a SECOND routing copy ------------------------------
    t = time.time()
    km_px = 0.5 * (dyk + dxk)
    zs_ = ndimage.gaussian_filter(np.where(land, zc, 0.0).astype(np.float32), sigma=max(1.0, 15.0 / km_px))
    gy_, gx_ = np.gradient(zs_, dyk, dxk)
    g_ = np.hypot(gy_, gx_)                                     # m/km, regional
    amp = np.minimum(NOISE_C * g_ * NOISE_L_KM, NOISE_CAP_M).astype(np.float32)
    nz = np.zeros((Hh, Ww), np.float32)
    for ok_km, wgt in NOISE_OCT_KM:
        wn = SS.rng(SEED, a.slug, "l8_meander", int(ok_km)).standard_normal((Hh, Ww)).astype(np.float32)
        f_ = ndimage.gaussian_filter(wn, sigma=max(1.0, ok_km / km_px))
        nz += wgt * f_ / max(float(f_.std()), 1e-9)
    excl = (lab > 0) | (lake > 0) | ring_block | port_zone | course_px
    excl = ndimage.binary_dilation(excl, iterations=3)
    mask_n = land & ~excl
    zc_n = zc.copy()
    zc_n[mask_n] += (amp * nz)[mask_n]
    F2, parent2, order_n, seen2 = RT.priority_flood(zc_n, land, outl, ring_block, lake > 0)
    rank = np.full(Hh * Ww, -1, np.int64)
    rank[order_n] = np.arange(order_n.size)
    rcv = RT.receivers(F2, parent2, land, outl, dyk, dxk)
    noise_stats = dict(px_noised=int(mask_n.sum()), amp_p50_m=float(np.median(amp[mask_n])) if mask_n.any() else 0.0,
                       amp_p99_m=float(np.percentile(amp[mask_n], 99)) if mask_n.any() else 0.0,
                       octaves_km=NOISE_OCT_KM, c=NOISE_C, L_km=NOISE_L_KM, cap_m=NOISE_CAP_M, seed=SEED,
                       seed_keys=[a.slug, "l8_meander", "<octave km>"], seed_schema=SS.SEED_SCHEMA)
    print(f"  R75-1 meander noise: {noise_stats['px_noised']:,} px, amplitude p50 {noise_stats['amp_p50_m']:.1f} m / "
          f"p99 {noise_stats['amp_p99_m']:.1f} m; noised flood + receivers in {time.time()-t:.0f} s")''')
# ---- R75-3 in the lakes table and the print
R('''                                  deficit_km3=round(float(deficit[r_]) / 1e9, 3), FLAG=bool(deficit[r_] > 0)))''',
  '''                                  deficit_km3=round(float(deficit[r_]) / 1e9, 3),
                                  author_sustained=AUTHOR_SUSTAINED.get((a.slug, res_lakes[r_][0])) if deficit[r_] > 0 else None,
                                  FLAG=bool(deficit[r_] > 0) and (a.slug, res_lakes[r_][0]) not in AUTHOR_SUSTAINED))''')
R('''              f"outflow {lt['outflow_m3s']} m3/s{'  ** DEFICIT FLAG **' if lt['FLAG'] else ''}")''',
  '''              f"outflow {lt['outflow_m3s']} m3/s{'  ** DEFICIT FLAG **' if lt['FLAG'] else ''}"
              f"{('  [author-sustained inflow ' + str(lt['deficit_km3']) + ' km3/yr: ' + lt['author_sustained'] + ']') if lt['author_sustained'] else ''}")''')
# ---- sinuosity diagnostic before the report
R('''    runoff_mm_yr = run_px.sum(1)''', '''    # reach sinuosity along the 10 largest rivers (100-km reaches, main stem = max-Q donor)
    qd = Qann.astype(np.float64)
    donors = np.nonzero(land_f & (rcv >= 0))[0]
    donors = donors[np.argsort(qd[donors], kind="stable")]
    best = np.full(Nf, -1, np.int64)
    best[rcv[donors]] = donors
    sins = []
    for m_ in top[:10]:
        path = [int(m_)]
        while best[path[-1]] >= 0 and len(path) < 200000 and qd[best[path[-1]]] >= RIVER_Q:
            path.append(int(best[path[-1]]))
        py_, px_ = np.array(path) // Ww, np.array(path) % Ww
        stepk = np.hypot(np.diff(py_) * dyk, np.diff(px_) * dxk)
        cum = np.r_[0, np.cumsum(stepk)]
        k0 = 0
        while k0 < len(cum) - 1:
            k1 = int(np.searchsorted(cum, cum[k0] + 100.0))
            if k1 >= len(cum):
                break
            chord = np.hypot((py_[k1] - py_[k0]) * dyk, (px_[k1] - px_[k0]) * dxk)
            if chord > 1.0:
                sins.append((cum[k1] - cum[k0]) / chord)
            k0 = k1
    sin_stats = dict(reaches=len(sins), p25=float(np.percentile(sins, 25)) if sins else None,
                     p50=float(np.median(sins)) if sins else None, p75=float(np.percentile(sins, 75)) if sins else None,
                     target="R26 ~1.15-1.24")
    if sins:
        print(f"  main-stem reach sinuosity (100 km, 10 largest rivers): p25 {sin_stats['p25']:.3f}  p50 {sin_stats['p50']:.3f}  "
              f"p75 {sin_stats['p75']:.3f}  ({len(sins)} reaches; R26 target ~1.15-1.24)")
    runoff_mm_yr = run_px.sum(1)''')
R('''               ruled_lakes=lakes_tab, rivers_top=rivers, runtime_s=round(time.time() - T0))''',
  '''               ruled_lakes=lakes_tab, rivers_top=rivers, meander_noise=noise_stats, sinuosity=sin_stats,
               runtime_s=round(time.time() - T0))''')
(D / "c1_l8_route_sheet_v6.py").write_text(s, encoding="utf-8")
print("wrote c1_l8_route_sheet_v6.py")
