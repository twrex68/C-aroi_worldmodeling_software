"""Independent readback of a drainage-linked modification on the saved canyon."""
import argparse
from collections import deque
import importlib.util
import json
from pathlib import Path
import secrets

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, laplace

ROUND = Path(__file__).resolve().parent
EVIDENCE = ROUND.parent
PARENT = EVIDENCE / "c01111/candidate_r1/out"
ORIGINAL = EVIDENCE / "c00509/candidate_r1/out"
ANCHOR = EVIDENCE / "c00810/candidate_r2/out"
CHECKPOINT = "LATEST-COMPLETE-50m.npz"


def load_referee(name, relative):
    spec = importlib.util.spec_from_file_location(name, EVIDENCE / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def upstream_cell_count(receiver):
    """Propagate unit cell area from leaves to root, including each donor once."""
    dest = receiver.ravel()
    links = np.flatnonzero(dest != np.arange(dest.size))
    pending = np.bincount(dest[links], minlength=dest.size)
    leaves = deque(np.flatnonzero(pending == 0).tolist())
    area = np.ones(dest.size, dtype=np.int64)
    processed = 0
    while leaves:
        i = leaves.popleft()
        processed += 1
        parent = dest[i]
        if parent == i:
            continue
        area[parent] += area[i]
        pending[parent] -= 1
        if pending[parent] == 0:
            leaves.append(parent)
    if processed != dest.size:
        raise ValueError("Parent receiver field contains a cycle")
    return area


def principal_membership(verify, fields, heads, samples):
    _, _, rec, _, ports = fields
    river = np.zeros(rec.size, dtype=np.uint8)
    for number, head in enumerate(heads):
        river[verify.route(rec, head, ports)] |= 1 << number
    stopped = rec.copy()
    occupied = np.flatnonzero(river)
    stopped[occupied] = occupied
    for _ in range(int(np.ceil(np.log2(rec.size)))):
        stopped = stopped[stopped]
    first = stopped[samples]
    labels = river[first]
    return labels, np.where(labels != 0, first, -1)


def main(out):
    r = load_referee("wall_referee", "c00810/independent.py")
    reach = load_referee("reach_referee", "c00911/independent.py")
    from blind_sheet import make
    v = r.verify
    plan = v.read(ROUND / "PLAN.json")
    if plan["id"] != "C-014" or plan["parent"] != "C-011":
        raise ValueError("Unexpected experiment")
    submitted = []
    for receipt in ROUND.glob("candidate_r*_owner.result.json"):
        result = v.read(receipt)
        run = ROUND / receipt.name.split("_owner.")[0] / "out"
        if result["exit_code"] == 0 and result["accounting"]["active_processes"] == 0 and (run / "CLAIMS.json").is_file():
            submitted.append(run)
    if len(submitted) != 1:
        raise ValueError(f"Expected one completed candidate with claims; found {submitted}")
    directory = submitted[0]
    claims = v.read(directory / "CLAIMS.json")
    controls = v.read(EVIDENCE / "c00810/verify_r1/out/CONTROLS.json")
    controls["protected_checks"]["original_fine_detail"] = dict(controls["protected_checks"]["wall_fine_detail"])
    controls["tolerances"].update(gully_relief_mean_m=1.e-7, crossing_grade_jump_mean=1.e-7, max_frozen_crossing_worsening=1.e-10, routed_crossing_grade_jump_mean=1.e-10)
    r.write(out / "CONTROLS.json", controls)
    report = v.compare(PARENT / CHECKPOINT, directory / CHECKPOINT, controls, r.JUNCTION)
    fields = [r.read_fields(d) for d in (PARENT, directory)]
    za, fixed, receiver, stage, _ = fields[0]
    with np.load(r.JUNCTION, allow_pickle=False) as j:
        wall = (j["cap"] - j["source_bed"] > 8) & ~fixed & ~j["corridor"]
    interior = np.zeros_like(wall)
    interior[64:-64,64:-64] = True
    wall &= interior
    parent_detail = float(np.percentile(np.abs(za-gaussian_filter(za, .75))[wall], 90))
    controls["protected_checks"]["wall_fine_detail"] = {"kind":"minimum", "measure":"fine_detail_p90_m", "value":parent_detail*.90}
    r.write(out / "CONTROLS.json", controls)
    area = upstream_cell_count(receiver).reshape(za.shape)
    gullies = wall & ~np.isfinite(stage) & (area >= 24) & (area <= 2400)
    if not gullies.any():
        raise ValueError("No parent drainage-sidewall samples")
    report["target_scope"] = {
        "wall_cells": int(wall.sum()), "gully_cells": int(gullies.sum()),
        "gully_relief_mean_m": "Gaussian 4-cell neighborhood mean minus surface height "
                              "on the same dry parent wall cells draining 24 to 2400 cells inclusive."
    }
    principal = [(y + 3200) // 50 * za.shape[1] + (32900 + 3200) // 50 for y in (18100, 23700)]
    labels, joins = {}, {}
    for side, group in zip(("parent", "candidate"), fields):
        labels[side], joins[side] = principal_membership(v, group, principal, np.flatnonzero(gullies.ravel()))
    sampled = np.flatnonzero(gullies.ravel())
    a, b = labels["parent"], labels["candidate"]
    changed = a != b
    report["target_scope"]["gully_sample_cells_reaching_a_principal"] = {
        side: int(np.count_nonzero(value)) for side, value in labels.items()
    }
    report["gully_membership"] = {
        "sample_count": int(sampled.size), "changed_memberships": int(changed.sum()),
        "lost": int(np.count_nonzero((a != 0) & (b == 0))),
        "new": int(np.count_nonzero((a == 0) & (b != 0))),
        "switched_river": int(np.count_nonzero((a != 0) & (b != 0) & changed)),
        "join_cells_changed": int(np.count_nonzero(joins["parent"] != joins["candidate"])),
        "changed_sample_ids": sampled[changed].tolist(),
        "label_bits": {"1": "principal 1", "2": "principal 2", "3": "shared principal reach"},
    }
    np.savez_compressed(out/"GULLY-MEMBERSHIP.npz", sample_flat=sampled, parent_river=a,
                        candidate_river=b, parent_join=joins["parent"], candidate_join=joins["candidate"])

    checks = report["checks"]
    crossing_measurements = load_referee("crossings_ref", "c01311/crossings_ref.py").crossing_measurements
    crossings, triples = crossing_measurements(PARENT / CHECKPOINT, fields[0], fields[1], wall, area, v, principal)
    np.savez_compressed(out / "CROSSINGS.npz", **triples)
    ci,cj,ck = (triples[k] for k in ("source","middle","downstream"))
    still_linked = (fields[1][2][ci] == cj) & (fields[1][2][cj] == ck)
    crossings["same_two_edges_on_candidate"] = int(still_linked.sum())
    crossings["at_least_one_edge_redirected"] = int((~still_linked).sum())
    if still_linked.any():
        crossings["mean_jump_on_still_linked_triples"] = {side:float(triples[side + "_jump"][still_linked].mean()) for side in ("parent","candidate")}
    from grade_audit import audit
    stricter, crossing_audit, extra_measures = audit(fields[0], fields[1], PARENT/CHECKPOINT, directory/CHECKPOINT,
        wall, area, upstream_cell_count(fields[1][2]), principal, v, triples, EVIDENCE/"c01311/verify_r1/out/CROSSINGS.npz", out)
    checks.update(stricter)
    r.write(out / "GRADE-AUDIT.json",crossing_audit)
    for side, numbers in extra_measures.items():
        report["measures"][side].update(numbers)
    report["crossing_protections"] = crossing_audit
    report["crossings"] = crossings
    checks["unchanged_outside_crossing_radius"] = crossings["changed_outside_10_cells"] == 0
    checks["broad_shape_p99_within_3m"] = crossings["broad_p99_abs_delta_m"] <= 3.
    checks.update(r.route_metrics(report, fields, controls["heads"] + principal))
    for side, values, path in zip(("parent", "candidate"), fields, (PARENT, directory)):
        z = values[0]
        m = report["measures"][side]
        m.update(fixed_samples=int(values[1].sum()), crossing_grade_jump_mean=crossings[side + "_mean"],
                 gully_relief_mean_m=float(np.mean((gaussian_filter(z, 4.) - z)[gullies])),
                 wall_curvature_m=float(np.mean(np.abs(laplace(gaussian_filter(z, 1.2)))[wall])),
                 fine_detail_p90_m=float(np.percentile(np.abs(z - gaussian_filter(z, .75))[wall], 90)))
        with Image.open(path / "CANDIDATE-FULL-50m.png") as im:
            checks[side + "_render_exact"] = np.array_equal(np.asarray(im.convert("RGB")), np.asarray(r.paint(z[64:-64,64:-64][::-1])))
    with np.load(directory / "SURFACES.npz", allow_pickle=False) as exported:
        checks["exported_parent_exact"] = np.array_equal(exported["baseline"], za[64:-64,64:-64])
    steps, child = (v.read(p / "STEPS.json") for p in (PARENT, directory))
    checks["parent_checkpoint_bound"] = (report["parent_sha256"] == plan["parent_sha"]
            and steps[:-1] == child[:-1] and steps[-1]["checkpoint"] == child[-1]["parent_evolution_checkpoint"])
    with np.load(PARENT / CHECKPOINT, allow_pickle=False) as a, np.load(directory / CHECKPOINT, allow_pickle=False) as b:
        for k in ("cover_m", "fixed", "outlets"):
            checks[k + "_unchanged"] = np.array_equal(a[k], b[k])
        checkpoints = [json.loads(str(archive["benchmark_checkpoint"])) for archive in (a,b)]
        checks["actual_rng_state_exact"] = checkpoints[0]["wall_rng_state"] == checkpoints[1]["wall_rng_state"]
    spill_ref = load_referee("spill_referee", "c01011/spill_audit.py")
    spill = spill_ref.audit(PARENT / CHECKPOINT, directory / CHECKPOINT)
    r.write(out / "SPILL-PATH-AUDIT.json", spill)
    latest = spill["entire_closure"]
    checks["gully_principal_membership_exact"] = not changed.any().item()
    original_fields = r.read_fields(ORIGINAL)
    original_control = EVIDENCE / "c01111/verify_r1/out"
    registered = v.read(original_control / "VERIFY.json")["original_c005_controls"]
    cohort = original_control / "GULLY-MEMBERSHIP.npz"
    if v.digest(cohort) != registered["sample_and_first_principal_sha256"] or v.digest(ORIGINAL / CHECKPOINT) != registered["checkpoint_sha256"]:
        raise ValueError("Original C-005 controls changed")
    with np.load(cohort, allow_pickle=False) as a:
        original_ids = a["sample_flat"]
        original_labels = a["parent_river"]
    original_wall = wall & ~np.isfinite(original_fields[3])
    original_area = upstream_cell_count(original_fields[2]).reshape(wall.shape)
    independently_selected = np.flatnonzero(original_wall & (original_area >= 24) & (original_area <= 2400))
    checks["original_c005_gully_cohort_reproduced"] = np.array_equal(original_ids, independently_selected)
    reproduced_labels, _ = principal_membership(v, original_fields, principal, original_ids)
    candidate_labels, candidate_joins = principal_membership(v, fields[1], principal, original_ids)
    checks["original_c005_gully_labels_reproduced"] = np.array_equal(reproduced_labels, original_labels)
    checks["original_c005_gully_principal_membership_exact"] = np.array_equal(candidate_labels, original_labels)
    report["original_gully_membership"] = {
        "sample_count": int(original_ids.size), "connected_original": int(np.count_nonzero(original_labels)),
        "connected_candidate": int(np.count_nonzero(candidate_labels)),
        "changed_sample_ids": original_ids[candidate_labels != original_labels].tolist(),
    }
    np.savez_compressed(out / "ORIGINAL-GULLY-MEMBERSHIP.npz", sample_flat=original_ids, original_river=original_labels,
                        candidate_river=candidate_labels, candidate_join=candidate_joins)
    original_spill = spill_ref.audit(ORIGINAL / CHECKPOINT, directory / CHECKPOINT)
    r.write(out / "ORIGINAL-SPILL-PATH-AUDIT.json", original_spill)
    original_routes = {}
    original_checks = r.route_metrics(original_routes, [original_fields, fields[1]], controls["heads"] + principal)
    for key in ("all_named_paths_exact","all_named_path_neighborhoods_exact","transect_heights_exact","unchanged_wet_bed","unchanged_stages"):
        checks["original_c005_" + key] = original_checks[key]
    checks["original_c005_fixed_mask_and_heights_exact"] = np.array_equal(fixed, original_fields[1]) and np.array_equal(
        fields[1][0][original_fields[1]], original_fields[0][original_fields[1]])
    report["original_c005_controls"] = dict(registered)

    checks["complete_parent_spill_path_geometry_and_receivers"] = all(latest[key] == 0 for key in ("changed_receivers","changed_beds","changed_stages"))
    checks["original_c005_spill_path_geometry_and_receivers"] = all(original_spill["entire_closure"][key] == 0 for key in ("changed_receivers","changed_beds","changed_stages"))
    checks["claim_identity"] = claims["candidate"] == plan["id"]
    m = report["measures"]
    unsupported = v.protection_failures(report, controls)
    if not all(k in claims for k in ("changed", "expect_visible", "protected_kept", "not_claimed")) or not claims.get("expect_measured"):
        unsupported.append("missing claim fields")
    for item in claims.get("expect_measured", []):
        key = item["measure"]
        tol = controls["tolerances"].get(key)
        if tol is None or any(key not in m[side] or not abs(m[side][key] - item[side]) <= tol for side in ("parent", "candidate")):
            unsupported.append(key)
    if m["candidate"]["crossing_grade_jump_mean"] >= m["parent"]["crossing_grade_jump_mean"]:
        unsupported.append("crossing grade jump reduction")
    checks["named_heads_preserved"] = report["lost_heads"] == []
    checks["bench_floor_held"] = m["candidate"]["longest_gentle_m"] >= controls["protected_checks"]["inherited_bench"]["value"]
    checks["parent_fine_detail_floor_held"] = m["candidate"]["fine_detail_p90_m"] >= controls["protected_checks"]["wall_fine_detail"]["value"]
    checks["original_fine_detail_floor_held"] = m["candidate"]["fine_detail_p90_m"] >= controls["protected_checks"]["original_fine_detail"]["value"]
    report.update(candidate=plan["id"], passed=all(checks.values()), claims_supported=not unsupported,
                  protected_checks=controls["protected_checks"], unsupported=unsupported, tokens=0,
                  solid_volume_difference_m3=float(np.sum(fields[1][0]-za)*2500.),
                  controls_sha256=v.digest(out / "CONTROLS.json"), claims_sha256=v.digest(directory / "CLAIMS.json"))
    report["summary"] = (f"Mean crossing grade jump {crossings['parent_mean']:.4f} to "
        f"{crossings['candidate_mean']:.4f} m/m. Parent gully memberships changed {changed.sum()} of {gullies.sum()}. "
        f"Fine detail {m['parent']['fine_detail_p90_m']:.3f} to {m['candidate']['fine_detail_p90_m']:.3f} m. "
        f"Bench {m['parent']['longest_gentle_m']} to {m['candidate']['longest_gentle_m']} m. "
        f"Lost heads {report['lost_heads']}. Claims unsupported {unsupported}.")
    r.write(out / "VERIFY.json", report)
    r.write(out / "REFERENCE-COMPARISON.json", reach.reference_comparison(r, report))
    if not (report["passed"] and report["claims_supported"]):
        return
    refs = v.read(r.LOOP / "canyon_references/NEXT-ROUND.json")["panels"]
    paths = [r.LOOP / "canyon_references" / ref["panel_file"] for ref in refs]
    if any(v.digest(path) != ref["sha256"] for path, ref in zip(paths, refs)):
        raise ValueError("Reference sheet identity changed")
    filename = "CANDIDATE-FULL-50m.png"
    # C-008 is a visual anchor only. Bind the exact crop to the unshuffled
    # pixels on the C-008 plate that the author actually inspected.
    archive = EVIDENCE / "c00810/verify_r1/out"
    historical = next(p for p in v.read(archive / "PACKETS.json")["packets"] if p["kind"] == "main")
    judged = archive / historical["sheet"]
    if v.digest(judged) != historical["sha256"]:
        raise ValueError("Archived C-008 judged sheet failed its digest check")
    left = 12 + 412 * historical["order"].index("candidate")
    with Image.open(judged) as sheet, Image.open(ANCHOR/filename) as anchor:
        if not np.array_equal(np.asarray(sheet.crop((left,25,left+400,425)).convert("RGB")),
                              np.asarray(anchor.crop((195,100,595,500)).convert("RGB"))):
            raise ValueError("C-008 anchor differs from the judged C-008 pixels")
    sheets = load_referee("crossing_sheets", "c01311/crossing_sheets.py")
    sample_profiles, packet_images = sheets.sample_profiles, sheets.packet_images
    profile_evidence = {}
    chosen = sample_profiles(v, spill_ref, fields[0], original_fields, profile_evidence, controls["heads"], principal, triples)
    registered_locations = v.read(EVIDENCE / "c01311/verify_r1/out/LOCAL-PROFILES.json")["selection"]["flat_indices_by_parent_percentile"]
    if registered_locations != chosen:
        raise ValueError("Blind crossing profile locations differ from C-013 frozen coordinates")
    source_views = []
    for surface, path in ((fields[0][0],PARENT),(fields[1][0],directory),(r.read_fields(ANCHOR)[0],ANCHOR)):
        with Image.open(path/filename) as pic:
            source_views.append((surface,pic.convert("RGB")))
    for label,(surface,_) in zip(("parent","candidate","anchor"),source_views):
        profile_evidence[label] = {k:surface.ravel()[ids].tolist() for k,ids in chosen.items()}
    profile_evidence["actual_edges_on_candidate"] = {k: bool(fields[1][2][i] == j and fields[1][2][j] == l)
                                                     for k,(i,j,l) in chosen.items()}
    r.write(out / "LOCAL-PROFILES.json", profile_evidence)
    packet_images(out,r,*source_views,refs,paths,chosen)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "out", "work"):
        parser.add_argument("--" + key, required=True, type=Path)
    args = parser.parse_args()
    from world_model.obligations import declared
    if not declared.record()["declaration"]["no_world_region"]:
        raise ValueError("Expected a manufactured fixture")
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        main(args.out)
    except Exception:
        import traceback
        (args.out / "ERROR.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise















