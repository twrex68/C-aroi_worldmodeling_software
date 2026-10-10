"""Two-profile numerical pilot with independent Decimal gates and owned kills.

Synthetic rates test only a migrated unit-conversion operator. No terrain model,
rainfall model, reboot or host-health claim. Failures stop this whole pilot.
"""
import argparse
from dataclasses import asdict
from datetime import datetime,timezone
from decimal import Decimal,localcontext
import json
import math
import os
from pathlib import Path
import struct
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT/"ChatGPT/world_model"
WORKER = PACKAGE/"tools/discharge_worker_v1.py"
sys.path.insert(0,str(PACKAGE.parent))
from world_model.checkpoint import CheckpointStore
from world_model.completion import StageContract
from world_model.contracts import ArrayHeader,ContractError,GridSpec,WorldSpec
from world_model.fields import AxisSpec,CellIndexSpec,PhaseAxis,TemporalSpec,TensorFieldSpec
from world_model.provenance import snapshot_config,snapshot_source
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.supervisor import JobLimits,run_stage
from world_model.windows_job import ExclusiveRunLock


def npy(shape,dtype,values):
    header = repr({"descr":dtype,"fortran_order":False,"shape":tuple(shape)})
    raw = header.encode("ascii")
    raw += b" "*((-(10+len(raw)+1))%64)+b"\n"
    fmt = {"<f4":"<f","<f8":"<d","<i8":"<q","|b1":"<B"}[dtype]
    return b"\x93NUMPY\x01\x00"+struct.pack("<H",len(raw))+raw+b"".join(struct.pack(fmt,v) for v in values)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--policy",type=Path,required=True)
    p.add_argument("--cearoi-world",type=Path,required=True)
    p.add_argument("--second-world",type=Path,required=True)
    p.add_argument("--root",type=Path,required=True)
    args = p.parse_args()
    policy = load_json(args.policy)
    if policy.get("schema") != "bounded-host-policy-v1" or policy.get("controlled_interruption_only") is not True or policy.get("automatic_retry") is not False or policy.get("serial_jobs") is not True:
        p.error("Explicit controlled-interruption serial policy required")
    limits = JobLimits(**policy["limits"])
    if limits.max_attempts != 2:
        p.error("Controlled proof requires exactly two allowed attempts")
    root = args.root.resolve()
    root.mkdir(parents=True,exist_ok=False)
    sources = sorted(PACKAGE.glob("*.py"))+[WORKER,Path(__file__).resolve()]
    saved_sources = [snapshot_source(path,PACKAGE/"evidence/source_store") for path in sources]
    saved_policy = snapshot_config(args.policy.resolve(),PACKAGE/"evidence/config_store")
    report = {"schema":"discharge-recovery-pilot-v1","_meta":"Synthetic rates on two world profiles; a numerical operator proof, not a full model or basin balance",
        "written_utc":datetime.now(timezone.utc).isoformat(),"passed":False,"limits":asdict(limits),"source_snapshots":saved_sources,
        "policy_snapshot":saved_policy,"cases":[],"errors":[],"reboot_verified":False,"host_health_verified":False}
    try:
        for world_path,fractions,dtype in ((args.cearoi_world,(0,1/16,3/16,8/16,1),"<f4"),(args.second_world,(0,.1,.4,1),"<f8")):
            world_path = world_path.resolve(strict=True)
            world = WorldSpec.from_dict(load_json(world_path))
            inputs = root/(world.world_id+"-inputs")
            inputs.mkdir()
            grid = GridSpec("pilot-"+world.world_id,world.world_id,(3,5),"geographic_degrees","synthetic-frame","center")
            phase = PhaseAxis("season-"+world.world_id,world.world_id,world.planet.year_s,tuple(world.planet.year_s*f for f in fractions),"synthetic epoch","Explicit recovery fixture; no climate canon")
            index = CellIndexSpec("pilot-indices",grid.grid_id,4,"<i8","C")
            field = TensorFieldSpec("pilot-discharge",world.world_id,grid.grid_id,"discharge","m3/s",None,"pilot-validity",dtype,False,
                "indexed_grid",(AxisSpec("entity","entity",4),AxisSpec("phase","phase",phase.count)),TemporalSpec("interval_mean",phase.axis_id),index.index_asset_id)
            # Two real sections, one invalid section, one valid zero-flow section.
            rates = tuple(tuple((i+1)*(.1+.07*k) if i != 1 else 0.0 for k in range(phase.count)) for i in range(4))
            binary_rates = npy((4,phase.count),dtype,(v for row in rates for v in row))
            (inputs/"rates.npy").write_bytes(binary_rates)
            (inputs/"validity.npy").write_bytes(npy((4,),"|b1",(1,1,0,1)))
            with zipfile.ZipFile(inputs/"indices.npz","x",compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("indices.npy",npy((4,),"<i8",(0,3,8,14)))
            arrays = {}
            for name,path,member,shape,dt in (("rates","rates.npy",None,(4,phase.count),dtype),("indices","indices.npz","indices",(4,),"<i8"),("validity","validity.npy",None,(4,),"|b1")):
                arrays[name] = {"path":path,"header":asdict(ArrayHeader(member,shape,dt,False,math.prod(shape)*int(dt[2:])))}
            config = {"schema":"discharge-worker-config-v1","grid":asdict(grid),"phase":{"schema":"seasonal-axis-v1","_meta":"Synthetic interval edges",**asdict(phase)},
                "index":asdict(index),"field":{"schema":"tensor-field-v1","_meta":"Synthetic indexed discharge",**asdict(field)},"arrays":arrays,
                "max_values":64,"max_payload_bytes":1024,"max_scan_bytes":1024}
            write_new_json(inputs/"config.json",config)
            dependency_groups = {g:{} for g in ("inputs","code","configuration","geometry","controls")}
            bindings = {g:{} for g in dependency_groups}
            roots = {"inputs":inputs,"project":ROOT,"runtime":Path(sys.executable).parent}
            def bind(group,key,path,asset_root):
                path = path.resolve(strict=True)
                dependency_groups[group][key] = file_identity(path)["sha256"]
                bindings[group][key] = {"root":asset_root,"path":path.relative_to(roots[asset_root]).as_posix()}
            for name in ("rates.npy","indices.npz","validity.npy","config.json"):
                bind("inputs","input-"+name.replace(".","-"),inputs/name,"inputs")
            bind("configuration","world",world_path,"project")
            bind("configuration","operating-policy",args.policy.resolve(),"project")
            for i,path in enumerate(sources):
                bind("code","source-"+str(i),path,"project")
            for name in (Path(sys.executable).name,"python313.dll"):
                bind("code","runtime-"+name.replace(".","-"),Path(sys.executable).parent/name,"runtime")
            dependencies = {**dependency_groups,"parameters":{"operator":"chronological binary64 discharge integral","max_values":64},"seeds":{},
                "environment":{"python":sys.version,"implementation":sys.implementation.name,"os":os.name,"threads":"1","pythonpath":"removed; explicit worker package root"}}
            contract = StageContract.from_dict({"schema":"stage-contract-v1","_meta":"Exact synthetic operator bindings; no geography or controls read",
                "world_id":world.world_id,"release_id":"recovery-pilot-v1","generation_id":"discharge-pilot-"+world.world_id,"stage_id":"discharge-volume",
                "dependencies":dependencies,"expected_outputs":["result.json","volume.bin","qa.json"],"expected_array_headers":{},"required_gates":["independent-volume"]})
            # Decode directly with struct, independently of the payload/operator APIs.
            fmt,size = ("<f",4) if dtype == "<f4" else ("<d",8)
            decoded = tuple(v[0] for v in struct.iter_unpack(fmt,binary_rates[-4*phase.count*size:]))
            with localcontext() as context:
                context.prec=80
                exact = [sum(Decimal.from_float(decoded[i*phase.count+k])*Decimal.from_float(phase.durations_s[k]) for k in range(phase.count))
                         if i != 2 else Decimal(0) for i in range(4)]
            def gates(artifacts):
                result = load_json(artifacts/"result.json")
                raw = (artifacts/"volume.bin").read_bytes()
                values = tuple(v[0] for v in struct.iter_unpack("<d",raw))
                if len(values) != 4:
                    raise ContractError("Numerical output size differs")
                residuals = [abs(Decimal.from_float(v)-e) for v,e in zip(values,exact)]
                # Explicit floating rounding allowance, relative to an independent
                # high-precision integral. This is not a physics calibration.
                bounds = [max(Decimal("1e-12"),abs(e)*Decimal("2e-15")) for e in exact]
                expected = {"schema":"indexed-discharge-volume-v1","world_id":world.world_id,"grid_id":grid.grid_id,"phase_axis_id":phase.axis_id,
                    "units":"m3","indices":[0,3,8,14],"validity":[True,True,False,True],"volume_m3":list(values),"section_sum_m3":math.fsum(values),
                    "sum_meaning":"Sum across supplied river sections; not basin outflow or a global water balance"}
                passed = result == expected and all(r<=b for r,b in zip(residuals,bounds)) and all(math.isfinite(v) and v>=0 for v in values)
                write_new_json(artifacts/"qa.json",{"schema":"independent-discharge-qa-v1","passed":passed,"oracle":"80-digit Decimal integral from struct-decoded exact floats",
                    "absolute_residual_m3":[str(r) for r in residuals],"absolute_bounds_m3":[str(b) for b in bounds],"physics_validated":False})
                return {"independent-volume":{"passed":passed,"evidence":"qa.json"}}
            env = {k:v for k,v in os.environ.items() if k.upper() not in {"PYTHONPATH","PYTHONHOME","OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"}}
            env.update(PYTHONNOUSERSITE="1",PYTHONHASHSEED="0")
            def run(target,fault=None):
                argv = [sys.executable,"-B",str(WORKER),"--root",str(target),"--config",str(inputs/"config.json"),"--world",str(world_path)]
                if fault:
                    argv += ["--fault-phase",fault]
                result = run_stage(argv,target,contract,bindings=bindings,dependency_roots=roots,limits=limits,gate_reader=gates,
                                   cancel_requested=(lambda:(target/"fault_ready.json").exists()) if fault else None,environment=env)
                report["cases"].append({"world":world.world_id,"fault":fault,"root":str(target),"result":result})
                write_new_json(root/("case-"+str(len(report["cases"]))+".json"),report["cases"][-1])
                if result["accounting"].get("active_processes") != 0 or result["state"] != ("CANCELLED" if fault else "COMPUTED"):
                    raise ContractError("Pilot stopped after unexpected state: "+result["state"])
                return result
            reference = root/(world.world_id+"-reference")
            run(reference)
            reference_outputs = {n:file_identity(reference/"artifacts"/n) for n in ("result.json","volume.bin")}
            # Four publication boundaries on the Cëaroi profile; another world
            # exercises different period, phase count and f8 input independently.
            if world_path == args.cearoi_world.resolve():
                for fault in ("blob_flushed","blob_published","commit_flushed","commit_published"):
                    target = root/(world.world_id+"-"+fault)
                    run(target,fault)
                    journal = CheckpointStore(target/"checkpoints",contract.signature,max_blob_bytes=32,max_entries=phase.count).recover()
                    expected_count = 2 if fault == "commit_published" else 1
                    if len(journal) != expected_count or (target/"artifacts/completion.json").exists():
                        raise ContractError("Interrupted publication exposed the wrong checkpoint/completion")
                    run(target)
                    recovery = load_json(target/"worker_recovery.json")
                    if recovery["recovered_phases"] != expected_count or any(file_identity(target/"artifacts"/n)!=row for n,row in reference_outputs.items()):
                        raise ContractError("Restart did not recover exact numerical output")
                    report["cases"][-1].update(bit_exact=True,verified_predecessor_phases=expected_count,reference_outputs=reference_outputs)
            report.setdefault("worlds",[]).append({"world":world.world_id,"year_s":world.planet.year_s,"phases":phase.count,"dtype":dtype,
                "contract":contract.as_dict(),"bindings":bindings,"roots":{k:str(v) for k,v in roots.items()},"reference_outputs":reference_outputs})
        for row in saved_sources+[saved_policy]:
            if file_identity(Path(row["path"])) != {k:row[k] for k in ("sha256","bytes")}:
                raise ContractError("Pilot source/policy changed during execution")
        report["passed"] = True
    except Exception as exc:
        report["errors"].append(type(exc).__name__+": "+str(exc))
    write_new_json(root/"report.json",report)
    print({"passed":report["passed"],"cases":len(report["cases"]),"errors":report["errors"]})
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    with ExclusiveRunLock(PACKAGE/"evidence/host_serial.lock"):
        raise SystemExit(main())
