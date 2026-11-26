import io
p = 'CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-24.md'
s = io.open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
a = '## 1. What changed, in five lines'
assert s.count(a) == 1
add = '''## 0. Addendum after the audit of 24 November

The author then asked for the prescribed audit to be run by the advisory session first. Its report is `ChatGPT/terrain_progress_audit_20261124/REPORT.md`. It changes this handoff as follows. Where a number below differs from one later in this file, the number here holds.

- **The registry is incomplete.** An independent check of six ruling files and the decision log found 16 of 84 geography decisions without a row and 7 recorded in part, mostly sheet-wide rules. Fourteen rows were added. The registry now has 328 rows, 280 current; 106 current on LP, of which 81 are carried by no input.
- **The gate had holes and is now version 2.** An empty, reversed or off-sheet box passed; a sheet written in capitals skipped the LP check; a filler reason and a one-word authority were accepted. These are fixed and tested. Six launchers under other names were invisible to the suite test; the closed list is now 99. Still open: a job started without the launcher, and a false "no world region".
- **Two questions I put to the author on 23 November as open had been answered on 2 October** (range fronts, R121-2; small plateaus, R121-3), and the answers differ. Both pairs are in the registry as unclear and are for the author.
- **`AGENTS.md` had dropped three standing instructions** (no installs without asking; provenance on every export; drawn channels give direction only). They are restored.
- **Step 0 of section 8 is done by this audit.** Start at the [terrain build series](consulting%20-%20claude/proposed_prompts/terrain_build_series_20261124/00_README.md), stage S0, with the [coding master prompt of 24 November](consulting%20-%20claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-24.md). An audit by a session that did none of this work is still owed; use [prompt v6](consulting%20-%20claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v6.md).
- **Plan:** `ChatGPT/world_model/LP_BUILD_PLAN_UPDATE_2026-11-24.md` and `ChatGPT/terrain_progress_audit_20261124/CARRY_OVER_LP.md`.

'''.replace('\n', nl)
s = s.replace(a, add + a)
io.open(p, 'w', encoding='utf-8', newline='').write(s)
