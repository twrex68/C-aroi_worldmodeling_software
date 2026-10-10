"""Configurable read-only audit worker. No inherited numerical code executes."""
import argparse
from array import array
import math
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from world_model.contracts import ArrayHeader, ContractError, WorldSpec, exact_keys, positive_int, number, identifier
from world_model.fields import PhaseAxis
from world_model.routing_validation import validate_sparse_indices, validate_receiver_stream, analyze_subgraph
from world_model.safe_io import load_json, resolve_asset, write_new_json
from world_model.stream_payload import stream_flat_chunks
from world_model.water_budget import WaterTerm, assess_budget


def audit(config, roots, mode):
    exact_keys(config, {"schema", "_meta", "world_id", "shape", "river_count", "archive", "partition", "legacy_report",
                       "world", "phase", "members", "partition_members", "windows", "budgets", "river_threshold_m3s",
                       "mean_relative_tolerance", "sentinels"}, "hydrology audit")
    if config["schema"] != "historical-hydrology-audit-v1":
        raise ContractError("Unknown audit schema")
    positive_int(config["river_count"], "river_count")
    threshold = number(config["river_threshold_m3s"], "river_threshold_m3s", positive=True)
    tolerance = number(config["mean_relative_tolerance"], "mean_relative_tolerance")
    if not 0 <= tolerance < 1:
        raise ContractError("Invalid mean comparison tolerance")
    paths = {key: resolve_asset(roots[config[key]["root"]], config[key]["path"]) for key in ("archive", "partition", "legacy_report", "world")}
    world = WorldSpec.from_dict(load_json(paths["world"]))
    phase = PhaseAxis.from_dict(config["phase"])
    phase.validate_world(world)
    if config["world_id"] != world.world_id:
        raise ContractError("Audit world mismatch")
    shape = config["shape"]
    if not isinstance(shape, list) or len(shape) != 2:
        raise ContractError("Audit grid shape required")
    for value in shape:
        positive_int(value, "shape")
    total, budgets = math.prod(shape), config["budgets"]
    exact_keys(budgets, {"max_archive_payload_bytes", "max_member_scan_bytes", "max_total_scan_bytes", "chunk_values", "max_chunk_bytes",
                         "max_domain_bytes", "max_bitmap_bytes", "max_index_bytes", "max_selected_cells"}, "audit budgets")
    for value in budgets.values():
        positive_int(value, "read budget")
    if total > budgets["max_domain_bytes"]:
        raise ContractError("Domain memory budget exceeded")
    exact_keys(config["members"], {"river_idx", "river_Q_phase_m3s", "Q_ann_m3s", "rcv", "terminal_lake", "valley_lake"}, "audit members")
    exact_keys(config["partition_members"], {"land_final", "lake_id"}, "partition members")
    exact_keys(config["sentinels"], {"outside_sentinel", "sea_sentinel", "terminal_sentinel"}, "receiver sentinels")
    if not isinstance(config["windows"], list) or not 1 <= len(config["windows"]) <= 128:
        raise ContractError("Explicit bounded windows required")
    window_ids, selected_bound = set(), 0
    for window in config["windows"]:
        exact_keys(window, {"id", "center_yx", "shape"}, "window")
        identifier(window["id"], "window id")
        if window["id"] in window_ids or any(not isinstance(window[k], list) or len(window[k]) != 2 for k in ("center_yx", "shape")):
            raise ContractError("Duplicate/malformed window")
        window_ids.add(window["id"])
        cy, cx = window["center_yx"]
        height, width = window["shape"]
        if any(type(v) is not int for v in (cy,cx,height,width)) or height < 1 or width < 1:
            raise ContractError("Invalid explicit graph window")
        selected_bound += height * width
        if cy - height//2 < 0 or cx - width//2 < 0 or cy - height//2 + height > shape[0] or cx - width//2 + width > shape[1] or selected_bound > budgets["max_selected_cells"]:
            raise ContractError("Window exceeds grid/budget")
    headers = {key: ArrayHeader.from_dict(value) for key, value in config["members"].items()}
    part_headers = {key: ArrayHeader.from_dict(value) for key, value in config["partition_members"].items()}
    expected = {"river_idx": ((config["river_count"],), "<i8"), "river_Q_phase_m3s": ((config["river_count"], phase.count), "<f4"),
                "Q_ann_m3s": (tuple(shape), "<f4"), "rcv": ((total,), "<i8"),
                "terminal_lake": (tuple(shape), "|b1"), "valley_lake": (tuple(shape), "|b1")}
    for key, (dimensions, dtype) in expected.items():
        h = headers[key]
        if h.member != key or h.shape != dimensions or h.dtype != dtype or h.fortran_order:
            raise ContractError("Incompatible declared audit member: " + key)
    for key, dtype in (("land_final", "|b1"), ("lake_id", "<i2")):
        h = part_headers[key]
        if h.member != key or h.shape != tuple(shape) or h.dtype != dtype or h.fortran_order:
            raise ContractError("Incompatible declared partition: " + key)
    scanned, members_done = 0, []
    def chunks(key, *, partition=False):
        nonlocal scanned
        header = (part_headers if partition else headers)[key]
        if scanned + header.payload_bytes > budgets["max_total_scan_bytes"]:
            raise ContractError("Cumulative selected-payload budget exceeded")
        scanned += header.payload_bytes
        yield from stream_flat_chunks(paths["partition" if partition else "archive"], header,
            max_payload_bytes=budgets["max_archive_payload_bytes"], max_scan_bytes=budgets["max_member_scan_bytes"],
            chunk_values=budgets["chunk_values"], max_chunk_bytes=budgets["max_chunk_bytes"])
        members_done.append(("partition:" if partition else "archive:") + key)
    domain = bytearray()
    for offset, block in chunks("land_final", partition=True):
        if offset != len(domain):
            raise ContractError("Incomplete domain read")
        domain.extend(block.tobytes())
    if len(domain) != total:
        raise ContractError("Wrong domain length")
    result = {"schema": "historical-hydrology-payload-result-v1", "mode": mode, "world_id": world.world_id,
              "grid_shape": shape, "routing_domain_member": "historical partition land_final",
              "domain_cells": domain.count(1), "total_cells": total, "historical_geography_only": True,
              "global_acyclicity_verified": False, "scientific_water_closure_verified": False,
              "terrain_adopted": False, "gates": {}}
    if mode == "flows":
        if budgets["chunk_values"] % phase.count:
            raise ContractError("Phase table chunks must align to complete rows")
        indices = validate_sparse_indices(chunks("river_idx"), total_cells=total, expected_count=config["river_count"],
            max_bitmap_bytes=budgets["max_bitmap_bytes"], max_index_bytes=budgets["max_index_bytes"], require_increasing=True)
        if any(not domain[i] for i in indices):
            raise ContractError("River index outside historical routing domain")
        annual = array("f")
        cursor, bad, threshold_mismatches, outside_nonzero = 0, 0, 0, 0
        for offset, block in chunks("Q_ann_m3s"):
            for j, value in enumerate(block):
                i = offset + j
                if not math.isfinite(value) or value < 0:
                    bad += 1
                if not domain[i] and value != 0:
                    outside_nonzero += 1
                is_index = cursor < len(indices) and indices[cursor] == i
                if ((value >= threshold) and bool(domain[i])) != is_index:
                    threshold_mismatches += 1
                if is_index:
                    annual.append(value)
                    cursor += 1
        if cursor != len(indices):
            raise ContractError("Annual grid did not cover all river indices")
        bad_rates, bad_means, max_abs, max_rel, rows = 0, 0, 0.0, 0.0, 0
        weights = tuple(dt / phase.period_s for dt in phase.durations_s)
        sample_ids = {window["center_yx"][0] * shape[1] + window["center_yx"][1] for window in config["windows"]}
        samples = []
        for offset, block in chunks("river_Q_phase_m3s"):
            if offset % phase.count or len(block) % phase.count:
                raise ContractError("Partial phase row")
            for j in range(0, len(block), phase.count):
                entity = (offset + j) // phase.count
                values = block[j:j + phase.count]
                invalid = any(not math.isfinite(v) or v < 0 for v in values)
                bad_rates += int(invalid)
                mean = math.fsum(v * w for v, w in zip(values, weights)) if not invalid else None
                if mean is not None and math.isfinite(annual[entity]):
                    difference = abs(mean - annual[entity])
                    scale = max(mean, annual[entity])
                    max_abs, max_rel = max(max_abs, difference), max(max_rel, difference / scale if scale else 0)
                    bad_means += int(difference > tolerance * scale)
                if indices[entity] in sample_ids:
                    samples.append({"flat_index": indices[entity], "annual_m3s": annual[entity], "phase_means_m3s": list(values)})
                rows += 1
        result.update(sparse_indices={"count":len(indices),"unique":True,"in_range":True,"strictly_increasing":True,"all_in_domain":True},
            annual_discharge={"invalid_values":bad,"threshold_index_mismatches":threshold_mismatches,"nonzero_outside_domain":outside_nonzero},
            seasonal_discharge={"rows":rows,"invalid_rows":bad_rates,"mean_mismatches":bad_means,"max_absolute_mean_difference_m3s":max_abs,
                "max_relative_mean_difference":max_rel,"relative_bound":config["mean_relative_tolerance"],"year_s":phase.period_s,"phase_durations_s":list(phase.durations_s)},samples=samples)
        result["gates"] = {"sparse-indices":True,"annual-grid":bad == threshold_mismatches == outside_nonzero == 0,
                           "seasonal-rates":bad_rates == 0 and rows == len(indices),"annual-phase-consistency":bad_means == 0 and len(samples) == len(sample_ids)}
    elif mode == "graph":
        selected, windows = set(), []
        for window in config["windows"]:
            cy, cx = window["center_yx"]
            height, width = window["shape"]
            if any(type(v) is not int for v in (cy,cx,height,width)) or height < 1 or width < 1:
                raise ContractError("Invalid explicit graph window")
            y0, x0 = cy - height // 2, cx - width // 2
            if y0 < 0 or x0 < 0 or y0 + height > shape[0] or x0 + width > shape[1] or height * width > budgets["max_selected_cells"]:
                raise ContractError("Window exceeds grid/budget")
            cells = tuple(y * shape[1] + x for y in range(y0,y0+height) for x in range(x0,x0+width))
            if len(selected) + len(cells) > budgets["max_selected_cells"]:
                raise ContractError("Selected windows exceed budget")
            selected.update(cells)
            windows.append((window,cells))
        qa, edges = validate_receiver_stream(chunks("rcv"),domain,selected_cells=selected,max_selected_cells=budgets["max_selected_cells"],**config["sentinels"])
        result["receivers"] = qa
        result["windows"] = []
        if qa["passed"]:
            for window,cells in windows:
                graph = analyze_subgraph({i:edges[i] for i in cells},domain,sea_sentinel=config["sentinels"]["sea_sentinel"],
                    terminal_sentinel=config["sentinels"]["terminal_sentinel"],max_nodes=budgets["max_selected_cells"])
                result["windows"].append({**window,**graph,"edges":[[i,edges[i]] for i in cells if domain[i]],
                    "center_receiver":edges[window["center_yx"][0]*shape[1]+window["center_yx"][1]]})
        masks = {}
        for key in ("terminal_lake","valley_lake"):
            count, outside, selected_true = 0, 0, []
            for offset, block in chunks(key):
                for j, value in enumerate(block):
                    if value:
                        i = offset+j
                        count += 1
                        outside += int(not domain[i])
                        if i in selected:
                            selected_true.append(i)
            masks[key] = {"true_cells":count,"true_outside_routing_domain":outside,"selected_true_cells":selected_true,
                          "meaning":"Modeled mask; does not replace authored lake_id"}
        authored, authored_in_domain, selected_authored = 0, 0, {}
        negative_ids = 0
        for offset, block in chunks("lake_id",partition=True):
            for j, value in enumerate(block):
                i = offset+j
                negative_ids += int(value < 0)
                if value > 0:
                    authored += 1
                    authored_in_domain += int(bool(domain[i]))
                    if i in selected:
                        selected_authored[str(i)] = value
        result.update(modeled_masks=masks,authored_lakes={"positive_id_cells":authored,"positive_id_in_domain":authored_in_domain,
            "negative_id_cells":negative_ids,"selected_ids":selected_authored})
        saved_report = load_json(paths["legacy_report"])
        mass = saved_report["checks"]["mass_km3"]
        terms = [WaterTerm("local-input","native-routing","year","inflow",mass["runoff_in"]*1e9,"saved report local input","independent"),
                 WaterTerm("sea","native-routing","year","outflow",mass["sea"]*1e9,"saved report sea accumulation","independent"),
                 WaterTerm("terminal","native-routing","year","outflow",mass["terminal"]*1e9,"saved report terminal accumulation","independent"),
                 WaterTerm("reservoir-evap","native-routing","year","outflow",mass["reservoir_evap"]*1e9,
                    "preserved v8 producer lines 457-464: local input minus sea minus terminal","residual")]
        result["water_budget_evidence"] = assess_budget(terms,scope_id="native-routing",period_id="year",
            required_terms={"local-input":"inflow","sea":"outflow","terminal":"outflow","reservoir-evap":"outflow","storage":"storage_change"},
            absolute_tolerance_m3=1,relative_tolerance=1e-4)
        result["water_budget_evidence"]["report_terms_recomputed_from_payload"] = False
        result["gates"] = {"receiver-structure":qa["passed"],"window-internal-cycles":qa["passed"] and all(w["internal_cycle_free"] for w in result["windows"]),
            "mask-domain":all(m["true_outside_routing_domain"] == 0 for m in masks.values()) and negative_ids == 0,
            "saved-mask-counts":masks["terminal_lake"]["true_cells"] == saved_report["reservoirs"]["terminal_lake_px"] and
                                masks["valley_lake"]["true_cells"] == saved_report["mountain_breach"]["valley_lake_px"]}
    else:
        raise ContractError("Unknown audit mode")
    result.update(selected_payload_bytes_scanned=scanned,completed_members=members_done,passed=all(result["gates"].values()))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,required=True)
    p.add_argument("--project-root",type=Path,required=True)
    p.add_argument("--data-root",type=Path,required=True)
    p.add_argument("--mode",choices=("flows","graph"),required=True)
    p.add_argument("--report",type=Path,required=True)
    args = p.parse_args()
    start = time.perf_counter()
    result = audit(load_json(args.config),{"project":args.project_root,"data":args.data_root},args.mode)
    result["worker_seconds"] = time.perf_counter()-start
    write_new_json(args.report,result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
