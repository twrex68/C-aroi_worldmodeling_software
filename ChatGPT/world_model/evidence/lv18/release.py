"""Record D-42 once: the level-plain discovery/acquisition round release.

Administrative release only, reusing the rl17/hp17 ledger encoding and guarded
writes. Credits 3.0 GB of new output allowance and one review layout exactly
once; releases no terrain attempt. Authority: author "Approve round"
(18 November 2026) on the proposed bounded acquisition round in
LEVEL_PLAIN_SOURCE_DISCOVERY_2026-11-18.md (D-41 roster, D-40 class decision).
"""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os

D = Path(__file__).resolve().parent
R = D.parents[3]
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def encode(v, old=b''):
    raw = (json.dumps(v, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    if b'\r\n' in old:
        raw = raw.replace(b'\n', b'\r\n')
    return (b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'') + raw

def new(p, v):
    with p.open('xb') as f:
        f.write(encode(v))

words = 'Approve round'
discovery = R / 'ChatGPT/world_model/LEVEL_PLAIN_SOURCE_DISCOVERY_2026-11-18.md'
proposal = R / 'ChatGPT/world_model/LEVEL_PLAIN_DISTRICT_CLASS_PROPOSAL_2026-11-18.md'
request = D / 'REQUEST.json'
stamp = datetime.now(timezone.utc).isoformat()

ledger_path = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
old = ledger_path.read_bytes()
ledger = read(ledger_path)
assert encode(ledger, old) == old, 'Ledger byte encoding drifted'
assert 'level_plain_discovery_release_20261118' not in ledger
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 23
allowance = ledger['production_focused_plan_20261106']['allowance_replacement_20261108']
balance = allowance['close_20261109']
assert balance['comparison_layouts_used_cumulative'] == 199
assert allowance['comparison_layouts_cumulative_ceiling'] == 159
assert balance['comparison_layouts_remaining'] == 0
assert balance['new_output_bytes_remaining'] == 244179855

(D / 'before').mkdir(exist_ok=True)
(D / 'before/release_ledger.json').write_bytes(old)

approval = dict(
    schema='level-plain-discovery-approval-v1',
    author_verbatim=words,
    decision='D-42',
    responds_to=dict(
        discovery_record=dict(path=discovery.relative_to(R).as_posix(), sha256=sha(discovery)),
        proposal=dict(path=proposal.relative_to(R).as_posix(), sha256=sha(proposal)),
        request=dict(path=request.relative_to(R).as_posix(), sha256=sha(request))),
    written_utc=stamp,
    execution_authorized=True,
    added_output_bytes=3000000000,
    added_layouts=1,
    added_terrain_attempts=0,
    round_owned_seconds_cap=1800,
    per_job_wall_seconds_cap=600,
    per_job_memory_bytes_cap=4294967296,
    providers_public_downloads_only=True,
    scientific_acceptance=False,
    source_admission=False)
new(D / 'APPROVAL.json', approval)
new(D / 'CONTROL.json', dict(
    run_id='lv18', author=words, written_utc=stamp,
    terrain_attempts_authorized=0, layouts_authorized=1,
    attempts_started=0, layouts_started=0,
    storage_released=True, storage_author_verbatim=words,
    memory_bytes=4294967296, round_owned_seconds_cap=1800,
    retained_bytes_cap=3000000000, jobs=[]))

allowance['comparison_layouts_cumulative_ceiling'] = 160
balance['comparison_layouts_remaining'] = 1  # One new explicit release; historical overrun stays 40.
balance['new_output_bytes_remaining'] += 3000000000
allowance['new_output_bytes_remaining_at_record'] += 3000000000
ledger['level_plain_discovery_release_20261118'] = dict(
    approval=str(D / 'APPROVAL.json'),
    request_sha256=sha(request),
    author_verbatim=words,
    decision='D-42',
    new_layouts=1, new_terrain_attempts=0,
    credited_output_bytes=3000000000, credited_once=True,
    previous_layouts_used=199, previous_layout_allowance=159,
    previous_output_bytes_remaining=244179855,
    limits=dict(round_owned_seconds_cap=1800, per_job_wall_seconds=600,
                per_job_memory_bytes=4294967296, automatic_retries=0),
    state='RELEASED_NOT_STARTED')
ledger['written_utc'] = stamp
assert ledger_path.read_bytes() == old
temporary = ledger_path.with_name(ledger_path.name + '.lv18-release.tmp')
with temporary.open('xb') as f:
    f.write(encode(ledger, old)); f.flush(); os.fsync(f.fileno())
os.replace(temporary, ledger_path)
print(json.dumps(dict(decision='D-42', layout_ceiling=160,
                      output_remaining=balance['new_output_bytes_remaining'],
                      attempts='23/23 unchanged')))
