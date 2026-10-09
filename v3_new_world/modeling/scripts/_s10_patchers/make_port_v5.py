import io, os, shutil, ast
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
src = 'v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v4.py'
dst = 'v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v5.py'
shutil.copy(src, dst)
s = io.open(dst, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:80]
    s = s.replace(old, new, count)

# ---------- header ----------
rep('"""L4 ocean \u2014 the v20 solver RE-POINTED at the new map, v4 (ADQ-36).',
    '"""L4 ocean \u2014 the v20 solver RE-POINTED at the new map, v5 (ADQ-36; hold RELEASED R62).\n\n'
    'v5 (R62) adds, before the first run: the F01 DIAGNOSTICS the audit found missing\n'
    '(solve residual, per-island residuals, a physically defined ACC section, gyre\n'
    'transports as delta-psi along zonal ocean segments); consumption of the D03\n'
    'fraction-aware physics mask for the wet/dry test; passage contracts routed\n'
    'through the F08 loader; a --rb-scale lever for the R51-4 (a) friction\n'
    'sensitivity; and report metadata rewritten to match what the file does.')

# ---------- GEN parameterized ----------
rep('GEN = RF / "l4_ocean_repointed_20260922_v4"',
    'GEN_ROOT = RF  # per-variant dirs: l4_ocean_20260922_v5_<tag>')

# ---------- main signature + GEN ----------
rep('def main(run):', 'def main(run, rb_scale=1.0, tag="base"):\n    GEN = GEN_ROOT / f"l4_ocean_20260922_v5_{tag}"')

# ---------- physics mask replaces the dilated threshold ----------
rep('''    land = down(land_f) > 0.5
    H_m = np.clip(-down(bath_f), H_MIN, H_MAX)
    ocean = ~land''',
'''    # ---- D03 (R62): the wet/dry test comes from the FRACTION-AWARE mask ----
    # The dilated stitch marks a cell land if ANY native pixel in it is land,
    # which narrows every strait and channel the ocean sees. The physics mask
    # (R61) carries true dry + freshwater fractions from the native sheets.
    # South cap: its measured land fraction 0.99022 (D04), north cap ocean.
    pm, pm_meta = CL.load("physics_mask", purpose="solve",
                          expect_keys=["f_dry", "f_lake"])
    print(f"  F08 mask   {pm_meta['version']} [{pm_meta['status']}] "
          f"{pm_meta['sha256'][:12]}")
    f_land_w = (pm["f_dry"] + pm["f_lake"]).astype(np.float32)
    f_land_f = to_full_sphere(f_land_w, 0.0, 0.99022)
    land_dilated = down(land_f) > 0.5            # kept ONLY for the report
    land = down(f_land_f) > 0.5
    H_m = np.clip(-down(bath_f), H_MIN, H_MAX)
    ocean = ~land
    mask_note = dict(
        land_frac_dilated=round(float(land_dilated.mean()), 4),
        land_frac_physics=round(float(land.mean()), 4))
    print(f"  wet/dry: land fraction {mask_note['land_frac_dilated']:.4f} "
          f"(dilated stitch) -> {mask_note['land_frac_physics']:.4f} "
          f"(physics mask)")''')

# ---------- passage contracts through the loader ----------
rep('    for _c in PASSAGES.load_contracts(FACE):',
    '    _pc, _pc_meta = CL.load("passage_contracts", purpose="solve")\n'
    '    FACE_PATH = PROJECT / _pc_meta["path"]\n'
    '    for _c in PASSAGES.load_contracts(FACE_PATH):')
rep('    face_contracts = json.loads(FACE.read_text(encoding="utf-8")).get(',
    '    face_contracts = json.loads(FACE_PATH.read_text(encoding="utf-8")).get(')

# ---------- friction lever ----------
rep('    r_field = R_B / H_m + R_EDDY + R_CHAN * w_fd[:, None]',
    '    R_B_eff = R_B * rb_scale                    # R51-4 (a) lever\n'
    '    print(f"  friction   R_B = {R_B} x {rb_scale} = {R_B_eff:.3e}  [{tag}]")\n'
    '    r_field = R_B_eff / H_m + R_EDDY + R_CHAN * w_fd[:, None]')

# ---------- diagnostics + report ----------
old_tail = s[s.index('    v = spsolve(A.tocsc(), rhs)'):s.index('if __name__ == "__main__":')]
new_tail = '''    v = spsolve(A.tocsc(), rhs)
    t_solve = time.time() - t0

    # ================= F01 DIAGNOSTICS (R62): a psi range is not a result ====
    finite = bool(np.all(np.isfinite(v)))
    resid = A @ v - rhs
    rel_resid = float(np.linalg.norm(resid) / max(np.linalg.norm(rhs), 1e-300))
    isl_rows = np.arange(n_oc, N)
    isl_resid = (float(np.max(np.abs(resid[isl_rows]))
                       / max(np.max(np.abs(rhs[isl_rows])), 1e-300))
                 if len(isl_rows) else 0.0)
    print(f"  solve: finite={finite}  relative residual {rel_resid:.2e}  "
          f"max island-row residual {isl_resid:.2e}")

    psi = np.zeros((MR, MC))
    psi[usable] = v[:n_oc]
    for kk in islands:
        psi[lab == kk] = v[n_oc + isl_index[kk]]
    lon_s = np.arange(MC) * 360.0 / MC

    # ---- ACC: meridional sections from the gauge (south cap, psi = 0) north
    # through ocean to the first SIGNIFICANT landmass. Transport through the
    # section = psi(that landmass) - 0. R47 located the southern gate near
    # 339 E (~1,480 km), so sections are taken across 329-349 E and the
    # MINIMUM |transport| over them is the gate throughput.
    def acc_section(c):
        col = lab[:, c]
        i = MR - 1
        while i >= 0 and (col[i] == GAUGE or not ocean[i, c]) and col[i] != 0:
            i -= 1
        while i >= 0 and col[i] == GAUGE:
            i -= 1
        i_south = i
        while i >= 0 and ocean[i, c]:
            i -= 1
        if i < 0:
            return None
        k = lab[i, c]
        if k in isl_index:
            return dict(lon=round(float(lon_s[c]), 2),
                        south_ocean_lat=round(float(LATm[i_south]), 2),
                        north_land_lat=round(float(LATm[i]), 2),
                        bounding_land=int(k),
                        transport_Sv=round(float(v[n_oc + isl_index[k]] / SV), 2),
                        width_km=round((i_south - i) * dy / 1000.0, 0))
        return dict(lon=round(float(lon_s[c]), 2), bounding_land=int(k),
                    transport_Sv=0.0, note="bounded by a sub-floor landmass "
                    "(pinned psi=0, legacy MIN_ISLAND_CELLS behaviour)")
    gate_cols = [c for c in range(MC) if 329.0 <= lon_s[c] <= 349.0]
    acc_secs = [x for x in (acc_section(c) for c in gate_cols) if x]
    real = [x for x in acc_secs if "note" not in x]
    acc_gate = min(real, key=lambda x: abs(x["transport_Sv"])) if real else None
    if acc_gate:
        print(f"  ACC gate (329-349E, min |transport|): "
              f"{acc_gate['transport_Sv']:+.1f} Sv at {acc_gate['lon']:.1f}E, "
              f"channel ~{acc_gate['width_km']:.0f} km")

    # ---- gyres: flow across a zonal ocean segment = delta-psi along it, so
    # max(psi) - min(psi) along each contiguous zonal ocean run is the
    # meridional (Sverdrup) transport that segment carries.
    def zonal_segments(i):
        row = ocean[i]
        if row.all():
            return [np.arange(MC)]
        start = int(np.argmin(row))           # begin on land so runs don't wrap
        order = (np.arange(MC) + start) % MC
        segs, cur = [], []
        for c in order:
            if row[c]:
                cur.append(c)
            elif cur:
                segs.append(np.array(cur)); cur = []
        if cur:
            segs.append(np.array(cur))
        return segs
    BANDS = {"N_subpolar": (45, 65), "N_subtropical": (15, 40),
             "S_subtropical": (-40, -15), "S_subpolar": (-65, -45)}
    gyres = {}
    for name, (la0, la1) in BANDS.items():
        rows = [i for i in range(MR) if la0 <= LATm[i] <= la1]
        best = []
        for i in rows:
            for seg in zonal_segments(i):
                if len(seg) < 8:
                    continue
                p = psi[i, seg]
                tr = float((p.max() - p.min()) / SV)
                best.append((tr, float(LATm[i]), float(lon_s[seg[0]]),
                             float(lon_s[seg[-1]])))
        best.sort(reverse=True)
        # one entry per basin: drop segments whose longitude span overlaps a
        # stronger one already kept
        kept = []
        for b in best:
            if all(not (b[2] <= k[3] and k[2] <= b[3]) for k in kept):
                kept.append(b)
            if len(kept) == 4:
                break
        gyres[name] = [dict(transport_Sv=round(t, 1), lat=round(la, 1),
                            lon_from=round(l0, 1), lon_to=round(l1, 1))
                       for t, la, l0, l1 in kept]
        print(f"  {name:14s} " + "  ".join(
            f"{g['transport_Sv']:.0f} Sv @{g['lat']:+.0f} ({g['lon_from']:.0f}-"
            f"{g['lon_to']:.0f}E)" for g in gyres[name]))

    out = {"producer": "c1_l4_ocean_repointed_v5.py", "date": str(date.today()),
           "variant": tag, "rb_scale": rb_scale,
           "ported_from": "modeling/cearoi_model/scripts/l4_ocean_v20_islands.py",
           "grid": [MR, MC], "n_islands": len(islands), "n_unknowns": int(N),
           "solve_seconds": round(t_solve, 1),
           "constants": {"R_B": R_B, "R_B_effective": R_B * rb_scale,
                         "R_EDDY": R_EDDY, "R_CHAN": R_CHAN,
                         "K_FD": K_FD, "N_FD": N_FD},
           "inputs": {"bed": "bed v7 (R56)", "winds": "winds v3 (R58)",
                      "mask": "physics mask v1 (R61)",
                      "passages": "contracts APPLIED (R59)"},
           "mask": mask_note,
           "diagnostics": {"finite": finite, "relative_residual": rel_resid,
                           "max_island_row_residual": isl_resid},
           "acc_gate": acc_gate, "acc_sections": acc_secs,
           "gyres_by_band": gyres,
           "psi_range_Sv": [round(float(psi[usable].min() / SV), 1),
                            round(float(psi[usable].max() / SV), 1)],
           "legacy_benchmark": "WITHDRAWN (R57-2) - ACC 210 / gyres 102,68,137 "
                               "may NOT be used to validate this result",
           "passages_applied": passage_log,
           "input_graph": CL.provenance(),
           "schema": {"psi": "m3/s, barotropic transport streamfunction",
                      "psi_full": "alias of psi for l4_thermocline_v20",
                      "grid": f"{MR}x{MC} full sphere -90..+90",
                      "units": "SI", "producer_version": 5},
           "known_open": ["F05 no f/H topographic steering - cannot test the "
                          "ridge isobath mechanism",
                          "sub-floor landmasses (<40 cells) are pinned psi=0 "
                          "with the gauge (legacy behaviour)",
                          "resolution sensitivity not yet run"]}
    np.savez_compressed(GEN / "psi_annual.npz",
                        psi=psi.astype(np.float32),
                        psi_full=psi.astype(np.float32),
                        land=land, H_m=H_m.astype(np.float32), lat=LATm)
    (GEN / "report.json").write_text(json.dumps(out, indent=1,
                                                ensure_ascii=False),
                                     encoding="utf-8")
    print(f"psi {psi[usable].min()/SV:+.0f}..{psi[usable].max()/SV:+.0f} Sv "
          f"in {time.time()-t0:.0f}s -> {GEN.name}")


'''
s = s.replace(old_tail, new_tail, 1)

rep('''    ap.add_argument("--run", action="store_true",
                    help="actually solve (ADQ-36 held this back)")
    main(ap.parse_args().run)''',
'''    ap.add_argument("--run", action="store_true",
                    help="actually solve (hold released at R62)")
    ap.add_argument("--rb-scale", type=float, default=1.0,
                    help="R51-4 (a) friction sensitivity: multiply R_B")
    ap.add_argument("--tag", default="base")
    a = ap.parse_args()
    main(a.run, a.rb_scale, a.tag)''')

# GEN existence check now references the local GEN -- already `if GEN.exists()`
io.open(dst, 'w', encoding='utf-8').write(s)
ast.parse(s)
print("port v5 written and parses")
print("remaining FACE refs:", s.count("FACE)"), s.count("FACE."))
