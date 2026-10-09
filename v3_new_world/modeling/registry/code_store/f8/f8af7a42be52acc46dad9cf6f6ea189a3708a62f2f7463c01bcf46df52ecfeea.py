from pathlib import Path

P = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
p = P / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
t = p.read_text(encoding="utf-8")
assert "entry 55" not in t
t = t.rstrip("\n") + """
- **Author, 2026-09-23 (entry 55):** on the lever-C method, *"Seasonal only (Recommended)"*. The L8 snow anomaly goes
  around the calibrated ramp with the annual absorbed shortwave held, so the R71-2 calibration stands. The full energy
  effect (land −3.5 °C on the column, global −0.77 °C) is deferred to the tuning pass.
  - Scope: `l4_snow_albedo_scope_20260924_v1_p2b`.
"""
p.write_text(t + "\n", encoding="utf-8")
p = P / "AUTHOR_RULINGS_2026-09-23_R81.md"
t = p.read_text(encoding="utf-8")
assert "## Lever C" not in t
t = t.rstrip("\n") + """

## Lever C method (author, entry 55: "Seasonal only")

- **Finding:** the annual EBM's ice ramp (planetary albedo 0.29 → 0.50 centred at −2 °C, `c1_greenhouse_tunes_v1`) is
  part of the locked calibration. Explicit snow therefore REPLACES it on land; it cannot be added to it.
- **Scope:** `c1_l4_snow_albedo_scope_v1` → `l4_snow_albedo_scope_20260924_v1_p2b`, on the land column, p2b snow cover,
  SWE_FULL 40 mm.
  - FULL (explicit snow albedo): annual −3.3 to −3.6 °C at 35–65°; global −0.77 °C before ocean and advection moderation.
    The land is more reflective than the ramp assumed; A had absorbed the difference.
  - NEUTRAL: annual change 0; seasonal range +1.8 / +2.4 / +2.3 / +2.1 °C at 35–45 / 45–55 / 55–65 / 65–75°.
- **Adopted for pass 2:** NEUTRAL. `c1_l4_air2d_v5 --snow-wb`: alpha_land = ramp + (0.50 − 0.29)·(f_snow − <f_snow>_q),
  so the annual absorbed shortwave is exact per latitude.
- **Deferred:** the full energy effect, to the tuning pass (it would reopen the R71-2 star/greenhouse calibration).
"""
p.write_text(t + "\n", encoding="utf-8")
print("ok")
