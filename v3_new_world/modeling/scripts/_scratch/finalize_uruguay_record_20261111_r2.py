"""Resume only documentation accounting after an unjustified 1 MB assertion.

The actual 2.6 MB includes two versions of the existing 1 MB track plan and
fits the author's remaining 325 MB. No author resource limit is changed.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O = B/'uruguay_final_documentation_close_20261111'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def save(p, j):
    prior = p.read_bytes() if p.exists() else b''
    nl = '\r\n' if b'\r\n' in prior else '\n'
    temp = p.with_name(p.name+'.reconcile-tmp')
    temp.write_bytes((json.dumps(j, indent=2, ensure_ascii=False)+'\n').replace('\n', nl).encode())
    os.replace(temp, p)

lp = B/'repair25_approved_cycle_20261101.json'
rp = R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j, ret = read(lp), read(rp)
al = j['production_focused_plan_20261106']['allowance_replacement_20261108']
cl = al['close_20261109']
assert cl['new_output_bytes_remaining'] == 325819049
oldpath = O/'RETENTION.json'
inv = read(oldpath)
for item in inv['files']:
    assert sha(Path(item['path'])) == item['sha256']
record = R/'ChatGPT/world_model/URUGUAY_FINAL_QUALIFICATION_2026-11-11.md'
oldrecord = O/'before_reconciliation_record.md'
assert not oldrecord.exists()
shutil.copy2(record, oldrecord)
text = record.read_text(encoding='utf-8')
head, tail = text.rsplit('Wall-clock spent:', 1)
first_line = 'Wall-clock spent:'+tail.splitlines()[0]+'\n'
paths = [Path(x['path']) for x in inv['files']]+[oldpath, oldrecord, Path(__file__)]
path = O/'RETENTION_R2.json'
size, charge = 0, 0
for _ in range(12):
    record.write_bytes((head+first_line+
        f'Compute and disk consumed: 577.256472 owned seconds; {242420971+charge:,} retained bytes including documentation reconciliation; 625.80 seconds and {325819049-charge:,} bytes remain.\n'+
        f'Files added/accounted: 331 original inventory paths plus {len(paths)+1} supplementary paths/versions; three layouts charged, zero remain.\n'+
        'Product value: two exact Uruguay confirmation plates, a 334.600000 km2 proposed addition, the measured remaining A1 gap, and verified access to approved Spanish source options toward the 50 m Lishan/Palantine plate.\n').encode())
    entries = [dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p)) for p in paths]
    total = sum(x['bytes'] for x in entries)+size
    final = dict(inv, files=entries, inventory_bytes=size, new_payload_bytes=total,
                 new_file_count=len(entries)+1, supersedes_unapplied_inventory=str(oldpath),
                 failure='First documentation close stopped before ledger publication on its ungrounded 1 MB assertion. Actual snapshots include the existing 1 MB track plan. Reconciled within the already approved remaining bytes; no new allowance.')
    save(path, final)
    actual = path.stat().st_size
    if actual == size and total == charge:
        break
    size, charge = actual, sum(x['bytes'] for x in entries)+actual
else:
    raise AssertionError('Recovery inventory did not stabilize')
assert 0 < charge == final['new_payload_bytes'] < cl['new_output_bytes_remaining']
j['new_cycle_payload_bytes'] += charge
j['new_payload_inventories'].append(str(path))
cl['new_output_bytes_this_cycle'] += charge
cl['new_output_bytes_remaining'] -= charge
al['new_output_bytes_remaining_at_record'] -= charge
j['uruguay_final_documentation_close_20261111'] = dict(inventory=str(path), new_bytes=charge, owned_seconds=0, new_layouts=0)
save(lp, j)
ret['new_payload_bytes_since_audit'] += charge
ret['current_free_disk_bytes'] = shutil.disk_usage(R).free
ret['reconciled_run_records'].append(dict(inventory=str(path), sha256=sha(path), new_payload_bytes=charge,
                                         new_file_count=final['new_file_count'], written_utc=final['written_utc']))
save(rp, ret)
print(json.dumps(dict(new_bytes=charge, remaining_bytes=cl['new_output_bytes_remaining'], remaining_seconds=625.8)))
