"""Time the three slow western parcels; write progress synchronously from the Python worker."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import time
from world_model.obligations import declared
from world_model.safe_io import load_json

ROUND=Path(__file__).resolve().parent
WEST=ROUND.parent/'la33'
NAMES=['front-W-1393-2968-2971','front-W-3421-5930-5933','front-W-5778-5009-5012']


def run(work,out,name):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    sys.path.insert(0,str(WEST))
    from carve import carve_task
    from location import POLICY,write
    if not name:
        work.mkdir(exist_ok=True,parents=True)
        results=[]
        for name in NAMES:
            cmd=[sys.executable,'-B',str(Path(__file__).resolve()),'--work',str(work),'--out',str(out),'--site',name]
            try:
                r=subprocess.run(cmd,capture_output=True,timeout=38)
                results.append(dict(name=name,returncode=r.returncode,error=r.stderr[-1000:].decode('utf-8',errors='replace')))
            except subprocess.TimeoutExpired:
                results.append(dict(name=name,bounded_seconds=38))
        write(out/'DIAGNOSIS.json',dict(sites=results))
        return
    store=Path(load_json(POLICY)['destination'])
    plan=load_json(WEST/'survey_r1/out/CONTACTS.json')['contacts']
    site=next(v for v in plan if v['id']==name)
    declared.require_inside('lp',site['owner'],root=root)
    start=time.monotonic()
    log=(out/(name+'.txt')).open('w',encoding='utf-8')
    latest=time.monotonic()
    watched={'relief.py','network_first.py','carve.py','drain.py','l3_plains_stage_v153.py'}
    def progress(frame,event,arg):
        nonlocal latest
        file=frame.f_code.co_filename
        if not any(file.endswith('/'+s) or file.endswith('\\'+s) for s in watched):return None
        now=time.monotonic()
        if event=='call' or now-latest>.65:
            log.write(f'{now-start:.3f} {event} {Path(file).name} {frame.f_code.co_name}:{frame.f_lineno}\n');log.flush();latest=now
        return progress
    try:
        sys.settrace(progress)
        result=carve_task((site,work,store))
    finally:
        sys.settrace(None);log.close()
    write(out/(name+'.json'),dict(seconds=time.monotonic()-start,result=result))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--site');a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.work,a.out,a.site)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
