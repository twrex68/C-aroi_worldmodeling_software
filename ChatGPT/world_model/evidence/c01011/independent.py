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
PARENT = EVIDENCE / "c00810/candidate_r2/out"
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


def main(out):
    r = load_referee("wall_referee", "c00810/independent.py")
    reach = load_referee("reach_referee", "c00911/independent.py")
    from blind_sheet import make
    v = r.verify
    plan = v.read(ROUND / "PLAN.json")
    if plan["id"] != "C-010" or plan["parent"] != "C-008":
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
    controls = v.read(EVIDENCE / "c00911/verify_r2/out/CONTROLS.json")
    controls["tolerances"]["gully_relief_mean_m"] = 1.e-7
    r.write(out / "CONTROLS.json", controls)
    report = v.compare(PARENT / CHECKPOINT, directory / CHECKPOINT, controls, r.JUNCTION)
    fields = [r.read_fields(d) for d in (PARENT, directory)]
    za, fixed, receiver, stage, _ = fields[0]
    with np.load(r.JUNCTION, allow_pickle=False) as j:
        wall = (j["cap"] - j["source_bed"] > 8) & ~fixed & ~j["corridor"]
    interior = np.zeros_like(wall)
    interior[64:-64,64:-64] = True
    wall &= interior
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
    connectivity = {}
    for side, group in zip(("parent", "candidate"), fields):
        _, _, rec, _, ports = group
        trunk = np.zeros(rec.size, dtype=bool)
        for head in principal:
            trunk[v.route(rec, head, ports)] = True
        stopped = rec.copy()
        stopped[trunk] = np.flatnonzero(trunk)
        for _ in range(int(np.ceil(np.log2(rec.size)))):
            stopped = stopped[stopped]
        connectivity[side] = int(np.count_nonzero(trunk[stopped] & gullies.ravel()))
    report["target_scope"]["gully_sample_cells_reaching_a_principal"] = connectivity
    checks = report["checks"]
    checks.update(r.route_metrics(report, fields, controls["heads"] + principal))
    for side, values, path in zip(("parent", "candidate"), fields, (PARENT, directory)):
        z = values[0]
        m = report["measures"][side]
        m.update(fixed_samples=int(values[1].sum()),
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
    from spill_audit import audit
    c005 = EVIDENCE / "c00509/candidate_r1/out" / CHECKPOINT
    c009 = EVIDENCE / "c00911/candidate_r1/out" / CHECKPOINT
    spill = {"C-008_from_C-005": audit(c005,PARENT/CHECKPOINT),
             "C-009_from_C-008": audit(PARENT/CHECKPOINT,c009),
             "C-010_from_C-008": audit(PARENT/CHECKPOINT,directory/CHECKPOINT)}
    r.write(out / "SPILL-PATH-AUDIT.json", spill)
    latest = spill["C-010_from_C-008"]["entire_closure"]
    checks["complete_parent_spill_path_geometry_and_receivers"] = all(latest[key] == 0 for key in ("changed_receivers","changed_beds","changed_stages"))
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
    if m["candidate"]["gully_relief_mean_m"] <= m["parent"]["gully_relief_mean_m"]:
        unsupported.append("gully relief increase")
    report.update(candidate=plan["id"], passed=all(checks.values()), claims_supported=not unsupported,
                  protected_checks=controls["protected_checks"], unsupported=unsupported, tokens=0,
                  solid_volume_difference_m3=float(np.sum(fields[1][0]-za)*2500.),
                  controls_sha256=v.digest(out / "CONTROLS.json"), claims_sha256=v.digest(directory / "CLAIMS.json"))
    report["summary"] = (f"Gully relief {m['parent']['gully_relief_mean_m']:.3f} to "
        f"{m['candidate']['gully_relief_mean_m']:.3f} m on {gullies.sum()} fixed drainage-wall cells. "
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
    tag = secrets.token_hex(7)
    image = out / "blind" / (tag + ".png")
    key = out / "keys" / (tag + ".json")
    image.parent.mkdir()
    key.parent.mkdir()
    filename = "CANDIDATE-FULL-50m.png"
    make(dict(parent=PARENT/filename, anchor=PARENT/filename, candidate=directory/filename),
         paths, (195,100,400,400), image, key)
    resolved = v.read(key)
    r.write(out / "PACKETS.json", dict(review_box_xyxy=[195,100,595,500], native_spacing_m=50,
        ref_panels=[ref["panel"] for ref in refs], packets=[dict(kind="main", sheet=str(image.relative_to(out)),
        key=str(key.relative_to(out)), order=resolved["order"], sha256=resolved["sheet_sha256"])]))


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




