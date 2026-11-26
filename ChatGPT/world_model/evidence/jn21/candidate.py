"""One attempt-26 run with the saved D02 panel and native D09 repair."""
import argparse
from contextlib import contextmanager, nullcontext
import importlib.util
from pathlib import Path
import shutil
import traceback

import numpy as np
import l3_plains_stage_v153 as plains
from cearoi_erosion_v4 import _step_len_m
from world_model import network_first_v2, pit_drainage
from world_model.manufactured_join import FORM, FRONT, PLAIN


D = Path(__file__).resolve().parent
JA, PR = D.parent/"ja21", D.parent/"pr21"
EVIDENCE = Path("ChatGPT/world_model/evidence")


def module_from(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


previous = module_from(JA/"candidate.py", "frozen_attempt25_candidate")
array_sha, read, sha, write = previous.array_sha, previous.read, previous.sha, previous.write
retain, pack, dispatch_saved, join_panels = previous.retain, previous.pack, previous.dispatch_saved, previous.join_panels


def options_for(cfg):
    target = cfg["targets"]
    relief = target["relief_1km_mw_m"]
    options = dict(plains.NETWORK_FIRST_PLAINS_FORMS[FORM])
    design = float(options.pop("design_over_relief_target"))*relief
    options.update(targets=target, design_relief_m=design, max_raise_m=2.*relief,
                   max_lower_m=1.55*relief, taper_m=cfg["taper_m"])
    return options


@contextmanager
def route_graft(witness, diagnosed, used, crop_reference=None):
    if crop_reference is None:
        legacy_module = previous.network_first
        previous.network_first = network_first_v2
        try:
            with previous.sparse_forest(witness, diagnosed, used):
                yield
        finally:
            previous.network_first = legacy_module
        return
    crop = module_from(PR/"fixtures.py", "frozen_pr21_crop_adapter")
    original = network_first_v2._grow_surface
    observed = []
    network_first_v2._grow_surface = crop.crop_forest(original, crop_reference, observed)
    try:
        yield
    finally:
        network_first_v2._grow_surface = original
        used["bounded_forest"] = observed


def run_plain(native, base, authored, fixed, ports, geometry, noise, distance, options, *,
              witness=None, diagnosed=None, crop_reference=None, network_only=False, native_repair=True):
    if native.dtype != np.float64 or base.dtype != np.float32 or native.shape != base.shape:
        raise ValueError("Exact native float64 and corresponding float32 C2 arrays required")
    assert np.array_equal(native.astype(np.float32).view(np.uint32), base.view(np.uint32))
    used = dict(complete_calls_returned_unchanged=0, graft=False)
    use_graft = witness is not None or crop_reference is not None
    context = route_graft(witness, diagnosed, used, crop_reference) if use_graft else nullcontext()
    opts = dict(options)
    if native_repair:
        opts["pit_repair_parent_m"] = native
    with context:
        height, stages, report = network_first_v2.construct(
            base, authored & ~fixed, fixed, ports, geometry, noise, distance, network_only=network_only, **opts
        )
    if network_only:
        assert height is None and stages == {} and report["heights_built"] is False
    elif native_repair:
        assert height.dtype == stages["upper_m"].dtype == stages["lower_m"].dtype == np.float64
        assert np.isfinite(height).all() and np.all(stages["lower_m"] <= height) and np.all(height <= stages["upper_m"])
        assert np.all(height >= native) and np.array_equal(height[fixed].view(np.uint64), native[fixed].view(np.uint64))
    else:
        assert height.dtype == np.float32
    return height, stages, report, used


def real_fields(root, pre):
    chart, prepared, binding, _, witness, diagnosed, records = previous.real_inputs(root, pre)
    base, fixed = chart["parent_halo_m"][1:-1, 1:-1], chart["fixed"]
    split = pre["plain_first_col"]
    native = base[:, split:].copy()
    base32 = native.astype(np.float32)
    context, ports, distance = (prepared[key] for key in ("context", "ports", "distance_m"))
    for key, value in (("float32_base", base32), ("context", context), ("ports", ports), ("distance", distance)):
        assert array_sha(value) == diagnosed["inputs"][key+"_sha256"], key
    frame, cfg = pre["plain_frame"], records["plain"]
    _, geometry = plains.district_latlon_geometry(frame, native.shape)
    noise, noise_info = plains.district_metric_noise(frame, cfg["seed"], cfg["targets"]["structure_hurst"],
                                                    execution_scope=pre["execution_scope"])
    return dict(base=base, fixed=fixed, split=split, binding=binding, cfg=cfg, witness=witness, diagnosed=diagnosed,
                native=native, base32=base32, context=context, ports=ports, distance=distance, geometry=geometry,
                noise=noise, noise_info=noise_info)


def front_checkpoint(fields, scope, pre):
    source = JA/"candidate_r1/out/FRONT.npy"
    receipt = read(JA/"candidate_r1/out/FRONT.json")
    assert sha(source) == receipt["sha256"] == scope["d02"]["sha256"]
    expected_reference = pre["fixtures"]["full_front_reference_only"]["sha256"]
    assert receipt["guide_overrides"] == 7 and receipt["reference_receiver_sha256"] == expected_reference
    front = np.load(source, mmap_mode="r", allow_pickle=False)
    split = fields["split"]
    fixed, parent = fields["fixed"][:, :split], fields["base"][:, :split]
    assert front.dtype == np.float64 and front.shape == parent.shape and np.isfinite(front).all()
    assert int(fixed.sum()) == receipt["fixed_cells"] == 296669
    assert np.array_equal(front[fixed].view(np.uint64), parent[fixed].view(np.uint64))
    assert np.array_equal(front[:, -1].view(np.uint64), parent[:, -1].view(np.uint64))
    return source, receipt, front


def call_real_plain(fields, *, network_only=False):
    native, ctx, ports = (fields[key] for key in ("native", "context", "ports"))
    return run_plain(
        native, fields["base32"], np.zeros_like(ctx), ctx, ports, fields["geometry"], fields["noise"],
        fields["distance"], options_for(fields["cfg"]), witness=fields["witness"], diagnosed=fields["diagnosed"],
        network_only=network_only,
    )


def refusal(out, error, fields):
    note = dict(status="D09_REFUSED", type=type(error).__name__, reason=str(error), returned_panel=False,
                provisional_height_saved=False, stencils=[])
    trace = error.__traceback__
    while trace is not None:
        frame = trace.tb_frame
        state = frame.f_locals
        if frame.f_code is run_plain.__code__:
            note["graft"] = state["used"]
        if frame.f_code is network_first_v2.construct.__code__:
            note["constructor_line"] = trace.tb_lineno
            for key in ("order", "hill_order", "ramp_order"):
                if key in state:
                    note[key+"_cells"] = len(state[key])
        if frame.f_code is pit_drainage.repair.__code__:
            note["native_repair_line"] = trace.tb_lineno
            for key in ("operations", "boundary_changes", "blocked"):
                if key in state:
                    note[key] = int(state[key])
            if "pits" in state:
                note["initial_nonport_minima"] = len(state["pits"])
            parent, fixed, ports = (fields[key] for key in ("native", "context", "ports"))
            actual, upper, lower = (state.get(key) for key in ("height", "upper", "lower"))
            if isinstance(actual, np.ndarray) and actual.dtype == np.float64 and actual.shape == parent.shape:
                finite = bool(np.isfinite(actual).all())
                custody = np.array_equal(actual[fixed].view(np.uint64), parent[fixed].view(np.uint64))
                valid = upper is not None and lower is not None and bool(
                    np.all(actual >= parent) and np.all(actual >= lower) and np.all(actual <= upper)
                )
                note["provisional_validation"] = dict(finite=finite, fixed_bit_exact=custody, limits=valid)
                if finite and custody and valid:
                    name = "PLAIN_PROVISIONAL.npy"
                    note.update(provisional_height_saved=True, provisional_file=name,
                                provisional_sha256=retain(out/name, actual),
                                provisional_scope="Actual legal native in-constructor height at refusal, before a returned panel.")
                blocked = int(state.get("blocked", -1))
                if blocked < 0:
                    indices = np.flatnonzero(~np.isfinite(actual) | (actual < parent) | (fixed & (actual != parent)))[:32]
                    if upper is not None and lower is not None:
                        indices = np.union1d(indices, np.flatnonzero((actual > upper) | (actual < lower))[:32])[:32]
                else:
                    indices = [blocked]
                for index in indices:
                    row, col = divmod(int(index), parent.shape[1])
                    cells = []
                    for y in range(max(0, row-1), min(parent.shape[0], row+2)):
                        for x in range(max(0, col-1), min(parent.shape[1], col+2)):
                            proposed = state.get("proposed32")
                            before = parent[y, x]+(float(proposed[y, x])-float(fields["base32"][y, x]))
                            cells.append(dict(chart_yx=[y, x+fields["split"]], fixed=bool(fixed[y, x]), port=bool(ports[y, x]),
                                              c2_m=float(parent[y, x]), before_transport_repair_m=number(before),
                                              at_refusal_m=number(actual[y, x]), lower_m=number(lower[y, x]) if lower is not None else None,
                                              upper_m=number(upper[y, x]) if upper is not None else None))
                    downstream = original_receiver(fields, row, col)
                    note["stencils"].append(dict(center_chart_yx=[row, col+fields["split"]], original_c2_receiver_chart_yx=downstream,
                                                  neighbors=cells))
        trace = trace.tb_next
    write(out/"D09_REFUSAL.json", note)


def number(value):
    return float(value) if np.isfinite(value) else None


def original_receiver(fields, y, x):
    parent = fields["native"]
    width = parent.shape[1]
    vectors = [np.ascontiguousarray(fields["geometry"][key]).ravel() for key in ("gyy", "gxy", "gyx", "gxx")]
    best, receiver = 0., None
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ty, tx = y+dy, x+dx
            if (dy or dx) and 0 <= ty < parent.shape[0] and 0 <= tx < width:
                length = _step_len_m(*vectors, y*width+x, dy, dx)
                grade = (parent[y, x]-parent[ty, tx])/length
                if grade > best:
                    best, receiver = grade, [ty, tx+fields["split"]]
    return receiver


def generate(root, out):
    pre = read(D/"PREFLIGHT.json")
    assert pre["passed"] and read(D/"CONTROL.json")["attempts_started"] == 1
    assert pre["candidate_sha256"] == sha(Path(__file__))
    for rel, expected in pre["pinned"].items():
        assert sha(root/rel) == expected, rel
    scope = read(PR/"APPROVAL_SCOPE.json")
    fields = real_fields(root, pre)
    source, front, _ = front_checkpoint(fields, scope, pre)
    destination = out/"FRONT.npy"
    shutil.copyfile(source, destination)
    assert sha(destination) == front["sha256"]
    write(out/"FRONT.json", dict(front, reused_attempt=25, source_file=source.relative_to(root).as_posix(),
                                 source_receipt_sha256=sha(JA/"candidate_r1/out/FRONT.json"), recarved=False))

    def unexpected_front():
        raise RuntimeError("This run can only reuse the frozen D02 panel")

    def plain_stage():
        try:
            height, stages, report, graft = call_real_plain(fields)
        except Exception as error:
            refusal(out, error, fields)
            raise
        assert graft["graft"] and "native_pit_repair" in report
        cfg = fields["cfg"]
        mask = fields["distance"] >= cfg["taper_m"]
        delta = height-fields["native"]
        options = options_for(cfg)
        rec = dict(form=FORM, seed=cfg["seed"], taper_m=cfg["taper_m"], context_cells=int(fields["context"].sum()),
                   receiving_cells=int(fields["ports"].sum()), constructor=report, noise_geometry=fields["noise_info"],
                   graft=graft, native_pit_repair=report["native_pit_repair"], native_float64_output=True,
                   secondary_delta_applied=False, max_raise_m=options["max_raise_m"], max_lower_m=options["max_lower_m"],
                   observed_max_raise_m=float(delta.max()), observed_max_lower_m=float(-delta.min()),
                   changed_cells=int(np.count_nonzero(delta)), component_drainage_pass=report["drains_by_construction"])
        return height, rec, {"PLAIN_STAGES.npz": stages, "PLAIN_MEASURE_MASK.npy": mask}

    panels, records, built = dispatch_saved(out, {FRONT: unexpected_front, PLAIN: plain_stage}, resume=True)
    assert built == [PLAIN]
    terrain = join_panels(panels, fields["base"], fields["fixed"])
    west, east = records[FRONT], records[PLAIN]
    write(out/"GENERATION.json", dict(
        attempt=26, terrain_sha256=retain(out/"TERRAIN.npy", terrain), plain_sha256=east["sha256"],
        front_sha256=west["sha256"], plain_measure_mask_sha256=east["sidecars"]["PLAIN_MEASURE_MASK.npy"],
        plain_stages_sha256=east["sidecars"]["PLAIN_STAGES.npz"], shape=list(terrain.shape),
        fixed_cells=int(fields["fixed"].sum()), plain_frame=pre["plain_frame"], execution_scope=pre["execution_scope"],
        targets=fields["cfg"]["targets"], d02=west, d09=east, seam_witnesses=[r["l8_port"] for r in fields["binding"]["witnesses"]],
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
