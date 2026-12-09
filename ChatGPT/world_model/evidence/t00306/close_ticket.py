"""Reconcile timed owners, close the review, and perform the ten-close harness audit."""
import math
from collections import Counter
from world_model.harness.order_release import D,TICKET,ROUND
from world_model.harness.replay_release import REPO,MODEL,read,digest,require,NO_PROGRESS
from world_model.harness.ticket_budget import QUEUE,locked_queue
from world_model.harness import harness_dashboard as dashboard
from world_model.harness.queue import transition,run
from world_model.evidence.t001b04.close_ticket import usage_at_close
from world_model.evidence.t002s06.close_ticket import stable_page
from world_model.safe_io import write_new_json

def rel(p):return p.relative_to(REPO).as_posix()
def text_new(p,lines):
    with p.open('x',encoding='utf8') as f:f.write('\n'.join(lines)+'\n')
def ticket(q):return next(t for t in q['tickets'] if t['id']==TICKET)
def older(q):return [t for t in q['tickets'] if t['id']!=TICKET]

def audit(q):
    """Read each actual close and owner; historical failures and zero-job refusals stay visible."""
    items=[]
    for t in sorted((v for v in q['tickets'] if v['status'] in dashboard.CLOSED),key=lambda v:v['closed_at']):
        receipts={}; elapsed=0.
        for key,entry in t.get('job_receipts',{}).items():
            p=MODEL/'evidence'/(key+'_owner.result.json');v=read(p)
            require(entry['state']=='settled' and entry['elapsed_seconds']==v['elapsed_seconds']
                and v['accounting']['active_processes']==0,'Unsettled historical owner '+key)
            receipts[key]=dict(path=rel(p),sha256=digest(p),seconds=v['elapsed_seconds'],exit_code=v['exit_code'])
            elapsed+=v['elapsed_seconds']
        ev=REPO/t['outcome']['evidence']
        require(ev.is_file() and len(receipts)==t['used']['jobs'] and math.isclose(elapsed,t['used']['owner_seconds'],abs_tol=1e-8),
                'Close evidence or charges differ '+t['id'])
        items.append(dict(id=t['id'],status=t['status'],closed_at=t['closed_at'],evidence=rel(ev),evidence_sha256=digest(ev),
            jobs=len(receipts),owner_seconds=elapsed,fix_attempts=t['used']['fix_attempts'],receipts=receipts,
            moved_progress=t['moved_progress'],changed_rows=t['outcome'].get('changed_rows',[]),
            km2_production=t['outcome'].get('km2_production',0),km2_accepted=t['outcome'].get('km2_accepted',0)))
    require(len(items)==10 and all(not i['changed_rows'] and not i['moved_progress'] and
        i['km2_production']==i['km2_accepted']==0 for i in items),'Ten-close progress differs')
    return dict(closes=items,counts=dict(Counter(i['status'] for i in items)),jobs=sum(i['jobs'] for i in items),
                owner_seconds=sum(i['owner_seconds'] for i in items),progress=q['progress'],scope='Ten closes including installation. Administrative audit of outcomes, immutable owner results, progress, restrictions and queue; no terrain evaluation.')

def main():
    opened=read(D/'OPEN_QUEUE.json');before=read(QUEUE);t=ticket(before);page=QUEUE.with_name('DASHBOARD.html')
    usage=dashboard.owner_usage(before)
    require(older(before)==older(opened) and before['progress']==opened['progress'] and t['status']=='in_progress'
        and usage['jobs']==5 and usage['pending_seconds']==0 and t['used']['fix_attempts']==1,'Review close state differs')
    ctl=read(D/'CONTROL.json')
    require(ctl['attempts_started']==ctl['layouts_started']==before['cycle']['gate_exceptions']==0,'Hold changed')
    charges={};gates={}
    for j in ctl['jobs']:
        name=j['id'];rec=D/(name+'_owner.result.json');v=read(rec)
        require(digest(D/(name+'_source.py'))==j['sha256'] and t['job_receipts'][ROUND+'/'+name]['elapsed_seconds']==v['elapsed_seconds']
                and v['exit_code']==int(name=='verify_r1') and not v['accounting']['active_processes'],'Owner mismatch '+name)
        charges[name]=dict(exit_code=v['exit_code'],owner_seconds=v['elapsed_seconds'],output_bytes=v['logical_output_bytes'],sha256=digest(rec))
        gates[name]={}
        for role in ['precheck','owner']:
            p=D/(name+'_'+role+'.obligations.json');g=read(p)
            require(g['allowed'] and not g['refusals'] and not g['declaration'].get('accept') and
                (g['declaration']==read(D/'OBLIGATIONS.json') if name.startswith('review') else
                 g['declaration']==read(D/'TILE.json') and len(g['tile_windows'])==2
                 and all(v['passed'] and not v['blocking'] and not v['accepted'] for v in g['results'])),'Geographic scope '+name)
            gates[name][role]=digest(p)
    readback=D/'verify_r2/out/READBACK.json';v=read(readback);review=REPO/v['review']
    author=D/'RECEIVING_ORDER.odt'
    require(v['passed'] and v['rows']==105 and v['contacts']==111 and v['skips']==0 and v['software_tests']==24
        and digest(author)==read(D/'DOCUMENT_READBACK.json')['odt_sha256']
        and all(digest(review/k)==val for k,val in v['outputs'].items()),'Saved output differs')
    previous_cp=MODEL/'evidence/t002s06/checkpoint/CHECKPOINT.json'
    for key,sha in read(previous_cp)['records'].items():
        p={rel(QUEUE):D/'OPEN_QUEUE.json',rel(page):D/'OPEN_DASHBOARD.html'}.get(key,REPO/key)
        require(digest(p)==sha,'Prior close inventory changed '+key)
    require(before['previous_cycles']==opened['previous_cycles']+[dict(opened['cycle'],checkpoint=rel(previous_cp))], 'Cycle history differs')
    order=read(review/'ORDER.json')
    auditfile=D/'TEN_CLOSE_AUDIT.json'
    outcome=dict(status='pass',evidence=rel(readback),summary=rel(D/'RESULT.txt'),author_review=rel(author),audit=rel(auditfile),
        rows=rel(review/'ROWS.json'),contacts=rel(review/'CONTACTS.json'),order=rel(review/'ORDER.json'),checked_rows=105,checked_contacts=111,
        first_physical_local=order['review_frontier_union'],first_signed_tile_district='LP-E023',whole_district_frontier=[],
        charges=charges,ticket_used=dict(t['used']),cycle_used=usage,token_usage=rel(D/'USAGE.json'),changed_rows=[],
        km2_production=0,km2_accepted=0,gate_exceptions=0,attempts_started=0,layouts_started=0,
        ledger_disposition='Review only across all 105 original IDs. Source ledger and every operator, bank and subtype retain their frozen identities.')
    # Trial transition verifies the tenth outcome before reading the fresh chat usage once.
    import copy
    trial=copy.deepcopy(before);transition(trial,TICKET,'pass',outcome);trial['cycle'].update(status='closed',final_usage=usage)
    anticipated=audit(trial)
    require(dashboard.summarize(trial)['closed']==10 and anticipated['counts']=={'pass':7,'fail':1,'blocked':2},'Close milestone differs')
    tokens=usage_at_close()
    if 'raw_total' in tokens:
        tokens['basis']='Latest completed app token event for the fresh LP-T003 chat at close.'
        require(tokens['raw_total']-tokens['cached_input']==tokens['new_input_plus_output'],'Token arithmetic differs')
    write_new_json(D/'USAGE.json',tokens)
    write_new_json(D/'OUTCOME.json',outcome)
    text_new(D/'RESULT.txt',[
        'LP-T003 | PASS | 6 December 2026','',
        'All 105 frozen instances and 111 mapped contacts reconciled to the ledger and boundary contracts. The 19 marked branches have 60 ordered district or open-block segments. Nine contacts have opposite directions on different marked reaches. Every instance has a named decision for its remaining ground.',
        'P12 and P14 each run from E002 into E023 and then marine. Build the marine receiver before the bounded E023 reach and E002 upstream. Both spans agree on every inter-writer donor. Districts intersecting read windows have no additional writer entitlement.',
        'Direct local outlet witnesses: '+', '.join(sorted(order['first_physical']))+'. Prior verified coastal frontages: '+', '.join(order['frontage_first'])+'. Combined local frontier: '+', '.join(order['review_frontier_union'])+'. No complete district qualifies.',
        'The named water handoffs, four-lake route, split outlets, P2 internal terminal, Riftlands exemptions, two basin chains, unowned island and cross-sheet passage are retained. The 20 unlocated registry obligations and 15 unresolved corridors limit geographic certainty. Original C2/L8 pilot sink assignments remain diagnostic.',
        'The first verifier exited 1 with zero output bytes. The corrected owner initializes its fresh output directory, reads the reverse dispatch shards and independently checks the expanded coastal records. All 24 affected software tests passed with zero skips. All four pages opened in Writer and rendered to PDF.',
        f"Five jobs consumed {usage['owner_seconds']:.9f} of 1,800 owner seconds. One fix. No pending reservations, geographic exceptions, attempts or layouts. Zero changed operator/bank rows and zero production or accepted square kilometres.",
        'The tenth-close audit reconciles the ten close records and all timed owner receipts. The three-close halt, LP-T004, terrain execution, production and full attempts 26/27 stay held.',
        'Close token record: '+str(tokens)])
    with locked_queue(QUEUE) as q:
        require(q==before,'Concurrent queue change')
        transition(q,TICKET,'pass',outcome);q['cycle'].update(status='closed',final_usage=usage)
    run('render',QUEUE);n=run('check',QUEUE);closed=read(QUEUE);vsum=dashboard.summarize(closed)
    require(older(closed)==older(opened) and closed['progress']==opened['progress'] and closed['previous_cycles']==before['previous_cycles']
        and ticket(closed)['outcome']==outcome and closed['cycle']['final_usage']==dashboard.owner_usage(closed)==usage
        and NO_PROGRESS in vsum['halts'] and 'This cycle is closed.' in vsum['halts'] and vsum['closed']==10
        and stable_page(page.read_text(encoding='utf8'))==stable_page(dashboard.html_view(closed,vsum,QUEUE)),'Closed queue or dashboard differs')
    a=audit(closed)
    require(a['jobs']==anticipated['jobs'] and a['owner_seconds']==anticipated['owner_seconds'],'Historical charges changed at close')
    a.update(queue_entries=n,previous_nine_closes_exact=True,prior_checkpoint_sha256=digest(previous_cp),precheck_and_execution_gates=gates,
             halts=vsum['halts'],held=['LP-T004','terrain execution','production','full attempt 26','full attempt 27'],
             decision='Continue the standing halt. Only a subsequent author release may admit additional work.')
    write_new_json(auditfile,a)
    text_new(D/'DASHBOARD.txt',[dashboard.text_view(closed,vsum)])
    log=REPO/'AGENTS_LOG.md';original=log.read_bytes()
    entry=f"**6 December, LP-T003 PASS.** Reviewed all 105 districts and 111 contacts. Both signed trunks require marine, LP-E023, then LP-E002. Fourteen districts have local terminal evidence and nine borders have opposing marked reach directions. Five jobs, {usage['owner_seconds']:.6f} owner seconds. Ten closes audited. LP-T004, production and full attempts 26/27 stay held. [Receiving order](ChatGPT/world_model/evidence/t00306/RECEIVING_ORDER.odt)\n\n"
    log.write_bytes(entry.encode('utf8')+original);require(log.read_bytes().endswith(original),'Log history changed')
    files=[p for p in D.rglob('*') if p.is_file()]+[QUEUE,page]
    cp=D/'checkpoint/CHECKPOINT.json'
    write_new_json(cp,dict(ticket=TICKET,status='closed',outcome='pass',ticket_used=t['used'],cycle_usage=usage,readback=rel(readback),
        ten_close_audit=rel(auditfile),queue_tickets_verified=n,dashboard_verified=True,holds=a['held'],records={rel(p):digest(p) for p in files}))
    require(all(digest(REPO/k)==val for k,val in read(cp)['records'].items()),'Checkpoint inventory differs')
    print(n,'valid queue entries;',len(a['closes']),'audited closes;',a['jobs'],'owners;',round(a['owner_seconds'],6),'seconds across ten tickets')
    print(tokens)
if __name__=='__main__':main()
