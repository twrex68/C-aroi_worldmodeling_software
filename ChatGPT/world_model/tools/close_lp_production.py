"""Reconcile an authorized LP production round, distinguishing construction from short tests."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'ChatGPT'))
from world_model.evidence.ap25.close import encode,LEDGER,RETENTION
from world_model.evidence_retention import retained_json

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)

def owner_usage(result,start):
    seconds=result['elapsed_seconds']
    if isinstance(seconds,(int,float)) and not isinstance(seconds,bool) and math.isfinite(seconds) and seconds>=0:
        return float(seconds),float(seconds),None
    if seconds is None and result['state']=='HOST_INTERRUPTED' and result.get('reconciled_after_host_event') and result['accounting']['active_processes']==0:
        ceiling=start['limits']['wall_seconds']
        if not 0<ceiling<=600:
            raise ValueError('Interrupted owner lacks a bounded reservation')
        return 0.,float(ceiling),'Actual elapsed time unavailable after host interruption; full bounded wall allowance charged conservatively.'
    raise ValueError('Unqualified owner runtime')

def close(round_id,base,extra):
    folder=ROOT/'ChatGPT/world_model/evidence'/round_id
    ctl=json.loads((folder/'CONTROL.json').read_bytes())
    checkpoint=folder/'checkpoint/CHECKPOINT.json';inventory=checkpoint.with_name('RETENTION.json')
    assert not checkpoint.exists() and ctl['attempts_started']==0
    layouts=ctl['layouts_started']
    if layouts:
        use=json.loads((folder/'LAYOUT_USE.json').read_bytes())
        assert layouts==use['layouts_rendered']==1 and use['new_layout_allowance']==0
        receipt=json.loads((folder/use['receipt']).read_bytes())
        plate=folder/use['revisions'][-1]
        assert use['inspected_at_native_scale'] and receipt['status']=='PASS' and receipt['review_only']
        assert receipt['image']==plate.name and sha256(plate.read_bytes()).hexdigest()==receipt['sha256']
    docs=[ROOT/LEDGER,ROOT/RETENTION];old=[git('show',base+':'+p.relative_to(ROOT).as_posix()) for p in docs]
    le,ret=map(json.loads,old)
    assert all(encode(obj,src)==src for obj,src in zip((le,ret),old))
    ids=[j['id'] for j in ctl['jobs']]
    assert set(ids)=={p.name.split('_owner.')[0] for p in folder.glob('*_owner.result.json')}
    hours=0.;measured_hours=0.;tests=0.;stamps=[];unmeasured=[]
    existing={row.get('result') for row in le['owners']}
    for job in ids:
        stem=folder/(job+'_owner');r=stem.with_suffix('.result.json')
        rec=json.loads(r.read_bytes());start=json.loads(stem.with_suffix('.start.json').read_bytes())
        assert retained_json(stem.with_suffix('.obligations.json'))['allowed'] and rec['accounting']['active_processes']==0
        assert str(r) not in existing and start['limits']['wall_seconds']<=600
        actual,sec,note=owner_usage(rec,start);hours+=sec;measured_hours+=actual;stamps.append(rec['written_utc'])
        if note:unmeasured.append(dict(result=str(r),reserved_seconds=sec,reason=note))
        test=job.startswith(('suite_','fixtures_','fixture_'))
        tests+=sec if test else 0.
        auth='standing_short_test_20261114' if test else 'D116_D117_full_LP_production_20261127'
        row=dict(result=str(r),seconds=rec['elapsed_seconds'],state=rec['state'],exit_code=rec['exit_code'],active_processes=0,peak_memory_bytes=rec['accounting'].get('reported_peak_job_memory_bytes'),source='codex_'+round_id,authority=auth)
        if note:row.update(charged_seconds=sec,accounting_basis=note)
        le['owners'].append(row)
    stamp=max(stamps)
    le['new_owned_seconds']+=measured_hours;le['new_execution_seconds_charged']+=hours
    le['new_execution_seconds_remaining']-=hours
    plan=le['production_focused_plan_20261106'];policy=plan['allowance_replacement_20261108'];balance=policy['close_20261109']
    balance['comparison_layouts_used_cumulative']+=layouts
    plan['charged_seconds_this_cycle']+=hours;plan['execution_remaining_seconds']=le['new_execution_seconds_remaining']
    balance['charged_seconds_receiving_join_cycle']=round(balance['charged_seconds_receiving_join_cycle']+hours,2)
    policy['charged_since_approval_seconds']=round(policy['charged_since_approval_seconds']+hours,2)
    track=le.setdefault('lp_full_production_20261127',dict(authority='D-116, D-117 and subsequent direction to carve the five marked plates and continue full LP terrain',charged_seconds=0.,rounds=[]))
    track['charged_seconds']+=hours-tests;track['rounds'].append(dict(round=round_id,work_order=ctl['authority'],production_seconds=hours-tests,short_test_seconds=tests))
    if tests:
        st=le['standing_short_test_policy_20261114'];st['actual_usage_seconds']+=tests;st['latest_checkpoint']=str(checkpoint)
    le['written_utc']=ret['written_utc']=stamp;le['new_payload_inventories'].append(str(inventory))
    selection=[folder.relative_to(ROOT).as_posix(),*extra]
    tree=git('ls-tree','-r','-l','-z',base,'--',*selection)
    before={}
    for row in tree.split(b'\0'):
        if row:
            meta,name=row.split(b'\t',1);before[name.decode('utf8')]=int(meta.split()[-1])
    paths={p for p in folder.rglob('*') if p.is_file()}|{ROOT/p for p in extra}
    entries=[]
    for p in sorted(paths-{inventory,checkpoint}):
        rel=p.relative_to(ROOT).as_posix();data=p.read_bytes()
        entries.append(dict(path=rel,sha256=sha256(data).hexdigest(),bytes=len(data),growth=max(0,len(data)-before.get(rel,0)),new=rel not in before))
    iv=encode(dict(base=base,written_utc=stamp,files=entries));minimum=sum(e['growth'] for e in entries)+len(iv)
    ret['reconciled_run_records'].append(dict(inventory=str(inventory),sha256=sha256(iv).hexdigest(),written_utc=stamp,new_file_count=sum(e['new'] for e in entries)+2,included_in_audit_closing_baseline=False))
    summary=dict(state='CLOSED',written_utc=stamp,owners=len(ids),owned_seconds=measured_hours,production_seconds=hours-tests,short_test_seconds=tests,attempts_used=le['candidate_attempts_used'],new_attempts=0,new_layouts=layouts,layouts_used=balance['comparison_layouts_used_cumulative'],layouts_allowed=policy['comparison_layouts_cumulative_ceiling'],publication_attestation=False,new_storage_credit_bytes=0)
    if unmeasured:summary.update(execution_seconds_charged=hours,unmeasured_owner_reservations=unmeasured)
    used=balance['new_output_bytes_this_cycle'];free=balance['new_output_bytes_remaining'];rem=policy['new_output_bytes_remaining_at_record']
    total=le['new_cycle_payload_bytes'];retained=ret['new_payload_bytes_since_audit'];charge=minimum
    for _ in range(12):
        balance.update(new_output_bytes_remaining=free-charge,new_output_bytes_this_cycle=used+charge)
        policy['new_output_bytes_remaining_at_record']=rem-charge
        le['new_cycle_payload_bytes']=total+charge;ret['new_payload_bytes_since_audit']=retained+charge
        ret['reconciled_run_records'][-1]['new_payload_bytes']=charge
        summary.update(new_payload_bytes=charge,remaining_output_bytes=free-charge)
        lr,rr,cp=encode(le,old[0]),encode(ret,old[1]),encode(summary)
        actual=minimum+len(cp)+max(0,len(lr)-len(old[0]))+max(0,len(rr)-len(old[1]))
        if actual==charge:break
        charge=actual
    else:raise ValueError('Storage charge did not converge')
    assert charge<=free
    outputs=[(inventory,None,iv),(docs[0],old[0],lr),(docs[1],old[1],rr),(checkpoint,None,cp)]
    checkpoint.parent.mkdir(exist_ok=True)
    for path,prior,_ in outputs:assert (path.read_bytes() if path.exists() else None)==prior,path
    for path,prior,content in outputs:
        temp=path.with_name(path.name+'.'+round_id+'.tmp')
        with temp.open('xb') as stream:
            stream.write(content);stream.flush();os.fsync(stream.fileno())
        os.replace(temp,path)
    assert all(path.read_bytes()==v for path,_,v in outputs)
    print(cp.decode())
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('round');p.add_argument('base');p.add_argument('--extra',nargs='*',default=[])
    a=p.parse_args();close(a.round,a.base,a.extra)
