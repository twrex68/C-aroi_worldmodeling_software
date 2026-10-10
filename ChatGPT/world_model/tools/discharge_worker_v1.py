"""Bounded configurable numerical worker; owns only its supplied job root."""
import argparse
from dataclasses import asdict
import os
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from world_model.checkpoint import CheckpointStore, publish_bytes
from world_model.completion import StageContract, canonical_bytes
from world_model.contracts import ArrayHeader, ContractError, GridSpec, WorldSpec, exact_keys
from world_model.discharge import DischargeVolume
from world_model.fields import CellIndexSpec, PhaseAxis, TensorFieldSpec
from world_model.payload import read_flat_slice
from world_model.safe_io import load_json, resolve_asset, write_new_json


def load_operator(config_path, world_path):
    config = load_json(config_path,max_bytes=1024*1024)
    exact_keys(config,{"schema","grid","phase","index","field","arrays","max_values","max_payload_bytes","max_scan_bytes"},"discharge_config")
    if config["schema"] != "discharge-worker-config-v1":
        raise ContractError("Unsupported discharge config")
    world = WorldSpec.from_dict(load_json(world_path))
    g = config["grid"]
    grid = GridSpec(**{**g,"shape":tuple(g["shape"])})
    phase = PhaseAxis.from_dict(config["phase"])
    phase.validate_world(world)
    index = CellIndexSpec.from_dict(config["index"])
    field = TensorFieldSpec.from_dict(config["field"])
    field.validate_bindings(grid,phase=phase,index=index)
    exact_keys(config["arrays"],{"indices","rates","validity"},"discharge_arrays")
    values = {}
    for name,row in config["arrays"].items():
        exact_keys(row,{"path","header"},"discharge_array")
        header = ArrayHeader.from_dict(row["header"])
        if name == "indices":
            index.validate_header(header)
        elif name == "rates":
            field.validate_header(header)
        elif (header.shape,header.dtype,header.fortran_order) != ((index.count,),"|b1",False):
            raise ContractError("discharge: entity validity header mismatch")
        values[name] = read_flat_slice(resolve_asset(config_path.parent,row["path"]),header,
            start=0,count=__import__("math").prod(header.shape),max_values=config["max_values"],
            max_payload_bytes=config["max_payload_bytes"],max_scan_bytes=config["max_scan_bytes"])
    rates = tuple(tuple(values["rates"][i*phase.count:(i+1)*phase.count]) for i in range(index.count))
    return DischargeVolume(grid,phase,index,field,values["indices"],rates,values["validity"],max_values=config["max_values"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--config",type=Path,required=True)
    parser.add_argument("--world",type=Path,required=True)
    parser.add_argument("--fault-phase",choices=("blob_flushed","blob_published","commit_flushed","commit_published"))
    args = parser.parse_args()
    args.root = args.root.resolve(strict=True)
    try:
        op = load_operator(args.config.resolve(strict=True),args.world.resolve(strict=True))
        snapshot = load_json(args.root/"dependency_snapshot.json")
        contract = StageContract.from_dict(snapshot["contract"])
        if contract.as_dict()["world_id"] != op.grid.world_id:
            raise ContractError("Worker world differs from stage contract")
        store = CheckpointStore(args.root/"checkpoints",contract.signature,max_blob_bytes=max(1,op.index.count*8),max_entries=op.phase.count)
        saved = store.recover()
        state = (0.0,)*op.index.count
        for sequence,record in enumerate(saved,1):
            exact_keys(record["state"],{"schema","completed_phases"},"discharge_checkpoint")
            if record["state"] != {"schema":"discharge-checkpoint-v1","completed_phases":sequence} or type(record["state"]["completed_phases"]) is not int:
                raise ContractError("Discharge checkpoint sequence/state mismatch")
            raw = resolve_asset(store.root,record["blob"]["path"]).read_bytes()
            state = op.recover(raw,sequence)
        completed = len(saved)
        def fault(phase):
            if args.fault_phase == phase:
                write_new_json(args.root/"fault_ready.json",{"schema":"owned-discharge-fault-ready-v1","pid":os.getpid(),"phase":phase,"committed_predecessors":completed})
                # Parent kills this owned worker at a selected publication boundary.
                # If the parent misses it, fail rather than silently proceed.
                time.sleep(5)
                raise ContractError("Controlled interruption was not delivered by the parent")
        for k in range(completed,op.phase.count):
            state = op.step(state,k)
            store.commit(op.encode(state),{"schema":"discharge-checkpoint-v1","completed_phases":k+1},
                         on_phase=fault if k == 1 else None)
        result = op.result(state)
        artifacts = args.root/"artifacts"
        publish_bytes(artifacts/"volume.bin",op.encode(state))
        publish_bytes(artifacts/"result.json",canonical_bytes(result)+b"\n")
        # Recovery is evidence, not part of the deterministic numerical output.
        write_new_json(args.root/"worker_recovery.json",{"schema":"discharge-recovery-v1","recovered_phases":completed,"final_phases":op.phase.count})
        return 0
    except Exception:
        publish_bytes(args.root/"worker_error.txt",traceback.format_exc().encode("utf-8")[:65536])
        return 65


if __name__ == "__main__":
    raise SystemExit(main())
