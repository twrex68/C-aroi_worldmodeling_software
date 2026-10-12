"""Small shared launcher for the Carrand design and independent receipt adapters.

Uses the existing owned Windows job with a caller-validated policy. This is not
a replacement production runner, numerical operator or checkpoint mechanism.
"""
import argparse
from dataclasses import asdict
from datetime import datetime,timezone
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parents[3]
PKG=ROOT/'ChatGPT/world_model'
sys.path.insert(0,str(PKG.parent))
from world_model.safe_io import load_json,file_identity,write_new_json
from world_model.supervisor import JobLimits,directory_usage
from world_model.windows_job import WindowsJob,ExclusiveRunLock
from world_model.provenance import snapshot_source,snapshot_config


def run(entry,profile,worker,extra_sources=(),policy_path=None):
    ap=argparse.ArgumentParser(); ap.add_argument('--report',type=Path,required=True); ap.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=ap.parse_args()
    if args.report.exists(): ap.error('Fresh evidence path required')
    if args.worker:
        try: worker(args.report); return 0
        except Exception: write_new_json(args.report,{'passed':False,'error':traceback.format_exc()}); return 1
    policy_path=Path(policy_path) if policy_path else PKG/'profiles/bounded_host_policy_v1.json'; policy=load_json(policy_path); limits=asdict(JobLimits(**policy['limits']))
    if policy['automatic_retry'] or not policy['serial_jobs'] or limits['max_attempts']!=1: ap.error('Policy mismatch')
    report=args.report.resolve(); work=report.with_suffix('.work'); work.mkdir(parents=True,exist_ok=False)
    if shutil.disk_usage(work).free<limits['min_free_bytes']: ap.error('Disk floor')
    sources=[Path(entry).resolve(),Path(__file__).resolve(),*(p for p in extra_sources if p.suffix=='.py'),*sorted(PKG.glob('*.py'))]
    configs=[*(p for p in extra_sources if p.suffix=='.json'),Path(profile),policy_path,PKG/'profiles/cearoi_v1.json',PKG/'profiles/cearoi_registration_reference_v1.json',PKG/'profiles/carrand_inventory_v3.json']
    identities=[{'path':str(p.relative_to(ROOT)),**file_identity(p)} for p in sources+configs]
    snapshots=[snapshot_source(p,PKG/'evidence/source_store') for p in sources]+[snapshot_config(p,PKG/'evidence/config_store') for p in configs]
    runtime={'python':sys.version,'executable_identity':file_identity(Path(sys.executable)),'packages':{p:importlib.metadata.version(p) for p in ('numpy','scipy','Pillow')}}
    argv=[sys.executable,'-B',str(Path(entry).resolve()),'--worker','--report',str(work/'worker.json')]
    env={k:v for k,v in os.environ.items() if k.upper() not in {'PYTHONPATH','PYTHONHOME','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'}}
    env.update(PYTHONNOUSERSITE='1',PYTHONHASHSEED='0',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    write_new_json(work/'start.json',dict(argv=argv,identities=identities,snapshots=snapshots,runtime=runtime,limits=limits))
    start=time.perf_counter(); reason=None
    with ExclusiveRunLock(PKG/'evidence/host_serial.lock'), WindowsJob(memory_bytes=limits['memory_bytes'],process_limit=limits['process_limit'],cpu_count=limits['cpu_count']) as job:
        job.start(argv,cwd=ROOT,environment=env)
        while True:
            account=job.accounting(); code=job.exit_code()
            if code is not None and account['active_processes']==0: break
            if time.perf_counter()-start>limits['wall_seconds']: reason='Wall limit'
            elif directory_usage(work,max_files=limits['max_files'])>limits['output_bytes']: reason='Output limit'
            elif shutil.disk_usage(work).free<limits['min_free_bytes']: reason='Disk floor'
            if reason: job.terminate(); break
            time.sleep(limits['poll_seconds'])
        if reason: job.wait_stopped(seconds=5)
        account=job.accounting(); code=job.exit_code()
    final_output_bytes=directory_usage(work,max_files=limits['max_files'])
    if final_output_bytes>limits['output_bytes']: reason=reason or 'Final output limit'
    changed=[r['path'] for r in identities if file_identity(ROOT/r['path'])!={k:r[k] for k in ('sha256','bytes')}]
    result=load_json(work/'worker.json') if (work/'worker.json').exists() else None
    passed=code==0 and not reason and not changed and account['active_processes']==0 and result and result['passed']
    write_new_json(report,dict(schema='bounded-carrand-adapter-v3',written_utc=datetime.now(timezone.utc).isoformat(),passed=bool(passed),solve_ready=False,
        policy_path=policy_path.relative_to(ROOT).as_posix(),final_output_bytes=final_output_bytes,seconds=time.perf_counter()-start,accounting=account,exit_code=code,reason=reason,changed=changed,identities=identities,runtime=runtime,limits=limits,result=result))
    print(json.dumps({'passed':bool(passed),'seconds':time.perf_counter()-start,'reason':reason,'active':account['active_processes']}))
    return 0 if passed else 1
