"""Complete the remaining58 inherited600-step regions, serially and once."""
import datetime
import os
import shutil
import subprocess
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from prepare_carrand_texture_growth_v1 import prepare
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN as PARENT
from launch_carrand_scoped_worker_v5 import bound
from world_model.windows_job import ExclusiveRunLock

CHAIN=E+'carrand_texture_growth_chain_v1/'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def terminal(region):
    stem='carrand_texture_region_%03d_full_c050_v1'%region;r,rr=passed(stem);c=read(r['result']['control']['path'])
    assert c['raw_growth_complete'] and c['passed'] and all(c['checks'].values())
    assert c['initial_region']==region and c['completed_steps']==c['inherited_total_steps']==600
    assert len(c['checkpoints'])==12 and c['chunk_steps']==50
    for p in c['checkpoints']:bound(p['checkpoint']);bound(p['commit'])
    return dict(initial_region=region,receipt=rr,control=r['result']['control'],completed_steps=600,
        seconds=r['seconds'],model_cells=c['model_cells'],output_bytes=r['final_output_bytes'],
        peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'],final_checkpoint=c['final_checkpoint'])

def main():
    held('texture_working_growth_v1');root=ROOT/CHAIN;root.mkdir(exist_ok=False);rows=[];region=None
    try:
        with ExclusiveRunLock(ROOT/E/'carrand_auxiliary_serial.lock'):
            proof,pr=passed('carrand_texture_growth_equivalence_v1');eq=read(proof['result']['control']['path'])
            assert eq['exact_whole_schedule_equivalence'] and eq['maximum_float64_difference_m']==0
            result,rr=passed('carrand_texture_fine_verify_v1');batch=read(result['result']['control']['path'])
            assert len(batch['regions'])==59 and all(r['inherited_tile_steps']==600 for r in batch['regions'])
            rows=[terminal(77)];queue=sorted((r for r in batch['regions'] if r['initial_region']!=77),key=lambda r:(-r['model_cells'],r['initial_region']))
            cfg=read(P+'carrand_texture_region_077_full_c050_v1.json')
            sources={r['path']:r for r in read(cfg['inputs']['provenance_dependencies']['path'])['sources']}
            sources[T+'run_carrand_texture_growth_chain_v1.py']=ref(T+'run_carrand_texture_growth_chain_v1.py')
            sources=[sources[k] for k in sorted(sources)]
            save(CHAIN+'START.json',dict(passed=True,controller_pid=os.getpid(),started_utc=now(),source=ref(T+'run_carrand_texture_growth_chain_v1.py'),
                parent_boundary=ref(PARENT+'ACK_texture_working_growth_v1.json'),sources=sources,equivalence=proof['result']['control'],
                equivalence_receipt=pr,resampling=result['result']['control'],resampling_receipt=rr,
                remaining_regions=[r['initial_region'] for r in queue],already_complete=rows,serial=True,automatic_retry=False,stop_on_failure=True))
            for item in queue:
                held('texture_working_growth_v1')
                for source in sources:bound(source)
                region=item['initial_region'];stem='carrand_texture_region_%03d_full_c050_v1'%region
                reserve=(59-len(rows))*268435456+1073741824;free=shutil.disk_usage(ROOT).free;assert free>=reserve
                save(CHAIN+('REGION_%03d_START.json'%region),dict(initial_region=region,started_utc=now(),stem=stem,free_bytes=free,reserved_maximum_bytes=reserve))
                assert prepare(region,50,False)==stem
                code=subprocess.call([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',E+stem+'.json'],cwd=ROOT)
                assert code==0,dict(region=region,exit_code=code)
                row=terminal(region);rows.append(row)
                save(CHAIN+('REGION_%03d_RESULT.json'%region),dict(passed=True,finished_utc=now(),**row))
                print('Completed additional region %03d: %d/59; %.2fs'%(region,len(rows),row['seconds']),flush=True)
            assert {r['initial_region'] for r in rows}=={r['initial_region'] for r in batch['regions']}
            save(CHAIN+'COMPLETE.json',dict(passed=True,finished_utc=now(),start=ref(CHAIN+'START.json'),regions=rows,
                region_count=59,model_cells=sum(r['model_cells'] for r in rows),steps_per_region=600,complete_region_steps=35400,
                exact_published_checkpoints=708,all59_raw_growth_complete=True,native_returns_complete=False,
                whole_fits_complete=False,terrain_complete=False,hydrology_complete=False))
            print('All59 additional regions completed their inherited600-step schedules.',flush=True)
    except BaseException as error:
        save(CHAIN+'STOPPED.json',dict(passed=False,stopped_utc=now(),initial_region=region,completed_regions=[r['initial_region'] for r in rows],error=repr(error),automatic_retry=False))
        raise
if __name__=='__main__':main()
