"""Independent saved-stage readback for the D-62 diagnostic."""

import argparse
import json
from pathlib import Path
import traceback

import numpy as np

from world_model.evidence.ja21 import verify as previous
from world_model.evidence.pr21 import verify as bounds_check


EVIDENCE = previous.EVIDENCE
prior = previous.prior
read, digest, pack, pinned = previous.read, previous.digest, previous.pack, previous.pinned
gate = previous.count_gate


def measure_reused_front(panel, baseline, fixed, owner, geom, binding, root, screening, reused, saved, receipt):
    d02 = prior.front_sections(panel, baseline, fixed, owner, geom, binding, root, screening)
    d02["fixed"] = prior.fixed_report(panel, baseline, fixed)
    d02["local_producer_report"] = receipt
    d02["reuse"] = reused
    d02["local_producer_report_consistent"] = bool(
        reused["passed"] and receipt.get("fixed_cells") == d02["fixed"]["total"] and
        receipt.get("changed") == d02["fixed"]["edited_cells"]+d02["fixed"]["changed"] and
        receipt.get("width_m") == d02["width_m"] and receipt.get("toe_col") == d02["toe_chart_col"] and
        receipt.get("axis_rows") == [r["axis_chart_row"] for r in d02["candidate"]["profiles"]] and
        saved is not None and previous.same_bits(saved, panel)
    )
    return d02


def repair_bounds(panel, parent, prep, config, candidate, receipt):
    """Check the saved native height against both original taper interpretations."""
    fixed = prep["context"]
    base = parent.astype(np.float32)
    low, high, cut, raise_ = bounds_check.inward_limits(base, fixed, prep["distance_m"], config)
    lower = bounds_check.transport(parent, base, low)
    upper = bounds_check.transport(parent, base, high)
    rounded = bounds_check.limits_report(panel, parent, fixed, lower, upper)
    continuous = bounds_check.limits_report(
        panel, parent, fixed, np.where(fixed, parent, parent-cut), np.where(fixed, parent, parent+raise_))
    below_parent = panel < parent
    stage_path = candidate/"PLAIN_STAGES.npz"
    stage_summary = dict(available=stage_path.is_file(), held_reason=None, bounds_bit_exact=False, identity_matches=False)
    if stage_path.is_file():
        file_hash = digest(stage_path)
        stage_summary["file_sha256"] = file_hash
        stage_summary["identity_matches"] = file_hash == receipt.get("sidecars", {}).get(stage_path.name)
        with np.load(stage_path, allow_pickle=False) as stages:
            if "lower_m" in stages.files and "upper_m" in stages.files:
                saved_lower, saved_upper = stages["lower_m"], stages["upper_m"]
                stage_summary.update(
                    lower_dtype=str(saved_lower.dtype), upper_dtype=str(saved_upper.dtype),
                    bounds_bit_exact=(previous.same_bits(lower, saved_lower) and previous.same_bits(upper, saved_upper)),
                )
            else:
                stage_summary["held_reason"] = "Saved stage archive has no paired lower and upper arrays"
    return dict(
        original_translated_rounded_bounds=rounded, original_continuous_taper_bounds=continuous,
        below_c2_parent_cells=int(below_parent.sum()), first_below_c2_parent_local_yx=np.argwhere(below_parent)[:8].tolist(),
        stage_archive=stage_summary,
        height_passed=bool(rounded["passed"] and continuous["passed"] and not below_parent.any()),
        passed=bool(rounded["passed"] and continuous["passed"] and not below_parent.any() and
                    stage_summary["identity_matches"] and stage_summary["bounds_bit_exact"]),
    )


def graft_certificate(d09, specification):
    proof = d09.get("graft", {})
    names = {
        "connected_cells": ("expected_covered_cells", "connected_cells"),
        "path_edges": ("graft_path_edges", "path_edges"),
        "newly_linked": ("newly_linked", "newly_linked"),
        "reparented": ("reparented", "reparented"),
        "receiver": ("expected_receiver_sha256", "witness_receiver_sha256"),
        "step": ("expected_metric_step_sha256", "witness_metric_step_sha256"),
        "traversal": ("expected_receiver_before_donor_order_sha256", "witness_receiver_before_donor_order_sha256"),
    }
    return {key: gate(proof.get(observed), specification[expected]) for key, (expected, observed) in names.items()}


def verify(root):
    evidence = root/EVIDENCE
    directory = evidence/"jn21"
    approval = read(directory/"APPROVAL.json")
    if approval["attempt"] != 26 or approval["execution_authorized"] is not True:
        raise ValueError("Missing D-62 release")
    scope = read(pinned(directory/approval["scope"], approval["scope_sha256"]))
    if scope["attempt"] != 26:
        raise ValueError("Wrong diagnostic scope")
    basis, required = scope["basis_sha256"], scope["postconditions"]

    def subject(relative):
        name = EVIDENCE/relative
        return pinned(root/name, basis[name.as_posix()])

    before_scope = read(subject("fc21/APPROVAL_SCOPE.json"))
    old_basis = before_scope["basis_sha256"]

    def previous_subject(relative):
        name = EVIDENCE/relative
        return pinned(root/name, old_basis[name.as_posix()])

    preflight = read(subject("ja21/PREFLIGHT.json"))

    def original_input(relative):
        name = EVIDENCE/relative
        return pinned(root/name, preflight["pinned"][name.as_posix()])

    previous_scope = read(previous_subject("rc21/APPROVAL_SCOPE.json"))
    previous_subject("fc21/verify.py")
    perimeter = previous_scope["proposed_off_seam_policy"]["immutable_refined_bindings"]
    if required["approved_perimeter_exceptions"] != [dict(origin=r["donor_yx"], sink=r["fine_yx"]) for r in perimeter]:
        raise ValueError("D-62 perimeter rules differ from the original C2 binding")
    binding = read(original_input("rc21/bind_r1/out/C2.json"))
    chart = pack(original_input("rc21/chart_r2/out/CHART.npz"))
    native = pack(original_input("rc21/bind_r1/out/NATIVE.npz"))
    exterior = pack(original_input("rc21/verify_r3/out/OUTSIDE.npz"))
    parent_source, sink_source = (binding["sources"][key] for key in ("parent", "sinks"))
    reader = previous.Readback(
        binding, native, chart, exterior, pinned(root/parent_source["path"], parent_source["sha256"]),
        pinned(root/sink_source["path"], sink_source["sha256"]), previous_scope,
    )
    screening = previous_subject("fq21/measure_r1/out/MEASURES.json")
    config = read(pinned(evidence/"bf14/baseline_r1/out/CONFIG.json",
                         "b5cb4e3ffbf169c94a9df84668fa863bb4938b34aeb8f358cfb87b5346278433"))
    prep = pack(pinned(evidence/"jp21"/preflight["prepared_file"], preflight["prepared_sha256"]))

    candidate = directory/"candidate_r1/out"
    generation = previous.optional_json(candidate/"GENERATION.json")
    front_receipt = previous.optional_json(candidate/"FRONT.json")
    plain_receipt = previous.optional_json(candidate/"PLAIN.json")
    terrain_path, front_path, plain_path = (candidate/name for name in ("TERRAIN.npy", "FRONT.npy", "PLAIN.npy"))
    baseline, fixed, owner = reader.base[1:-1, 1:-1], chart["fixed"], chart["owner"]
    west, east = np.s_[:, :reader.split], np.s_[:, reader.split:]
    terrain = previous.open_panel(terrain_path, baseline.shape)
    front = previous.open_panel(front_path, baseline[west].shape)
    plain = previous.open_panel(plain_path, baseline[east].shape)
    expected_front = subject("ja21/candidate_r1/out/FRONT.npy")
    original_front_receipt_path = subject("ja21/candidate_r1/out/FRONT.json")
    original_front = read(original_front_receipt_path)
    prior_attempt_front_sha = scope["d02"]["sha256"]
    original_front_sha = digest(expected_front)
    front_sha = digest(front_path) if front_path.is_file() else None
    reused = dict(
        source_file=expected_front.relative_to(root).as_posix(), required_sha256=prior_attempt_front_sha,
        source_sha256=original_front_sha, saved_sha256=front_sha,
        exact_file_reuse=front_sha == original_front_sha == prior_attempt_front_sha,
        reported_receipt_names_reuse=bool(
            front_receipt.get("reused_attempt") == 25 and front_receipt.get("recarved") is False and
            front_receipt.get("source_file") == expected_front.relative_to(root).as_posix() and
            front_receipt.get("source_receipt_sha256") == digest(original_front_receipt_path)
        ),
        guide_receipt_exact=bool(
            front_receipt.get("guide_overrides") == original_front["guide_overrides"] == 7 and
            front_receipt.get("reference_receiver_sha256") == original_front["reference_receiver_sha256"]
        ),
    )
    reused["passed"] = bool(front is not None and reused["exact_file_reuse"] and
                            reused["guide_receipt_exact"] and reused["reported_receipt_names_reuse"] and
                            front_receipt.get("sha256") == prior_attempt_front_sha)
    report = dict(
        attempt=26, decision="D-62", status="DIAGNOSTIC_HELD", scientific_acceptance=False,
        passed=False, whole_grid_verification_performed=False,
        available_stage_files=[path.name for path in (
            terrain_path, front_path, plain_path, candidate/"PLAIN_PROVISIONAL.npy",
        ) if path.is_file()],
        source_identities=dict(scope_sha256=approval["scope_sha256"], prior_front_sha256=original_front_sha),
    )
    if terrain is None:
        report["reason"] = "No saved full float64 joined field is available"
        if front is not None:
            report.update(prior.assess_partial_front(root, front_path, chart, binding, exterior, native, previous_scope,
                                                     reader.sinks, reader.geom, screening))
            report["d02"]["reuse"] = reused
            report["mandatory_donor"] = previous.add_contact_arcs(reader, None, report, required, partial=True)
    else:
        terrain_sha = digest(terrain_path)
        report["terrain"] = dict(shape=list(terrain.shape), dtype=str(terrain.dtype), file_sha256=terrain_sha)
        report["fixed"] = prior.fixed_report(terrain, baseline, fixed)
        report["d02"] = measure_reused_front(
            terrain[west], baseline[west], fixed[west], owner[west], reader.geom, binding, root, screening,
            reused, front, front_receipt,
        )

    if terrain is None and plain is None:
        report["d09"] = previous.assess_plain_refusal(candidate, baseline[east], config, preflight, prep)
    else:
        z = plain if terrain is None else terrain[east]
        d09 = previous.assess_d09(z, baseline[east], candidate, config, preflight, prep, generation)
        d09["native_taper_limits"] = repair_bounds(z, baseline[east], prep, config, candidate, plain_receipt)
        d09["graft_certificate"] = graft_certificate(d09["local_producer_report"], scope["d09"]["forest"])
        d09["saved_panel_bit_exact_to_readback"] = bool(plain is not None and previous.same_bits(z, plain))
        d09["file_sha256"] = digest(plain_path) if plain_path.is_file() else None
        d09["file_identity_matches"] = bool(d09["file_sha256"] and d09["file_sha256"] == plain_receipt.get("sha256"))
        report["d09"] = d09
    if terrain is None:
        return report

    routing, receiver, ids, keys, codes = previous.route_saved(reader, terrain)
    center_results = prior.trace_native(native, binding, exterior, previous_scope, ids, keys, codes)
    mandatory = previous.add_contact_arcs(reader, receiver, center_results, required)
    report.update(routing=routing, mandatory_donor=mandatory, whole_grid_verification_performed=True, **center_results)
    d02, d09, fixed_check = report["d02"], report["d09"], report["fixed"]
    native_caps = d09["native_taper_limits"]
    generated_plain = d09["local_producer_report"]
    native_receipt_passes = (
        generated_plain == plain_receipt and generated_plain.get("native_float64_output") is True and
        generated_plain.get("secondary_delta_applied") is False and
        bool(generated_plain.get("native_pit_repair")) and
        generated_plain.get("native_pit_repair") == generated_plain.get("constructor", {}).get("native_pit_repair") and
        native_caps["stage_archive"].get("file_sha256") == generation.get("plain_stages_sha256")
    )
    old_count = len(required["approved_perimeter_exceptions"])
    certificate = d09["graft_certificate"]
    gates = dict(
        finite_candidate_heights=gate(int(np.isfinite(terrain).sum()), terrain.size),
        identical_fixed_heights=gate(fixed_check["bit_exact"], required["fixed_float64_samples"]),
        all_cells_to_sanctioned_sinks=gate(routing["sanctioned_cells"], required["all_cells_to_sanctioned_sinks"]),
        unsanctioned_raw_sinks=gate(routing["unserved_sinks"], required["additional_raw_sinks"]),
        unbound_exterior_targets=gate(routing["unresolved_exit_targets"], required["unbound_exits"]),
        unbound_outgoing_arcs=gate(routing["unbound_outgoing_arcs"], required["unbound_exits"]),
        continued_reentry_stages_exact=gate(routing["exterior_reentry_height_changes"], 0),
        current_c2_donors=gate(sum(row["passes"] for row in report["current_seam"]), required["current_seam_at_native_sink"]),
        historical_l8_donors=gate(sum(row["passes"] for row in report["historical_seam"]),
                                  required["historical_seam_at_assigned_c2_sink"]),
        restored_current_donor=gate(int(mandatory["required_sink_pass"]), 1),
        mandatory_actual_crossing=gate(int(mandatory["required_crossing_pass"]), 1),
        immutable_exceptions=gate(sum(row["passes"] for row in report["immutable_exceptions"]), old_count),
        d55_witnesses=gate(sum(row["passes"] for row in report["witnesses"]), required["d55_witnesses"]),
        native_center_comparisons=gate(report["native_centers"]["total"], 1950),
        d02_exact_attempt25_reuse=gate(int(d02["local_producer_report_consistent"]), 1),
        d02_exact_fixed=gate(d02["fixed"]["bit_exact"], 296669),
        d02_straight_section_assessments=gate(sum(len(r["measure"]) for r in d02["candidate"]["profiles"]), 4),
        d09_registered_morphology=gate(d09["measures_passing"], 4),
        d09_exact_local_context=gate(d09["local_context"]["bit_exact"], d09["local_context"]["total"]),
        d09_height_limits=gate(int(native_caps["passed"]), 1),
        d09_report_consistency=gate(int(d09["local_producer_report_consistent"]), 1),
        d09_graft_certificate=gate(sum(r["passed"] for r in certificate.values()), len(certificate)),
        d09_mask_matches_expected=gate(int(d09["measure_mask_matches_preflight"]), 1),
        d09_mask_digest_matches=gate(int(d09["mask_digest_matches"]), 1),
        d09_saved_panel_identity=gate(int(d09["file_identity_matches"] and
                                           d09["file_sha256"] == generation.get("plain_sha256") and
                                           d09["saved_panel_bit_exact_to_readback"]), 1),
        d09_native_return_evidence=gate(int(native_receipt_passes), 1),
        saved_terrain_file_identity=gate(int(terrain_sha == generation.get("terrain_sha256")), 1),
        exterior_perimeter_exact=gate(int(routing["exterior_boundary_bit_exact"]), 1),
        unchanged_outgoing_arcs=gate(int(routing["outgoing_arcs_same_as_input"]), 1),
    )
    report["gates"] = gates
    report["passed"] = all(row["passed"] for row in gates.values())
    if report["passed"]:
        report["status"] = "DIAGNOSTIC_CONDITIONS_MET"
    report["limitations"] = [
        "The raw physical D8 readback includes pinned exterior paths and re-entry on the exact protected perimeter.",
        "D02 sections use the unqualified screening references at matched spans and retain unsupported or open measurements.",
        "D09 morphology reports four registered measures within this diagnostic footprint.",
    ]
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        report = verify(args.root.resolve())
        (args.out/"VERIFY.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
