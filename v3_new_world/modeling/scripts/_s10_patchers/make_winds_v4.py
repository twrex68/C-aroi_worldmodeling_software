from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l5_winds_v3.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('c1_l5_winds_v3.py  --  F09/D02: the 2-D, 16-phase wind and stress field.',
  'c1_l5_winds_v4.py  --  F09/D02: the 2-D, 16-phase wind and stress field, WITH THE\n'
  'CIRCULATION\'S SEASONAL LAG (R70-9, author: "Consistent lag, full chain").\n\n'
  'v4 = v3 + ONE CHANGE. v3 tied the belt shift (15 sin Ls) and the land-sea thermal\n'
  'contrast (via the subsolar latitude) to INSTANTANEOUS insolation. The surface climate lags\n'
  'insolation by 107 Ed (land) to 140 Ed (ocean) on this planet, and on Earth the ITCZ and\n'
  'storm tracks follow the THERMAL equator, not the sun. v4 evaluates:\n'
  '  * the belt shift at the time t - LAG_CIRC, LAG_CIRC = the phase lag of the land/ocean-\n'
  '    blended zonal surface temperature at 15 deg (the thermal equator);\n'
  '  * the land-sea thermal contrast at t - LAG_LAND, LAG_LAND = the lag of the land column at 35.\n'
  'Both lags are DERIVED from the R69 seasonal EBM columns (air2d rec_*_phases, which do not\n'
  'depend on winds), not tuned. The true solar longitudes are still written; the lagged\n'
  '"circulation longitudes" are written alongside, for L6.\n')
R('GEN = RF / "l5_winds_20260922_v3"', 'GEN = RF / "l5_winds_20260922_v4"')
R('''    lams = phase_solar_longitudes()''', '''    lams = phase_solar_longitudes()
    # ---- v4: the derived lags ----------------------------------------------
    import cearoi_climate_loader_v1 as CL
    A2, a2m = CL.load("air2d", purpose="solve",
                      expect_keys=["rec_ocean_phases", "rec_land_phases", "lat_ebm", "land", "lat"])
    le_, ro_, rl_ = A2["lat_ebm"], A2["rec_ocean_phases"].astype(float), A2["rec_land_phases"].astype(float)
    h1 = lambda y: (-np.angle(np.fft.rfft(y)[1]) / (2 * np.pi)) % 1.0
    ref = h1(np.sin(lams))
    i15, i35 = int(np.argmin(np.abs(le_ - 15))), int(np.argmin(np.abs(le_ - 35)))
    fl15 = float(A2["land"][np.argmin(np.abs(A2["lat"] - 15.0))].mean())
    LAG_CIRC = (h1(fl15 * rl_[i15] + (1 - fl15) * ro_[i15]) - ref) % 1.0
    LAG_LAND = (h1(rl_[i35]) - ref) % 1.0
    print(f"v4 lags (derived, air2d {a2m['version']}): circulation {LAG_CIRC*YEAR_ED:.0f} Ed, "
          f"land thermal contrast {LAG_LAND*YEAR_ED:.0f} Ed")
    lam_fine = phase_solar_longitudes(3200)
    tf = (np.arange(3200) + 0.5) / 3200
    def ls_at(tfrac):
        return float(np.interp(tfrac % 1.0, tf, np.unwrap(lam_fine), period=1.0) % (2 * np.pi))
    tk = (np.arange(N_PHASE) + 0.5) / N_PHASE
    lam_circ = np.array([ls_at(t - LAG_CIRC) for t in tk])
    lam_land = np.array([ls_at(t - LAG_LAND) for t in tk])''')
R('''    for k, lam in enumerate(lams):
        subsolar = math.degrees(math.asin(math.sin(math.radians(TILT))
                                          * math.sin(lam)))
        shift = WIND["itcz_migration_deg"] * math.sin(lam)''', '''    for k, lam in enumerate(lams):
        # v4: the land-sea contrast follows the LAND's lagged season; the belts the thermal equator
        subsolar = math.degrees(math.asin(math.sin(math.radians(TILT))
                                          * math.sin(lam_land[k])))
        shift = WIND["itcz_migration_deg"] * math.sin(lam_circ[k])''')
R('''        GEN / "l5_winds_v3.npz",''', '''        GEN / "l5_winds_v4.npz",''')
R('''        solar_longitudes_rad=lams,
    )''', '''        solar_longitudes_rad=lams,
        circulation_longitudes_rad=lam_circ, land_season_longitudes_rad=lam_land,
        lag_circ_frac=np.float64(LAG_CIRC), lag_land_frac=np.float64(LAG_LAND),
    )''')
R('''        producer="c1_l5_winds_v3.py", date=str(date.today()),''', '''        producer="c1_l5_winds_v4.py", date=str(date.today()),
        v4_change=dict(lag_circ_Ed=LAG_CIRC * YEAR_ED, lag_land_Ed=LAG_LAND * YEAR_ED,
                       derived_from=a2m["version"], authority="R70-9"),''')
R('''    print(f"\\nwrote {GEN.name}/l5_winds_v3.npz")''', '''    print(f"\\nwrote {GEN.name}/l5_winds_v4.npz")''')
(D / "c1_l5_winds_v4.py").write_text(s, encoding="utf-8")
print("wrote c1_l5_winds_v4.py")
