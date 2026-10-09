"""make_route_v16.py -- build c1_l8_route_sheet_v16.py from v15 (exact-match replacement): R81 lever D, --lake-storage."""
from pathlib import Path

D = Path(__file__).resolve().parents[1]
dst = D / "c1_l8_route_sheet_v16.py"
assert not dst.exists()
s = (D / "c1_l8_route_sheet_v15.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


i = s.index('"""') + 3
s = s[:i] + """c1_l8_route_sheet_v16.py -- v15 + R81 LEVER D, --lake-storage: every SPILLING reservoir's per-phase outflow is
level-pool routed (cearoi_route_v3.accumulate_phases_storage: S = A h, weir Q = 1.7 w h^1.5, w = W_COEF Qbar^0.5,
periodic steady state) instead of v15's pass-through with deficit carry. A = the reservoir's open-water area at spill
level (the same pixels whose evaporation is its loss). Annual decisions, masses and every other step are unchanged;
without --lake-storage it is v15 (null regression). Earth anchor: cearoi_route_v3.earth_anchor_level_pool (Ladoga-Neva).

""" + s[i:]
R("import cearoi_route_v2 as RT", "import cearoi_route_v3 as RT                      # v16: v2 + level-pool storage (v2 paths unchanged)")
R('    GEN = RF / f"l8_routing_20260923_v15_{a.tag}"', '    GEN = RF / f"l8_routing_20260924_v16_{a.tag}"')
R('''    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])''',
  '''    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--lake-storage", action="store_true", help="R81 lever D: level-pool routing at spilling lakes")
    ap.add_argument("--w-coef", type=float, default=RT.W_COEF, help="outlet width coefficient (w = c Qbar^0.5)")''')
R('''    res_loss = res_loss_ph.sum(1)''', '''    res_loss = res_loss_ph.sum(1)
    res_area_m2 = np.bincount(resid_px[in_wat], weights=area[in_wat] * 1e6, minlength=nres)[:nres].astype(np.float64)''')
R('''    acc = RT.accumulate_phases(order2, rcv, local_ph, res_of_exit2, res_loss_ph, res_spill)''',
  '''    storage_rep = None
    if a.lake_storage:                                      # v16: R81 lever D
        acc, sdiag = RT.accumulate_phases_storage(order2, rcv, local_ph, res_of_exit2, res_loss_ph, res_spill, res_area_m2,
                                                  H.PHASE_D * 86400.0, a.w_coef, RT.C_WEIR, RT.NSUB, RT.MAX_YEARS, RT.TOL)
        rs = np.nonzero(res_spill & (sdiag[:, 0] > 0))[0]
        storage_rep = dict(w_coef=a.w_coef, c_weir=RT.C_WEIR, nsub=RT.NSUB, routed=int(rs.size),
                           years_max=int(sdiag[rs, 0].max()) if rs.size else 0,
                           unconverged=int((sdiag[rs, 0] >= RT.MAX_YEARS).sum()) if rs.size else 0,
                           closure_residual_max=float(np.abs(sdiag[rs, 1]).max()) if rs.size else 0.0,
                           level_range_m_p50=float(np.median(sdiag[rs, 3])) if rs.size else 0.0,
                           level_range_m_max=float(sdiag[rs, 3].max()) if rs.size else 0.0,
                           earth_anchor=RT.earth_anchor_level_pool())
        print(f"  LEVER D: level-pool routed {rs.size:,} spilling reservoirs (w_coef {a.w_coef}); spin-up years max "
              f"{storage_rep['years_max']}, unconverged {storage_rep['unconverged']}; closure residual max "
              f"{storage_rep['closure_residual_max']:.1e}; level range p50 {storage_rep['level_range_m_p50']:.2f} m, "
              f"max {storage_rep['level_range_m_max']:.2f} m")
    else:
        acc = RT.accumulate_phases(order2, rcv, local_ph, res_of_exit2, res_loss_ph, res_spill)''')
R('''    rep = dict(producer=Path(__file__).name, date=str(date.today()), slug=a.slug, tag=a.tag,''',
  '''    rep = dict(producer=Path(__file__).name, date=str(date.today()), slug=a.slug, tag=a.tag, lake_storage=storage_rep,''')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name)
