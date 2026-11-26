"""Independent D-61 audit of bounded pit-repair evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np

from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


EVIDENCE = Path("ChatGPT/world_model/evidence")
NEIGHBORS = tuple((dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pinned(path, expected):
    if sha(path) != expected:
        raise ValueError(f"Changed verification input: {path}")
    return path


def pack(path):
    with np.load(path, allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def same_bits(a, b):
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    if a.dtype not in (np.float32, np.float64):
        return bool(np.array_equal(a, b))
    unsigned = np.uint32 if a.dtype == np.float32 else np.uint64
    return bool(np.array_equal(a.view(unsigned), b.view(unsigned)))


def inward_limits(base, fixed, distance, config):
    """Independently reproduce the per-cell taper and inward rounding."""
    relief = config["targets"]["relief_1km_mw_m"]
    raise_m, lower_m = 2.*relief, 1.55*relief
    u = np.clip(distance/config["taper_m"], 0., 1.)
    smooth = u*u*(3.-2.*u)
    lo_absolute = base.astype(np.float64)-lower_m*smooth
    hi_absolute = base.astype(np.float64)+raise_m*smooth
    lo, hi = lo_absolute.astype(np.float32), hi_absolute.astype(np.float32)
    lo = np.where(lo < lo_absolute, np.nextafter(lo, np.float32(np.inf)), lo)
    hi = np.where(hi > hi_absolute, np.nextafter(hi, np.float32(-np.inf)), hi)
    lo[fixed] = hi[fixed] = base[fixed]
    return lo, hi, lower_m*smooth, raise_m*smooth


def transport(parent, base, stage):
    delta = stage.astype(np.float64)-base.astype(np.float64)
    result = parent+delta
    return np.where(delta == 0., parent, result)


def position_metrics(binding, bounds, split, exterior_origin):
    geom = sheet_geom("lp", *binding["shape"])
    y0, _, x0, _ = binding["window"]
    sy, sx = binding["subdivisions"]
    ya, yb, xa, xb = map(int, bounds)
    ymin, xmin = map(int, exterior_origin)
    cy, cx = (y0-ymin)*sy, (x0-xmin)*sx
    native_y = ymin+(cy+np.arange(ya, yb)[:, None]-sy//2)/sy
    native_x = xmin+(cx+split+np.arange(xa, xb)[None, :]-sx//2)/sx
    lat, lon = geom.latlon(native_y, native_x)
    for dy, dx in NEIGHBORS:
        other = geom.latlon(native_y+dy/sy, native_x+dx/sx)
        yield gc_km(lat, lon, *other)


def raw_routes(z, halo_input, lower, fixed, sanctioned, expected_exits, metrics, origin_chart):
    """Resolve every origin by strict physical D8 with the immutable one-cell halo."""
    h, w = z.shape
    halo = halo_input.astype(z.dtype)
    halo[1:-1, 1:-1] = z
    lower_halo = halo.copy()
    lower_halo[1:-1, 1:-1] = lower
    index = np.arange(z.size, dtype=np.int32).reshape(z.shape)
    yy, xx = np.indices(z.shape)
    ny, nx = yy.copy(), xx.copy()
    best = np.zeros(z.shape, dtype=np.float64)
    immutable_minimum = fixed.copy()
    for (dy, dx), dist in zip(NEIGHBORS, metrics):
        adjacent = halo[1+dy:1+dy+h, 1+dx:1+dx+w]
        rate = (z.astype(np.float64)-adjacent)/dist
        selected = rate > best
        best[selected] = rate[selected]
        ny[selected] = yy[selected]+dy
        nx[selected] = xx[selected]+dx
        immutable_minimum &= lower_halo[1+dy:1+dy+h, 1+dx:1+dx+w] >= z
    leaves = (ny < 0) | (nx < 0) | (ny >= h) | (nx >= w)
    receiver = np.where(leaves, index, ny*w+nx).astype(np.int32).ravel()
    roots = receiver.copy()
    for _ in range(z.size.bit_length()):
        following = roots[roots]
        if np.array_equal(following, roots):
            break
        roots = following
    keys, counts = np.unique(roots, return_counts=True)
    if np.any(receiver[keys] != keys):
        raise ValueError("Strict physical D8 failed to resolve a terminal")
    end = np.full(z.size, "not_terminal", dtype="U32")
    exits = []
    oy, ox = origin_chart
    for origin in index[leaves]:
        y, x = divmod(int(origin), w)
        target = [int(ny[y, x])+oy, int(nx[y, x])+ox]
        declared = expected_exits.get(int(origin))
        good = declared is not None and target == declared["target_chart_yx"]
        end[origin] = "declared_boundary_exit" if good else "unbound_boundary_exit"
        exits.append(dict(
            origin_local_yx=[y, x], origin_chart_yx=[y+oy, x+ox], target_chart_yx=target,
            declared_target_chart_yx=declared["target_chart_yx"] if declared is not None else None,
            sealed_exterior_terminal_context_id=declared["terminal_context_id"] if good else None,
            fixed=bool(fixed[y, x]), matches_declaration=good,
        ))
    sinks = (best == 0) & ~leaves
    end[(sinks & sanctioned).ravel()] = "sanctioned_interior_sink"
    end[(sinks & ~sanctioned & immutable_minimum).ravel()] = "immutable_nonport_sink"
    end[(sinks & ~sanctioned & ~immutable_minimum & fixed).ravel()] = "other_fixed_nonport_sink"
    end[(sinks & ~sanctioned & ~fixed).ravel()] = "editable_nonport_sink"
    conditions = ("declared_boundary_exit", "sanctioned_interior_sink", "unbound_boundary_exit",
                  "immutable_nonport_sink", "other_fixed_nonport_sink", "editable_nonport_sink")
    totals = {}
    for name in conditions:
        selected = end[keys] == name
        totals[name] = dict(terminals=int(selected.sum()), origins=int(counts[selected].sum()))
    served = np.isin(end[keys], conditions[:2])
    terminals = []
    for key, count in zip(keys, counts):
        y, x = divmod(int(key), w)
        terminals.append(dict(origin_local_yx=[y, x], origin_chart_yx=[y+oy, x+ox],
                              status=str(end[key]), origins=int(count), fixed=bool(fixed[y, x])))
    # The reference field uses -1 for both physical exits and raw local sinks.
    local_receiver = np.where(best > 0., receiver.reshape(z.shape), -1)
    local_receiver[leaves] = -1
    return dict(
        origins=z.size, served_origins=int(counts[served].sum()),
        unserved_origins=int(counts[~served].sum()), every_origin_served=bool(served.all()),
        all_nonport_sinks=sum(totals[name]["terminals"] for name in conditions[3:]),
        fixed_cell_exit_arcs=sum(row["fixed"] for row in exits),
        installed_boundary_ports=len(expected_exits),
        verified_declared_exit_arcs=sum(row["matches_declaration"] for row in exits),
        missing_declared_exit_arcs=len(expected_exits)-sum(row["matches_declaration"] for row in exits),
        exit_arcs=exits, destination_counts=totals, terminal_roster=terminals,
    ), local_receiver


def limits_report(height, baseline, fixed, lower, upper):
    below = height < lower
    above = height > upper
    finite = np.isfinite(height)
    fixed_changed = height[fixed].view(np.uint32 if height.dtype == np.float32 else np.uint64) != (
        baseline[fixed].view(np.uint32 if height.dtype == np.float32 else np.uint64))
    max_below = float(np.max(lower[below].astype(float)-height[below])) if below.any() else 0.
    max_above = float(np.max(height[above].astype(float)-upper[above])) if above.any() else 0.
    return dict(
        cells=height.size, finite_cells=int(finite.sum()), lower_violations=int(below.sum()),
        upper_violations=int(above.sum()), first_below_local_yx=np.argwhere(below)[:20].tolist(),
        first_above_local_yx=np.argwhere(above)[:20].tolist(),
        max_below_lower_m=max_below, max_above_upper_m=max_above,
        fixed_cells=int(fixed.sum()), fixed_bit_exact=int(fixed.sum()-fixed_changed.sum()),
        fixed_violations=int(fixed_changed.sum()),
        changed_height_cells=int(np.count_nonzero(height != baseline)),
        passed=bool(finite.all() and not (below.any() or above.any() or fixed_changed.any())),
    )


def inspect_stage(stage, saved_transport, f, lo, hi, cut, raise_, metrics, exits, origins):
    z32 = np.asarray(stage)
    if z32.shape != f["base"].shape or z32.dtype != np.float32:
        raise ValueError("Saved float32 verification stage differs from the bounded support")
    expected_transport = transport(f["parent"], f["base"], z32)
    z64 = expected_transport if saved_transport is None else saved_transport
    if z64.shape != z32.shape or z64.dtype != np.float64:
        raise ValueError("Saved float64 verification stage differs from the bounded support")
    fixed, sanctioned, halo = f["context"], f["sanctioned_local"], f["halo"]
    lo64 = transport(f["parent"], f["base"], lo)
    hi64 = transport(f["parent"], f["base"], hi)
    lo_continuous = np.where(fixed, f["parent"], f["parent"]-cut)
    hi_continuous = np.where(fixed, f["parent"], f["parent"]+raise_)
    raw32, _ = raw_routes(z32, halo, lo, fixed, sanctioned, exits, metrics, origins)
    raw64, _ = raw_routes(z64, halo, lo64, fixed, sanctioned, exits, metrics, origins)
    report32 = limits_report(z32, f["base"], fixed, lo, hi)
    report64 = limits_report(z64, f["parent"], fixed, lo64, hi64)
    continuous64 = limits_report(z64, f["parent"], fixed, lo_continuous, hi_continuous)
    transport_pass = same_bits(z64, expected_transport)
    return dict(
        transport_bit_exact=transport_pass, transport_source="saved" if saved_transport is not None else "reconstructed",
        float32=dict(limits=report32, routing=raw32),
        float64=dict(limits=report64, continuous_taper_limits=continuous64, routing=raw64),
        passed=bool(transport_pass and report32["passed"] and report64["passed"] and continuous64["passed"] and
                    raw32["every_origin_served"] and raw64["every_origin_served"]),
    )


def inspect_native(height, f, lo, hi, cut, raise_, metrics, exits, origins):
    """The repaired field lives on the C2 datum. A float32 cast is a diagnostic."""
    if height.shape != f["parent"].shape or height.dtype != np.float64:
        raise ValueError("The native repair must save its actual float64 field")
    fixed, sanctioned, halo = f["context"], f["sanctioned_local"], f["halo"]
    parent = f["parent"]
    lo64 = transport(parent, f["base"], lo)
    hi64 = transport(parent, f["base"], hi)
    lo_continuous = np.where(fixed, parent, parent-cut)
    hi_continuous = np.where(fixed, parent, parent+raise_)
    native_limits = limits_report(height, parent, fixed, lo64, hi64)
    analytic_limits = limits_report(height, parent, fixed, lo_continuous, hi_continuous)
    raw64, _ = raw_routes(height, halo, lo64, fixed, sanctioned, exits, metrics, origins)
    cast = height.astype(np.float32)
    raw32, _ = raw_routes(cast, halo, lo64.astype(np.float32), fixed, sanctioned, exits, metrics, origins)
    native_sinks = {tuple(row["origin_local_yx"]) for row in raw64["terminal_roster"]
                    if row["status"].endswith("nonport_sink")}
    precision_only = [row for row in raw32["terminal_roster"]
                      if row["status"] == "immutable_nonport_sink" and
                      tuple(row["origin_local_yx"]) not in native_sinks]
    for row in precision_only:
        point = tuple(row["origin_local_yx"])
        row["original_primary_fixed"] = bool(f["primary_fixed"][point])
        row["crop_ring"] = bool(f["crop_ring"][point])
    # Project onto the original producer datum separately from the direct cast.
    projected = (f["base"].astype(float)+(height-parent)).astype(np.float32)
    historical_limits = limits_report(projected, f["base"], fixed, lo, hi)
    return dict(
        float64=dict(limits=native_limits, continuous_taper_limits=analytic_limits, routing=raw64),
        discarded_absolute_float32=dict(
            limits=limits_report(cast, parent.astype(np.float32), fixed, lo64.astype(np.float32),
                                 hi64.astype(np.float32)),
            routing=raw32, precision_only_immutable_nonport_sinks=len(precision_only),
            precision_only_immutable_unserved_origins=sum(row["origins"] for row in precision_only),
            precision_obstruction_samples=precision_only,
        ),
        historical_float32_coordinate_projection=dict(limits=historical_limits),
        passed=bool(native_limits["passed"] and analytic_limits["passed"] and raw64["every_origin_served"]),
    )


def replay_legacy_breach(captured):
    """Replay the original ordered lowering operations from saved pre-breach bits."""
    height = captured["before"].copy().ravel()
    expected = captured["after"].ravel()
    receiver = captured["routing_parent"].ravel()
    roots = captured["is_root"].ravel()
    lower = captured["lower"].ravel()
    lowered = blocked = below_count = 0
    samples = []
    for start in captured["pits"]:
        current = int(start)
        for _ in range(height.size):
            parent = int(receiver[current])
            if roots[current] or parent < 0:
                blocked += 1
                break
            if height[parent] < height[current]:
                break
            if roots[parent]:
                blocked += 1
                break
            new_height = np.nextafter(height[current], np.float32(-np.inf))
            if new_height < lower[parent]:
                below_count += 1
                if len(samples) < 20:
                    samples.append(dict(pit_flat_id=int(start), lowered_flat_id=parent,
                                        new_height_m=float(new_height), lower_m=float(lower[parent])))
            height[parent] = new_height
            lowered += 1
            current = parent
        else:
            raise ValueError("Saved original breach path has a cycle")
    return dict(
        attempted_pits=int(captured["pits"].size), lowering_operations=lowered, blocked_routes=blocked,
        operations_below_registered_lower=below_count, lower_bound_witnesses=samples,
        distinct_changed_cells=int(np.count_nonzero(height != captured["before"].ravel())),
        matches_captured_after_bits=same_bits(height, expected),
    )


def find_document(round_dir, selected_dir, name):
    if selected_dir is not None:
        return selected_dir/name
    paths = sorted(round_dir.glob("*/out/"+name))
    if len(paths) != 1:
        raise ValueError(f"Expected one {name} in the diagnostic round, found {len(paths)}")
    return paths[0]


def selected_receipts(document):
    obj = read(document)
    return {
        r["name"]: read(pinned(document.parent/r["receipt"], r["sha256"]))
        for r in obj["cases"]
    }


def inspect_fixture(case, manifest, support, baseline_dir, old, repair_dir, repaired):
    f = pack(pinned(baseline_dir/case["input"], case["input_sha256"]))
    y0, y1, x0, x1 = (int(v) for v in f["bounds"])
    split = manifest["full_chart_split"]
    origins = (y0, x0+split)
    region = np.s_[y0:y1, x0:x1]
    chart_region = np.s_[y0:y1, x0+split:x1+split]
    chart, ext, pre = support["chart"], support["exterior"], support["prepared"]
    fshape = (y1-y0, x1-x0)
    config = support["config"]
    if fshape != f["parent"].shape or f["parent"].size != case["cells"]:
        raise ValueError("Fixture shape differs from the bounded scope")
    ring = np.zeros(fshape, dtype=bool)
    ring[[0, -1], :] = True
    ring[:, [0, -1]] = True
    bound_exits = {int(cell): dict(target_chart_yx=target.tolist(), terminal_context_id=int(terminal))
                   for cell, target, terminal in zip(f["exit_local_ids"], f["exit_chart_target_yx"],
                                                     f["exit_terminal_context_ids"])}
    sector_sinks = ext["sink_for_crop"][chart_region]
    sy, sx = support["binding"]["subdivisions"]
    ymin, xmin = map(int, ext["native_origin"])
    ey, ex = np.divmod(f["exit_terminal_context_ids"], int(ext["full_shape"][1]))
    sanctioned_exit_destinations = bool(
        ((ey % sy == sy//2) & (ex % sx == sx//2)).all() and
        support["sinks"][ymin+ey//sy, xmin+ex//sx].all()
    )
    expected_ports = chart["sanctioned"][chart_region].copy()
    expected_ports.ravel()[f["exit_local_ids"]] = True
    frozen = dict(
        crop_bounds=case["bounds"] == f["bounds"].tolist(),
        original_halo=same_bits(f["halo"], chart["parent_halo_m"][y0:y1+2, x0+split:x1+split+2]),
        parent_equals_halo_center=same_bits(f["parent"], f["halo"][1:-1, 1:-1]),
        base_float32_cast=same_bits(f["base"], f["parent"].astype(np.float32)),
        primary_fixed=same_bits(f["primary_fixed"], chart["fixed"][chart_region]),
        original_context=same_bits(f["original_context"], pre["context"][region]),
        expanded_context=same_bits(f["context"], pre["context"][region] | ring),
        crop_ring=same_bits(f["crop_ring"], ring),
        original_taper_distances=same_bits(f["distance_m"], pre["distance_m"][region]),
        local_sanctioned=same_bits(f["sanctioned_local"], chart["sanctioned"][chart_region]),
        bound_ports=same_bits(f["ports"], expected_ports),
        fixed_ports=bool(f["context"][f["ports"]].all()),
        exact_sealed_exit_labels=same_bits(f["exit_terminal_context_ids"],
                                         sector_sinks.ravel()[f["exit_local_ids"]]),
        sanctioned_exit_destinations=sanctioned_exit_destinations,
    )
    lo, hi, cut, raise_ = inward_limits(f["base"], f["context"], f["distance_m"], config)
    metrics = list(position_metrics(support["binding"], f["bounds"], split, ext["native_origin"]))
    uncarved, reference = raw_routes(f["parent"], f["halo"], f["parent"], f["context"], f["sanctioned_local"],
                                     bound_exits, metrics, origins)
    frozen["raw_reference_receivers"] = bool(np.array_equal(reference, f["raw_reference"]))
    frozen["raw_reference_bound_exits"] = (
        uncarved["verified_declared_exit_arcs"] == len(bound_exits) and uncarved["every_origin_served"]
    )
    result = dict(
        crop_bounds_plain_relative=f["bounds"].tolist(), chart_origin_yx=list(origins), cells=int(f["parent"].size),
        crop_controls=dict(
            primary_fixed=int(f["primary_fixed"].sum()), original_context=int(f["original_context"].sum()),
            added_fixed_ring=int((ring & ~f["original_context"]).sum()), fixed_total=int(f["context"].sum()),
            declared_sanctioned_local_ports=int(f["sanctioned_local"].sum()),
            declared_boundary_ports=len(bound_exits),
        ),
        frozen_inputs=frozen, unmodified_C2=uncarved, original=dict(
            returned_height=old["returned_height"], error=old["error"], old_breach_captured=False,
        ),
    )
    original = result["original"]
    if old.get("observed_breach"):
        receipt = old["observed_breach"]
        data = pack(pinned(baseline_dir/receipt["state_file"], receipt["state_sha256"]))
        replay = replay_legacy_breach(data)
        replay["counts_match_receipt"] = bool(
            replay["attempted_pits"] == receipt["pits"] and
            replay["lowering_operations"] == receipt["lowering_operations"] and
            replay["blocked_routes"] == receipt["blocked_routes"]
        )
        before = inspect_stage(data["before"], None, f, lo, hi, cut, raise_, metrics, bound_exits, origins)
        after = inspect_stage(data["after"], None, f, lo, hi, cut, raise_, metrics, bound_exits, origins)
        original.update(
            old_breach_captured=True, old_breach_replay=replay,
            original_limits_bit_exact=same_bits(lo, data["lower"]) and same_bits(hi, data["upper"]),
            below_lower_before=before["float32"]["limits"]["lower_violations"],
            below_lower_after=after["float32"]["limits"]["lower_violations"],
            before_breach=before, after_breach=after,
        )
    if old["returned_height"]:
        path = pinned(baseline_dir/old["height_file"], old["height_sha256"])
        original["returned_height_field"] = inspect_stage(
            np.load(path, allow_pickle=False), None, f, lo, hi, cut, raise_, metrics, bound_exits, origins)
    reproduced_blocked = bool(
        old["error"] and "no descending route" in old["error"]["reason"] and original["old_breach_captured"] and
        original["old_breach_replay"]["blocked_routes"] > 0 and
        original["old_breach_replay"]["matches_captured_after_bits"] and
        original["old_breach_replay"]["counts_match_receipt"] and original["original_limits_bit_exact"]
    )
    original["original_refusal_independently_reproduced"] = reproduced_blocked
    result["repaired"] = dict(returned_height=repaired["returned_height"], error=repaired["error"], passed=False)
    if repaired["returned_height"]:
        path = pinned(repair_dir/repaired["height_file"], repaired["height_sha256"])
        z = np.load(path, allow_pickle=False)
        audit = inspect_native(z, f, lo, hi, cut, raise_, metrics, bound_exits, origins)
        limits = pack(pinned(repair_dir/repaired["limits_file"], repaired["limits_sha256"]))
        if limits["lower"].dtype == np.float64:
            archive_matches = (same_bits(limits["lower"], transport(f["parent"], f["base"], lo)) and
                               same_bits(limits["upper"], transport(f["parent"], f["base"], hi)))
            bound_datum = "native float64"
        else:
            archive_matches = same_bits(limits["lower"], lo) and same_bits(limits["upper"], hi)
            bound_datum = "original float32"
        result["repaired"].update(
            audit, reported_limits_match_frozen=archive_matches, recorded_limit_datum=bound_datum,
            height_sha256=repaired["height_sha256"],
        )
        result["repaired"]["passed"] = audit["passed"] and archive_matches
    result["passed"] = bool(all(frozen.values()) and reproduced_blocked and result["repaired"]["passed"])
    return result


def verify(root, baseline_dir=None, repair_dir=None):
    directory = root/EVIDENCE/"pr21"
    input_doc = find_document(directory, baseline_dir, "FIXTURES.json")
    repair_doc = find_document(directory, repair_dir, "REPAIR.json")
    baseline_dir, repair_dir = input_doc.parent, repair_doc.parent
    manifests = read(input_doc)
    old, repaired = selected_receipts(baseline_dir/"BASELINE.json"), selected_receipts(repair_doc)
    sources = manifests["source_sha256"]

    def source(relative):
        path = EVIDENCE/relative
        return pinned(root/path, sources[path.as_posix()])

    config = read(source("bf14/baseline_r1/out/CONFIG.json"))
    binding = read(source("rc21/bind_r1/out/C2.json"))
    preflight = read(source("ja21/PREFLIGHT.json"))
    refusal = read(source("ja21/candidate_r1/out/D09_REFUSAL.json"))
    constructor = manifests["constructor_options"]
    relief = config["targets"]["relief_1km_mw_m"]
    if (constructor["targets"] != config["targets"] or constructor["taper_m"] != config["taper_m"] or
            constructor["max_raise_m"] != 2.*relief or constructor["max_lower_m"] != 1.55*relief):
        raise ValueError("Bounded fixtures do not use the original D09 targets and caps")
    prepared = pack(pinned(root/EVIDENCE/"jp21"/preflight["prepared_file"], preflight["prepared_sha256"]))
    sink_src = binding["sources"]["sinks"]
    support = dict(
        config=config, binding=binding, prepared=prepared, chart=pack(source("rc21/chart_r2/out/CHART.npz")),
        exterior=pack(source("rc21/verify_r3/out/OUTSIDE.npz")),
        sinks=np.load(pinned(root/sink_src["path"], sink_src["sha256"]), mmap_mode="r", allow_pickle=False),
    )
    fixtures = {
        case["name"]: inspect_fixture(case, manifests, support, baseline_dir, old[case["name"]],
                                      repair_dir, repaired[case["name"]])
        for case in manifests["cases"]
    }
    null_file = repair_dir/"NULL.json"
    null = read(null_file)
    baseline_records = {r["name"]: r for r in read(baseline_dir/"BASELINE.json")["cases"]}
    null_fixtures = {}
    for name, record in null["cases"].items():
        old_case = old[name]
        null_fixtures[name] = bool(
            record["original_receipt_sha256"] == baseline_records[name]["sha256"] and
            record["null_refusal_reason"] == (old_case["error"] or {}).get("reason") and
            record["null_returns_height"] == old_case["returned_height"] and
            record["frozen_breach_arrays_exact"] == bool(old_case.get("observed_breach")) and
            record["counts_and_constructor_reporting_exact"]
        )
    null_manufactured = {
        size: bool(record["cells"] == int(size)**2 and record["constructor_report_exact"] and
                   len(record["heights_sha256"]) == 64 and record["stage_sha256"] and
                   all(len(pin) == 64 for pin in record["stage_sha256"].values()))
        for size, record in null["manufactured"].items()
    }
    null_code_identities = dict(
        original=null["original_constructor_sha256"] == sources["ChatGPT/world_model/network_first.py"],
        opt_in=null["opt_in_constructor_sha256"] == sha(root/EVIDENCE.parent/"network_first_v2.py"),
        repair=null["pit_implementation_sha256"] == sha(root/EVIDENCE.parent/"pit_drainage.py"),
    )
    null_pass = (
        set(null_fixtures) == set(fixtures) and all(null_fixtures.values()) and
        set(null_manufactured) == {"193", "257"} and all(null_manufactured.values()) and
        all(null_code_identities.values())
    )
    passed = bool(all(case["passed"] for case in fixtures.values()) and null_pass)
    return dict(
        status="BOUNDED_REPAIR_VERIFIED" if passed else "BOUNDED_REPAIR_HELD",
        bounded_fixtures=fixtures, passed=passed,
        regression_counts=dict(
            fixtures=len(fixtures),
            original_refusals_reproduced=sum(case["original"]["original_refusal_independently_reproduced"]
                                            for case in fixtures.values()),
            repaired_native_cases_passed=sum(case["repaired"]["passed"] for case in fixtures.values()),
            original_null_breach_pairs_passed=sum(null_fixtures.values()),
            manufactured_null_pairs_passed=sum(null_manufactured.values()),
        ),
        paired_original_null=dict(
            file_sha256=sha(null_file), passed=null_pass, original_fixture_receipts_match=null_fixtures,
            manufactured_receipts_match=null_manufactured, code_identities_match=null_code_identities,
            generation_side_byte_comparison=null,
        ),
        fixture_manifest_sha256=sha(input_doc), repair_manifest_sha256=sha(repair_doc),
        actual_attempt25_refusal=refusal, original_lower_and_upper_taper_m=config["taper_m"],
        original_raise_cap_m=2.*relief, original_cut_cap_m=1.55*relief,
        bounded_crops_only=True, candidate_attempts_started=0, scientific_acceptance=False,
        limitations=[
            "Each original C2 crop ring and one-cell external halo remain fixed. Declared leaving arcs require the exact physical receiver under that boundary condition.",
            "Sanctioned receiving cells and eligible physical exits are the only successful raw terminals. Immutable nonport minima fail the corresponding representation.",
            "The attempt 25 refusal is frozen source evidence. The original full-panel heights were unavailable and were never regenerated.",
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    parser.add_argument("--baseline-dir", type=Path)
    parser.add_argument("--repair-dir", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        report = verify(args.root, args.baseline_dir, args.repair_dir)
        (args.out/"VERIFY.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
