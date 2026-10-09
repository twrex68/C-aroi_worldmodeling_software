from pathlib import Path

P = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
p = P / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
t = p.read_text(encoding="utf-8")
assert "entry 54" not in t
t = t.rstrip("\n") + ("\n- **Author, 2026-09-23 (entry 54):** on lever B's wet overshoot, *\"Carry B, tune later (Recommended)\"*.\n"
                      "  Lever B carries into C and D; the wet side is tuned in the convergence pass (R79-2) → R81 lever B.\n")
p.write_text(t, encoding="utf-8")
p = P / "AUTHOR_RULINGS_2026-09-23_R81.md"
t = p.read_text(encoding="utf-8")
assert "entry 54" not in t
t = t.rstrip("\n") + "\n- **Author decision (entry 54):** lever B CARRIES into C and D; the wet overshoot is tuned in the convergence pass.\n"
p.write_text(t, encoding="utf-8")
print("ok")
