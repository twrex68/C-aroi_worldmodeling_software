"""Reconcile the signed owners, close the queue entry, and independently reopen the dashboard."""
import re
import subprocess
from pathlib import Path

from world_model.evidence.t001b04.close_ticket import usage_at_close
from world_model.harness import harness_dashboard as dash
from world_model.harness.queue import run,transition
from world_model.harness.replay_release import REPO,MODEL,NO_PROGRESS,digest,read,require
from world_model.harness.ticket_budget import QUEUE,locked_queue
from world_model.harness.tile_dispatch_release import D,TICKET,ROUND,STEPS,REPAIR,BUNDLE,RELEASE
from world_model.harness.tile_repair_release import PRIOR
from world_model.safe_io import write_new_json


def rel(path):
    return path.relative_to(REPO).as_posix()


def stable_page(page):
    return re.sub(r'rendered \d{4}-\d\d-\d\d \d\d:\d\d','rendered TIME',page)


def main():
    opened,before = read(D/'OPEN_QUEUE.json'),read(QUEUE)
    page = QUEUE.with_name('DASHBOARD.html')
    prior = read(REPAIR/'checkpoint/CHECKPOINT.json')
    archive = dict(opened['cycle'],checkpoint=rel(REPAIR/'checkpoint/CHECKPOINT.json'))
    require(before['previous_cycles']==opened['previous_cycles']+[archive]
            and before['tickets'][:-1]==opened['tickets'] and before['progress']==opened['progress']
            and before['cycle']['authorized_tickets']==[TICKET], 'Historical queue scope differs')
    for name,sha in prior['records'].items():
        path = {rel(QUEUE):D/'OPEN_QUEUE.json',rel(page):D/'OPEN_DASHBOARD.html'}.get(name,REPO/name)
        require(digest(path)==sha,'Predecessor bytes differ '+name)
    for name,sha in read(PRIOR/'checkpoint/CHECKPOINT.json')['records'].items():
        if name not in (rel(QUEUE),rel(page)):
            require(digest(REPO/name)==sha,'Original evidence differs '+name)
    t=before['tickets'][-1]
    ctl=read(D/'CONTROL.json')
    manifest=read(D/'INPUTS.json')
    require(t['id']==TICKET and t['status']=='in_progress' and t['author_release']==RELEASE
            and t['input_manifest_sha256']==digest(D/'INPUTS.json')
            and all(digest(REPO/n)==sha for n,sha in manifest['files'].items())
            and list(STEPS)==[j['id'] for j in ctl['jobs']] and len(t['job_receipts'])==len(STEPS),
            'Ticket, invocation order or source identity differs')
    charges={}
    for job,control in zip(STEPS,ctl['jobs'],strict=True):
        own=read(D/(job+'_owner.result.json'))
        start=read(D/(job+'_owner.start.json'))
        item=t['job_receipts'][ROUND+'/'+job]
        require(item['state']=='settled' and own['exit_code']==0 and own['accounting']['active_processes']==0
                and own['elapsed_seconds']==item['elapsed_seconds'] and Path(own['start_record'])==D/(job+'_owner.start.json')
                and start['limits']['wall_seconds']==item['reserved_seconds']==120
                and control['sha256']==digest(D/(job+'_source.py'))==digest(D/STEPS[job]), 'Owner receipt differs '+job)
        for stage in ('precheck','owner'):
            g=read(D/f'{job}_{stage}.obligations.json')
            require(g['allowed'] and not g['refusals'] and g['saved_bundle_sha256']==digest(BUNDLE)
                    and g['declaration']==read(REPAIR/'OBLIGATIONS.json') and len(g['results'])==2
                    and [len(w['footprints']) for w in g['tile_windows']]==[4,8]
                    and all(v['passed'] and not v['blocking'] and not v['accepted'] for v in g['results']),
                    'Gate differs '+job+' '+stage)
        charges[job]=dict(owner_seconds=own['elapsed_seconds'],exit_code=own['exit_code'],output_bytes=own['logical_output_bytes'])
    usage=dash.owner_usage(before)
    require(usage==dict(jobs=4,owner_seconds=sum(v['owner_seconds'] for v in charges.values()),pending_seconds=0)
            and ctl['attempts_started']==ctl['layouts_started']==before['cycle']['gate_exceptions']==t['used']['fix_attempts']==0,
            'Usage or holds differ')
    rec=D/'verify_r1/out/READBACK.json'
    verdict=read(rec)
    require(verdict['passed'] and verdict['bundle_sha256']==digest(BUNDLE) and verdict['skips']==0
            and set(verdict['cases'])=={c['folder'] for c in read(BUNDLE)['cases']},'Independent case roster differs')
    cases=verdict['cases']
    lines=['LP-T002S | PASS | 6 December 2026','',
        'Author instruction “proceed” released the district-dispatch follow-up to LP-T002 using the verified LP-T002R input. RELEASE.json records the original instruction and the limited acknowledgement. The original cycle closed blocked before dispatch. The input-repair cycle closed pass after one failed output write and a successful repair.',
        'The normal precheck and the execution gate qualified four geographic ruling overlaps on P12 and eight on P14. All eight distinct rulings were carried through the saved tile companion. No geographic exceptions. The registry still lists 20 unlocated rows and 15 unresolved physical route corridors.',
        'The district instances intersecting the read rectangles were checked separately against the actual finite writers. LP-E002 and LP-E023 each own land cells on both rivers. Only the downstream tile handles the marine terminal at each authored shore. Coordinates are native LP row, column.','']
    for name,v in cases.items():
        lines.append(f"{name} | {v['tiles']} tiles | {v['land_writers']} land cells + {v['marine_cells']} marine = {v['finite']} finite | source {v['source_yx']} to shore {v['shore_yx']} at {v['stage_m']} m | {v['shared_native_cells']} shared native cells | {len(v['seams'])} receiving crossings | {v['reused_batches']} persisted batches reused and {v['resumed_batches']} built.")
    lines += ['','A separate reader traced physical steepest descent from every finite cell and recovered each first trunk station, tile, district, receiver coordinate, receiving height and terminal. All shared read heights and all writer coordinates agreed. The two span choices produced identical physical cells, elevations and receivers per river.',
        'The clean forward and reverse dispatches matched on every saved batch. The partial owner published a proper prefix on every plan. A different process recovered the prefix, skipped its completed dispatch calls and reproduced the full forward commit chain. No owner, receiver or seam-height mismatch was found.',
        f"The fresh verifier also passed {verdict['software_tests']} affected software tests with zero skips. ATTESTATION.json identifies the tested worktree files and owner receipts.",
        '','Settled owner charges']
    lines.extend(f"{job} | exit {v['exit_code']} | {v['owner_seconds']:.6f} seconds | {v['output_bytes']:,} output bytes" for job,v in charges.items())
    lines += [f"LP-T002S used {usage['jobs']}/8 jobs and {usage['owner_seconds']:.6f}/1,792 owner seconds, zero fixes, zero pending seconds.",
        'Earlier closed cycles retain LP-T002 at 1 job / 0.209610 seconds and LP-T002R at 3 jobs / 6.968735 seconds. The successor ceiling subtracts both usages from the original 12 jobs / 1,800 seconds and rounds available seconds down.',
        'New production and accepted area are both 0 km². The 105-row ledger has zero operator or bank changes. Terrain production and full attempts 26/27 remain held. The three-close halt remains in force for other work.']
    assurance=dict(scope='Working-tree bounded district-dispatch execution and affected software tests',
        base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        input_manifest_sha256=digest(D/'INPUTS.json'),readback_sha256=digest(rec),software_tests=verdict['software_tests'],
        skips=0,software={rel(p):digest(p) for p in [D/'verify_r1/out/SOFTWARE.txt',MODEL/'tests/test_trunk_tiles.py',
        MODEL/'tests/test_obligations_gate.py']},receipts={j:digest(D/(j+'_owner.result.json')) for j in charges})
    write_new_json(D/'ATTESTATION.json',assurance)
    tokens=usage_at_close()
    if 'raw_total' in tokens:
        require(tokens['thread'] not in (read(PRIOR/'USAGE.json')['thread'],read(REPAIR/'USAGE.json')['thread']),
                'Token reading belongs to an earlier chat')
        tokens['basis']='Latest completed app usage event for the fresh LP-T002S chat at ticket close.'
        lines.append('Close tokens | {raw_total:,} raw | {cached_input:,} cached input | {new_input_plus_output:,} raw minus cached.'.format(**tokens))
    else:
        lines.append('Close token reading unavailable. '+tokens['reason'])
    write_new_json(D/'USAGE.json',tokens)
    with (D/'RESULT.txt').open('x',encoding='utf8') as f:
        f.write('\n'.join(lines)+'\n')
    outcome=dict(status='pass',evidence=rel(rec),summary=rel(D/'RESULT.txt'),attestation=rel(D/'ATTESTATION.json'),
        charges=charges,ticket_used=t['used'],cycle_used=usage,token_usage=rel(D/'USAGE.json'),changed_rows=[],
        km2_production=0,km2_accepted=0,gate_exceptions=0,attempts_started=0,layouts_started=0,
        ledger_disposition={r:{'basis':'bounded finite land writer; operator and bank unchanged',
                              'cells_per_river_at_each_span':{b:cases[b+'_30']['land_writers'][r] for b in ('p12','p14')}}
                            for r in t['ledger_rows']})
    write_new_json(D/'OUTCOME.json',outcome)
    with locked_queue(QUEUE) as q:
        require(q==before,'Queue changed during close')
        transition(q,TICKET,'pass',outcome)
        q['cycle'].update(status='closed',final_usage=usage)
    run('render',QUEUE)
    count=run('check',QUEUE)
    closed=read(QUEUE)
    view=dash.summarize(closed)
    require(closed['tickets'][:-1]==opened['tickets'] and closed['progress']==opened['progress']
            and closed['previous_cycles']==before['previous_cycles'] and closed['tickets'][-1]['outcome']==outcome
            and closed['cycle']['final_usage']==dash.owner_usage(closed)==usage and NO_PROGRESS in view['halts']
            and 'This cycle is closed.' in view['halts']
            and stable_page(page.read_text(encoding='utf8'))==stable_page(dash.html_view(closed,view,QUEUE)),
            'Closed queue or dashboard differs')
    (D/'DASHBOARD.txt').write_text(dash.text_view(closed,view)+'\n',encoding='utf8')
    log=REPO/'AGENTS_LOG.md'
    entry=(f"**6 December, LP-T002S PASS.** Both river strips dispatched through LP-E002, LP-E023 and their marine terminals at 30 and 80 km. All 38 tile crossings agreed. Fresh-owner restart reused 24 batches. Four jobs used {usage['owner_seconds']:.6f} owner seconds. Production and full attempts 26/27 stay held. [Dispatch readback](ChatGPT/world_model/evidence/t002s06/RESULT.txt)\n\n")
    original=log.read_bytes()
    log.write_bytes(entry.encode('utf8')+original)
    require(log.read_bytes().endswith(original),'Log history differs')
    files=[p for p in D.rglob('*') if p.is_file()]+[QUEUE,page]
    checkpoint=D/'checkpoint/CHECKPOINT.json'
    write_new_json(checkpoint,dict(ticket=TICKET,status='closed',outcome='pass',ticket_used=t['used'],cycle_usage=usage,
        prior_closed_cycles=manifest['closed_cycles'],predecessor_checkpoint_sha256=digest(REPAIR/'checkpoint/CHECKPOINT.json'),
        historical_tickets_exact=True,readback=rel(rec),queue_tickets_verified=count,dashboard_verified=True,halts=view['halts'],
        records={rel(p):digest(p) for p in files}))
    require(all(digest(REPO/k)==v for k,v in read(checkpoint)['records'].items()),'Checkpoint inventory differs')
    print('\n'.join(lines[-4:]))
    print(count,'queue entries and dashboard verified,',len(files),'checkpoint records reopened.')

if __name__=='__main__':
    main()
