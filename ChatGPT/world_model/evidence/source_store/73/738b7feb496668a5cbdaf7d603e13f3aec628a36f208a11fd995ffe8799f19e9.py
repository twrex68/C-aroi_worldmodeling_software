"""Two serial bounded audits of explicitly bound historical hydrology payloads."""
import argparse
from collections import deque
from dataclasses import asdict
from datetime import datetime, timezone
from decimal import Decimal, localcontext
import math
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "ChatGPT/world_model"
WORKER = PACKAGE / "tools/hydrology_audit_worker_v1.py"
sys.path.insert(0,str(PACKAGE.parent))
from world_model.completion import StageContract
from world_model.contracts import ContractError
from world_model.provenance import snapshot_config, snapshot_source
from world_model.safe_io import file_identity, load_json, resolve_asset, write_new_json
from world_model.supervisor import JobLimits, run_stage
from world_model.windows_job import ExclusiveRunLock


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,required=True)
    p.add_argument("--policy",type=Path,required=True)
    p.add_argument("--data-root",type=Path,required=True)
    p.add_argument("--root",type=Path,required=True)
    args = p.parse_args()
    config, policy = load_json(args.config), load_json(args.policy)
    if policy.get("serial_jobs") is not True or policy.get("automatic_retry") is not False:
        p.error("Serial no-automatic-retry policy required")
    limits = JobLimits(**policy["limits"])
    if limits.max_attempts != 1:
        p.error("Ordinary audits require one allowed attempt")
    root = args.root.resolve()
    root.mkdir(parents=True,exist_ok=False)
    roots = {"project":ROOT,"data":args.data_root.resolve(strict=True),"runtime":Path(sys.executable).parent}
    groups = {g:{} for g in ("inputs","code","configuration","geometry","controls")}
    bindings = {g:{} for g in groups}
    def bind(group,key,path,root_key,expected=None):
        path = path.resolve(strict=True)
        identity = file_identity(path)
        if expected is not None and identity != {k:expected[k] for k in ("sha256","bytes")}:
            raise ContractError("Pinned input differs: " + key)
        groups[group][key] = identity["sha256"]
        bindings[group][key] = {"root":root_key,"path":path.relative_to(roots[root_key]).as_posix()}
    for key in ("archive","partition","legacy_report","world"):
        row = config[key]
        bind("configuration" if key == "world" else "inputs",key.replace("_","-"),resolve_asset(roots[row["root"]],row["path"]),row["root"],row)
    for key,path in (("audit-profile",args.config),("operating-policy",args.policy)):
        bind("configuration",key,path,"project")
    sources = sorted(PACKAGE.glob("*.py"))+[WORKER,Path(__file__).resolve()]
    snapshots = [snapshot_source(path,PACKAGE/"evidence/source_store") for path in sources]
    config_snapshots = [snapshot_config(path.resolve(),PACKAGE/"evidence/config_store") for path in (args.config,args.policy)]
    for i,path in enumerate(sources):
        bind("code","source-"+str(i),path,"project")
    for name in (Path(sys.executable).name,"python313.dll"):
        bind("code","runtime-"+name.replace(".","-"),Path(sys.executable).parent/name,"runtime")
    saved_report = load_json(resolve_asset(roots[config["legacy_report"]["root"]],config["legacy_report"]["path"]))
    report = {"schema":"bounded-hydrology-payload-audit-v1","written_utc":datetime.now(timezone.utc).isoformat(),
        "passed":False,"cases":[],"errors":[],"source_snapshots":snapshots,"config_snapshots":config_snapshots,
        "limits":asdict(limits),"scientific_water_closure_verified":False,"global_acyclicity_verified":False,
        "host_health_verified":False,"terrain_adopted":False}
    env = {k:v for k,v in os.environ.items() if k.upper() not in {"PYTHONPATH","PYTHONHOME"}}
    env.update(PYTHONNOUSERSITE="1",PYTHONHASHSEED="0")
    try:
        for mode in ("flows","graph"):
            deps = {**groups,"parameters":{"mode":mode,"purpose":"read-only historical payload validation"},"seeds":{},
                "environment":{"python":sys.version,"os":os.name,"threads":"1","package_root":"explicit worker-local path"}}
            contract = StageContract.from_dict({"schema":"stage-contract-v1","_meta":"Pinned read-only payload audit; not a climate/terrain model run",
                "world_id":config["world_id"],"release_id":"historical-payload-audit-v1","generation_id":"hydrology-payload-"+mode,
                "stage_id":mode,"dependencies":deps,"expected_outputs":["result.json","qa.json"],"expected_array_headers":{},
                "required_gates":["payload-validation","independent-samples"]})
            def gates(artifacts):
                doc = load_json(artifacts/"result.json")
                errors = []
                if doc.get("mode") != mode or doc.get("world_id") != config["world_id"] or doc.get("grid_shape") != config["shape"]:
                    errors.append("Worker identity mismatch")
                if doc.get("passed") != all(doc.get("gates",{}).values()) or not doc.get("gates"):
                    errors.append("Worker gate structure mismatch")
                selected = ["land_final","river_idx","Q_ann_m3s","river_Q_phase_m3s"] if mode == "flows" else ["land_final","rcv","terminal_lake","valley_lake","lake_id"]
                expected_bytes = sum((config["partition_members"] if key in {"land_final","lake_id"} else config["members"])[key]["payload_bytes"] for key in selected)
                expected_members = [("partition:" if key in {"land_final","lake_id"} else "archive:")+key for key in selected]
                if doc.get("completed_members") != expected_members or doc.get("selected_payload_bytes_scanned") != expected_bytes:
                    errors.append("Incomplete payload/CRC scan inventory")
                observations = []
                if mode == "flows":
                    expected_ids = {w["center_yx"][0]*config["shape"][1]+w["center_yx"][1] for w in config["windows"]}
                    if {s["flat_index"] for s in doc["samples"]} != expected_ids or len(doc["samples"]) != len(expected_ids):
                        errors.append("Missing/duplicate prescribed sample")
                    weights = [Decimal.from_float(b-a)/Decimal.from_float(config["phase"]["period_s"])
                               for a,b in zip(config["phase"]["edges_s"],config["phase"]["edges_s"][1:])]
                    with localcontext() as context:
                        context.prec = 80
                        for sample in doc["samples"]:
                            phases = sample["phase_means_m3s"]
                            if len(phases) != len(weights) or any(not math.isfinite(v) or v < 0 for v in phases):
                                raise ContractError("Invalid sampled phases")
                            mean = sum(Decimal.from_float(v)*w for v,w in zip(phases,weights))
                            actual = Decimal.from_float(sample["annual_m3s"])
                            delta = abs(mean-actual)
                            bound = max(mean,actual)*Decimal.from_float(config["mean_relative_tolerance"])
                            observations.append({"flat_index":sample["flat_index"],"decimal_mean":str(mean),"difference":str(delta),"bound":str(bound)})
                            if delta > bound:
                                errors.append("Independent sample mean differs")
                            legacy = next(r for r in saved_report["rivers_top"] if r["yx"][0]*config["shape"][1]+r["yx"][1] == sample["flat_index"])
                            for value, published in ((sample["annual_m3s"],legacy["q_m3s"]),(min(phases),legacy["q_min_phase"]),(max(phases),legacy["q_max_phase"])):
                                if abs(value-published) > .051+abs(value)*2**-24:
                                    errors.append("Sample differs from rounded historical river report")
                else:
                    for window in doc["windows"]:
                        edges = dict(window["edges"])
                        indegree = {i:0 for i in edges}
                        for target in edges.values():
                            if target in indegree:
                                indegree[target] += 1
                        queue = deque(i for i,d in indegree.items() if not d)
                        visited = 0
                        while queue:
                            i = queue.popleft()
                            visited += 1
                            target = edges[i]
                            if target in indegree:
                                indegree[target] -= 1
                                if indegree[target] == 0:
                                    queue.append(target)
                        observations.append({"window":window["id"],"nodes":len(edges),"kahn_visited":visited,"cycle_free":visited == len(edges)})
                        if (visited == len(edges)) != window["internal_cycle_free"] or window["center_receiver"] != config["sentinels"]["sea_sentinel"]:
                            errors.append("Independent window graph/report endpoint differs")
                    if len(doc["windows"]) != len(config["windows"]) or doc["water_budget_evidence"]["independent_closure_verified"]:
                        errors.append("Window count/closure claim differs")
                write_new_json(artifacts/"qa.json",{"schema":"hydrology-payload-independent-qa-v1","passed":not errors,
                    "errors":errors,"observations":observations,"oracle":"80-digit sampled seasonal integral and rounded original report" if mode == "flows" else "Independent Kahn elimination on saved window edges",
                    "global_acyclicity_verified":False,"scientific_water_closure_verified":False})
                return {"payload-validation":{"passed":doc["passed"],"evidence":"result.json"},"independent-samples":{"passed":not errors,"evidence":"qa.json"}}
            target = root/mode
            result = run_stage([sys.executable,"-B",str(WORKER),"--config",str(args.config.resolve()),"--project-root",str(ROOT),
                "--data-root",str(roots["data"]),"--mode",mode,"--report",str(target/"artifacts/result.json")],target,contract,
                bindings=bindings,dependency_roots=roots,limits=limits,gate_reader=gates,environment=env)
            report["cases"].append({"mode":mode,"root":str(target),"result":result,"contract":contract.as_dict(),"bindings":bindings,
                                    "roots":{k:str(v) for k,v in roots.items()}})
            if result["state"] != "COMPUTED" or result["accounting"].get("active_processes") != 0:
                raise ContractError("Audit stopped after unexpected state: "+result["state"])
        report["passed"] = True
    except Exception as exc:
        report["errors"].append(type(exc).__name__+": "+str(exc))
    write_new_json(root/"report.json",report)
    print({"passed":report["passed"],"cases":len(report["cases"]),"errors":report["errors"]})
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    with ExclusiveRunLock(PACKAGE/"evidence/host_serial.lock"):
        raise SystemExit(main())
