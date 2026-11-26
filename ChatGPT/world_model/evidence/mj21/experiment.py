"""Run bounded join fixtures, preserving the phase reached by each worker."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import traceback
import numpy as np
from world_model.manufactured_join import FRONT, PLAIN, run_join


def save(report_path,data):
    report_path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n",encoding="utf-8")


p=argparse.ArgumentParser()
for name in ("root","work","out"):p.add_argument("--"+name,type=Path,required=True)
a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
here=Path(__file__).resolve().parent
job=a.out.parent.name
try:
    if job.startswith("tests"):
        raise ValueError("Use the test worker")
    if job.startswith("probe"):
        results=[]
        for n in (193,257):
            for order in [(FRONT,PLAIN),(PLAIN,FRONT)]:
                case=f"{n}_{order[0]}"
                fields,meta=run_join(a.root,a.out/case,n,order)
                assert meta["built"]==list(order)
                np.savez(a.out/(case+".npz"),**fields)
                results.append(dict(case=case,**meta,hashes={k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in fields.items()}))
                save(a.out/"RUNS.json",results)
    elif job.startswith("interrupt"):
        def cut(district,phase):
            if district==PLAIN and phase=="blob_published":
                save(a.out/"INJECTED.json",dict(district=district,phase=phase,expected_exit_code=86))
                os._exit(86)
        run_join(a.root,a.out/"journal",257,(FRONT,PLAIN),on_phase=cut)
        raise AssertionError("Fault not reached")
    elif job.startswith("resume"):
        prior=here/"interrupt_r1/out"
        result=json.loads((here/"interrupt_r1_owner.result.json").read_text(encoding="utf-8-sig"))
        assert result["exit_code"]==86 and result["accounting"]["active_processes"]==0
        # Resume an exact copy to preserve the first worker's stopped disk state.
        import shutil
        journal=a.out/"journal"
        shutil.copytree(prior/"journal",journal)
        records=list(journal.glob("commit-*.json"))
        assert len(records)==1 and len(list((journal/"blobs").glob("*.bin")))==2
        fields,meta=run_join(a.root,journal,257,(PLAIN,FRONT))
        assert meta["built"]==[PLAIN]
        np.savez(a.out/"RESUMED.npz",**fields)
        save(a.out/"RESUME.json",dict(committed_before=1,blobs_before=2,**meta))
    else:
        raise ValueError(job)
except Exception:
    (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf-8")
    raise
