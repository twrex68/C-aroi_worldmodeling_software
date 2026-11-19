"""Record D-44 once: the level-plain qualification round release.

Administrative release only (rl17/lv18 mechanics). Credits TWO confirm-plate
review layouts (cumulative ceiling 160 to 162); credits NO new storage: the
round draws on the existing 2,531,313,856-byte remaining allowance, capped at
2.0 GB of new retention for this round; releases no terrain attempt.
Authority: author "Release round" (18 November 2026) on open decision 25.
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

words = 'Release round'
log = R / 'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md'
targets = R / 'ChatGPT/world_model/evidence/lt18/measure_r1/out/TARGETS.json'
stamp = datetime.now(timezone.utc).isoformat()

ledger_path = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
old = ledger_path.read_bytes()
ledger = read(ledger_path)
assert encode(ledger, old) == old
assert 'level_plain_qualification_release_20261118' not in ledger
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 23
allowance = ledger['production_focused_plan_20261106']['allowance_replacement_20261108']
balance = allowance['close_20261109']
assert balance['comparison_layouts_used_cumulative'] == 200
assert allowance['comparison_layouts_cumulative_ceiling'] == 160
assert balance['comparison_layouts_remaining'] == 0
assert balance['new_output_bytes_remaining'] == 2531313856

(D / 'before').mkdir(exist_ok=True)
(D / 'before/release_ledger.json').write_bytes(old)

approval = dict(
    schema='level-plain-qualification-approval-v1',
    author_verbatim=words, decision='D-44',
    responds_to=dict(open_decision=25,
                     targets=dict(path=targets.relative_to(R).as_posix(), sha256=sha(targets))),
    written_utc=stamp, execution_authorized=True,
    added_output_bytes=0,
    round_retained_bytes_cap=2000000000,
    existing_allowance_bytes_at_release=2531313856,
    added_layouts=2, added_terrain_attempts=0,
    round_owned_seconds_cap=1800,
    per_job_wall_seconds_cap=600, per_job_memory_bytes_cap=4294967296,
    providers_public_downloads_only=True, no_account_creation=True,
    scientific_acceptance=False, source_admission=False)
new(D / 'APPROVAL.json', approval)
new(D / 'CONTROL.json', dict(
    run_id='lq18', author=words, written_utc=stamp,
    terrain_attempts_authorized=0, layouts_authorized=2,
    attempts_started=0, layouts_started=0,
    storage_released=False,
    storage_note='No new credit; draws on existing remaining allowance, round cap 2.0 GB retained',
    memory_bytes=4294967296, round_owned_seconds_cap=1800,
    retained_bytes_cap=2000000000, jobs=[]))

allowance['comparison_layouts_cumulative_ceiling'] = 162
balance['comparison_layouts_remaining'] = 2  # Two explicit confirm plates; historical overrun stays 40.
ledger['level_plain_qualification_release_20261118'] = dict(
    approval=str(D / 'APPROVAL.json'), author_verbatim=words, decision='D-44',
    new_layouts=2, new_terrain_attempts=0, credited_output_bytes=0,
    round_retained_bytes_cap=2000000000,
    previous_layouts_used=200, previous_layout_allowance=160,
    limits=dict(round_owned_seconds_cap=1800, per_job_wall_seconds=600,
                per_job_memory_bytes=4294967296, automatic_retries=0),
    state='RELEASED_NOT_STARTED')
ledger['written_utc'] = stamp
assert ledger_path.read_bytes() == old
temporary = ledger_path.with_name(ledger_path.name + '.lq18-release.tmp')
with temporary.open('xb') as f:
    f.write(encode(ledger, old)); f.flush(); os.fsync(f.fileno())
os.replace(temporary, ledger_path)
print(json.dumps(dict(decision='D-44', layout_ceiling=162, layouts_remaining=2,
                      output_remaining_unchanged=balance['new_output_bytes_remaining'])))
