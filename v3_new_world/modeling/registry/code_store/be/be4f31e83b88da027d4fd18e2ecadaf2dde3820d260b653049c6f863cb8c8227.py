import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
au = ("**Arisca-Ulthwain `20260927_v1` DONE 22:50 (28 Sep), bookkeeping 22:54 (registry `GENERATION_REGISTRY_20260928_v4`): "
"seven of nine gates green — 2 of 7 passes unproven (complex 5 a 224 m back-climb, complex 8 no route) and lone 17 (7 px) "
"keeping a 123 m spike; UA-4 (ruled margin 24 m) flattened like KT-1 (D31 on a large-cell sheet → ADQ-135 amended); its "
"three compact fjord regions MET their band (D32 withdrawn for it: interior relief 412 m, Norway 1.03 / 1.22); the rolled "
"surface `rf1/drainage_integrity_20260927_v1_arisca_ulthwain/arisca_ulthwain_elev_integrity.npy`; plates "
"`S12_rollout_v1/arisca_ulthwain_20260927_v1_*` (audit F55 row). NOTHING launched after it (R105).**")
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
anchor_h = "     **THE ORDER FROM HERE:** AU finishes on v30 →"
edits.append((Hf, anchor_h, "     " + au + "\n" + anchor_h))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
anchor_m = "Kal Torith's refit on v31: ADQ-134/135, on the author's word.**"
edits.append((M, anchor_m, anchor_m + " " + au))
G = "AGENTS.md"
anchor_g = "     (ADQ-134/135).**"
gadd = (" **Arisca-Ulthwain `20260927_v1` DONE 22:50: seven of nine green (2 passes unproven, lone 17's spike; UA-4\n"
"     flattened by a 24 m ruled margin = D31 on a large-cell sheet, ADQ-135 amended; its fjord regions met their band);\n"
"     registry `GENERATION_REGISTRY_20260928_v4`; nothing launched after it — Sironia waits for v31.**")
edits.append((G, anchor_g, anchor_g + gadd))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
