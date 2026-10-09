from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l5_winds_v5.py").read_text(encoding="utf-8")
reps = [
    ('c1_l5_winds_v5.py  --  v4 + OCEANIC SUBTROPICAL ANTICYCLONES',
     'c1_l5_winds_v6.py  --  v5 with the subtropical-high AMPLITUDE ANCHORED TO EARTH (v5 realized only\n'
     '~150-210 Pa of interior-to-coast contrast): the unit-amplitude annual pattern is measured and\n'
     'scaled so that the mean pressure contrast between subtropical (15-35 deg) basin interiors and\n'
     'eastern-boundary coasts is CONTRAST_PA = 800 Pa -- the annual-mean Earth analog (Pacific High\n'
     '~1020-1025 hPa vs the California coast ~1013-1015). An Earth pressure observation, not a\n'
     'climate target.\n\n'
     'c1_l5_winds_v5.py  --  v4 + OCEANIC SUBTROPICAL ANTICYCLONES'),
    ('GEN = RF / "l5_winds_20260922_v5"', 'GEN = RF / "l5_winds_20260922_v6"\nCONTRAST_PA = 800.0'),
    ('''    PH_rec = np.zeros((N_PHASE, H, W))''', '''    PH_rec = np.zeros((N_PHASE, H, W))
    # ---- v6: anchor the realized contrast to Earth ---------------------------
    unit = np.exp(-((np.abs(LA) - STH["phi_deg"]) / STH["sig_deg"]) ** 2) * O_anom
    unit = unit - unit.mean(axis=1, keepdims=True)
    eastland = np.zeros_like(land); westland = np.zeros_like(land)
    for kk_ in range(1, 4):
        eastland |= np.roll(land, -kk_, 1); westland |= np.roll(land, kk_, 1)
    sub = (np.abs(LA) >= 15) & (np.abs(LA) < 35) & ~land
    eb = sub & eastland & ~westland
    interior = sub & ~eastland & ~westland
    c_unit = float(unit[interior].mean() - unit[eb].mean())
    STH["amp_Pa"] = CONTRAST_PA / max(c_unit, 1e-9)
    print(f"v6: unit-pattern interior-to-eastern-coast contrast {c_unit:.3f} -> amplitude "
          f"{STH['amp_Pa']:.0f} Pa for a realized {CONTRAST_PA:.0f} Pa")'''),
    ('''        GEN / "l5_winds_v5.npz",''', '''        GEN / "l5_winds_v6.npz",'''),
    ('''        producer="c1_l5_winds_v5.py", date=str(date.today()),''',
     '''        producer="c1_l5_winds_v6.py", date=str(date.today()), contrast_Pa=CONTRAST_PA,'''),
    ('/l5_winds_v5.npz")', '/l5_winds_v6.npz")'),
]
for a, b in reps:
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)
(D / "c1_l5_winds_v6.py").write_text(s, encoding="utf-8")
print("wrote c1_l5_winds_v6.py")
