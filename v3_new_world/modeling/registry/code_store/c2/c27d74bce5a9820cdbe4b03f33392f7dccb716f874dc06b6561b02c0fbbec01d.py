import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
old = "  (summit − the 5 km ring p90); one 66 km SI-2b piece beside Pantal north's ramp went 2 → 72% extreme (a ramp edge).\n"
new = old + ("- *The integrator's `--apron-frac 0` runs (v1, 12:09–12:18, scratch `seam_apron0/`):* Sironia sheet 0.135 → 0.089 (island\n"
"  plateau 0.317 → 0.128, raised-plateau region 0.101 → 0.072, range + margin 0.195 → 0.192 untouched but a few margin cells\n"
"  touched by neighbouring ramps), 1,297,818 cells changed, every gate true except the graded-classes gate, which still counted\n"
"  the measured-only range class (a v2 item); LP: the sheet gate true, one new closed basin of 24 cells left after the five\n"
"  repair passes (a v2 item). Both passed to Agent I for v2.\n")
t = rd(A); n = t.count(old); print("count", n); assert n == 1
wr(A, t.replace(old, new, 1)); print("written")
