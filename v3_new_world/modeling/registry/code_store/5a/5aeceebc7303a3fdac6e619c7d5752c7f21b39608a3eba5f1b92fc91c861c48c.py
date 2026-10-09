from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_climate_stage_freeze_v4.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('OUT_DEFAULT = RF / "climate_stage_freeze_20260922_v9.json"',
  'OUT_DEFAULT = RF / "climate_stage_freeze_20260922_v15.json"   # v5 of this script: R71-2 adopted baseline')
R('''        path=RF / "l5_winds_20260922_v4/l5_winds_v4.npz",
        producer="c1_l5_winds_v4.py", version="20260922_v4",
        status="approved", authority="R70-9 (author: consistent lag, full chain); v3 = R58-2",''',
  '''        path=RF / "l5_winds_20260922_v6/l5_winds_v6.npz",
        producer="c1_l5_winds_v6.py", version="20260922_v6",
        status="approved", authority="R71-2a (author: adopt lag and highs); v4 = R70-9, v3 = R58-2",''')
R('''        path=RF / "l4_ocean_20260922_v6_base/psi_annual.npz",
        producer="c1_l4_ocean_repointed_v6.py", version="20260922_v6_base",
        status="approved", authority="R63-5 (author confirmed v6 as baseline)",''',
  '''        path=RF / "l4_ocean_20260922_v7_exp_sth/psi_annual.npz",
        producer="c1_l4_ocean_repointed_v7.py (flat mode = v6 physics)", version="20260922_v7_exp_sth",
        status="approved", authority="R71-2a (on winds v6); v6_base = R63-5",''')
R('''        notes="net circumpolar +176.7 Sv; ACC gate 132.2 Sv at 345.2E. psi's "''',
  '''        notes="net circumpolar +259.0 Sv; ACC gate 144.3 Sv; subtropical gyres 123/107/85 N, "
              "127/84/72 S (R71-1; v6_base was 176.7 / 132.2). psi's "''')
R('COUPLED_GEN = os.environ.get("FREEZE_COUPLED", "l4_ocean_ebm_couple_20260922_v2_r69_star1002_gh1065")',
  'COUPLED_GEN = os.environ.get("FREEZE_COUPLED", "l4_ocean_ebm_couple_20260922_v3_r69_sth")')
R('AIR2D_GEN = os.environ.get("FREEZE_AIR2D", "l4_air2d_20260922_v3_r69")',
  'AIR2D_GEN = os.environ.get("FREEZE_AIR2D", "l4_air2d_20260922_v4_r69_sth")')
R('''        status="approved", authority="R69-4 (author: adopt + edit canon)",''',
  '''        status="approved", authority="R71-2a (lag + highs, NO upwelling); star/greenhouse R69-4",''')
R('''        producer="c1_l4_air2d_v3.py", version=AIR2D_GEN.replace("l4_air2d_", ""),''',
  '''        producer=("c1_l4_air2d_v4.py" if "_v4_" in AIR2D_GEN else "c1_l4_air2d_v3.py"),
        version=AIR2D_GEN.replace("l4_air2d_", ""),''')
R('''    # --- libraries whose behaviour the results depend on --------------------''',
  '''    dict(
        name="precip",
        path=RF / "l6_precip_20260922_v8_sth/l6_precip_v1.npz",
        producer="c1_l6_precip_v8.py", version="20260922_v8_sth",
        status="approved", authority="R71-2a",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        phase_times=dict(n_phases=16, phase_length_Ed=38.75, origin="perihelion", basis="R51-2"),
        units=dict(P_rate_phases="mm per 360 Earth days (Koppen basis, Earth-analog RATE)",
                   P_cearoi_year="mm per 620-Ed year", f_lake="freshwater fraction"),
        notes="F07 rescale REMOVED; storm track 1/2 ITCZ; lagged circulation; slopes 100 km; "
              "smoothed monsoon reference; land rate 775 mm / 360 Ed (Earth ~789)",
    ),
    dict(
        name="koppen",
        path=RF / "l7_koppen_20260922_v3_sth/l7_koppen_v1.npz",
        producer="c1_l7_koppen_v3.py", version="20260922_v3_sth",
        status="approved", authority="R71-2a, R71-2c (desert 4.7% accepted)",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        units=dict(code="int class id (see legend JSON)", T_windows="C", P30_windows="mm per 30 Ed"),
        notes="R51-2 calendar 20 x 30 Ed + 20 Ed; freshwater excluded; A 8.8 B 26.5 C 21.9 D 39.9 E 3.0",
    ),
    # --- libraries whose behaviour the results depend on --------------------''')
R('''    dict(name="solver_l4", path=SCRIPTS / "c1_l4_ocean_repointed_v6.py",  # production solver (R67-2: flat bottom)
         producer="-", version="v6", status="candidate",''',
  '''    dict(name="solver_l4", path=SCRIPTS / "c1_l4_ocean_repointed_v7.py",  # production: v7 --topo flat (R67-2)
         producer="-", version="v7", status="candidate",''')
(D / "c1_climate_stage_freeze_v5.py").write_text(s, encoding="utf-8")
print("wrote c1_climate_stage_freeze_v5.py")
