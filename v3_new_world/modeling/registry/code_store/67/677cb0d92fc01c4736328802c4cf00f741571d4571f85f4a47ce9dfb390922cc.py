import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")

HEADER = """> # ⚠ THIS FILE IS PROVISIONALLY INVALID — DO NOT QUOTE ITS CLIMATE FIGURES
>
> **Marked 2026-09-22 under R52-3 (ADQ-38 proposal 1), per master prompt §3b / R47.**
>
> Every temperature, rainfall, transport, ice and Köppen figure below was solved
> on **the pre-redraw map** and, since R54-1, also on a **retired star**. Both
> inputs have changed. The figures are kept — not deleted — so the new cascade
> can be compared against them, but **none of them may be quoted, carried
> forward, or used as a fitting target** until re-derived.
>
> **Stated plainly: Cëaroi currently has no valid climate description.** It has
> topography and bathymetry; it does not yet have a climate.
>
> **The four figures that DID survive independent testing:**
>
> | figure | value | why it survives |
> |---|---|---|
> | Hadley terminus | **20.8–21.3°** | derived from Ω·a alone — re-derived 2026-09-21 and CONFIRMED |
> | Westerly maximum | **42.5°** | re-measured on the L5 wind field |
> | Northern circumpolar closure | **closed above +55°** | re-measured on the new map (canon's "50–78°N" was close) |
> | R_CHAN | **0** — there is no form-drag brake | corrected in canon at R47-6 (ADQ-37) |
>
> **Everything else in this file is held pending the re-run.** The full
> new-vs-old acceptance table arrives in one pass at the end of the cascade
> (R52-5), with an early plain-language habitability read after the ocean solve.
>
> Individual figures are deliberately **not** annotated one by one: there are
> roughly forty of them and the cascade replaces them wholesale.

---

"""

p = 'canon_final/03_oceans_winds_currents_NARRATIVE.md'
s = io.open(p, encoding='utf-8').read()
if 'THIS FILE IS PROVISIONALLY INVALID' in s:
    print('03 NARRATIVE: header already present')
else:
    lines = s.split('\n')
    i = 1 if lines and lines[0].startswith('#') else 0
    out = '\n'.join(lines[:i]) + ('\n\n' if i else '') + HEADER + '\n'.join(lines[i:])
    io.open(p, 'w', encoding='utf-8').write(out)
    print('03 NARRATIVE: header inserted')

p = 'canon_final/03_oceans_winds_currents_REFRESHER.md'
s = io.open(p, encoding='utf-8').read()
if 'THIS FILE IS PROVISIONALLY INVALID' in s:
    print('03 REFRESHER: header already present')
else:
    lines = s.split('\n')
    i = 1 if lines and lines[0].startswith('#') else 0
    out = '\n'.join(lines[:i]) + ('\n\n' if i else '') + HEADER + '\n'.join(lines[i:])
    io.open(p, 'w', encoding='utf-8').write(out)
    print('03 REFRESHER: header inserted')

# ---- R52-6a: the two stale rows in the canon validity audit ----
p = 'CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md'
s = io.open(p, encoding='utf-8').read()
R = [
("| Axial tilt | 21° | spin |",
 "| Axial tilt | **24°** | spin — *corrected 2026-09-22 (R52-6a): this row printed 21°; R51 landed after this audit was written* |"),
("| Year / day | 616.5 Ed = 528.4 ld | orbit |",
 "| Year / day | **620.0 Ed = 531.43 ld** | orbit — *corrected 2026-09-22 (R52-6a): this row printed 616.5 / 528.4* |"),
("| Mass / radius / gravity | 3.306 M⊕ · 1.650 R⊕ = 10,512 km · 1.215 g | bulk properties |",
 "| Mass / radius / gravity | **3.261 M⊕ · 1.650 R⊕ = 10,512.07 km · 1.198 g** | bulk properties — *superseded 2026-09-22 (R53-1): printed 3.306 / 1.215 g. Configuration-derived, so it survives the redraw; it changed because the calculator's planet tab was adopted, not because the map moved.* |"),
]
n = 0
for a, b in R:
    if a in s:
        s = s.replace(a, b, 1); n += 1
    else:
        print('AUDIT NOT FOUND:', a[:60])

NOTE = """
---

## ⚠ Corrections applied 2026-09-22 (R52-6a, R53, R54)

This audit was written at 08:00 on 2026-09-22. **R51 landed at 09:56 the same
morning, and R53/R54 later the same day.** Three rows in §1 "STILL VALID" were
therefore stale as printed and have been corrected in place above:

- **axial tilt** 21° → **24°** (R51-1)
- **year** 616.5 Ed → **620.0 Ed** (R51-1)
- **mass / gravity** 3.306 M⊕ / 1.215 g → **3.261 M⊕ / 1.198 g** (R53-1)

All three were right *in kind* — they are configuration-derived and do survive
the redraw, which is what this audit was assessing. They were wrong *in value*.

**Two further rows are now superseded for a reason this audit could not have
anticipated** — not the redraw, but the adoption of the calculator as source of
record (R53) and the retirement of the stellar brightening (R54-1):

- the **star** (F3V / 2.310 L☉ / 1.233 M☉ → **F5.6V / 2.215 / 1.220**)
- **insolation** (1,361.2 W/m² = 1.000× Earth → **1,303.9 = 0.958×**)

**This strengthens rather than weakens the audit's central finding.** It sorted
canon by provenance and concluded that `canon_final/03` was invalid because it
was map-derived. It is now invalid *twice over* — map **and** star.
"""
if 'Corrections applied 2026-09-22' not in s:
    s = s + NOTE
io.open(p, 'w', encoding='utf-8').write(s)
print(f'AUDIT: {n}/{len(R)} rows corrected, note appended')
