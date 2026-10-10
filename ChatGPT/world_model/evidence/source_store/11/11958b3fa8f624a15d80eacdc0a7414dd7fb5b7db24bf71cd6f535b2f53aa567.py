"""Supervise a complete receiver graph with compact storage under existing caps."""
import argparse
from dataclasses import asdict
from datetime import datetime,timezone
import math
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
PACKAGE=ROOT/"ChatGPT/world_model"
WORKER=PACKAGE/"tools/receiver_cycle_worker_v1.py"
sys.path.insert(0,str(PACKAGE.parent))
from world_model.completion import StageContract
from world_model.contracts import ContractError
from world_model.provenance import snapshot_source,snapshot_config
from world_model.safe_io import load_json,file_identity,resolve_asset,write_new_json
from world_model.supervisor import JobLimits,run_stage
from world_model.windows_job import ExclusiveRunLock


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("config","policy","data-root","prior-audit","root"):
        p.add_argument("--"+name,type=Path,required=True)
    args=p.parse_args()
    config,policy=load_json(args.config),load_json(args.policy)
    if policy.get("serial_jobs") is not True or policy.get("automatic_retry") is not False:
        p.error("Serial no-retry policy required")
    limits=JobLimits(**policy["limits"])
    if limits.max_attempts!=1:
        p.error("One ordinary attempt required")
    total=math.prod(config["shape"])
    # Reserve measured interpreter/ZIP overhead separately from exact arrays.
    reserve=32*1024*1024
    if total*5+reserve>limits.memory_bytes:
        p.error("Compact receiver/state buffers plus 32 MiB reserve exceed policy")
    root=args.root.resolve()
    root.mkdir(parents=True,exist_ok=False)
    roots=dict(project=ROOT,data=args.data_root.resolve(strict=True),runtime=Path(sys.executable).parent)
    groups={g:{} for g in ("inputs","code","configuration","geometry","controls")}
    bindings={g:{} for g in groups}
    def bind(group,key,path,root_key,expected=None):
        path=path.resolve(strict=True)
        identity=file_identity(path)
        if expected and identity!={k:expected[k] for k in ("sha256","bytes")}:
            raise ContractError("Pinned asset differs: "+key)
        groups[group][key]=identity["sha256"]
        bindings[group][key]=dict(root=root_key,path=path.relative_to(roots[root_key]).as_posix())
    for key in ("archive","partition"):
        row=config[key]
        bind("inputs",key,resolve_asset(roots[row["root"]],row["path"]),row["root"],row)
    bind("inputs","prior-payload-audit",args.prior_audit,"project")
    prior=load_json(args.prior_audit)
    if prior["passed"] is not True or prior["grid_shape"]!=config["shape"] or prior["mode"]!="graph":
        p.error("Passing same-grid prior graph audit required")
    for key,path in (("audit-profile",args.config),("operating-policy",args.policy)):
        bind("configuration",key,path,"project")
    sources=sorted(PACKAGE.glob("*.py"))+[WORKER,Path(__file__).resolve()]
    snapshots=[snapshot_source(path,PACKAGE/"evidence/source_store") for path in sources]
    configs=[snapshot_config(path.resolve(),PACKAGE/"evidence/config_store") for path in (args.config,args.policy)]
    for i,path in enumerate(sources):
        bind("code","source-"+str(i),path,"project")
    for name in (Path(sys.executable).name,"python313.dll"):
        bind("code","runtime-"+name.replace(".","-"),Path(sys.executable).parent/name,"runtime")
    deps={**groups,"parameters":dict(receiver_bytes=total*4,state_bytes=total,overhead_reserve_bytes=reserve,max_cycle_examples=16),"seeds":{},
        "environment":dict(python=sys.version,os=os.name,threads="1",package_root="explicit worker path")}
    contract=StageContract.from_dict(dict(schema="stage-contract-v1",_meta="Complete historical receiver graph; no terrain/climate generation",
        world_id=config["world_id"],release_id="historical-payload-audit-v1",generation_id="complete-receiver-cycles",stage_id="cycles",
        dependencies=deps,expected_outputs=["result.json","qa.json"],expected_array_headers={},required_gates=["complete-cycle-check","domain-counts"]))
    def gates(artifacts):
        doc=load_json(artifacts/"result.json")
        cyc=doc["cycles"]
        valid=doc["passed"] is True and doc["global_acyclicity_verified"] is True and cyc["visited_cells"]==cyc["total_cells"]==total
        valid=valid and cyc["cycle_components"]==cyc["cyclic_nodes"]==0 and not cyc["examples"]
        domain=doc["receiver_domain_counts"]=={k:prior["receivers"]["counts"][k] for k in ("outside","sea","terminal","edges")} and doc["invalid_domain_edges"]==0
        write_new_json(artifacts/"qa.json",dict(schema="complete-receiver-graph-qa-v1",passed=valid and domain,
            oracle="Compact three-color traversal independently checked against Kahn elimination fixtures; domain counts compared with earlier exact-mask streaming audit",
            all_cells_visited=cyc["visited_cells"]==total,prior_domain_counts_agree=domain,scientific_water_closure_verified=False))
        return {"complete-cycle-check":dict(passed=valid,evidence="result.json"),"domain-counts":dict(passed=domain,evidence="qa.json")}
    env={k:v for k,v in os.environ.items() if k.upper() not in {"PYTHONPATH","PYTHONHOME"}}
    env.update(PYTHONNOUSERSITE="1",PYTHONHASHSEED="0")
    target=root/"cycles"
    result=run_stage([sys.executable,"-B",str(WORKER),"--config",str(args.config.resolve()),"--project-root",str(ROOT),"--data-root",str(roots["data"]),
        "--report",str(target/"artifacts/result.json"),"--max-receiver-bytes",str(total*4),"--max-state-bytes",str(total)],target,contract,
        bindings=bindings,dependency_roots=roots,limits=limits,gate_reader=gates,environment=env)
    passed=result["state"]=="COMPUTED" and result["accounting"].get("active_processes")==0
    write_new_json(root/"report.json",dict(schema="bounded-complete-receiver-audit-v1",written_utc=datetime.now(timezone.utc).isoformat(),passed=passed,
        result=result,contract=contract.as_dict(),bindings=bindings,roots={k:str(v) for k,v in roots.items()},limits=asdict(limits),
        source_snapshots=snapshots,config_snapshots=configs,scientific_water_closure_verified=False,host_health_verified=False))
    print(dict(passed=passed,state=result["state"],reason=result["reason"]))
    return 0 if passed else 1


if __name__=="__main__":
    with ExclusiveRunLock(PACKAGE/"evidence/host_serial.lock"):
        raise SystemExit(main())
