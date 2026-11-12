"""Preserve the scientific close and add the required lesson/session ending."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import shutil

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O = B/'uruguay_final_documentation_close_20261111'
O.mkdir()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def write(p, raw):
    temp = p.with_name(p.name+'.documentation-tmp')
    with temp.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, p)

def save(p, value):
    prior = p.read_bytes() if p.exists() else b''
    nl = '\r\n' if b'\r\n' in prior else '\n'
    bom = b'\xef\xbb\xbf' if prior.startswith(b'\xef\xbb\xbf') else b''
    write(p, bom+(json.dumps(value, indent=2, ensure_ascii=False)+'\n').replace('\n', nl).encode())

lp = B/'repair25_approved_cycle_20261101.json'
rp = R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
record = R/'ChatGPT/world_model/URUGUAY_FINAL_QUALIFICATION_2026-11-11.md'
track = R/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
j, ret = read(lp), read(rp)
al = j['production_focused_plan_20261106']['allowance_replacement_20261108']
cl = al['close_20261109']
assert cl['owned_seconds_remaining'] == 625.8 and cl['new_output_bytes_remaining'] == 325819049
for i, path in enumerate([record, track, lp, rp]):
    shutil.copy2(path, O/f'before_{i}_{path.name}')
lesson = ('\n\n## Source-screening lesson, 11 November 2026\n\n'
          'Fine-image brightness is an ambiguity screen, not a land-cover or height-error classifier. '
          'The Uruguay unfiltered-pixel screen fragmented natural shadow/texture into 1,934 components; '
          'retain that failed result and check coherent patches, mapped features and actual imagery before proposing exclusions. '
          'Declare screen support, buffers, remaining minor-work uncertainty and selection losses. '
          'Do not turn a successful WCS read into native-grid or datum qualification: the Spanish MDT25 probes have a '
          'radiance-unit metadata conflict and a 12.5 m phase difference from the advertised native origin. '
          'When reusing an exclusive-create evidence writer, publish a new manifest generation or write the final manifest once; '
          'a metadata failure after successful PNG saves still consumes the rendered layouts. '
          'Evidence and exact final plates: URUGUAY_FINAL_QUALIFICATION_2026-11-11.md. No admission is implied.\n')
raw = track.read_bytes()
write(track, raw+lesson.replace('\n', '\r\n' if b'\r\n' in raw else '\n').encode())
stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
first = min(datetime.datetime.fromisoformat(read(p)['written_utc']) for p in (R/'ChatGPT/world_model/evidence').glob('uruguay_final*_owner.start.json'))
wall = (datetime.datetime.fromisoformat(stamp)-first).total_seconds()
base = record.read_bytes()+b'\n\nThe closing documentation reconciliation preserves the prior scientific-close files and adds the source-screening lesson to the matching track plan. It uses no terrain execution or review layout. The following four lines are the final session record; exact supplementary byte accounting is retained in uruguay_final_documentation_close_20261111/RETENTION.json.\n\n'
ip = O/'RETENTION.json'
paths = [p for p in O.iterdir() if p.is_file()]+[record, track, Path(__file__)]
charge, invsize = 0, 0
for _ in range(12):
    tail = (f'Wall-clock spent: {wall:.2f} seconds through documentation close; final CI/merge wait excluded.\n'
            f'Compute and disk consumed: 577.256472 owned seconds; {242420971+charge:,} retained bytes including documentation reconciliation; '
            f'625.80 seconds and {325819049-charge:,} bytes remain.\n'
            f'Files added/accounted: 331 original inventory paths plus {len(paths)+1} supplementary paths/versions; three layouts charged, zero remain.\n'
            'Product value: two exact Uruguay confirmation plates, a 334.600000 km2 proposed addition, the measured remaining A1 gap, and verified access to approved Spanish source options toward the 50 m Lishan/Palantine plate.\n')
    write(record, base+tail.encode())
    entries = [dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p)) for p in paths]
    total = sum(x['bytes'] for x in entries)+invsize
    inv = dict(written_utc=stamp, kind='uruguay-final-documentation-close', files=entries,
               inventory_bytes=invsize, new_payload_bytes=total, new_file_count=len(entries)+1,
               owned_seconds=0, new_layouts=0, note='Prior record/track/ledger/retention snapshots preserved. Current full document versions and this script conservatively charged; original scientific close remains historical.')
    save(ip, inv)
    actual = ip.stat().st_size
    if actual == invsize and total == charge:
        break
    invsize, charge = actual, sum(x['bytes'] for x in entries)+actual
else:
    raise AssertionError('Documentation inventory did not stabilize')
assert charge == inv['new_payload_bytes'] and 0 < charge < 1000000
j['new_cycle_payload_bytes'] += charge
j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle'] += charge
cl['new_output_bytes_remaining'] -= charge
al['new_output_bytes_remaining_at_record'] -= charge
j['uruguay_final_documentation_close_20261111'] = dict(inventory=str(ip), new_bytes=charge, owned_seconds=0, new_layouts=0)
j['written_utc'] = stamp
save(lp, j)
ret['new_payload_bytes_since_audit'] += charge
ret['written_utc'] = stamp
ret['current_free_disk_bytes'] = shutil.disk_usage(R).free
ret['reconciled_run_records'].append(dict(inventory=str(ip), sha256=sha(ip), new_payload_bytes=charge,
                                         new_file_count=inv['new_file_count'], written_utc=stamp))
save(rp, ret)
print(json.dumps(dict(new_bytes=charge, remaining_bytes=cl['new_output_bytes_remaining'], remaining_seconds=625.8)))
