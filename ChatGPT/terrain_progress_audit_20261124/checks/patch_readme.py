import io
p = 'ChatGPT/world_model/obligations/README.md'
s = io.open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
def rep(a, b):
    global s
    a, b = a.replace('\n', nl), b.replace('\n', nl)
    assert s.count(a) == 1, a[:50]
    s = s.replace(a, b)
rep('{"no_world_region": true, "reason": "analytical plane, no world cells"}', '{"no_world_region": true, "kind": "analytical_plane", "reason": "analytical plane, no world cells"}')
rep('- "No world region" needs a reason and is recorded for the audit.',
    '- "No world region" needs a kind (`analytical_plane`, `manufactured_fixture`, `earth_reference_data`, `software_test`, `documentation`) and a reason, and is recorded for the audit. If the worker script names world data, the record carries a warning.\n'
    '- A region names its sheet and is a box inside the sheet or an instance. An empty, reversed or off-sheet box is refused; a box is rounded outward.')
rep('- An exception names the ruling and gives a reason and an authority. It is written to `<job>_owner.obligations.json`.',
    '- An exception names one current row that a declared region overlaps, with a reason of at least three different words and an authority that names a ruling, a decision or the author with a date. An exception for an unknown row, or one that no region needs, is refused. It is written to `<job>_owner.obligations.json`, with the hash of the registry that judged it.\n'
    '- The job runs with `CEAROI_OBLIGATIONS_RECORD` set. A worker on real cells calls `declared.require_inside(sheet, box)` so that a window outside the declared region stops the job.')
rep('| `REGISTRY.json`, `REGISTRY.csv` | The rows. 314 decisions taken in, 269 current obligations.', '| `REGISTRY.json`, `REGISTRY.csv` | The rows. 328 decisions taken in, 280 current obligations.')
rep('| `registry_lib.py` | One implementation behind the lookup, the check and the gate |', '| `registry_lib.py` | One implementation behind the lookup, the check and the gate |\n| `declared.py` | For workers: stop when the window worked is outside the declared region |')
rep('- A false "no world region" is recorded, not prevented. The audit checks those statements.',
    '- A false "no world region" is recorded, not prevented. The audit checks those statements.\n'
    '- **The registry is incomplete.** An independent check on 24 November read six ruling files and the decision log from D-35: of 84 geography decisions, 16 had no row and 7 were recorded in part, mostly sheet-wide rules and individual basin routes. Fourteen rows were added. Files not yet checked should be assumed to have the same gaps. A 40-row sample against sources found no wrong row and nine with small citation or quotation faults.\n'
    '- The gate tests overlap of place. It does not test that the output honours the ruling; that needs ruling tests, which are not written.\n'
    '- A job started without the launcher is not gated. The supervisor does not yet require a gate record.\n'
    '- Rulings about drainage routes are located by their basins, not by the route between a basin and its receiving water. Several rows about one fjord sub-district are located by the whole fjord district mask and over-refuse.')
io.open(p, 'w', encoding='utf-8', newline='').write(s)
t = 'ChatGPT/world_model/obligations/run_job_template.ps1'
s = io.open(t, encoding='utf-8', newline='').read()
a = '# or a statement that they touch none, with a reason. See ChatGPT/world_model/obligations/README.md.'
assert s.count(a) == 1
s = s.replace(a, a + ('\r\n' if '\r\n' in s else '\n') + '# A worker that reads or writes real cells calls declared.require_inside(sheet, box) before loading world data.')
io.open(t, 'w', encoding='utf-8', newline='').write(s)
