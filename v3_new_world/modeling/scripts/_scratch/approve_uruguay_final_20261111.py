"""Record the author's explicit incremental qualification allowance once."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import shutil
import time
import uuid

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O = B/'uruguay_final_approval_20261111'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))


def publish(p, raw):
    tmp = p.with_name(p.name+'.approval-'+uuid.uuid4().hex+'.tmp')
    with tmp.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    for attempt in range(8):
        try:
            os.replace(tmp, p)
            break
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(.15)


def save(p, doc):
    old = p.read_bytes() if p.exists() else b''
    nl = '\r\n' if b'\r\n' in old else '\n'
    raw = (json.dumps(doc, indent=2, ensure_ascii=False)+'\n').replace('\n', nl).encode()
    publish(p, (b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)


p = B/'repair25_approved_cycle_20261101.json'
j = read(p)
assert len(j['owners']) == 648
al = j['production_focused_plan_20261106']['allowance_replacement_20261108']
cl = al['close_20261109']
assert cl['owned_seconds_remaining'] == 3.06
assert cl['new_output_bytes_remaining'] == 68240020 and cl['comparison_layouts_remaining'] == 1
mask = B/'district_priority_masks_20261111/out/review_masks.npz'
mask_sha = hashlib.sha256(mask.read_bytes()).hexdigest()
assert mask_sha == '69c86542cae032ceb2a73ab720a5cd17b6f1817f5b53d33dc35e9b18a5b3bb8a'
docs = ['AGENTS.md', 'AUTHOR_DECISION_QUEUE.md', 'CEAROI_CURRENT_STATE_MANIFEST.md',
        'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
O.mkdir()
for i, path in enumerate([p]+[R/d for d in docs]):
    shutil.copy2(path, O/f'before_{i}_{path.name}')
stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
approval = dict(written_utc=stamp, author_reply_verbatim='Request approved procees',
                approved_request='Another 1,200 owned execution seconds, 500 MB and two review layouts to finish Uruguay exclusion masks and confirmation plates, then check approved source options for the remaining A1 area deficit.',
                work_record='ChatGPT/world_model/URUGUAY_FINAL_QUALIFICATION_2026-11-11.md',
                added_owned_seconds=1200, added_output_bytes=500000000, added_layouts=2,
                retained_candidate_mask_sha256=mask_sha, newly_admitted_area_km2=0,
                composition_or_fitting_authorized=False, footprint_moves_authorized=False)
cl['owned_seconds_remaining'] += 1200
cl['new_output_bytes_remaining'] += 500000000
cl['comparison_layouts_remaining'] += 2
al['owned_seconds_total'] += 1200
al['owned_seconds_remaining_at_record'] += 1200
al['new_output_bytes_total'] += 500000000
al['new_output_bytes_remaining_at_record'] += 500000000
al['comparison_layouts_cumulative_ceiling'] += 2
j['uruguay_final_approval_20261111'] = approval
j['status'] = 'URUGUAY_FINAL_QUALIFICATION_AUTHORIZED_NO_ADMISSION'
j['written_utc'] = stamp
save(O/'APPROVAL.json', approval)
save(p, j)
pointer = ('**11 November author approval - Uruguay exclusion qualification continues.** The author approved another 1,200 owned seconds, '
           '500 MB and two layouts to finish Uruguay exclusions and confirmation plates, then check approved source options for the remaining A1 deficit. '
           'Authoritative starting allowance: 1,203.06 seconds, 568,240,020 output bytes, three layouts (106/109), attempts 7/14. '
           'The exact 578.805625 km2 candidate is retained for qualification, not admitted. A1 admission remains 6,920.196875 km2. '
           'Approval: evidence/LP_R04_20261025/uruguay_final_approval_20261111/APPROVAL.json. '
           'Work record: ChatGPT/world_model/URUGUAY_FINAL_QUALIFICATION_2026-11-11.md. '
           'Source-admission and terrain-fitting gates remain; no new footprint move, applied DSM weights or stereo production.')
for rel in docs:
    path = R/rel
    raw = path.read_bytes()
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    if bom:
        raw = raw[len(bom):]
    sep = b'\r\n\r\n' if b'\r\n' in raw else b'\n\n'
    publish(path, bom+pointer.encode()+sep+raw)
print(json.dumps(dict(remaining_seconds=cl['owned_seconds_remaining'],
                      remaining_bytes=cl['new_output_bytes_remaining'],
                      layouts_remaining=cl['comparison_layouts_remaining'])))
