import io
p = 'ChatGPT/world_model/LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md'
s = io.open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
head = '# District carvers and the first integrated Lishan/Palantine build' + nl
assert s.startswith(head)
note = (nl + '**Amended 24 November 2026.** Read [the build plan and architecture update](LP_BUILD_PLAN_UPDATE_2026-11-24.md) with this document; where they differ, the update holds. In particular: the parent surface supplies geography only, the east face of LP-E008 is hinterland and not a "west-dipping" front, the sanctioned sinks of D-57 are pilot only, and old sea-floor depths are never controls. The dated entries below are kept as written.' + nl)
io.open(p, 'w', encoding='utf-8', newline='').write(head + note + s[len(head):])
p = 'README.md'
s = io.open(p, encoding='utf-8', newline='').read()
a = 'Then the [20 November handoff](CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-20.md), the'
assert s.count(a) == 1
s = s.replace(a, 'The [24 November audit](ChatGPT/terrain_progress_audit_20261124/REPORT.md) tested both and led to the [build plan update](ChatGPT/world_model/LP_BUILD_PLAN_UPDATE_2026-11-24.md), the [coding master prompt of 24 November](consulting%20-%20claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-24.md), [audit prompt v6](consulting%20-%20claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v6.md) and the [terrain build prompt series](consulting%20-%20claude/proposed_prompts/terrain_build_series_20261124/00_README.md), all proposed for adoption. ' + a)
io.open(p, 'w', encoding='utf-8', newline='').write(s)
