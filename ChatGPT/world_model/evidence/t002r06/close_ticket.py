"""Close the input repair against independent saved-file evidence and settled owner receipts."""
import re
from pathlib import Path

from world_model.evidence.t001b04.close_ticket import usage_at_close
from world_model.harness import harness_dashboard as dash
from world_model.harness.queue import run, transition
from world_model.harness.replay_release import MODEL, REPO, NO_PROGRESS, digest, read, require
from world_model.harness.ticket_budget import QUEUE, locked_queue
from world_model.harness.tile_repair_release import D, PRIOR, RELEASE, ROUND, TICKET
from world_model.safe_io import write_new_json

def rel(path):
    return path.relative_to(REPO).as_posix()


def other_tickets(q):
    return [t for t in q['tickets'] if t['id']!=TICKET]


def main():
    opened, before = read(D/'OPEN_QUEUE.json'),read(QUEUE)
    previous=read(PRIOR/'checkpoint/CHECKPOINT.json')
    require(digest(D/'OPEN_QUEUE.json')==previous['records'][rel(QUEUE)] and
            all(digest(REPO/p)==sha for p,sha in previous['records'].items()
                if Path(p).parent != QUEUE.relative_to(REPO).parent),'Historical T002 evidence differs')
    arch=dict(opened['cycle'],checkpoint=rel(PRIOR/'checkpoint/CHECKPOINT.json'))
    require(before['previous_cycles']==opened['previous_cycles']+[arch] and other_tickets(before)==other_tickets(opened)
            and before['progress']==opened['progress'] and before['cycle']['authorized_tickets']==[TICKET],
            'Other tickets, earlier cycles or progress changed')
    t=next(t for t in before['tickets'] if t['id']==TICKET)
    ctl=read(D/'CONTROL.json')
    usage=dash.owner_usage(before)
    jobs=['bind_r1','bind_r2','verify_r1']
    require([j['id'] for j in ctl['jobs']]==jobs and set(t['job_receipts'])=={ROUND+'/'+j for j in jobs}
            and t['used']['fix_attempts']==2 and not t['last_fix_failed'] and not t.get('pending_fix_job')
            and t['agents']==[] and t['budget']==read(D/'RELEASE.json')['budget']
            and t['author_release']==RELEASE and t['input_manifest_sha256']==digest(D/'INPUTS_v2.json')
            and all(digest(REPO/k)==v for k,v in read(D/'INPUTS_v2.json')['files'].items()),
            'Repair state or final identities differ')
    charges={}
    for job,record,code in zip(jobs,ctl['jobs'],[1,0,0],strict=True):
        owner=read(D/(job+'_owner.result.json'))
        start=read(D/(job+'_owner.start.json'))
        charge=t['job_receipts'][ROUND+'/'+job]
        require(owner['exit_code']==code and owner['accounting']['active_processes']==0
                and charge['state']=='settled' and owner['elapsed_seconds']==charge['elapsed_seconds']
                and digest(D/(job+'_source.py'))==record['sha256'] and start['limits']['wall_seconds']==120
                and start['limits']['memory_bytes']==4294967296 and start['limits']['cpu_count']==4,
                'Owner or charge differs: '+job)
        charges[job]=dict(exit_code=code,owner_seconds=owner['elapsed_seconds'],output_bytes=owner['logical_output_bytes'])
    require(usage==dict(jobs=3,owner_seconds=sum(c['owner_seconds'] for c in charges.values()),pending_seconds=0)
            and ctl['attempts_started']==ctl['layouts_started']==before['cycle']['gate_exceptions']==0,
            'Cycle usage or holds differ')
    bundle=D/'bind_r2/out/BOUND.json'
    rec=D/'verify_r1/out/READBACK.json'
    data=read(rec)
    require(data['passed'] and data['bundle_sha256']==digest(bundle),'Independent reader differs')
    bound=read(bundle)
    for window in bound['windows']:
        require(digest(bundle.parent/window['file'])==window['sha256'],'Saved field identity differs')
    readback=read(PRIOR/'READBACK.json')
    for gate_file in ('verify_r1_precheck.obligations.json','verify_r1_owner.obligations.json'):
        gate=read(D/gate_file)
        require(gate['allowed'] and not gate['refusals'] and gate['saved_bundle_sha256']==digest(bundle)
                and gate['declaration']==read(D/'OBLIGATIONS.json')
                and not gate['declaration'].get('accept') and gate['registry_sha256']==data['registry_sha256'],
                'Unverified gate decision')
        for w, hit, earlier in zip(gate['tile_windows'],gate['results'],readback['windows'].values(),strict=True):
            require(w['bbox']==earlier['native_bbox'] and hit['passed'] and not hit['blocking'] and not hit['accepted']
                    and set(w['footprints'])==set(earlier['blocking'])==
                    {h['obligation_id'] for h in hit['hits'] if h['flag']=='VERIFIED_TILE_INPUT'},'Window gate differs')
            for folder,case in w['cases'].items():
                other=data['cases'][folder]
                require(other['finite_cells']==case['finite'] and other['bbox']==w['bbox'] and
                        other['source_yx']==case['start_yx'] and other['shore_yx']==case['shore_yx']
                        and all(other['ruling_cells'][k]['window_cells']==v['cells'] and
                                other['ruling_cells'][k]['finite_cells']==case['ruling_counts'][k]
                                for k,v in w['footprints'].items()),'Saved reader differs from gate '+folder)
    require(sum(c['tiles_read'] for c in data['cases'].values())==42 and
            set(data['cases'])=={c['folder'] for c in read(PRIOR/'INDEX.json')['cases']},'Four saved plans required')
    # These guards use only completed records and never start another geographic job.
    from world_model.harness.tile_repair_release import acknowledged
    last=read(D/'RELEASE.json')['acknowledged_closes']
    require(acknowledged(before,t,last) and not acknowledged(before,t,last[::-1])
            and not acknowledged(before,t|dict(id='LP-T003'),last)
            and not acknowledged(before,t|dict(author_release=''),last)
            and not acknowledged(before,before['tickets'][0],last)
            and not acknowledged(before|dict(cycle=before['cycle']|dict(authorized_tickets=[TICKET,'LP-T003'])),t,last),
            'Release acknowledgement is not limited to this ticket')
    tokens=usage_at_close()
    if 'raw_total' in tokens:
        require(tokens['thread']!=read(PRIOR/'USAGE.json')['thread'],'Token event belongs to predecessor chat')
        tokens['basis']='Latest completed app usage event for the fresh T002R chat at ticket close.'
    write_new_json(D/'USAGE.json',tokens)
    seconds=usage['owner_seconds']
    lines=[
        'LP-T002R | PASS | 6 December 2026','',
        'The 6 December author instruction was “proceed with fixes”. The release covered the missing input controls identified at the blocked T002 close.',
        'The opening check verified all 40 T002 checkpoint entries, both registered input hashes and the four native journals. All earlier close records and receipts remain intact.',
        'The normal gate on the saved bundle admitted all 4 P12 and 8 P14 hits for the same eight distinct rulings. The independent owner reopened both grids, all four payloads and 42 tile read views. Exact cell masks, journal sources, shore stages and native coordinates agree at both spans.','',
        'All coordinates below are native LP row, column. Window bounds are half open.',
        'P12 [3248,6107,3504,6429], 860 finite cells at each span, 9/4 tile views at 30/80 km. Ledger sink (3371,6217), label 4592, strip start (3369,6223), east shore (3344,6332) at 0 m. Of 401 source cells in the window, 48 lie on the strip. All 860 trial cells and the shore agree.',
        'P14 [2989,5997,3361,6520], 1,917 finite cells at each span, 21/8 tile views. Ledger sink (3241,6169), label 4451, strip start (3237,6148), northeast shore (3085,6423) at 0 m. Of 296 source cells in the window, 19 lie on the strip. All 1,917 trial cells and the shore agree.',
        'The P12 window includes 59 P14 source-label cells off the strip. The P14 window includes 41 P12 source cells, 801 P12 trial cells and its shore off the P14 strip. These role counts can overlap.',
        'P6 label 2823 and its ledger sink (2716,5897) are outside both windows. Its east shore (2990,6442) is one marine cell in the P14 window, outside the finite strip and all tile read rectangles at both spans.',
        'The complete 14-basin Palantine roster, destinations, P2 closure and five Riftlands surface-route exemptions travel with the input. Bound source labels occupy 460 window cells on P12 and 337 on P14.',
        'LP-2 lies east of the central eastern range along its upper two thirds. The six named provinces LP-RC21, 15, 07, 04, 39 and 79 bind to raster region 6, raised ridge and hill. Its 13,731 P14 window cells all lie off-strip and outside the tile read rectangles. The P12 window contains none.',
        'The D-111 hill-country patch in LP-E023 occupies 4,744 reviewed cells of block 35/65. P12 includes all 4,744 and P14 includes 61. Both strips and their tile read rectangles miss the patch at both spans.',
        'The 15 unresolved physical route corridors and 20 rows without locators remain recorded by the gate. The two verified native trial footprints establish neither final 50 m courses nor final channel widths. P6 has source and shore controls only.','',
        'Successor input: bind_r2/out/BOUND.json, P12.npz and P14.npz, the four original journals and world_model.saved_tile_controls.read_bound_tiles. Read rectangles touch LP-E002 and LP-E023. A separately registered district-dispatch check can now test finite-cell writers, marine receiving cells, shared elevations and fresh-owner restart through dispatch at both spans.',
        'No district dispatch, terrain production, bank/operator changes, accepted area, layouts or full attempts. Production and full attempts 26/27 remain held.','',
        'The first owner passed its geographic checks and exited 1 before saving output. The supervisor supplied a fresh parent; the first worker opened an NPZ before creating its output directory. The corrected writer created the directory and completed with the same controls. The failed receipt is retained.',
        *[f"{j}: exit {v['exit_code']}, {v['owner_seconds']:.6f} owner seconds, {v['output_bytes']:,} output bytes." for j,v in charges.items()],
        f'3/4 jobs, {seconds:.6f}/600 owner seconds, 2/2 fix attempts, 0 subagents, 0 pending seconds and 0 gate exceptions. The T002R cycle closed with zero new production or accepted area and zero ledger rows changed. The three-close halt applies to further work.'
    ]
    if 'raw_total' in tokens:
        lines.append('Close tokens: {raw_total:,} raw, {cached_input:,} cached input, {new_input_plus_output:,} raw minus cached.'.format(**tokens))
    else:
        lines.append('Close token reading unavailable: '+tokens['reason'])
    with (D/'RESULT.txt').open('x',encoding='utf8') as out:
        out.write('\n'.join(lines)+'\n')
    outcome=dict(status='pass',evidence=rel(rec),summary=rel(D/'RESULT.txt'),bundle=rel(bundle),
        bundle_sha256=digest(bundle),gate=rel(D/'verify_r1_owner.obligations.json'),charges=charges,
        ticket_used=t['used'],cycle_used=usage,token_usage=rel(D/'USAGE.json'),km2_production=0,km2_accepted=0,
        changed_rows=[],attempts_started=0,layouts_started=0,gate_exceptions=0,
        ledger_disposition={r:'Saved tile controls verified. District dispatch requires a separately scoped run.' for r in t['ledger_rows']},
        successor='Check the finite land writers, marine receivers, shared heights and fresh-owner restart through LP-E002/LP-E023 dispatch at both saved spans. Separate registration and release required.')
    write_new_json(D/'OUTCOME.json',outcome)
    with locked_queue(QUEUE) as q:
        require(q==before,'Concurrent change during close')
        transition(q,TICKET,'pass',outcome)
        q['cycle'].update(status='closed',final_usage=usage)
    run('render',QUEUE)
    count=run('check',QUEUE)
    live=read(QUEUE)
    require(other_tickets(live)==other_tickets(opened) and live['previous_cycles']==before['previous_cycles']
            and live['progress']==opened['progress'] and dash.owner_usage(live)==usage
            and next(t for t in live['tickets'] if t['id']==TICKET)['outcome']==outcome,'Queue close differs')
    view=dash.summarize(live)
    page=QUEUE.with_name('DASHBOARD.html')
    def normalize(s):
        return re.sub(r'rendered \d{4}-\d\d-\d\d \d\d:\d\d','rendered TIME',s)
    require(normalize(page.read_text(encoding='utf8'))==normalize(dash.html_view(live,view,QUEUE))
            and NO_PROGRESS in view['halts'] and 'This cycle is closed.' in view['halts'],'Dashboard differs')
    (D/'DASHBOARD.txt').write_text(dash.text_view(live,view)+'\n',encoding='utf8')
    log=REPO/'AGENTS_LOG.md'
    entry=(f'**6 December, LP-T002R PASS.** The saved P12 and P14 inputs carry all eight geographic rulings at both spans. '
           f'The independent reader checked 42 tile views. Three jobs used {seconds:.6f} owner seconds, including the first output-write failure. '
           'District dispatch requires a separate scope. Production and full attempts 26/27 stay held. [Input repair](ChatGPT/world_model/evidence/t002r06/RESULT.txt)\n\n')
    original=log.read_bytes()
    log.write_bytes(entry.encode('utf8')+original)
    files=[p for p in D.rglob('*') if p.is_file()] + [QUEUE,page]
    cp=D/'checkpoint/CHECKPOINT.json'
    write_new_json(cp,dict(ticket=TICKET,status='closed',outcome='pass',ticket_used=t['used'],cycle_usage=usage,
        previous_closes_exact=True,predecessor_checkpoint_sha256=digest(PRIOR/'checkpoint/CHECKPOINT.json'),
        prior_cycle_usage=previous['cycle_usage'],queue_tickets_verified=count,dashboard_verified=True,halts=view['halts'],
        gate=rel(D/'verify_r1_owner.obligations.json'),readback=rel(rec),records={rel(p):digest(p) for p in files}))
    require(all(digest(REPO/k)==v for k,v in read(cp)['records'].items()),'Checkpoint readback differs')
    print('\n'.join(lines[-5:]))
    print('Queue, dashboard and checkpoint verified.')

if __name__=='__main__':
    main()
