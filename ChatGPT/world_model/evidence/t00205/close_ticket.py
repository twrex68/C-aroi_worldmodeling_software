"""Reconcile the geographic refusal with the separate registry queries and the immutable owner."""
import json
import re
import subprocess

from world_model.evidence.t001b04.close_ticket import usage_at_close
from world_model.harness import harness_dashboard as dashboard, tile_release as scope
from world_model.harness.path_gate import validate
from world_model.harness.queue import run, transition
from world_model.harness.replay_release import REPO, MODEL, NO_PROGRESS, digest, read, require
from world_model.harness.ticket_budget import QUEUE, locked_queue
from world_model.safe_io import write_new_json

D = scope.DIRECTORY
PREFIX = D.relative_to(REPO).as_posix() + '/'


def baseline():
    rev = read(scope.RELEASE)['prerequisite_commit']
    return json.loads(subprocess.check_output(['git', 'show', rev+':'+QUEUE.relative_to(REPO).as_posix()],cwd=REPO))


def verify_refusal():
    gate = read(D/'index_r1_precheck.obligations.json')
    require(gate['allowed'] is False and gate['refusals'] and not gate['declaration'].get('accept')
            and gate['declaration'] == read(D/'OBLIGATIONS.json')
            and gate['registry_sha256'] == digest(MODEL/'obligations/REGISTRY.json'), 'Wrong gate record')
    groups = {}
    for basin, region, result in zip(('P12','P14'),gate['regions'],gate['results'],strict=True):
        independent = read(D/(basin+'-window.json'))
        ids = result['blocking']
        require(ids == independent['blocking'] and result['cells'] == independent['cells']
                and result['region'] == independent['region'] and not result['accepted'], 'Lookup disagreement')
        groups[basin] = dict(native_bbox=region['bbox'], blocking=ids,
            ruling_sources=[dict(id=h['obligation_id'], carrier=h['carrier'], decision=h['decision'],
            file=h['source_file'],line=h['source_line']) for h in independent['hits'] if h['flag']=='BLOCK'])
    require(len(gate['refusals']) == sum(len(r['blocking']) for r in groups.values()), 'Unexplained refusal')
    require(not (D/'index_r1').exists() and not list(D.glob('index_r1_owner*')), 'Unexpected geographic owner')
    index = read(D/'INDEX.json')
    for item in index['cases']:
        journal = scope.REPORT.parent/'build_r1/out'/item['folder']/'journal'
        commit = journal/'commit-000001.json'
        require(digest(commit)==item['commit_sha256'] and digest(journal/read(commit)['blob']['path'])
                ==item['blob_sha256'], 'Saved tt27 identity changed at close')
    return dict(status='blocked',location='index_r1 normal geographic precheck',gate=PREFIX+'index_r1_precheck.obligations.json',
        gate_sha256=digest(D/'index_r1_precheck.obligations.json'),windows=groups,index=PREFIX+'INDEX.json',
        reopening='Four original indexes reopened and all four opaque payloads hash-verified. Independent saved tt27 summary checked.',
        terrain_worker_started=False,first_unmatched_cell=None,
        reason='The precheck stopped execution before any finite-cell comparison or district dispatch.',
        inherited_exceptions=False,unlocated_rows=gate['results'][0]['untested_without_locator'],
        unresolved_route_corridors=len(gate['results'][0]['unresolved_route_corridors']))


def main():
    before = read(QUEUE)
    base = baseline()
    ticket = next(t for t in before['tickets'] if t['id']==scope.TICKET)
    usage = dashboard.owner_usage(before)
    result = read(D/'checks_r1_owner.result.json')
    ctl = read(D/'CONTROL.json')
    charge = ticket['job_receipts']
    require(ticket['status']=='in_progress' and set(charge)=={'t00205/checks_r1'}
            and charge['t00205/checks_r1']['state']=='settled' and result['exit_code']==0
            and result['accounting']['active_processes']==0 and charge['t00205/checks_r1']['elapsed_seconds']
            ==ticket['used']['owner_seconds']==result['elapsed_seconds'] and usage==dict(jobs=1,
            owner_seconds=result['elapsed_seconds'],pending_seconds=0) and read(D/'checks_r1/out/RESULT.json')['passed']
            and len(ctl['jobs'])==1 and ctl['jobs'][0]['sha256']==digest(D/'checks_r1_source.py')
            ==digest(D/'admission_checks.py') and read(D/'checks_r1_owner.obligations.json')['allowed']
            and ctl['attempts_started']==ctl['layouts_started']==before['cycle']['gate_exceptions']==0, 'Charge or owner differs')
    prior = read(scope.PRIOR/'checkpoint/CHECKPOINT.json')
    archived = dict(base['cycle'],status='closed',final_usage=prior['cycle_usage'],
        checkpoint='ChatGPT/world_model/evidence/t001c04/checkpoint/CHECKPOINT.json')
    require(before['previous_cycles']==base['previous_cycles']+[archived]
            and [t for t in before['tickets'] if t['id']!=scope.TICKET]==
            [t for t in base['tickets'] if t['id']!=scope.TICKET], 'Historical ticket or cycle changed')
    rec = verify_refusal()
    write_new_json(D/'READBACK.json',rec)
    token = usage_at_close()
    if 'raw_total' in token:
        token['basis']='Latest completed app usage event from the fresh LP-T002 chat at close.'
    write_new_json(D/'USAGE.json',token)
    seconds = usage['owner_seconds']
    lines = ['LP-T002 | BLOCKED | 5 December 2026','',
        'The normal obligations precheck refused the first geographic worker before reservation.',
        'Independent registry window queries reproduce all twelve overlaps, covering eight distinct rulings.',
        'Native row/column bounds below are half open. Each window contains the full saved arrays for both spans.']
    for name,r in rec['windows'].items():
        lines += [name+' '+str(r['native_bbox']), *('  '+oid for oid in r['blocking'])]
    lines += ['', 'The original 30/80 km indexes and signed terrain payload identities reopened on P12 (9/4 tiles) and P14 (21/8).',
        'The saved tile read rectangles intersect LP-E002 and LP-E023 district blocks. E008 and E024 are dependency witnesses elsewhere.',
        'Existing tt27 source and shore controls and its historical acceptances are recorded in the old journal.',
        'T002 has no input binding admitted by the current gate for these eight geographical obligations.',
        'The missing controls cover Palantine routing, P6/P12/P14 outlets, LP-2 rough country and hill country at block 35/65.',
        'The author decision concerns a bounded successor to carry those existing rulings through its consumer.',
        'Finite-cell writer assignment, district dispatch, receiving cells, shared heights and fresh-owner restart remain untested here.',
        'There is no first differing terrain cell. The first stop was the geographic precheck.',
        '', 'T001C verified at ae7285231, including all 119 checkpoint records. The archived cycle retains 14 jobs and 499.897136 seconds.',
        f'T002 used one admission-test job of 12, {seconds:.6f} of 1,800 owner seconds, zero pending seconds and zero gate exceptions.',
        'One administrative fix corrected a reserved Python keyword in the close script before it executed. Zero geographic retries.',
        'Zero terrain jobs, new production or accepted area, operator/bank changes, layouts or attempts. Production and full attempts 26/27 stay held.']
    if 'raw_total' in token:
        lines.append('Fresh chat close tokens: {raw_total:,} raw, {cached_input:,} cached, {new_input_plus_output:,} raw minus cached.'.format(**token))
    else:
        lines.append('Fresh chat token reading unavailable: '+token['reason'])
    (D/'RESULT.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
    outcome = dict(status='blocked',evidence=PREFIX+'READBACK.json',summary=PREFIX+'RESULT.txt',gate=rec['gate'],
        blockers={n:r['blocking'] for n,r in rec['windows'].items()}, ticket_used=ticket['used'], cycle_used=usage,
        job_receipts=charge,token_usage=PREFIX+'USAGE.json',km2_production=0,km2_accepted=0,changed_rows=[],
        attempts_started=0,layouts_started=0,ledger_disposition={n:'Read-rectangle overlap only. Geographic precheck refused before operator or bank dispatch.'
        for n in ticket['ledger_rows']})
    write_new_json(D/'OUTCOME.json',outcome)
    follow = dict(id='LP-T002R',type='code',title='Carry the P12 and P14 rulings into the saved tile input',
        status='queued',discovered_from=scope.TICKET,depends_on=['LP-T001C'],ledger_rows=ticket['ledger_rows'],
        consuming_step='Qualify the input for any successor to the blocked district-dispatch check.',
        hypothesis='Bind the registered route identities, rough-region mask and reviewed block patch to the exact saved windows and finite strip footprint.',
        frozen_inputs=[dict(path=rec['gate'],sha256=rec['gate_sha256']),dict(path=PREFIX+'INDEX.json',sha256=digest(D/'INDEX.json'))],
        stop='First unresolved ruling, spatial mismatch or gate refusal. Author release required before execution.',
        needs_author=True,budget=dict(jobs=4,owner_seconds=600,fix_attempts=2,subagents=0),
        used=dict(jobs=0,owner_seconds=0,fix_attempts=0),agents=[])
    follow['pass']='An independent reader demonstrates the applicable controls on both current windows and the normal gate admits the verified input.'
    with locked_queue(QUEUE) as live:
        require(live==before,'Concurrent queue change')
        transition(live,scope.TICKET,'blocked',outcome)
        live['cycle'].update(status='closed',final_usage=usage)
        live['tickets'].append(follow)
        validate(live)
    run('render',QUEUE)
    count = run('check',QUEUE)
    live = read(QUEUE)
    require(live['previous_cycles']==before['previous_cycles'] and live['progress']==base['progress']
        and dashboard.owner_usage(live)==usage and next(t for t in live['tickets'] if t['id']==scope.TICKET)['outcome']==outcome
        and [t for t in live['tickets'] if t['id'] not in (scope.TICKET,follow['id'])]==
            [t for t in base['tickets'] if t['id']!=scope.TICKET], 'Prior state or T002 close differs')
    view = dashboard.summarize(live)
    page = QUEUE.with_name('DASHBOARD.html')
    def normal(s):
        return re.sub(r'rendered \d{4}-\d\d-\d\d \d\d:\d\d','rendered TIME',s)
    require(normal(page.read_text(encoding='utf8'))==normal(dashboard.html_view(live,view,QUEUE))
            and NO_PROGRESS in view['halts'] and 'This cycle is closed.' in view['halts'], 'Dashboard differs')
    (D/'DASHBOARD.txt').write_text(dashboard.text_view(live,view)+'\n',encoding='utf8')
    log = REPO/'AGENTS_LOG.md'
    line = (f'**5 December, LP-T002 BLOCKED.** The four tt27 indexes reopened. The normal gate refused both geographic windows on eight rulings before district dispatch. '
        f'One admission-test job used {seconds:.6f} owner seconds. Production and full attempts 26/27 stay held. [Refusal and close](ChatGPT/world_model/evidence/t00205/RESULT.txt)\n\n')
    original = log.read_bytes()
    log.write_bytes(line.encode('utf8')+original)
    files = [p for p in D.iterdir() if p.is_file()] + [D/'checks_r1/out/RESULT.json',QUEUE,page]
    path = D/'checkpoint/CHECKPOINT.json'
    write_new_json(path,dict(ticket=scope.TICKET,status='closed',outcome='blocked',ticket_used=ticket['used'],
        cycle_usage=usage,prior_cycle_usage=prior['cycle_usage'],prior_tickets_exact=True,
        queue_tickets_verified=count,dashboard_verified=True,halts=view['halts'],followup=follow['id'],
        records={p.relative_to(REPO).as_posix():digest(p) for p in files}))
    require(all(digest(REPO/k)==v for k,v in read(path)['records'].items()), 'T002 checkpoint readback differs')
    print('\n'.join(lines[-4:]))
    print(count,'queue entries verified; dashboard and checkpoint verified.')


if __name__ == '__main__':
    main()
