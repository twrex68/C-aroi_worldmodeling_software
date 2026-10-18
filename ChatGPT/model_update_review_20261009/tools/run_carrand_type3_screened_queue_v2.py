"""Run screened Carrand type-3 owners serially, stopping on the first fault.

Every producer is still a separate immutable, resource-bounded job. This
orchestrator does not retry, relabel, restamp or stitch checkpoints.
"""
import argparse
import subprocess
import sys

from carrand_bounded_job_v1 import ROOT,load_json
from prepare_carrand_region143_context_v3 import P,E,read,passed
from prepare_carrand_type3_owner_stage_v1 import name

TOOLS=ROOT/'ChatGPT/model_update_review_20261009/tools'
STAGES=('context','verified','growth','pilot','journal','numeric')
EXCEPTIONAL_DONE={14,25,138}


def fully_completed(tile):
    """Skip only a complete six-stage chain; partial/failed chains remain fatal."""
    if tile in EXCEPTIONAL_DONE:return True
    paths=[(ROOT/(P+name(tile,stage)+'.json'),ROOT/(E+name(tile,stage)+'.json'))
           for stage in STAGES]
    if not all(profile.exists() and report.exists() for profile,report in paths):
        return False
    return all(load_json(report).get('passed') for _,report in paths)


def call(argv):
    result=subprocess.run(argv,cwd=ROOT,text=True,capture_output=True)
    if result.stdout:print(result.stdout.strip(),flush=True)
    if result.stderr:print(result.stderr.strip(),file=sys.stderr,flush=True)
    if result.returncode:raise RuntimeError(f'Stopped on exit {result.returncode}: {argv}')


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--max-tiles',type=int,default=1)
    ap.add_argument('--tile-id',type=int)
    a=ap.parse_args()
    if a.max_tiles<1:raise ValueError('A positive finite tile limit is required')
    screen,_=passed('carrand_type3_owner_screen_v2')
    control=read(screen['result']['control']['path'])
    eligible=[r for r in control['candidates']
              if r['ready_for_generic_type3_preparation'] and not fully_completed(r['tile_id'])]
    eligible.sort(key=lambda r:(-r['missing_cells'],r['tile_id']))
    if a.tile_id is not None:
        eligible=[r for r in eligible if r['tile_id']==a.tile_id]
        if len(eligible)!=1:raise ValueError('Requested tile is not a fresh screened owner')
    completed=[]
    for row in eligible[:a.max_tiles]:
        ti=row['tile_id']
        print(f'TILE {ti}: {row["missing_cells"]} disjoint missing cells',flush=True)
        for stage in STAGES:
            stem=name(ti,stage)
            profile=ROOT/(P+stem+'.json')
            report=ROOT/(E+stem+'.json')
            if profile.exists() or report.exists():
                if not profile.exists() or not report.exists():
                    raise RuntimeError(f'Partial existing stage; inspect before resume: {stem}')
                result=load_json(report)
                if not result.get('passed'):
                    raise RuntimeError(f'Existing failed stage; no automatic retry: {stem}')
                print(f'  {stage}: previously passed',flush=True)
                continue
            call([sys.executable,str(TOOLS/'prepare_carrand_type3_owner_stage_v1.py'),
                  '--tile-id',str(ti),'--stage',stage])
            call([sys.executable,str(TOOLS/'launch_carrand_scoped_worker_v5.py'),
                  '--report',E+stem+'.json'])
            result=load_json(report)
            if not result.get('passed'):raise RuntimeError(f'Failed stage: {stem}')
            print(f'  {stage}: {result["seconds"]:.2f}s, '
                  f'{result["final_output_bytes"]} output bytes',flush=True)
        completed.append(dict(tile_id=ti,missing_cells=row['missing_cells']))
        print(f'TILE {ti}: all six stages passed',flush=True)
    print(dict(completed=completed,checked_missing_cells=sum(r['missing_cells'] for r in completed)),flush=True)


if __name__=='__main__':main()
