"""Update active prose entry points without rewriting historical records."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
targets=['README.md','prompts/CEAROI_MASTER_PROMPT_physical.md']
before={p:dict(sha256=sha(R/p),crlf=(R/p).read_bytes().count(b'\r\n'),lf=(R/p).read_bytes().count(b'\n')) for p in targets}
p=R/'README.md';raw=p.read_bytes();start=raw.index(b'## Current capabilities');end=raw.index(b'## Repository organization')
raw=raw[:start]+(D/'README_CURRENT.md').read_bytes()+raw[end:]
needle=b'This README is written primarily for the project author and code assistants working on the software.'
raw=raw.replace(needle,needle+b'\n\n**Current restart:** [14 November production handoff](CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md), [coding master prompt](consulting%20-%20claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-14.md), and [recurring audit prompt v4](consulting%20-%20claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v4.md). These consolidate current decisions and the post-PR #98 state; older dated records remain history.',1)
raw=raw.replace(b'- [Current capabilities](#current-capabilities)',b'- [Current capabilities](#current-capabilities)\n- [Shortest viable path](#shortest-viable-path-to-the-lp-plate)\n- [Progress and rabbit-hole controls](#progress-and-rabbit-hole-controls)',1)
old=b'Bathymetry spacing is a separate decision and may be coarser.'
assert raw.count(old)==1;raw=raw.replace(old,b'LP shelves/coastal water use 250 m and deep basins 1 km under D1; other marine products retain their explicit targets.',1)
old=b'Use the shared master prompt at the start of a coding session, followed by the relevant task prompt. Replace placeholders with the actual task, world, component and authorized scope. For C'
position=raw.index(old);end=raw.index(b'\n',position)
raw=raw[:position]+b'For current terrain work, start with the [14 November coding prompt](consulting%20-%20claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-14.md) and [consolidated handoff](CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md). The reusable briefs below supplement them; replace placeholders with the actual task, world, component and authorized scope. Use [audit v4](consulting%20-%20claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v4.md) for an independent progress review, without creating a schedule.'+raw[end:]
old=b'| Current C';pos=raw.index(old,raw.index(b'## Detailed documentation and status'));end=raw.index(b'\n',pos)
raw=raw[:pos]+b'| Current integration scope and open production gates | [Current handoff](CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md), [coding prompt](consulting%20-%20claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-14.md) and [v6 planning manifest](ChatGPT/world_model/profiles/lp_production_manifest_v6.json). Its 25 m pins remain historical; a tested 50 m production binding is still required. |'+raw[end:]
needle=b'Other worlds specify their own reference requirements explicitly in their configuration and working instructions.'
raw=raw.replace(needle,b'The eleven approved T6 banks alone may use the evidenced five-plus shortage exception without lowering quality or sample/total area. '+needle,1)
p.write_bytes(raw)
p=R/'prompts/CEAROI_MASTER_PROMPT_physical.md';raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
update='''**14 November current terrain direction.** Read the [current production handoff](../CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md), [coding master prompt](../consulting%20-%20claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-14.md), [README](../README.md) and [audit v4](../consulting%20-%20claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v4.md) before the dated historical entries below. Later author decisions supersede older 25 m, 6-12-example, hosted-CI and 300-second instructions without changing historical evidence. Current land target is 50 m globally with finer selected refinement; LP shelf/coastal water is 250 m and deep basins 1 km. Generate new district-informed landforms, preserve authored geography/hydrology, and retain stages for the hydrology/climate/refinement cycle. No exact Earth-height mosaics or source-area cap on generated land.

Normal reference banks have 7-15 distinct regional examples of 1,000-5,000 km2 each, at least 10,000 km2 total and three continents where possible; only the eleven approved T6 banks have the documented five-plus shortage exception. Quality stays mandatory. D3 fill is limited to the designated raw-bank classes with its proof gate unresolved; no fill/two-pass full plate for the nine missing-bank classes. The full LP hold remains. Marine sea-polygon extraction waits for final shoreline under P1f; keep inland Palan identity separate from Libera/Kunis.

Current software work follows er14's original-error path diagnosis, not another real attempt: trace lower/upper constraint propagation, test bounded alternatives, preserve both original errors and morphology ranges, and stop variants after two failures for a discriminating test. Failed tree/corridor tests are not global impossibility. Use the standing 600-second per intended-short-test ceiling with actual accounting, no repeated small time requests. Terrain/layout/storage authority remains separate. Use full local tests or exact applicable identity-based carry-forward and committed attestations, not hosted Actions. Keep running notes, independent saved-output checks and scoped audit findings; defer acquisition, refactoring and polish without a named production consumer. The linked handoff carries the complete current plan and evidence.

'''
p.write_bytes(bom+update.encode('utf-8')+raw[len(bom):])
with (D/'EDIT_RECEIPT.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(dict(before=before,after={p:dict(sha256=sha(R/p),crlf=(R/p).read_bytes().count(b'\r\n'),lf=(R/p).read_bytes().count(b'\n')) for p in targets}),f,indent=2);f.write('\n')
