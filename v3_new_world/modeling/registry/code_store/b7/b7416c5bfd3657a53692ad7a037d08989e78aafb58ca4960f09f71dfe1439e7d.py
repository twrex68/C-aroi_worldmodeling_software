"""Patcher (S12, R94 / R95 / R98): l3_mountain_lem_v9 -> v10.
 (1) UPLAND REGIONS (Stage C v9 fields upl_type / upl_group / upl_mean / upl_peak): after the ranges and the R91 margins,
     each group is fitted to its target (fjord / lone-cluster: the mean; islands: the peak), the scale factors smoothed
     across groups, a soft knee under upl_peak (blocks/lem_v10_uplands.txt). Upland cells are left out of the hill and
     margin rescales.
 (2) LONE SUMMITS from Stage C v9's lone_target (the record summit, or the local fjord height in fjord regions, R94);
     the lone-identity gate checks against it.
 (3) LONG TILES CHECKPOINT: tiles of >= CHUNK_MIN_CELLS engine cells run in CHUNK_STEPS-step chunks, each followed by a
     partial checkpoint (z on the engine grid, steps done, the stop history); a crash resumes from the last chunk. The
     result equals an unbroken run up to float32 rounding at the chunk boundaries.
Null path: without the v9 fields the uplands step is skipped and lone targets fall back to the record summit."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v9.py").read_text(encoding="utf-8")
block = (Path(__file__).resolve().parent / "blocks" / "lem_v10_uplands.txt").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_mountain_lem_v9.py --',
              '"""' + NL + 'l3_mountain_lem_v10.py -- v9 + the UPLAND REGIONS fit (R94 fjord coasts, R95 lone clusters, R98 islands: mean /' + NL
              + 'peak targets, soft knee), lone summits from Stage C v9 lone_target, and chunked checkpoints for long tiles.' + NL + NL
              + 'l3_mountain_lem_v9.py --', 1)
R = []
# fields
R.append(('    accf = F["acc_crit_km2"][sw]; dmf = F["d_mult"][sw]' + NL,
          '    accf = F["acc_crit_km2"][sw]; dmf = F["d_mult"][sw]' + NL
          + '    upl = F["upl_type"][sw] if "upl_type" in F.files else None                      # v10: Stage C v9 upland regions' + NL
          + '    ugrp = F["upl_group"][sw] if upl is not None else None' + NL
          + '    umean = F["upl_mean"][sw] if upl is not None else None' + NL
          + '    upeak = F["upl_peak"][sw] if upl is not None else None' + NL
          + '    ltgt = F["lone_target"][sw] if "lone_target" in F.files else None' + NL))
# constants
R.append(('HILL_CLIP = (0.002, 5.0)', 'CHUNK_STEPS, CHUNK_MIN_CELLS = 50, 1500000   # v10: long tiles checkpoint every 50 steps' + NL + 'HILL_CLIP = (0.002, 5.0)'))
# the chunked grow helper, defined before the tile loop
R.append(('    for ti, tl in enumerate(tiles):' + NL,
          NL.join([
              "    def grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path):",
              "        '''v10: engine run; big tiles in CHUNK_STEPS chunks with a partial checkpoint after each chunk.'''",
              "        hist_ = []; done = 0; zc = z_in; stopped = None; rep_ = None",
              "        if part_path.exists():",
              "            pp = np.load(part_path)",
              "            if str(pp['sig']) == sig and pp['z'].shape == z_in.shape:",
              "                zc = pp['z']; done = int(pp['done']); hist_ = [float(v_) for v_ in pp['hist']]",
              "        chunk = CHUNK_STEPS if z_in.size >= CHUNK_MIN_CELLS else a.max_steps",
              "        while done < a.max_steps:",
              "            n_ = min(chunk, a.max_steps - done)",
              "            flag = [False]",
              "",
              "            def stop_(s, zz_, rec_, base=done):",
              "                hist_.append(rec_.get('crest_p99_m', 0.0))",
              "                if base + s < 20:",
              "                    return False",
              "                g_ = (hist_[-1] - hist_[-11]) / max(abs(hist_[-11]), 1.0) / 10.0",
              "                if g_ < 1e-3:",
              "                    flag[0] = True",
              "                    return True",
              "                return False",
              "            zc, rep_ = E5.erode(zc, geom=geom_, protect=prot_, outlets=outl_, params=dict(K=K_, D=D_, n_steps=n_, dt=a.dt),",
              "                                fill_mode='drain', uplift=U_, acc_crit_km2=acc_, stop=stop_, track_mask=track_)",
              "            done += int(rep_.get('lem', {}).get('steps_run') or n_)",
              "            if flag[0]:",
              "                stopped = done",
              "                break",
              "            if chunk < a.max_steps and done < a.max_steps:",
              "                np.savez(part_path, z=zc, done=done, hist=np.array(hist_), sig=sig)",
              "        rep_ = dict(rep_ or {}); rep_['lem'] = dict(steps_run=done, stopped_at=stopped)",
              "        rep_.setdefault('seconds_warm_step', None)",
              "        if part_path.exists():",
              "            part_path.unlink()",
              "        return zc, rep_",
              "",
              "    for ti, tl in enumerate(tiles):",
          ]) + NL))
# the three engine calls
R.append(("            ztc, rep = E5.erode(zs_c, geom=geom_c, protect=(~own_c).astype(np.uint8), outlets=ot_c," + NL
          + "                                params=dict(K=a.kalp * up(km[sl]), D=a.D * up(dmf[sl]), n_steps=a.max_steps, dt=a.dt)," + NL
          + "                                fill_mode='drain', uplift=a.u0 * np.where(own_c, up(u[sl]), 0.0)," + NL
          + "                                acc_crit_km2=a.acc_scale * up(accf[sl]), stop=stop, track_mask=own_c)" + NL,
          "            ztc, rep = grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, a.kalp * up(km[sl]), a.D * up(dmf[sl])," + NL
          + "                            a.u0 * np.where(own_c, up(u[sl]), 0.0), a.acc_scale * up(accf[sl]), own_c, work / f'tile_{ti:04d}_part.npz')" + NL))
R.append(("            ztc, rep = E5.erode(zs_c, geom=geom_c, protect=(~own_c).astype(np.uint8), outlets=ot_c," + NL
          + "                                params=dict(K=a.kalp * dn(km[sl]), D=a.D * dn(dmf[sl]), n_steps=a.max_steps, dt=a.dt)," + NL
          + "                                fill_mode=\"drain\", uplift=a.u0 * np.where(own_c, dn(u[sl]), 0.0)," + NL
          + "                                acc_crit_km2=a.acc_scale * dn(accf[sl]), stop=stop, track_mask=own_c)" + NL,
          "            ztc, rep = grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, a.kalp * dn(km[sl]), a.D * dn(dmf[sl])," + NL
          + "                            a.u0 * np.where(own_c, dn(u[sl]), 0.0), a.acc_scale * dn(accf[sl]), own_c, work / f'tile_{ti:04d}_part.npz')" + NL))
R.append(("            zt, rep = E5.erode(zs[sl], geom=geom, protect=pt.astype(np.uint8), outlets=ot," + NL
          + "                               params=dict(K=a.kalp * km[sl].astype(np.float64), D=(a.D * dmf[sl]).astype(np.float64)," + NL
          + "                                           n_steps=a.max_steps, dt=a.dt)," + NL
          + "                               fill_mode=\"drain\", uplift=a.u0 * u[sl].astype(np.float64)," + NL
          + "                               acc_crit_km2=(a.acc_scale * accf[sl]).astype(np.float64), stop=stop, track_mask=own)" + NL,
          "            zt, rep = grow(zs[sl], geom, pt.astype(np.uint8), ot, a.kalp * km[sl].astype(np.float64), (a.D * dmf[sl]).astype(np.float64)," + NL
          + "                           a.u0 * u[sl].astype(np.float64), (a.acc_scale * accf[sl]).astype(np.float64), own, work / f'tile_{ti:04d}_part.npz')" + NL))
# margins and hills skip upland cells
R.append(("    marg = dom & (cls == 11)" + NL, "    marg = dom & (cls == 11) & ((upl == 0) if upl is not None else True)" + NL))
R.append(("    lab_h, n_h = ndimage.label((cls == 6) & dom, np.ones((3, 3), bool))" + NL,
          "    lab_h, n_h = ndimage.label((cls == 6) & dom & ((upl == 0) if upl is not None else True), np.ones((3, 3), bool))" + NL))
# the uplands step before the lones
anchor = "    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))" + NL + "    lobj = ndimage.find_objects(lab_l)" + NL
R.append((anchor, block + anchor))
# lone target
R.append(("        top = float(z_rec[sll][m].max()); bl = float(zs[sll][m].min()); ach = float(zi[m].max())" + NL,
          "        top = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())   # v10: R94-raised summits" + NL
          + "        bl = float(zs[sll][m].min()); ach = float(zi[m].max())" + NL))
# gate against the lone target
R.append(("        bad = spread_km > 5.0 or abs(top - float(z_rec[sll][m].max())) > 1.0" + NL,
          "        tref = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())" + NL
          + "        bad = spread_km > 5.0 or abs(top - tref) > 1.0" + NL))
R.append(("hill_at_cap_share=g_hill_atc,", "hill_at_cap_share=g_hill_atc, uplands_v10=upl_report,"))
for a_, b_ in R:
    assert p.count(a_) == 1, (p.count(a_), a_[:90])
    p = p.replace(a_, b_, 1)
(S / "l3_mountain_lem_v10.py").write_text(p, encoding="utf-8"); print("v10 written")
