"""Continue after v6's host reboot without replaying northern steps.

One serial controller, unchanged numerical workers, immutable job boundaries.
Never retry a failed job or overwrite an existing profile/attempt.
"""
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime,timezone
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save
from launch_carrand_scoped_worker_v5 import bound
from carrand_process_identity_v2 import process_identity
from world_model.windows_job import ExclusiveRunLock
from carrand_durable_metadata_v1 import save

CHAIN=E+'carrand_continuation_chain_v7/'
PRIOR=E+'carrand_continuation_chain_v6/'
PLAN=P+'carrand_continuation_plan_v7.json'

def now():return datetime.now(timezone.utc).isoformat()

def terminal(stem,region,step,total):
    rp=E+stem+'.json';r=read(rp)
    assert r['passed'] and not r['changed'] and r['accounting']['active_processes']==0
    c=read(bound(r['result']['control']).relative_to(ROOT).as_posix())
    assert c['passed'] and all(c['checks'].values()) and c['completed_steps']==step and c['inherited_total_steps']==total
    if region!='northern':assert c['initial_region']==region
    keys=(('final_checkpoint','final_commit') if all(k in c for k in ('final_checkpoint','final_commit')) else ('checkpoint','commit','parent_link')) if c.get('raw_growth_complete') else ('checkpoint','commit','parent_link')
    for k in keys:bound(c[k])
    return dict(receipt=ref(rp),control=r['result']['control'],seconds=r['seconds'],
        completed_steps=step,initial_region=region,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'],output_bytes=r['final_output_bytes'])

def boundary(task):
    while True:
        pending=[]
        for hp in sorted((ROOT/CHAIN).glob('HOLD_*.json')):
            rel=hp.relative_to(ROOT).as_posix();h=read(rel);assert h['controller_pid']==os.getpid() and h['reason']
            rp=hp.with_name(hp.name.replace('HOLD_','RELEASE_',1))
            if rp.exists():assert read(rp.relative_to(ROOT).as_posix())['hold']==ref(rel);continue
            ap=hp.with_name(hp.name.replace('HOLD_','ACK_',1))
            if not ap.exists():save(ap.relative_to(ROOT).as_posix(),dict(controller_pid=os.getpid(),hold=ref(rel),acknowledged_utc=now(),next_task=task,worker_active=False,numerical_job_interrupted=False))
            pending.append(hp)
        if not pending:return
        time.sleep(2)

def jobs(plan):
    for r in plan['remaining_small_regions']:
        yield dict(kind='small',region=r,step=300,total=300,stem='carrand_small_region_%03d_full_c050_v3'%r,
            builder='prepare_carrand_small_growth_v3.py',args=[str(r)])
    for block in plan['large_blocks']:
        parent=block['parent_stem']
        for step in range(block['first_step'],block.get('last_step',block['total'])+1):
            region=block['region'];stem=block['stem_pattern']%step
            args=['--step',str(step),'--parent-receipt',E+parent+'.json'] if region=='northern' else ['--step',str(step),'--parent',parent]
            if region in (121,143):args=['segment',*args]
            yield dict(kind='segment',region=region,step=step,total=block['total'],stem=stem,builder=block['builder'],args=args,parent_stem=parent)
            parent=stem

def main():
    root=ROOT/CHAIN;root.mkdir(exist_ok=False);task=None;completed=0
    try:
        with ExclusiveRunLock(ROOT/E/'carrand_orchestration.lock'):
            plan=read(PLAN)
            assert not (ROOT/PRIOR/'STOPPED.json').exists()
            assert not (ROOT/PRIOR/'COMPLETE.json').exists()
            old_launch=read(E+'carrand_continuation_chain_v6_launch.json')
            old_identity=process_identity(old_launch['controller_pid'])
            assert not (old_identity.get('live') and old_identity.get('creation_filetime')==old_launch['creation_filetime'])
            assert plan['prior_launch']==ref(E+'carrand_continuation_chain_v6_launch.json')
            assert plan['prior_start']==ref(PRIOR+'START.json')
            assert plan['prior_release']==ref(PRIOR+'RUN_RELEASE.json')
            terminal121=terminal('carrand_fit_region_121_segment_600_v1',121,600,600)
            assert terminal121['receipt']==plan['terminal_121']['receipt'] and terminal121['control']==plan['terminal_121']['control']
            terminal143=terminal('carrand_fit_region_143_segment_600_v2',143,600,600)
            assert terminal143['receipt']==plan['terminal_143']['receipt'] and terminal143['control']==plan['terminal_143']['control']
            terminal101=terminal('carrand_northern_segment_101_v2','northern',101,300)
            assert terminal101['receipt']==plan['terminal_northern_step101']['receipt'] and terminal101['control']==plan['terminal_northern_step101']['control']
            assert plan['prior_last_result']==ref(PRIOR+'JOB_0005_RESULT.json')
            assert plan['interrupted_start']==ref(PRIOR+'JOB_0006_START.json')
            assert plan['incident']==ref(E+'carrand_v6_step102_reboot_v1.json')
            assert plan['preservation']==ref(E+'carrand_data_preservation_v100.json')
            assert plan['remaining_jobs']==497
            assert not (ROOT/E/'carrand_northern_segment_102_v2.json').exists()
            assert not (ROOT/E/'carrand_northern_segment_102_v3.json').exists()
            assert not (ROOT/E/'carrand_northern_segment_102_v3.work').exists()
            for r in plan['sources']:bound(r)
            save(CHAIN+'START.json',dict(schema='carrand-continuation-chain-v1',controller_pid=os.getpid(),started_utc=now(),plan=ref(PLAN),
                prior_launch=plan['prior_launch'],prior_start=plan['prior_start'],prior_release=plan['prior_release'],
                terminal_121=plan['terminal_121'],terminal_143=plan['terminal_143'],terminal_northern_step101=plan['terminal_northern_step101'],
                prior_last_result=plan['prior_last_result'],interrupted_start=plan['interrupted_start'],
                incident=plan['incident'],preservation=plan['preservation'],sources=plan['sources'],
                total_remaining_jobs=plan['remaining_jobs'],initial_run_release_required=True,serial=True,automatic_retry=False,stop_on_failure=True))
            while not (root/'RUN_RELEASE.json').exists():time.sleep(2)
            assert read(CHAIN+'RUN_RELEASE.json')['start']==ref(CHAIN+'START.json')
            for task in jobs(plan):
                boundary(task)
                for r in plan['sources']:bound(r)
                stem=task['stem']
                for p in (P+stem+'.json',P+stem+'_dependencies.json',E+stem+'.json',E+stem+'.work'):
                    if (ROOT/p).exists():raise ValueError('Fresh continuation target already exists: '+p)
                if task['kind']=='segment':terminal(task['parent_stem'],task['region'],task['step']-1,task['total'])
                reserve=(plan['remaining_jobs']-completed)*268435456+1073741824
                free=shutil.disk_usage(ROOT).free
                if free<reserve:raise ValueError('Insufficient retained-output disk reserve')
                tag='JOB_%04d'%(completed+1)
                save(CHAIN+tag+'_START.json',dict(task=task,started_utc=now(),free_bytes=free,reserved_maximum_bytes=reserve))
                code=subprocess.call([sys.executable,'-X','faulthandler','-B',str(ROOT/T/task['builder']),*task['args']],cwd=ROOT)
                if code:raise ValueError('Profile construction failed: '+str(code))
                for metadata in (P+stem+'.json',P+stem+'_dependencies.json'):
                    read(metadata)
                    with (ROOT/metadata).open('r+b') as stream:stream.flush();os.fsync(stream.fileno())
                code=subprocess.call([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',E+stem+'.json'],cwd=ROOT)
                if code:raise ValueError('Bounded numerical job failed: '+str(code))
                result=terminal(stem,task['region'],task['step'],task['total'])
                save(CHAIN+tag+'_RESULT.json',dict(passed=True,finished_utc=now(),task=task,**result));completed+=1
            save(CHAIN+'COMPLETE.json',dict(passed=True,finished_utc=now(),completed_jobs=completed,all_requested_raw_growth_complete=True,
                native_returns_complete=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False))
    except BaseException as error:
        save(CHAIN+'STOPPED.json',dict(passed=False,stopped_utc=now(),attempted_task=task,completed_jobs=completed,error=repr(error),automatic_retry=False));raise

if __name__=='__main__':main()
