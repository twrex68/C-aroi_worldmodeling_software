from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_climate_stage_freeze_v5.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('OUT_DEFAULT = RF / "climate_stage_freeze_20260922_v15.json"   # v5 of this script: R71-2 adopted baseline',
  'OUT_DEFAULT = RF / "climate_stage_freeze_20260922_v16.json"   # v6 of this script: R72 M0 release lock')
R('''    # --- libraries whose behaviour the results depend on --------------------''',
  '''    # --- R72 (M0): what v15 missed ------------------------------------------
    dict(
        name="thermal_core",
        path=RF / "l4_thermal_core_20260922_v3_sth/thermal_core_v1.npz",
        producer="c1_l4_thermal_core_v3.py", version="20260922_v3_sth",
        status="approved", authority="R71-2a (adopted); absent from v15 (R72 correction)",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        units=dict(u="m/s layer velocity", v="m/s", h="m thermocline", SST="C"),
        notes="read by the coupling by DIRECT PATH (--core); u, v, h derived from the R55 profile "
              "and HELD under R69 (declared)",
    ),
    dict(
        name="lag_seed_air2d",
        path=RF / "l4_air2d_20260922_v3_r69_w4/air2d_v1.npz",
        producer="c1_l4_air2d_v3.py", version="20260922_v3_r69_w4",
        status="approved", authority="R70-9 / R71-2a: the historical input winds v6 derived its lag from",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        units=dict(rec_ocean_phases="C", rec_land_phases="C"),
        notes="winds v6 lag = 123.889 Ed (circulation) / 107.609 Ed (land) from this file's EBM "
              "columns; pass it explicitly for exact replay (the default freeze no longer selects it)",
    ),
    # --- libraries whose behaviour the results depend on --------------------''')
R('''def main():''', '''def _code_closure_entries():
    """R72: every local source file of the R71 chain producers (from the release dossier)."""
    import json as _j
    dp = PROJECT / "v3_new_world/modeling/releases/R71/dossier.json"
    if not dp.exists():
        raise SystemExit("REFUSED: run c1_release_dossier_r71_v1.py first (the dossier defines the closure)")
    have = {Path(g["path"]).name for g in GRAPH}
    out = []
    for c in _j.loads(dp.read_text(encoding="utf-8"))["code_closure"]:
        f = Path(c["file"]).name
        if f in have:
            continue
        out.append(dict(name="code_" + f.replace(".py", ""), path=SCRIPTS / f, producer="-",
                        version=f.replace(".py", "").split("_")[-1], status="validated",
                        notes="R72 code-closure member of the R71 release (see releases/R71/dossier.json)"))
    return out


def main():
    GRAPH.extend(_code_closure_entries())''')
(D / "c1_climate_stage_freeze_v6.py").write_text(s, encoding="utf-8")
print("wrote c1_climate_stage_freeze_v6.py")
