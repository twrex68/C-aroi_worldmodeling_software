"""Close the released level-plain discovery round once, preserving all receipts.

Reuse rl17 close mechanics: guarded atomic publication, stable byte inventory
with convergence, actual-use seconds under the standing short-test authority.
Storage and the one layout were credited by release.py; this close charges
actual retention once and consumes the layout. No terrain attempt was
authorized or used.
"""
from datetime import datetime, timezone
import copy, hashlib, json, os, shutil
from pathlib import Path

D = Path(__file__).resolve().parent; R = D.parents[3]; O = D / 'checkpoint'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def encode(data, previous=b''):
    raw = (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    if b'\r\n' in previous:
        raw = raw.replace(b'\n', b'\r\n')
    return (b'\xef\xbb\xbf' if previous.startswith(b'\xef\xbb\xbf') else b'') + raw

def write(path, raw):
    temp = path.with_name(path.name + '.lv18.tmp')
    with temp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(temp, path)

assert not O.exists(), 'Fresh close required'
lp = D.parent / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp = R / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
oldl, oldr = lp.read_bytes(), rp.read_bytes(); ledger, retention = read(lp), read(rp)
assert encode(ledger, oldl) == oldl and encode(retention, oldr) == oldr
release = ledger['level_plain_discovery_release_20261118']
assert release['credited_once'] and release['credited_output_bytes'] == 3000000000
assert release['state'] == 'RELEASED_NOT_STARTED'
assert 'level_plain_discovery_20261118' not in ledger

ctl = read(D / 'CONTROL.json')
assert ctl['attempts_started'] == 0 and ctl['layouts_started'] == 1
assert len(ctl.get('counter_adjustments', [])) == 1
verify = read(D / 'verify_r1/out/VERIFY.json'); render = read(D / 'render_r2/out/RENDER.json')
screen = read(D / 'screen_r1/out/SCREEN.json')
assert verify['passed'] and render['passed'] and render['image_saved']
assert sha(D / 'render_r2/out/REVIEW.png') == render['image_sha256']
assert len(screen['windows']) == 9

owners = []
for start in sorted(D.glob('*_owner.start.json')):
    result_path = start.with_name(start.name.replace('.start.', '.result.'))
    result = read(result_path)
    assert result['accounting']['active_processes'] == 0 and result['elapsed_seconds'] <= 600
    assert result['accounting']['applied_memory_limit_bytes'] == 4294967296
    assert not any(row.get('result') == str(result_path) for row in ledger['owners'])
    owners.append(dict(result=str(result_path), seconds=result['elapsed_seconds'], state=result['state'],
                       exit_code=result['exit_code'], active_processes=0,
                       peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
                       source='claude_level_plain_discovery', authority='standing_short_test_20261114'))
assert len(owners) == 14, len(owners)
assert sum(row['exit_code'] != 0 for row in owners) == 1
assert read(D / 'render_r1_owner.result.json')['exit_code'] == 1
owned = sum(row['seconds'] for row in owners)
assert owned <= 1800, owned

plan = ledger['production_focused_plan_20261106']; allowance = plan['allowance_replacement_20261108']; balance = allowance['close_20261109']
assert balance['owned_seconds_remaining'] == .83
assert ledger['candidate_attempts_used'] == ledger['candidate_attempts_max'] == 23
assert balance['comparison_layouts_used_cumulative'] == 199 and allowance['comparison_layouts_cumulative_ceiling'] == 160
assert balance['new_output_bytes_remaining'] == 3244179855 and balance['comparison_layouts_remaining'] == 1
free = shutil.disk_usage(R).free; assert free >= ledger['min_free_bytes']

stamp = datetime.now(timezone.utc).isoformat(); O.mkdir()
(O / 'before_ledger.json').write_bytes(oldl); (O / 'before_retention.json').write_bytes(oldr)
docs = [R / 'ChatGPT/world_model/LEVEL_PLAIN_DISTRICT_CLASS_PROPOSAL_2026-11-18.md',
        R / 'ChatGPT/world_model/LEVEL_PLAIN_SOURCE_DISCOVERY_2026-11-18.md']
paths = sorted(p for p in D.rglob('*') if p.is_file()) + docs
entries = [dict(path=p.relative_to(R).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in paths]

# Conservative growth charge for the two running records edited this round
# (D-40 to D-42 entries): current size minus the committed HEAD blob size.
# This may double-count the small uncommitted D-33/D-34 entries already
# present before this round; the overcharge is accepted and disclosed.
import subprocess
growth = []
for name in ('AGENTS.md', 'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md'):
    head = subprocess.run(['git', 'cat-file', '-s', 'HEAD:' + name], cwd=R, capture_output=True, text=True)
    base = int(head.stdout.strip()) if head.returncode == 0 else 0
    now = (R / name).stat().st_size
    growth.append(dict(path=name, head_blob_bytes=base, bytes=now, charged_growth=max(0, now - base), sha256=sha(R / name)))

ip, sp = O / 'RETENTION.json', O / 'CHECKPOINT.json'
inventory_raw = encode(dict(written_utc=stamp, files=entries, tracked_growth=growth,
                            note='New retained files and conservative positive growth against the committed revision; source data beyond these windows was not retained.'))
base_charge = sum(v['bytes'] for v in entries) + sum(v['charged_growth'] for v in growth) + len(inventory_raw)

summary = dict(written_utc=stamp, state='CLOSED', owners=len(owners), owned_seconds=owned,
               owned_test_seconds=owned, released_attempt_seconds=0.0,
               authority='standing_short_test_20261114 under the D-42 1800-second round cap',
               retained_failures=[
                   'fetch_r1, fetch_r2, fetch_r3, fetch_r4: schannel CA-bundle failures from the non-ASCII project path and the wheel-injected GDAL_CURL_CA_BUNDLE; fixed by an ASCII temp CA copy pinned in both env vars',
                   'fetch_r5: us_redriver retained a 32,400-cell edge sliver from a neighboring TNM tile; containment selection added; correct grid retained in fetch_r6; sliver bytes retained and charged',
                   'fetch_r8: eu_alfold Lechner DEM.zip returned 404 (recorded; GLO-30 fallback used); eu_po deferred pending tile-name decode, resolved in fetch_r10',
                   'fetch_r9: sa_pampas IGN WCS is disabled; au_riverine DEA bucket holds no 1 s DEM; both recorded, GLO-30 fallbacks used',
                   'render_r1: startup failure, matplotlib absent from the model environment by design; no image saved; layout counter rolled back once with a recorded adjustment; render_r2 (PIL) is the counted layout'],
               windows_retained=9, continents=4,
               screen='ChatGPT/world_model/evidence/lv18/screen_r1/out/SCREEN.json',
               verify_passed=True, image=str(D / 'render_r2/out/REVIEW.png'),
               image_sha256=render['image_sha256'],
               new_attempts=0, new_layouts=1, automatic_retries=0,
               source_admission=False, scientific_acceptance=False,
               attempts_used=23, attempts_allowed=23,
               layouts_used=200, layouts_allowed=160, historical_layout_overrun=40,
               ordinary_non_test_seconds_remaining=.83,
               storage_release_credited_by='release.py once, before launch; not credited at close',
               nonowner_reading_editing_time='Unmeasured (web research, document writing); disclosed, not charged as numerical execution',
               new_payload_bytes=0, remaining_output_bytes=0)
next_work = ('Author per-window confirmation on the lv18 screening sheet (open decision 24); then level-plain qualification '
             '(dated imagery, works screening, exclusion masks, confirm plates) as its own released round; C-supplement rivers from the author. No attempt or layout remains.')

ledger['owners'].extend(owners); ledger['new_owned_seconds'] += owned
ledger['new_execution_seconds_charged'] = ledger['new_owned_seconds'] + ledger['unowned_failed_launch_seconds'] + ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining'] = ledger['new_owned_seconds_cap'] - ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle'] += owned; plan['execution_remaining_seconds'] = ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle'] = round(balance['charged_seconds_receiving_join_cycle'] + owned, 2)
allowance['charged_since_approval_seconds'] = round(allowance['charged_since_approval_seconds'] + owned, 2)
ledger['standing_short_test_policy_20261114']['actual_usage_seconds'] += owned
ledger['standing_short_test_policy_20261114']['latest_checkpoint'] = str(sp)
balance['comparison_layouts_used_cumulative'] = 200; balance['comparison_layouts_remaining'] = 0
release.update(state='CONSUMED_CLOSED', checkpoint=str(sp), storage_credit_repeated_at_close=False)
ledger['new_payload_inventories'].append(str(ip))
ledger['level_plain_discovery_20261118'] = dict(checkpoint=str(sp), inventory=str(ip),
    record=str(R / 'ChatGPT/world_model/LEVEL_PLAIN_SOURCE_DISCOVERY_2026-11-18.md'),
    authority='Author D-40 to D-42', next=next_work)
ledger['status'] = plan['status'] = 'LEVEL_PLAIN_DISCOVERY_SCREENED_AWAITING_WINDOW_CONFIRMATIONS'
ledger['qualification_round_20261110']['next'] = next_work; ledger['written_utc'] = stamp
retention.update(current_free_disk_bytes=free, written_utc=stamp)
retention['reconciled_run_records'].append(dict(inventory=str(ip), sha256=hashlib.sha256(inventory_raw).hexdigest(),
    new_payload_bytes=0, new_file_count=len(entries) + 2, written_utc=stamp, included_in_audit_closing_baseline=False))

charge = base_charge
for _ in range(12):
    final_l, final_r = copy.deepcopy(ledger), copy.deepcopy(retention)
    fa = final_l['production_focused_plan_20261106']['allowance_replacement_20261108']; fb = fa['close_20261109']
    final_l['new_cycle_payload_bytes'] += charge; fb['new_output_bytes_this_cycle'] += charge
    fb['new_output_bytes_remaining'] -= charge; fa['new_output_bytes_remaining_at_record'] -= charge
    final_r['new_payload_bytes_since_audit'] += charge; final_r['reconciled_run_records'][-1]['new_payload_bytes'] = charge
    summary.update(new_payload_bytes=charge, remaining_output_bytes=fb['new_output_bytes_remaining'])
    lr, rr = encode(final_l, oldl), encode(final_r, oldr); sr = encode(summary)
    actual = base_charge + len(sr) + max(0, len(lr) - len(oldl)) + max(0, len(rr) - len(oldr))
    if actual == charge:
        break
    charge = actual
else:
    raise AssertionError('Accounting metadata byte count did not converge')
assert summary['remaining_output_bytes'] > 0 and charge < 3000000000
assert lp.read_bytes() == oldl and rp.read_bytes() == oldr
write(ip, inventory_raw); write(lp, lr); write(rp, rr); write(sp, sr)
print(json.dumps(dict(owners=len(owners), owned_seconds=owned, charge=charge,
                      remaining_output_bytes=summary['remaining_output_bytes'],
                      layouts='200/160 (overrun 40 unchanged)', attempts='23/23')))
