"""Independent physical readback of the saved D-60 diagnostic."""

import argparse
import json
from pathlib import Path
import sys
import traceback

import numpy as np

# The prior verifier imports its NumPy-only section routines from its own folder.
sys.path.append(str(Path(__file__).resolve().parent.parent / "jp21"))
from world_model.evidence.fc21.verify import Readback, resolve_terminals, walk
from world_model.evidence.jp21 import verify as prior
from world_model.district_carver import assess_generated_morphology
from world_model.district_descriptors_v5 import generated_metric_summary


EVIDENCE = prior.EVIDENCE
read, digest, pack, pinned = prior.read, prior.digest, prior.pack, prior.pinned
count_gate = prior.count_gate


def optional_json(path):
    return read(path) if path.is_file() else {}


def same_bits(a, b):
    return a.shape == b.shape and a.dtype == b.dtype == np.float64 and np.array_equal(
        a.view(np.uint64), b.view(np.uint64))


def open_panel(path, shape):
    if not path.is_file():
        return None
    z = np.load(path, mmap_mode="r", allow_pickle=False)
    return z if z.shape == shape and z.dtype == np.float64 else None


def route_saved(reader, terrain):
    """Recompute D8 at each assembled sample and use the pinned exterior arcs."""
    bounds = (0, reader.h, 0, reader.w)
    origins = reader.chart_indices(bounds)
    halo = reader.base.copy()
    halo[1:-1, 1:-1] = terrain
    receiver = reader.baseline.copy()
    reader.set_local(receiver, halo, bounds)
    terminal = resolve_terminals(receiver)[origins]
    keys, counts = np.unique(terminal, return_counts=True)
    statuses = [reader.sink_info(int(key)) for key in keys]
    authorized = np.array([row["status"] == "sanctioned_sink" for row in statuses])
    unknown = np.array([row["status"] == "unbound_exterior" for row in statuses])
    unintended = ~(authorized | unknown)
    roster = [
        dict(row, chart_cells=int(count), sanctioned=row["status"] == "sanctioned_sink")
        for row, count in zip(statuses, counts)
    ]
    next_ids = receiver[origins]
    ny, nx = np.divmod(next_ids, reader.context_w)
    exits = ((ny < reader.cy) | (ny >= reader.cy+reader.h) |
             (nx < reader.cx) | (nx >= reader.cx+reader.w))
    split_x = reader.cx+reader.split
    from_front = (origins % reader.context_w) < split_x
    into_front = nx < split_x
    across = ~exits & (from_front != into_front)
    known_exit = reader.known[next_ids[exits]]
    perimeter = np.zeros(terrain.shape, dtype=bool)
    perimeter[[0, -1], :] = True
    perimeter[:, [0, -1]] = True
    perimeter_exact = same_bits(terrain[perimeter], reader.base[1:-1, 1:-1][perimeter])
    source = reader.exterior["node"]
    target = receiver[source]
    ey, ex = np.divmod(target, reader.context_w)
    enters = ((reader.cy <= ey) & (ey < reader.cy+reader.h) &
              (reader.cx <= ex) & (ex < reader.cx+reader.w))
    reentry = target[enters]
    reentry_before = reader.exterior["receiver_height_m"][enters]
    reentry_now = terrain[ey[enters]-reader.cy, ex[enters]-reader.cx]
    center_keys = terminal[reader.sy//2::reader.sy, reader.sx//2::reader.sx]
    terminal_codes = np.full(receiver.size, -1, dtype=np.int64)
    route_codes = np.full(receiver.size, 2, dtype=np.uint8)
    route_codes[keys[authorized]] = 0
    route_codes[keys[unintended]] = 1
    terminal_codes[keys[authorized]] = [
        reader.native_id(row["native_footprint_yx"])
        for row, ok in zip(statuses, authorized) if ok
    ]
    report = dict(
        chart_cells=terrain.size, sanctioned_cells=int(counts[authorized].sum()),
        unserved_cells=int(counts[~authorized].sum()), sanctioned_sinks=int(authorized.sum()),
        unserved_sinks=int(unintended.sum()), unserved_sink_cells=int(counts[unintended].sum()),
        unresolved_exit_targets=int(unknown.sum()), unresolved_exit_cells=int(counts[unknown].sum()),
        outgoing_arcs=int(exits.sum()), unbound_outgoing_arcs=int((~known_exit).sum()),
        outgoing_arcs_same_as_input=bool(
            np.array_equal(origins[exits], reader.exterior["outgoing"]) and
            np.array_equal(next_ids[exits], reader.exterior["outgoing_next"])
        ),
        pinned_exterior_nodes=len(source), pinned_exterior_reentries=len(reentry),
        exterior_reentry_height_changes=int(np.count_nonzero(reentry_now.view(np.uint64) !=
                                                               reentry_before.view(np.uint64))),
        exterior_boundary_bit_exact=perimeter_exact, seam_crossing_arcs=int(across.sum()),
        outgoing_front_to_plain=int((across & from_front).sum()),
        outgoing_plain_to_front=int((across & ~from_front).sum()), terminals=roster,
    )
    return report, receiver, terminal_codes[center_keys], center_keys, route_codes[center_keys]


def add_contact_arcs(reader, receiver, results, requirements, *, partial=False):
    """Compare native, fine-input and actual first contacts for each bound donor."""
    by_origin = {}
    for key in ("current_seam", "historical_seam", "witnesses", "immutable_exceptions"):
        for row in results[key]:
            origin = reader.native_id(row["origin_yx"])
            if origin not in by_origin:
                native = reader.native_path(origin)
                fine = walk(reader.baseline, reader.fine_center(origin))
                fine_arc = reader.crossing(fine)
                arcs = dict(
                    native_c2_first_contact_arc=reader.native_contact(native),
                    native_c2_first_contact_arc_on_digital_spine=reader.describe_arc(
                        reader.crossing(reader.native_digital_path(native))),
                    fine_input_first_contact_arc=reader.describe_arc(fine_arc),
                    candidate_first_contact_arc=None, candidate_crossing_chart_yx=None,
                    same_first_contact_arc_as_fine_input=None,
                )
                if not partial:
                    actual = walk(receiver, reader.fine_center(origin))
                    candidate_arc = reader.crossing(actual)
                    description = reader.describe_arc(candidate_arc)
                    arcs.update(
                        candidate_first_contact_arc=description,
                        candidate_crossing_chart_yx=[point["chart_yx"] for point in description] if description else None,
                        same_first_contact_arc_as_fine_input=candidate_arc == fine_arc,
                        candidate_path_cells=len(actual),
                    )
                by_origin[origin] = arcs
            row.update(by_origin[origin])
    target = requirements["mandatory_donor"]
    row, = [row for row in results["current_seam"] if row["origin_yx"] == target["origin"]]
    return dict(
        row, required_sink_yx=target["sink"],
        required_crossing_chart_yx=requirements["actual_crossing_of_prescribed_donor"],
        required_sink_pass=row["candidate_terminal_yx"] == target["sink"],
        required_crossing_pass=(row["candidate_crossing_chart_yx"] ==
                                requirements["actual_crossing_of_prescribed_donor"]),
    )


def assess_d09(panel, baseline, candidate, config, preflight, support, generation, *, provisional=False):
    """Measure saved D09 without depending on successful routing or gate checks."""
    mask_path = candidate/"PLAIN_MEASURE_MASK.npy"
    receipt = optional_json(candidate/"PLAIN.json")
    metadata = dict(receipt, **generation)
    report = generation.get("d09", receipt.get("d09", receipt))
    frame = preflight["plain_frame"]
    expected_mask = support["distance_m"] >= config["taper_m"]
    mask = np.load(mask_path, mmap_mode="r", allow_pickle=False) if mask_path.is_file() else None
    mask_sha = digest(mask_path) if mask is not None else None
    mask_shape_ok = mask is not None and mask.shape == panel.shape and mask.dtype == bool
    differences = int(np.count_nonzero(mask ^ expected_mask)) if mask_shape_ok else None
    expected_sha = metadata.get("plain_measure_mask_sha256", receipt.get("sidecars", {}).get(mask_path.name))
    mask_matches = mask_shape_ok and differences == 0
    finite = bool(np.isfinite(panel).all())
    measured = (generated_metric_summary(panel, expected_mask, frame,
                                         execution_scope=preflight["execution_scope"])
                if finite and expected_mask.any() else None)
    metrics = measured["metrics"] if measured else {}
    gate = assess_generated_morphology(
        metrics, config["ranges"], complete_support=bool(measured and measured["complete_contributor_support"]))
    reported_gate = gate
    measures_in_range = sum(row["inside"] for row in gate["comparisons"].values())
    if provisional:
        reported_gate = dict(
            gate, status="HELD_CONSTRUCTOR_REFUSAL", passed=False,
            comparisons={key: dict(row, inside=False, reason="provisional_height_only")
                         for key, row in gate["comparisons"].items()},
        )
    context = prior.fixed_report(panel, baseline, support["context"])
    relief = config["targets"]["relief_1km_mw_m"]
    hi, lo = 2.*relief, 1.55*relief
    delta = panel-baseline
    tolerance = float(np.spacing(float(np.max(np.abs(panel))))) if finite else 0.
    above = int(np.count_nonzero(delta > hi+tolerance))
    below = int(np.count_nonzero(delta < -lo-tolerance))
    observed_hi = float(delta.max()) if finite else None
    observed_lo = float(-delta.min()) if finite else None
    limit_results = dict(
        max_raise_m=hi, max_lower_m=lo, observed_max_raise_m=observed_hi, observed_max_lower_m=observed_lo,
        above_raise_limit=above, below_lower_limit=below, passed=finite and above == below == 0,
    )
    ports = int(support["ports"].sum())
    comparisons = dict(
        targets_match_frozen_config=metadata.get("targets", config["targets"]) == config["targets"],
        frame_and_execution_scope_match=(metadata.get("plain_frame", frame) == frame and
            metadata.get("execution_scope", preflight["execution_scope"]) == preflight["execution_scope"]),
        context_count_matches=report.get("context_cells") == context["total"],
        port_count_matches=report.get("receiving_cells") == ports,
        changed_count_matches=report.get("changed_cells") == context["edited_cells"]+context["changed"],
        caps_match=report.get("max_raise_m") == hi and report.get("max_lower_m") == lo,
        constructor_report_agrees_with_local_gate=(
            report.get("constructor", {}).get("drains_by_construction") is report.get("component_drainage_pass") and
            type(report.get("component_drainage_pass")) is bool
        ),
    )
    result = dict(
        registered_ranges=config["ranges"], targets=config["targets"], metric_frame=frame,
        metrics=metrics, gate=reported_gate, measures_passing=0 if provisional else measures_in_range,
        slope_cells=measured["slope_cells"] if measured else 0, mask_cells=int(expected_mask.sum()),
        measurement_support_valid=measured is not None,
        measure_mask_shape=list(mask.shape) if mask is not None else None, measure_mask_sha256=mask_sha,
        mask_digest_matches=bool(mask_sha and mask_sha == expected_sha),
        mask_shape_and_dtype_match=mask_shape_ok, mask_difference_from_preflight=differences,
        measure_mask_matches_preflight=mask_matches, local_context=context,
        bound_receiving_cells=ports, local_producer_report=report,
        local_producer_report_checks=comparisons, local_producer_report_consistent=all(comparisons.values()),
        height_limits=limit_results, complete_plain_panel=not provisional,
        measurement_stage="PROVISIONAL_IN_CONSTRUCTOR_HEIGHT" if provisional else "RETURNED_PLAIN_PANEL",
    )
    if provisional:
        result["provisional_range_comparison"] = dict(gate, measures_in_range=measures_in_range)
        result["measurement_mask_authority"] = "Frozen preflight control distance at the registered taper threshold"
        result["local_producer_report_consistent"] = None
        result["local_producer_report_checks"] = None
    return result


def assess_plain_refusal(candidate, baseline, config, preflight, prep):
    refusal = optional_json(candidate/"D09_REFUSAL.json")
    result = dict(
        complete_plain_panel=False, reason="No saved D09 float64 panel is available",
        metrics={}, gate=assess_generated_morphology({}, config["ranges"], complete_support=False),
        registered_ranges=config["ranges"], measures_passing=0,
        measurement_stage="UNAVAILABLE", constructor_refusal=refusal or None,
    )
    if not refusal.get("provisional_height_saved"):
        return result
    path = candidate/"PLAIN_PROVISIONAL.npy"
    if refusal.get("provisional_file") != path.name or not path.is_file():
        result["provisional_readback_refusal"] = "The recorded provisional file is unavailable"
        return result
    file_sha = digest(path)
    if file_sha != refusal.get("provisional_sha256"):
        result.update(provisional_readback_refusal="Provisional file identity differs from its receipt",
                      provisional_file_sha256=file_sha)
        return result
    provisional = open_panel(path, baseline.shape)
    if provisional is None:
        result["provisional_readback_refusal"] = "Provisional height shape or dtype differs from the bound plain"
        return result
    result = assess_d09(provisional, baseline, candidate, config, preflight, prep, {}, provisional=True)
    result.update(
        reason="D09 construction refused; only an in-constructor provisional height was retained",
        constructor_refusal=refusal, provisional_file=path.name, provisional_file_sha256=file_sha,
    )
    return result


def verify(root):
    e = root/EVIDENCE
    ja = e/"ja21"
    approval = read(ja/"APPROVAL.json")
    if approval["attempt"] != 25 or approval["execution_authorized"] is not True:
        raise ValueError("Missing D-60 release")
    scope = read(pinned(ja/approval["scope"], approval["scope_sha256"]))
    required = scope["postconditions"]
    basis = scope["basis_sha256"]
    preflight_path = e/"jp21/PREFLIGHT.json"
    preflight = read(pinned(preflight_path, basis[f"{EVIDENCE.as_posix()}/jp21/PREFLIGHT.json"]))
    pinned(e/"fc21/verify.py", basis[f"{EVIDENCE.as_posix()}/fc21/verify.py"])

    def old(relative):
        path = EVIDENCE/relative
        return pinned(root/path, preflight["pinned"][path.as_posix()])

    binding = read(old("rc21/bind_r1/out/C2.json"))
    chart = pack(old("rc21/chart_r2/out/CHART.npz"))
    native = pack(old("rc21/bind_r1/out/NATIVE.npz"))
    exterior = pack(old("rc21/verify_r3/out/OUTSIDE.npz"))
    previous_scope = read(pinned(e/"rc21/APPROVAL_SCOPE.json", basis[f"{EVIDENCE.as_posix()}/rc21/APPROVAL_SCOPE.json"]))
    perimeter_bindings = previous_scope["proposed_off_seam_policy"]["immutable_refined_bindings"]
    if required["approved_perimeter_exceptions"] != [
        dict(origin=item["donor_yx"], sink=item["fine_yx"]) for item in perimeter_bindings
    ]:
        raise ValueError("D-60 perimeter exceptions differ from the sealed C2 controls")
    source = binding["sources"]
    reader = Readback(
        binding, native, chart, exterior, pinned(root/source["parent"]["path"], source["parent"]["sha256"]),
        pinned(root/source["sinks"]["path"], source["sinks"]["sha256"]), previous_scope,
    )
    screening = pinned(e/"fq21/measure_r1/out/MEASURES.json", basis[f"{EVIDENCE.as_posix()}/fq21/measure_r1/out/MEASURES.json"])
    config = read(pinned(e/"bf14/baseline_r1/out/CONFIG.json",
                         "b5cb4e3ffbf169c94a9df84668fa863bb4938b34aeb8f358cfb87b5346278433"))
    prep = pack(pinned(preflight_path.parent/preflight["prepared_file"], preflight["prepared_sha256"]))
    candidate = ja/"candidate_r1/out"
    generation = optional_json(candidate/"GENERATION.json")
    baseline = reader.base[1:-1, 1:-1]
    west, east = np.s_[:, :reader.split], np.s_[:, reader.split:]
    terrain_path, front_path, plain_path = (candidate/name for name in ("TERRAIN.npy", "FRONT.npy", "PLAIN.npy"))
    terrain = open_panel(terrain_path, baseline.shape)
    front = open_panel(front_path, baseline[west].shape)
    plain = open_panel(plain_path, baseline[east].shape)
    result = dict(
        attempt=25, decision="D-60", status="DIAGNOSTIC_HELD", scientific_acceptance=False,
        passed=False, whole_grid_verification_performed=terrain is not None,
        available_stage_files=[p.name for p in (
            terrain_path, front_path, plain_path, candidate/"PLAIN_PROVISIONAL.npy",
        ) if p.is_file()],
        source_identities=dict(scope_sha256=approval["scope_sha256"], c2_preflight_sha256=digest(preflight_path)),
    )

    if terrain is None and front is not None:
        result.update(prior.assess_partial_front(root, front_path, chart, binding, exterior, native, previous_scope,
                                                 reader.sinks, reader.geom, screening))
        result["mandatory_donor"] = add_contact_arcs(reader, None, result, required, partial=True)
    elif terrain is None:
        result["reason"] = "No saved full float64 joined field or valid western panel"
    if terrain is not None:
        fixed = prior.fixed_report(terrain, baseline, chart["fixed"])
        routing, receiver, ids, keys, codes = route_saved(reader, terrain)
        native_results = prior.trace_native(native, binding, exterior, previous_scope, ids, keys, codes)
        mandatory = add_contact_arcs(reader, receiver, native_results, required)
        d02 = prior.front_sections(terrain, baseline, chart["fixed"], chart["owner"], reader.geom,
                                   binding, root, screening)
        d02["fixed"] = prior.fixed_report(terrain[west], baseline[west], chart["fixed"][west])
        d02["local_producer_report"] = generation.get("d02", optional_json(front_path.with_suffix(".json")))
        front_report = d02["local_producer_report"]
        d02["local_producer_report_consistent"] = bool(
            front is not None and digest(front_path) == front_report.get("sha256") == generation.get("front_sha256") and
            front_report.get("guide_overrides") == scope["d02_proposed_authority"]["seam_guide"]["receiver_overrides"] and
            front_report.get("fixed_cells") == d02["fixed"]["total"] and
            front_report.get("changed") == d02["fixed"]["edited_cells"]+d02["fixed"]["changed"] and
            front_report.get("width_m") == d02["width_m"] and front_report.get("toe_col") == d02["toe_chart_col"] and
            front_report.get("axis_rows") == [row["axis_chart_row"] for row in d02["candidate"]["profiles"]]
        )
        file_sha = digest(terrain_path)
        result.update(
            terrain=dict(shape=list(terrain.shape), dtype=str(terrain.dtype), file_sha256=file_sha),
            fixed=fixed, routing=routing, d02=d02, mandatory_donor=mandatory, **native_results,
        )
    if terrain is not None or plain is not None:
        result["d09"] = assess_d09(terrain[east] if terrain is not None else plain, baseline[east],
                                   candidate, config, preflight, prep, generation)
    else:
        result["d09"] = assess_plain_refusal(candidate, baseline[east], config, preflight, prep)
    if terrain is None:
        return result

    d09 = result["d09"]
    graft = d09["local_producer_report"].get("graft", {})
    certificate = scope["d09_proposed_authority"]
    graft_checks = {
        "connected_cells": ("expected_covered_cells", graft.get("connected_cells")),
        "path_edges": ("graft_path_edges", graft.get("path_edges")),
        "newly_linked": ("newly_linked", graft.get("newly_linked")),
        "reparented": ("reparented", graft.get("reparented")),
        "receiver": ("expected_receiver_sha256", graft.get("witness_receiver_sha256")),
        "step": ("expected_metric_step_sha256", graft.get("witness_metric_step_sha256")),
        "traversal": ("expected_receiver_before_donor_order_sha256",
                      graft.get("witness_receiver_before_donor_order_sha256")),
    }
    d09["graft_certificate"] = {key: count_gate(actual, certificate[expected])
                                for key, (expected, actual) in graft_checks.items()}
    gates = dict(
        finite_candidate_heights=count_gate(int(np.isfinite(terrain).sum()), terrain.size),
        identical_fixed_heights=count_gate(fixed["bit_exact"], required["fixed_float64_samples"]),
        all_cells_to_sanctioned_sinks=count_gate(routing["sanctioned_cells"], required["all_cells_to_sanctioned_sinks"]),
        unsanctioned_raw_sinks=count_gate(routing["unserved_sinks"], required["additional_raw_sinks"]),
        unbound_exterior_targets=count_gate(routing["unresolved_exit_targets"], required["unbound_exits"]),
        unbound_outgoing_arcs=count_gate(routing["unbound_outgoing_arcs"], required["unbound_exits"]),
        continued_reentry_stages_exact=count_gate(routing["exterior_reentry_height_changes"], 0),
        current_c2_donors=count_gate(sum(row["passes"] for row in result["current_seam"]), required["current_seam_at_native_sink"]),
        historical_l8_donors=count_gate(sum(row["passes"] for row in result["historical_seam"]), required["historical_seam_at_assigned_c2_sink"]),
        restored_current_donor=count_gate(int(mandatory["required_sink_pass"]), 1),
        mandatory_actual_crossing=count_gate(int(mandatory["required_crossing_pass"]), 1),
        immutable_exceptions=count_gate(sum(row["passes"] for row in result["immutable_exceptions"]),
                                       len(required["approved_perimeter_exceptions"])),
        d55_witnesses=count_gate(sum(row["passes"] for row in result["witnesses"]), required["d55_witnesses"]),
        native_center_comparisons=count_gate(result["native_centers"]["total"], 1950),
        d02_straight_section_assessments=count_gate(sum(len(row["measure"]) for row in d02["candidate"]["profiles"]), 4),
        d02_report_consistency=count_gate(int(d02["local_producer_report_consistent"]), 1),
        d09_registered_morphology=count_gate(d09["measures_passing"], 4),
        d09_exact_local_context=count_gate(d09["local_context"]["bit_exact"], d09["local_context"]["total"]),
        d09_height_limits=count_gate(int(d09["height_limits"]["passed"]), 1),
        d09_report_consistency=count_gate(int(d09["local_producer_report_consistent"]), 1),
        d09_graft_certificate=count_gate(sum(row["passed"] for row in d09["graft_certificate"].values()),
                                         len(graft_checks)),
        d09_mask_matches_expected=count_gate(int(d09["measure_mask_matches_preflight"]), 1),
        d09_mask_digest_matches=count_gate(int(d09["mask_digest_matches"]), 1),
        saved_terrain_file_identity=count_gate(int(file_sha == generation.get("terrain_sha256")), 1),
        saved_panel_bytes_match_joined=count_gate(
            int(front is not None and same_bits(front, terrain[west]))+
            int(plain is not None and same_bits(plain, terrain[east])), 2),
        exterior_perimeter_exact=count_gate(int(routing["exterior_boundary_bit_exact"]), 1),
        unchanged_outgoing_arcs=count_gate(int(routing["outgoing_arcs_same_as_input"]), 1),
    )
    result["gates"] = gates
    result["passed"] = all(row["passed"] for row in gates.values())
    if result["passed"]:
        result["status"] = "DIAGNOSTIC_CONDITIONS_MET"
    result["limitations"] = [
        "Physical D8 characterizes the saved grid and uses the pinned exterior continuation. The fixed boundary and its re-entry heights are checked explicitly.",
        "D02 widths and incision use the unqualified screening references at matched spans. Every unsupported or open measurement is retained.",
        "D09 reports four registered rolling-plain values on the producer's frozen eligible support.",
    ]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        report = verify(args.root)
        (args.out/"VERIFY.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
