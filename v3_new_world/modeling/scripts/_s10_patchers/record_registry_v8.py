"""record_registry_v8.py -- point the end-of-S10 records at registry v8; note the concurrent Codex-side registry runs."""
from pathlib import Path

P = Path(__file__).resolve().parents[4]
for name in ("CEAROI_S10_COMPLETE_RECORD_2026-09-23.md", "CEAROI_S11_HANDOFF_2026-09-23.md", "AGENTS.md"):
    p = P / name
    t = p.read_text(encoding="utf-8")
    n = t.count("GENERATION_REGISTRY_20260923_v5")
    t = t.replace("GENERATION_REGISTRY_20260923_v5", "GENERATION_REGISTRY_20260923_v8")
    p.write_text(t, encoding="utf-8")
    print(name, n, "pointer(s) -> v8")

cr = P / "CEAROI_S10_COMPLETE_RECORD_2026-09-23.md"
t = cr.read_text(encoding="utf-8")
old = "  - Also built: `registry/SET_ASIDE_REGISTER.json` (25 folders) and registry **v5**, with 714 generations; every\n    pass-2 generation is grade A/B.\n"
assert t.count(old) == 1
t = t.replace(old, old + """  - **End of session:**
    - Registry **v8**: 743 generations; every pass-2 generation is grade A/B; the grade-D entries are only set-aside
      attempts.
    - The set-aside register holds 26 folders.
    - 59 backfilled sidecars in all.
    - v6 and v7 (17:40 and 17:50) were written by a concurrent process, inferred to be the ChatGPT/Codex side, which was
      active in `ChatGPT/map_style_synthesis_20260923/` at the same minutes. They are kept.
""", 1)
cr.write_text(t, encoding="utf-8")

h = P / "CEAROI_S11_HANDOFF_2026-09-23.md"
t = h.read_text(encoding="utf-8")
old = "**Style (ADQ-57b):** the author picks from the proposals in `ChatGPT/map_style_synthesis_20260923/`"
assert t.count(old) == 1
t = t.replace(old, "**Style (ADQ-57b):** the Codex side added Colorado preview renders of all three styles on 2026-09-23 "
              "(`colorado_examples_v1/`, `design_board_v2/`). The author picks from the proposals in "
              "`ChatGPT/map_style_synthesis_20260923/`", 1)
h.write_text(t, encoding="utf-8")
print("ok")
