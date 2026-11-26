"""The scoped attempt-25 LP-E008 D02 and LP-E024 D09 adapter."""
import argparse
from contextlib import contextmanager
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

import numpy as np
import cearoi_metric_v1 as metric
import l3_plains_stage_v153 as plains
from world_model import collision_front_v2, network_first
from world_model.manufactured_join import FORM, FRONT, PLAIN, inputs


D = Path(__file__).resolve().parent
JP, RC, FC = (D.parent / name for name in ("jp21", "rc21", "fc21"))
sys.path.insert(0, str(FC))
from fixtures import reference_d8
from witness import certify


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def array_sha(array):
    return hashlib.sha256(np.ascontiguousarray(array).view(np.uint8)).hexdigest()


def write(path, document):
    buffered = path.with_suffix(path.suffix + ".pending")
    buffered.write_text(json.dumps(document, indent=2, allow_nan=False) + "\n", encoding="utf8")
    buffered.replace(path)


def retain(path, data, *, archive=False):
    pending = path.with_suffix(path.suffix + ".pending")
    with pending.open("wb") as stream:
        if archive:
            np.savez_compressed(stream, **data)
        else:
            np.save(stream, data, allow_pickle=False)
    pending.replace(path)
    return sha(path)


def pack(path):
    with np.load(path, allow_pickle=False) as bundle:
        return {key: bundle[key] for key in bundle.files}


def prior_candidate():
    spec = importlib.util.spec_from_file_location("attempt24_candidate", JP/"candidate.py")
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)
    return prior


def front_options(records):
    cfg = records["contact"]
    return dict(width_m=1000.*cfg["width_km"][0], wavelength_m=1000.*cfg["front"]["fabric_wavelength_km"],
                relief_m=cfg["front"]["fabric_amp_m"], enabled=True)


def front_geometry(pre, shape, bounds):
    y0, y1, x0, x1 = bounds
    geo, _ = plains.district_latlon_geometry(pre["full_frame"], shape)
    y, x = np.ogrid[y0:y1, x0:x1]
    lat, lon = geo.latlon(y, x)
    toe = 1000.*metric.gc_km(lat, lon, *geo.latlon(y, pre["plain_first_col"]-1))
    if x1 == pre["plain_first_col"]:
        toe[:, -1] = 0.
    valley = np.minimum.reduce([1000.*metric.gc_km(lat, lon, *geo.latlon(row, x))
                               for row in pre["front_axis_rows"]])
    return toe, valley


def carve_front(parent, toe, valley, fixed, rec, options):
    # A zero-toe endpoint has zero nominal uplift even on the frozen v1 path.
    hold = fixed | (toe == 0)
    front = collision_front_v2.carve_front_on_parent(parent, toe, valley, hold,
                                                     reference_receiver=rec, **options)
    if front.dtype != np.float64 or not np.array_equal(front[hold].view(np.uint64), parent[hold].view(np.uint64)):
        raise ValueError("D02 changed a primary fixed or zero-toe height")
    assert np.all(front >= parent)
    return front


def overrides(reference, bounds, guide):
    y0, y1, x0, x1 = bounds
    w = x1-x0
    result = reference.copy()
    assert len(guide["sparse_overrides"]) == 7
    for row in guide["sparse_overrides"]:
        sy, sx = row["source_chart_yx"]
        ty, tx = row["receiver_chart_yx"]
        assert y0 <= sy < y1 and x0 <= sx < x1
        old = row["original_local_receiver_id"]
        if old >= 0:
            oy, ox = divmod(old, 78)
            old = (oy-y0)*w+ox+312-x0
        address = sy-y0, sx-x0
        assert result[address] == old, row
        new = (ty-y0)*w+tx-x0 if y0 <= ty < y1 and x0 <= tx < x1 else -1
        assert new != old
        result[address] = new
    return result


def run_front(chart, binding, pre, options, bounds, *, guide=None, fixture_ring=False):
    y0, y1, x0, x1 = bounds
    position = np.s_[y0:y1, x0:x1]
    base = chart["parent_halo_m"][1:-1, 1:-1]
    fixed = chart["fixed"][position].copy()
    assert (chart["owner"][position] == 8).all()
    if fixture_ring:
        fixed[[0, -1], :] = True
        fixed[:, [0, -1]] = True
    parent = base[position]
    toe, valley = front_geometry(pre, base.shape, bounds)
    reference = reference_d8(chart["parent_halo_m"], binding, bounds, chart["sanctioned"][position])
    if guide is not None:
        reference = overrides(reference, bounds, guide)
    front = carve_front(parent, toe, valley, fixed, reference, options)
    return front, dict(reference_receiver_sha256=array_sha(reference), fixed_cells=int(fixed.sum()),
                       zero_toe_cells=int(np.count_nonzero(toe == 0)), guide_overrides=7 if guide else 0,
                       changed=int(np.count_nonzero(front != parent)), axis_rows=pre["front_axis_rows"],
                       toe_col=pre["plain_first_col"]-1, **options)


@contextmanager
def sparse_forest(witness, diagnosed, used):
    original = network_first._grow_surface

    def grow(cost, root, usable, v0, v1, v2, v3, h, w, surface, start, room):
        result = original(cost, root, usable, v0, v1, v2, v3, h, w, surface, start, room)
        receiver, order, step, _ = result
        if len(order) == receiver.size:
            used["complete_calls_returned_unchanged"] += 1
            return result
        if witness is None or used.get("graft"):
            return result
        proof = witness["witness"]
        assert proof["proposal_succeeded"] and receiver.size == proof["checked_forest_cells"]
        missing = np.ones(receiver.size, dtype=bool)
        missing[order] = False
        assert int(missing.sum()) == 92 and array_sha(missing) == diagnosed["diagnosis"]["seeded_missing_sha256"]
        for name, value in dict(exact_seeded_receiver=receiver, exact_seeded_order=order, exact_seeded_step=step,
                                original_room=room, original_roots=root, original_root_level=start).items():
            assert array_sha(value) == proof[name+"_sha256"], name
        repaired = receiver.copy()
        for item in proof["sparse_edges"]:
            src, dst = item["child_plain_id"], item["receiver_plain_id"]
            assert receiver[src] == item["baseline_seeded_receiver_plain_id"]
            repaired[src] = dst
        result_order, result_step, best, floor, illegal, outside = certify(
            repaired, root, usable, v0, v1, v2, v3, h, w, surface, start, room, cost
        )
        assert len(result_order) == receiver.size and illegal == 0 and not outside.size
        for name, value in dict(witness_receiver=repaired, witness_metric_step=result_step,
                                witness_receiver_before_donor_order=result_order, witness_accumulated_floor=floor).items():
            identity = array_sha(value)
            assert identity == proof[name+"_sha256"], name
            used[name+"_sha256"] = identity
        changed = repaired != receiver
        used.update(graft=True, seeded_missing_cells=92, path_edges=len(proof["sparse_edges"]),
                    newly_linked=int(np.count_nonzero(changed & missing)),
                    reparented=int(np.count_nonzero(changed & ~missing)), connected_cells=len(result_order))
        assert (used["path_edges"], used["newly_linked"], used["reparented"]) == (3552, 92, 2893)
        return repaired, result_order, result_step, best

    network_first._grow_surface = grow
    try:
        yield
    finally:
        network_first._grow_surface = original


def run_plain(prior, base, authored, context, ports, frame, scope, distance, cfg, *, witness=None,
              diagnosed=None, network_only=False):
    used = dict(complete_calls_returned_unchanged=0, graft=False)
    construct = network_first.construct

    def forest_only(*args, **kwargs):
        return construct(*args, **kwargs, network_only=True)

    with sparse_forest(witness, diagnosed, used):
        if network_only:
            network_first.construct = forest_only
        try:
            raw, stages, report, noise = prior.construct_plain(
                base.astype(np.float32), authored, context, ports, frame, scope, distance, cfg
            )
        finally:
            network_first.construct = construct
    if network_only:
        assert raw is None and stages == {} and report["heights_built"] is False
        return None, stages, report, noise, used
    return prior.apply_carver_delta(base, raw, authored | context), stages, report, noise, used


def dispatch_saved(out, jobs, *, order=(FRONT, PLAIN), resume=False, on_saved=None):
    """Use the same component receipts for real dispatch and bounded restart proof."""
    names = {FRONT: "FRONT", PLAIN: "PLAIN"}
    if len(order) != 2 or set(order) != set(names):
        raise ValueError("Dispatch each bound district once")
    panels, records, built = {}, {}, []
    for district in order:
        stem = names[district]
        path = out/f"{stem}.npy"
        receipt = out/f"{stem}.json"
        if resume and receipt.exists():
            record = read(receipt)
            assert record["district"] == district and record["sha256"] == sha(path)
            assert all(sha(out/name) == identity for name, identity in record["sidecars"].items())
            panel = np.load(path, allow_pickle=False)
        else:
            if not resume and (path.exists() or receipt.exists()):
                raise ValueError("Fresh component output required")
            panel, record, extra = jobs[district]()
            hashes = {name: retain(out/name, value, archive=name.endswith(".npz")) for name, value in extra.items()}
            record.update(district=district, sha256=retain(path, panel), sidecars=hashes)
            write(receipt, record)
            built.append(district)
            if on_saved is not None:
                on_saved(district)
        assert panel.dtype == np.float64 and np.isfinite(panel).all()
        panels[district], records[district] = panel, record
    return panels, records, built


def join_panels(panels, base, fixed):
    result = np.column_stack((panels[FRONT], panels[PLAIN]))
    assert result.shape == base.shape
    assert np.array_equal(result[fixed].view(np.uint64), base[fixed].view(np.uint64))
    return result


def real_inputs(root, pre):
    jp_pre = read(JP/"PREFLIGHT.json")
    assert (jp_pre["prepared_sha256"], jp_pre["prepared_file"]) == (pre["prepared_sha256"], pre["prepared_file"])
    chart = pack(RC/"chart_r2/out/CHART.npz")
    prepared = pack(JP/pre["prepared_file"])
    split = pre["plain_first_col"]
    assert (chart["owner"][:, :split] == 8).all() and (chart["owner"][:, split:] == 24).all()
    assert chart["parent_halo_m"].dtype == np.float64
    assert np.all(prepared["context"][chart["fixed"][:, split:]]) and np.all(prepared["context"][prepared["ports"]])
    binding = read(RC/"bind_r1/out/C2.json")
    guide = read(FC/"verify_r2/out/GUIDE.json")
    witness = read(FC/"d09_r2/out/WITNESS.json")
    diagnosed = read(FC/"d09_r1/out/D09.json")
    return chart, prepared, binding, guide, witness, diagnosed, inputs(root)


def retain_plain_refusal(out, error, prior, parent, fixed):
    record = dict(status="CONSTRUCTOR_REFUSED", type=type(error).__name__, reason=str(error),
                  returned_panel=False, provisional_height_saved=False)
    trace = error.__traceback__
    while trace is not None:
        frame = trace.tb_frame
        if frame.f_code is run_plain.__code__:
            record["graft"] = frame.f_locals["used"]
        if frame.f_code is network_first.construct.__code__:
            state = frame.f_locals
            record["constructor_line"] = trace.tb_lineno
            for key in ("order", "hill_order", "ramp_order", "pits"):
                if key in state:
                    record[key+"_cells"] = len(state[key])
            for key in ("count", "held", "blocked", "lifted", "breached", "attempt"):
                if isinstance(state.get(key), (int, np.integer)):
                    record[key] = int(state[key])
            height = state.get("height")
            if isinstance(height, np.ndarray) and height.dtype == np.float32 and height.size == parent.size:
                height = height.reshape(parent.shape)
                upper, lower = state.get("upper"), state.get("lower")
                valid = dict(
                    finite=bool(np.isfinite(height).all()),
                    fixed_bit_exact=np.array_equal(height[fixed].view(np.uint32),
                                                   parent.astype(np.float32)[fixed].view(np.uint32)),
                    limits=upper is not None and lower is not None and bool(np.all((lower <= height) & (height <= upper))),
                )
                record["provisional_validation"] = valid
                if all(valid.values()):
                    provisional = prior.apply_carver_delta(parent, height, fixed)
                    assert np.array_equal(provisional[fixed].view(np.uint64), parent[fixed].view(np.uint64))
                    name = "PLAIN_PROVISIONAL.npy"
                    record.update(provisional_height_saved=True, provisional_file=name,
                                  provisional_sha256=retain(out/name, provisional),
                                  provisional_scope="Actual in-constructor height at refusal, float64 delta transport.")
        trace = trace.tb_next
    write(out/"D09_REFUSAL.json", record)


def generate(root, out):
    pre = read(D/"PREFLIGHT.json")
    assert pre["passed"] and read(D/"CONTROL.json")["attempts_started"] == 1
    assert pre["candidate_sha256"] == sha(Path(__file__))
    for rel, expected in pre["pinned"].items():
        assert sha(root/rel) == expected, rel
    chart, prepared, binding, guide, witness, diagnosed, rec = real_inputs(root, pre)
    prior = prior_candidate()
    base, fixed = chart["parent_halo_m"][1:-1, 1:-1], chart["fixed"]
    split = pre["plain_first_col"]
    parent_plain = base[:, split:]
    ctx, ports, dist = (prepared[key] for key in ("context", "ports", "distance_m"))
    frame, scope, cfg = pre["plain_frame"], pre["execution_scope"], rec["plain"]
    assert (array_sha(parent_plain.astype(np.float32)), array_sha(ctx), array_sha(ports), array_sha(dist)) == tuple(
        diagnosed["inputs"][key+"_sha256"] for key in ("float32_base", "context", "ports", "distance")
    )

    def front_stage():
        front, report = run_front(chart, binding, pre, front_options(rec), [0, base.shape[0], 0, split], guide=guide)
        return front, report, {}

    def plain_stage():
        try:
            plain, stages, report, noise, graft = run_plain(
                prior, parent_plain, np.zeros_like(ctx), ctx, ports, frame, scope, dist, cfg,
                witness=witness, diagnosed=diagnosed
            )
        except Exception as error:
            retain_plain_refusal(out, error, prior, parent_plain, ctx)
            raise
        assert graft["graft"]
        mask = dist >= cfg["taper_m"]
        delta = plain-parent_plain
        relief = cfg["targets"]["relief_1km_mw_m"]
        proof = dict(form=FORM, seed=cfg["seed"], taper_m=cfg["taper_m"], context_cells=int(ctx.sum()),
                     receiving_cells=int(ports.sum()), constructor=report, noise_geometry=noise, graft=graft,
                     max_raise_m=2.*relief, max_lower_m=1.55*relief, observed_max_raise_m=float(delta.max()),
                     observed_max_lower_m=float(-delta.min()), changed_cells=int(np.count_nonzero(delta)),
                     component_drainage_pass=report["drains_by_construction"])
        return plain, proof, {"PLAIN_STAGES.npz": stages, "PLAIN_MEASURE_MASK.npy": mask}

    panels, reports, built = dispatch_saved(out, {FRONT: front_stage, PLAIN: plain_stage})
    assert built == [FRONT, PLAIN]
    terrain = join_panels(panels, base, fixed)
    front, plain = reports[FRONT], reports[PLAIN]
    write(out/"GENERATION.json", dict(
        attempt=25, terrain_sha256=retain(out/"TERRAIN.npy", terrain), plain_sha256=plain["sha256"],
        front_sha256=front["sha256"], plain_measure_mask_sha256=plain["sidecars"]["PLAIN_MEASURE_MASK.npy"],
        plain_stages_sha256=plain["sidecars"]["PLAIN_STAGES.npz"], shape=list(terrain.shape),
        fixed_cells=int(fixed.sum()), plain_frame=frame, execution_scope=scope, targets=cfg["targets"],
        d02=front, d09=plain, seam_witnesses=[r["l8_port"] for r in binding["witnesses"]],
        preflight_sha256=sha(D/"PREFLIGHT.json"), candidate_sha256=sha(Path(__file__)),
        code_sha256={path: identity for path, identity in pre["pinned"].items() if path.endswith((".py", ".ps1"))},
        scientific_acceptance=False,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        generate(args.root.resolve(), args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
