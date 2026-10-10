"""Bounded complete historical receiver graph check; no model rerun."""
import argparse
import math
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from world_model.contracts import ArrayHeader, ContractError
from world_model.receiver_cycles import compact_receivers, check_global_cycles
from world_model.safe_io import load_json, resolve_asset, write_new_json
from world_model.stream_payload import stream_flat_chunks


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,required=True)
    p.add_argument("--project-root",type=Path,required=True)
    p.add_argument("--data-root",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True)
    p.add_argument("--max-receiver-bytes",type=int,required=True)
    p.add_argument("--max-state-bytes",type=int,required=True)
    args=p.parse_args()
    start=time.perf_counter()
    config=load_json(args.config)
    roots={"project":args.project_root,"data":args.data_root}
    total=math.prod(config["shape"])
    headers={key:ArrayHeader.from_dict(config[group][key]) for key,group in (("rcv","members"),("land_final","partition_members"))}
    if headers["rcv"].shape != (total,) or headers["rcv"].dtype != "<i8" or headers["land_final"].shape != tuple(config["shape"]) or headers["land_final"].dtype != "|b1":
        raise ContractError("Unexpected complete-graph schemas")
    if sum(h.payload_bytes for h in headers.values())>config["budgets"]["max_total_scan_bytes"]:
        raise ContractError("Complete graph exceeds configured cumulative read budget")
    def chunks(key,asset):
        path=resolve_asset(roots[config[asset]["root"]],config[asset]["path"])
        budgets=config["budgets"]
        return stream_flat_chunks(path,headers[key],max_payload_bytes=budgets["max_archive_payload_bytes"],
            max_scan_bytes=budgets["max_member_scan_bytes"],chunk_values=budgets["chunk_values"],max_chunk_bytes=budgets["max_chunk_bytes"])
    sentinels=config["sentinels"]
    rcv=compact_receivers(chunks("rcv","archive"),total_cells=total,endpoint_sentinels=tuple(sentinels.values()),max_receiver_bytes=args.max_receiver_bytes)
    counts=dict(outside=0,sea=0,terminal=0,edges=0)
    invalid,done=0,0
    for offset,block in chunks("land_final","partition"):
        for j,in_domain in enumerate(block):
            i=offset+j
            target=rcv[i]
            if not in_domain:
                counts["outside"]+=1
                invalid+=int(target!=sentinels["outside_sentinel"])
            elif target==sentinels["sea_sentinel"]:
                counts["sea"]+=1
            elif target==sentinels["terminal_sentinel"]:
                counts["terminal"]+=1
            elif target>=0:
                counts["edges"]+=1
                invalid+=int(rcv[target]==sentinels["outside_sentinel"])
            else:
                invalid+=1
            done+=1
    if done!=total:
        raise ContractError("Incomplete domain stream")
    cycles=check_global_cycles(rcv,max_state_bytes=args.max_state_bytes,max_cycle_examples=16)
    write_new_json(args.report,{"schema":"complete-receiver-graph-result-v1","world_id":config["world_id"],"grid_shape":config["shape"],
        "receiver_domain_counts":counts,"invalid_domain_edges":invalid,"cycles":cycles,
        "passed":cycles["passed"] and invalid==0,"global_acyclicity_verified":cycles["passed"] and invalid==0,
        "selected_payload_bytes_scanned":headers["rcv"].payload_bytes+headers["land_final"].payload_bytes,
        "completed_members":["archive:rcv","partition:land_final"],"worker_seconds":time.perf_counter()-start,
        "scientific_water_closure_verified":False,"terrain_adopted":False})
    return 0


if __name__=="__main__":
    raise SystemExit(main())
