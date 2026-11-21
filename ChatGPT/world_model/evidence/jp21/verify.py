"""Independent saved-stage readback for the D-57 C2 pilot."""

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np

from cearoi_metric_v1 import RADIUS_KM, gc_km, unit_xyz
from cearoi_s12_sheet_geom_v3 import sheet_geom
from world_model.district_carver import assess_generated_morphology
from world_model.district_descriptors_v5 import generated_metric_summary
from sections import OFFSETS, add_row, agg


EVIDENCE = Path("ChatGPT/world_model/evidence")
NEIGHBORS = tuple((dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
UPSTREAM_STATIONS_M = (2000, 4000, 6000, 8000)
ROUTE_STATUS = (
    "sanctioned_sink", "definite_unintended_sink", "unbound_exterior", "unresolved_missing_plain",
    "no_physical_terminal", "missing_plain_at_origin",
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pinned(path, sha256):
    if digest(path) != sha256:
        raise ValueError(f"Readback input identity mismatch: {path}")
    return path


def pack(path):
    with np.load(path, allow_pickle=False) as data:
        return {name: data[name] for name in data.files}


def readback_routes(terrain, parent_halo, binding, exterior, sanctioned, geom, owner, *, front_only=False):
    """Trace strict raw descent on the saved terrain and pinned exterior paths."""
    sy, sx = binding["subdivisions"]
    y0, _, x0, x1 = binding["window"]
    height, width = map(int, exterior["full_shape"])
    ymin, xmin = map(int, exterior["native_origin"])
    h, w = terrain.shape
    start_y, start_x = (y0-ymin)*sy, (x0-xmin)*sx
    end_y, end_x = start_y+h, start_x+w
    chart = np.s_[start_y:end_y, start_x:end_x]
    index = np.arange(height*width, dtype=np.int32).reshape(height, width)
    origins = index[chart]
    raw = index.copy().ravel()
    outside = exterior["node"]
    raw[outside] = exterior["receiver"]
    known = np.zeros(height*width, dtype=bool)
    known[outside] = True
    known.reshape(height, width)[chart] = True

    halo = parent_halo.copy()
    halo[1:-1, 1:-1] = terrain
    if front_only:
        halo[:, -1] = np.nan
    native_x = xmin + (np.arange(start_x, end_x)[None, :]-sx//2)/sx
    for first in range(0, h, 70):
        last = min(h, first+70)
        native_y = ymin + (np.arange(start_y+first, start_y+last)[:, None]-sy//2)/sy
        lat, lon = geom.latlon(native_y, native_x)
        scores = []
        for dy, dx in NEIGHBORS:
            ylat, xlon = geom.latlon(native_y+dy/sy, native_x+dx/sx)
            neighbor = halo[first+1+dy:last+1+dy, 1+dx:w+1+dx]
            scores.append((terrain[first:last]-neighbor) / gc_km(lat, lon, ylat, xlon))
        possible = np.stack(scores)
        selection = possible.argmax(axis=0)
        positive = np.max(possible, axis=0) > 0
        shift = np.array([dy*width+dx for dy, dx in NEIGHBORS], dtype=np.int32)
        raw[origins[first:last]] = origins[first:last] + np.where(positive, shift[selection], 0)
    if front_only:
        # A frontier cell lacks the full D8 stencil. Pinned exterior paths
        # that re-enter the absent plain also terminate as unresolved.
        frontier = origins[:, -1]
        known[frontier] = False
        raw[frontier] = frontier

    local_next = raw[origins]
    next_y, next_x = np.divmod(local_next, width)
    internal = ((start_y <= next_y) & (next_y < end_y) &
                (start_x <= next_x) & (next_x < end_x))
    exits = ~internal
    outgoing_match = bool(np.array_equal(origins[exits], exterior["outgoing"]) and
                          np.array_equal(local_next[exits], exterior["outgoing_next"]))
    cross = internal & (owner.reshape(-1)[
        np.clip(next_y-start_y, 0, h-1)*w + np.clip(next_x-start_x, 0, w-1)] != owner)
    exterior_steps_descend = bool(np.all(
        (outside == exterior["receiver"]) |
        (exterior["height_m"] > exterior["receiver_height_m"])))

    terminal = raw.copy()
    for _ in range(raw.size.bit_length()):
        following = terminal[terminal]
        if np.array_equal(following, terminal):
            break
        terminal = following
    terminal = terminal[origins]
    keys, counts = np.unique(terminal, return_counts=True)
    ty, tx = np.divmod(keys, width)
    native_y, native_x = ymin+ty//sy, xmin+tx//sx
    on_native = (ty % sy == sy//2) & (tx % sx == sx//2)
    truly_terminal = raw[keys] == keys
    authorized = known[keys] & truly_terminal & on_native & sanctioned[native_y, native_x]
    unresolved = ~known[keys]
    missing_plain = (front_only & unresolved & (start_y <= ty) & (ty < end_y) &
                     (end_x-1 <= tx) & (tx < start_x+(x1-x0)*sx))
    open_exterior = unresolved & ~missing_plain
    no_terminal = known[keys] & ~truly_terminal
    unserved = ~authorized
    roster = [
        dict(context_yx=[int(y), int(x)], native_yx=[int(ny), int(nx)] if exact else None,
             chart_cells=int(count), sanctioned=bool(ok), exterior_unbound=bool(open_exit),
             unresolved_missing_plain=bool(missing), raw_terminal=bool(stop and not missing and not open_exit))
        for y, x, ny, nx, exact, count, ok, open_exit, missing, stop in
        zip(ty, tx, native_y, native_x, on_native, counts, authorized, open_exterior, missing_plain, truly_terminal)
    ]
    direct_exterior_exits = exits & ((next_x < start_x) | (next_x >= start_x+(x1-x0)*sx) |
                                     (next_y < start_y) | (next_y >= end_y))
    status = np.zeros(raw.size, dtype=np.uint8)
    status[keys[unserved & ~unresolved & ~no_terminal]] = 1
    status[keys[open_exterior]] = 2
    status[keys[missing_plain]] = 3
    status[keys[no_terminal]] = 4
    stats = dict(
        chart_cells=terrain.size, sanctioned_cells=int(counts[authorized].sum()),
        unserved_cells=int(counts[unserved].sum()), sanctioned_sinks=int(authorized.sum()),
        unserved_sinks=int((unserved & ~unresolved & ~no_terminal).sum()),
        unserved_sink_cells=int(counts[unserved & ~unresolved & ~no_terminal].sum()),
        unresolved_exit_targets=int(open_exterior.sum()), unresolved_exit_cells=int(counts[open_exterior].sum()),
        unresolved_missing_plain_targets=int(missing_plain.sum()),
        unresolved_missing_plain_cells=int(counts[missing_plain].sum()),
        missing_plain_frontier_nodes=len(frontier) if front_only else 0,
        nonterminal_cells=int(counts[no_terminal].sum()),
        outgoing_arcs=int(direct_exterior_exits.sum()),
        unbound_outgoing_arcs=int((direct_exterior_exits & ~known[local_next]).sum()),
        outgoing_arcs_same_as_input=outgoing_match if not front_only else None, seam_crossing_arcs=int(cross.sum()),
        outgoing_front_to_plain=int((cross & (owner == 8)).sum()),
        outgoing_plain_to_front=int((cross & (owner == 24)).sum()),
        pinned_exterior_nodes=len(outside),
        pinned_exterior_reentries=int(np.isin(exterior["receiver"], origins).sum()),
        pinned_exterior_steps_descend=exterior_steps_descend, terminals=roster,
    )
    terminal_ids = np.full(raw.size, -1, dtype=np.int64)
    terminal_ids[keys[authorized]] = native_y[authorized]*sanctioned.shape[1]+native_x[authorized]
    centers = terminal[sy//2::sy, sx//2::sx]
    return stats, terminal_ids[centers], centers, status[centers]


def trace_native(native, binding, exterior, scope, actual, center_keys, route_status):
    """Compare every native center, then apply the donor and perimeter obligations."""
    width = binding["shape"][1]
    current = {r["from_id"]: r["to_id"] for r in binding["seam"]}
    historical = {r["donor"]: r for r in binding["lineage"]}
    exceptions = {
        r["donor_yx"][0]*width+r["donor_yx"][1]: r
        for r in scope["proposed_off_seam_policy"]["immutable_refined_bindings"]
    }

    def yx(index):
        return list(divmod(int(index), width)) if index >= 0 else None

    reports = {}
    for cell, expected, fine, final, key, editable, code in zip(
        native["native_ids"].flat, native["terminal"].flat, exterior["native_input_fates"].flat,
        actual.flat, center_keys.flat, exterior["can_change_centers"].flat, route_status.flat,
    ):
        cell = int(cell)
        reports[cell] = dict(
            origin_yx=yx(cell), native_terminal_yx=yx(expected), fine_input_terminal_yx=yx(fine),
            candidate_terminal_yx=yx(final), candidate_context_terminal_id=int(key) if key >= 0 else None,
            candidate_route_status=ROUTE_STATUS[code],
            reaches_sanctioned_sink=bool(final >= 0), matches_native=bool(final == expected),
            matches_fine_input=bool(final == fine), fine_input_differs_from_native=bool(fine != expected),
            fine_input_route_can_touch_editable=bool(editable),
            current_c2_seam=cell in current, historical_l8_seam=cell in historical,
            immutable_exception=cell in exceptions,
        )
    rows = list(reports.values())
    current_rows = [
        dict(reports[cell], native_first_receiver_yx=yx(receiver), passes=reports[cell]["matches_native"])
        for cell, receiver in current.items()
    ]
    historical_rows = [
        dict(reports[cell], l8_port=r["l8_port"], l8_receiver_yx=yx(r["l8_receiver"]),
             l8_reservoir=r["l8_reservoir"], l8_terminal_yx=yx(r["l8_terminal"]),
             required_c2_terminal_yx=yx(r["c2_terminal"]),
             passes=reports[cell]["candidate_terminal_yx"] == yx(r["c2_terminal"]))
        for cell, r in historical.items()
    ]
    fixed_rows = [
        dict(reports[cell], expected_fine_yx=r["fine_yx"],
             passes=reports[cell]["candidate_terminal_yx"] == r["fine_yx"])
        for cell, r in exceptions.items()
    ]
    witnesses = []
    for r in binding["witnesses"]:
        report = reports[r["c2_trace"][0]]
        witnesses.append(dict(
            report, l8_port=r["l8_port"], l8_reservoir=r["label"], expected_c2_yx=r["c2_end_yx"],
            passes=report["candidate_terminal_yx"] == r["c2_end_yx"],
        ))
    return dict(
        native_centers=dict(
            total=len(rows), matching_native=sum(r["matches_native"] for r in rows),
            matching_fine_input=sum(r["matches_fine_input"] for r in rows),
            sanctioned=sum(r["reaches_sanctioned_sink"] for r in rows),
            route_status_counts={status: sum(r["candidate_route_status"] == status for r in rows)
                                 for status in ROUTE_STATUS},
            fine_input_differences=sum(r["fine_input_differs_from_native"] for r in rows),
            editable_off_seam_baseline_differences=sum(
                r["fine_input_differs_from_native"] and r["fine_input_route_can_touch_editable"] and
                not (r["current_c2_seam"] or r["historical_l8_seam"]) for r in rows),
            comparisons=rows),
        current_seam=current_rows, historical_seam=historical_rows,
        immutable_exceptions=fixed_rows, witnesses=witnesses,
    )


def profile_at_station(terrain, baseline, fixed, owner, geom, binding, donor, toe, width):
    """Choose one station from the D02 geometry before inspecting any elevations."""
    y0, _, x0, _ = binding["window"]
    sy, sx = binding["subdivisions"]
    donor_y, donor_x = divmod(donor, binding["shape"][1])
    axis_y = (donor_y-y0)*sy+sy//2
    ys = y0 + (np.arange(terrain.shape[0])-sy//2)/sy
    xs = x0 + (np.arange(terrain.shape[1])-sx//2)/sx
    d02_columns = np.flatnonzero((owner[axis_y] == 8) & ~fixed[axis_y])
    lat, lon = geom.latlon(ys[:, None], xs[d02_columns][None, :])
    axis_lat, axis_lon = geom.latlon(donor_y, xs[d02_columns][None, :])
    cross_m = np.sign(ys[:, None]-donor_y)*1000.*gc_km(axis_lat, axis_lon, lat, lon)
    supported_stations = []
    for number, col in enumerate(d02_columns):
        cross = cross_m[:, number]
        iy = np.searchsorted(cross, OFFSETS)
        if iy[0] == 0 or iy[-1] >= len(cross):
            continue
        contributing = np.arange(iy[0]-1, iy[-1]+1)
        if np.all(owner[contributing, col] == 8):
            supported_stations.append((int(col), number, contributing))
    full = [v for v in supported_stations if toe[axis_y, v[0]] >= width]
    acceptable = full if full else supported_stations
    if not acceptable:
        missing = np.full(len(OFFSETS), np.nan)
        detail = dict(donor_yx=[donor_y, donor_x], axis_chart_row=axis_y,
                      station_supported=False, full_uplift=False,
                      refusal="no_editable_axis_station_with_complete_d02_support")
        return add_row(missing, **detail), add_row(missing, **detail)
    col, number, contributing = min(acceptable, key=lambda v: abs(toe[axis_y, v[0]]-width))
    cross = cross_m[:, number]
    right = np.searchsorted(cross, OFFSETS)
    left = np.where(cross[right] == OFFSETS, right, right-1)
    fixed_offsets = fixed[left, col] | fixed[right, col]
    detail = dict(donor_yx=[donor_y, donor_x], axis_chart_row=axis_y,
                  station_chart_col=col, station_native_x=float(xs[col]), station_supported=True,
                  toe_distance_m=float(toe[axis_y, col]), full_uplift=bool(toe[axis_y, col] >= width),
                  min_profile_toe_m=float(np.min(toe[contributing, col])),
                  fixed_profile_contributor_count=int(fixed[contributing, col].sum()),
                  profile_contributor_count=int(contributing.size),
                  fixed_profile_fraction=float(fixed[contributing, col].mean()),
                  fixed_sample_fraction_by_span={
                      str(span): float(fixed_offsets[np.abs(OFFSETS) <= span].mean())
                      for span in (1000, 2000)
                  })
    return (add_row(np.interp(OFFSETS, cross, terrain[:, col]), **detail),
            add_row(np.interp(OFFSETS, cross, baseline[:, col]), **detail))


def upstream_index(graph):
    """Count contributors in the whole bound native graph, including each node."""
    upstream = {cell: [] for cell in graph}
    counts = dict.fromkeys(graph, 1)
    for cell, receiver in graph.items():
        if receiver >= 0:
            upstream[receiver].append(cell)
    remaining = {cell: len(branches) for cell, branches in upstream.items()}
    leaves = deque(cell for cell in graph if remaining[cell] == 0)
    counted = 0
    while leaves:
        cell = leaves.popleft()
        counted += 1
        receiver = graph[cell]
        if receiver >= 0:
            counts[receiver] += counts[cell]
            remaining[receiver] -= 1
            if remaining[receiver] == 0:
                leaves.append(receiver)
    if counted != len(graph):
        raise ValueError("A cycle in the pinned native graph prevents upstream indexing")
    return upstream, counts


def sample_cross_section(terrain, baseline, fixed, owner, geom, binding, points):
    """Sample identical positions, admitting only complete D02 contributors."""
    lat = np.degrees(np.arctan2(points[:, 2], np.hypot(points[:, 0], points[:, 1])))
    lon = np.degrees(np.arctan2(points[:, 1], points[:, 0]))
    ny, nx = geom.inverse(lat, lon)
    y0, _, x0, _ = binding["window"]
    sy, sx = binding["subdivisions"]
    y, x = (ny-y0)*sy+sy//2, (nx-x0)*sx+sx//2
    # Forward/inverse roundoff can put an exact sample on either side of a knot.
    y = np.where(np.abs(y-np.rint(y)) <= 1.e-7, np.rint(y), y)
    x = np.where(np.abs(x-np.rint(x)) <= 1.e-7, np.rint(x), x)
    iy, ix = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y-iy, x-ix
    h, w = terrain.shape
    outside = (y < 0) | (y > h-1) | (x < 0) | (x > w-1)
    another_class = np.zeros(len(OFFSETS), dtype=bool)
    has_fixed = np.zeros_like(another_class)
    has_editable = np.zeros_like(another_class)
    invalid_numeric = np.zeros_like(another_class)
    after, before = np.zeros(len(OFFSETS)), np.zeros(len(OFFSETS))
    for dy, wy in ((0, 1.-fy), (1, fy)):
        for dx, wx in ((0, 1.-fx), (1, fx)):
            weight = wy*wx
            used = weight > 0
            rows = np.clip(iy+dy, 0, h-1)
            cols = np.clip(ix+dx, 0, w-1)
            grid = (rows, cols)
            another_class |= used & (owner[grid] != 8)
            has_fixed |= used & fixed[grid]
            has_editable |= used & ~fixed[grid]
            actual, original = terrain[grid], baseline[grid]
            invalid_numeric |= used & (~np.isfinite(actual) | ~np.isfinite(original))
            after += weight*np.where(used, actual, 0.)
            before += weight*np.where(used, original, 0.)
    geometry_ok = ~(outside | another_class)
    supported = geometry_ok & ~invalid_numeric
    after[~supported] = before[~supported] = np.nan
    support = {}
    for span in (1000, 2000):
        eligible = np.abs(OFFSETS) <= span
        supported_n = int(np.count_nonzero(eligible & supported))
        required_n = int(np.count_nonzero(eligible))
        usable = eligible & supported
        fixed_n = int(np.count_nonzero(usable & has_fixed))
        support[str(span)] = dict(
            samples_required=required_n, samples_supported=supported_n, complete=supported_n == required_n,
            outside_chart=int(np.count_nonzero(eligible & outside)),
            outside_d02=int(np.count_nonzero(eligible & ~outside & another_class)),
            nonfinite=int(np.count_nonzero(eligible & geometry_ok & invalid_numeric)),
            fixed_samples=fixed_n, fixed_fraction=fixed_n/supported_n if supported_n else None,
            wholly_fixed_samples=int(np.count_nonzero(usable & ~has_editable)),
        )
    return after, before, support, [float(y[len(y)//2]), float(x[len(x)//2])]


def upstream_sections(terrain, baseline, fixed, owner, geom, binding):
    upstream, counts = upstream_index(dict(binding["graph"]))
    y0, _, x0, _ = binding["window"]
    sy, sx = binding["subdivisions"]
    width = binding["shape"][1]
    h, w = owner.shape

    def in_front(cell):
        y, x = divmod(cell, width)
        iy, ix = (y-y0)*sy+sy//2, (x-x0)*sx+sx//2
        return 0 <= iy < h and 0 <= ix < w and owner[iy, ix] == 8

    witnesses = []
    for witness in binding["witnesses"]:
        donor = witness["c2_trace"][0]
        branch = [donor]
        while in_front(branch[-1]):
            options = [cell for cell in upstream[branch[-1]] if in_front(cell)]
            if not options:
                break
            branch.append(min(options, key=lambda cell: (-counts[cell], cell)))
        native_path = np.array([divmod(cell, width) for cell in branch])
        lat, lon = geom.latlon(native_path[:, 0], native_path[:, 1])
        xyz = unit_xyz(lat, lon)
        steps = 1000.*gc_km(lat[:-1], lon[:-1], lat[1:], lon[1:])
        distance = np.r_[0., steps.cumsum()]
        after_rows, before_rows = [], []
        for station in UPSTREAM_STATIONS_M:
            detail = dict(station_m=station)
            if station > distance[-1]:
                detail["status"] = "no_upstream_path_at_station"
                after = before = np.full(len(OFFSETS), np.nan)
            else:
                i = min(int(np.searchsorted(distance, station, side="right"))-1, len(steps)-1)
                fraction = float((station-distance[i])/steps[i])
                angle = steps[i]/(RADIUS_KM*1000.)
                # Spherical interpolation along the selected upstream segment.
                center = (np.sin((1.-fraction)*angle)*xyz[i] + np.sin(fraction*angle)*xyz[i+1])/np.sin(angle)
                across = np.cross(xyz[i], xyz[i+1])
                across /= np.linalg.norm(across)
                theta = OFFSETS/(RADIUS_KM*1000.)
                points = np.cos(theta)[:, None]*center + np.sin(theta)[:, None]*across
                after, before, support, center_yx = sample_cross_section(
                    terrain, baseline, fixed, owner, geom, binding, points)
                detail.update(
                    status="sampled", native_segment_yx=native_path[i:i+2].tolist(),
                    segment_fraction=fraction, center_chart_yx=center_yx, support_by_span=support,
                )
            after_rows.append(add_row(after, **detail))
            before_rows.append(add_row(before, **detail))
        witnesses.append(dict(
            donor_yx=native_path[0].tolist(), l8_port=witness["l8_port"],
            route_length_m=float(distance[-1]), native_path_yx=native_path.tolist(),
            native_path_contributor_counts=[counts[cell] for cell in branch],
            candidate=dict(profiles=after_rows, summary=agg(after_rows)),
            pre_carve=dict(profiles=before_rows, summary=agg(before_rows)),
        ))
    return dict(
        stations_m=list(UPSTREAM_STATIONS_M), witnesses=witnesses,
        branch_policy="Follow the upstream D02 receiver tree by greatest contributing cell count over the entire bound native graph, with lower native cell ID breaking ties.",
        section_policy="Interpolate each fixed upstream station along its native great-circle segment. Sample the perpendicular section at 50 m intervals using only bilinear contributors within D02. Retain any support or valley-measurement refusals.",
        candidate=agg([row for w in witnesses for row in w["candidate"]["profiles"]]),
        pre_carve=agg([row for w in witnesses for row in w["pre_carve"]["profiles"]]),
    )


def front_sections(terrain, baseline, fixed, owner, geom, binding, root, screening_path):
    front_binding = read(pinned(root/EVIDENCE/"mj21/bind_r1/out/BINDING.json",
                               "98cc8a7c453fa18ea7083d114c6b2b7c8ae64bc221e4881dddcecc34ebfa7a5c"))
    width = 1000.*front_binding["width_km"][0]
    y0, _, x0, _ = binding["window"]
    sy, sx = binding["subdivisions"]
    ys = y0 + (np.arange(terrain.shape[0])[:, None]-sy//2)/sy
    xs = x0 + (np.arange(terrain.shape[1])[None, :]-sx//2)/sx
    contact_col = int(np.flatnonzero(owner[0] == 8)[-1])
    toe_x = x0 + (contact_col-sx//2)/sx
    lat, lon = geom.latlon(ys, xs)
    ylat, xlon = geom.latlon(ys, toe_x)
    toe = 1000.*gc_km(lat, lon, ylat, xlon)
    rows = [profile_at_station(terrain, baseline, fixed, owner, geom, binding, r["c2_trace"][0], toe, width)
            for r in binding["witnesses"]]
    candidate, pre_carve = map(list, zip(*rows))
    screening = read(screening_path)
    return dict(
        width_m=width, toe_chart_col=contact_col, offsets_m=OFFSETS.tolist(), station_count=len(rows),
        full_uplift_station_count=sum(r["full_uplift"] for r in candidate),
        station_policy="Choose the editable witness-axis column at or beyond full uplift closest to the structural width with complete 4 km D02 support. If full uplift is outside support, use the closest supported station and report the limitation.",
        candidate=dict(profiles=candidate, summary=agg(candidate)),
        pre_carve=dict(profiles=pre_carve, summary=agg(pre_carve)),
        native_upstream_sections=upstream_sections(terrain, baseline, fixed, owner, geom, binding),
        screening_references=[dict(id=r["id"], label=r["label"], summary=r["summary"])
                              for r in screening["reference"]],
        manufactured={k: r["summary"] for k, r in screening["manufactured"].items()},
        eligible_front_cores=0, bank_qualification=False, acceptance_thresholds=False,
    )


def fixed_report(terrain, baseline, fixed):
    changed = terrain.view(np.uint64) != baseline.view(np.uint64)
    fixed_changes = changed & fixed
    return dict(total=int(fixed.sum()), bit_exact=int(fixed.sum()-fixed_changes.sum()),
                changed=int(fixed_changes.sum()), edited_cells=int((changed & ~fixed).sum()),
                first_changed_chart_yx=np.argwhere(fixed_changes)[:16].tolist())


def assess_plain(root, candidate_path, generation, terrain, baseline, fixed, owner, geom, binding):
    """Recompute the registered comparison from saved float64 terrain."""
    config = read(pinned(root/EVIDENCE/"bf14/baseline_r1/out/CONFIG.json",
                        "b5cb4e3ffbf169c94a9df84668fa863bb4938b34aeb8f358cfb87b5346278433"))
    first_col = int(np.flatnonzero(owner[0] == 24)[0])
    plain = terrain[:, first_col:]
    mask_path = candidate_path/"PLAIN_MEASURE_MASK.npy"
    mask = np.load(mask_path, mmap_mode="r", allow_pickle=False)
    mask_sha = digest(mask_path)
    preflight_file = root/EVIDENCE/"jp21/PREFLIGHT.json"
    preflight = read(preflight_file)
    prepared_file = pinned(preflight_file.parent/preflight["prepared_file"], preflight["prepared_sha256"])
    with np.load(prepared_file, allow_pickle=False) as prepared:
        context = prepared["context"]
        ports = prepared["ports"]
        expected_mask = prepared["distance_m"] >= config["taper_m"]
    frame = generation["plain_frame"]
    execution = generation["execution_scope"]
    report = generation["d09"]
    y0, _, x0, _ = binding["window"]
    sy, sx = binding["subdivisions"]
    chart_y = np.array([0, 0, plain.shape[0]-1, plain.shape[0]-1])
    chart_x = np.array([0, plain.shape[1]-1, 0, plain.shape[1]-1])
    native_y = y0 + (chart_y-sy//2)/sy
    native_x = x0 + (first_col+chart_x-sx//2)/sx
    lat, lon = geom.latlon(native_y, native_x)
    frame_lat = frame["lat_n"] - (chart_y+.5)*frame["dlat_deg"]
    frame_lon = frame["lon_w"] + (chart_x+.5)*frame["dlon_deg"]
    frame_error = float(np.max(gc_km(lat, lon, frame_lat, frame_lon))*1000.)
    frame_matches = ((frame["H"], frame["W"]) == plain.shape and frame_error <= 1.e-5 and
                     frame == preflight["plain_frame"] and execution == preflight["execution_scope"])
    mask_shape_matches = mask.shape == plain.shape and mask.dtype == bool
    mask_matches = mask_sha == generation.get("plain_measure_mask_sha256")
    mask_cells = int(mask.sum()) if mask.dtype == bool else None
    fixed_contributors = int((mask & fixed[:, first_col:]).sum()) if mask_shape_matches else None
    mask_difference = int(np.count_nonzero(mask ^ expected_mask)) if mask_shape_matches else None
    local_fixed = fixed_report(plain, baseline[:, first_col:], context)
    targets_match = generation["targets"] == config["targets"]
    finite = bool(np.isfinite(plain).all())
    limit_hi = float(report["max_raise_m"])
    limit_lo = float(report["max_lower_m"])
    delta = plain - baseline[:, first_col:]
    # The float64 addition preserves the C2 datum within one final-height ULP.
    tolerance = np.spacing(float(np.max(np.abs(plain)))) if finite else 0.
    raise_count = int(np.count_nonzero(delta > limit_hi + tolerance))
    lower_count = int(np.count_nonzero(delta < -(limit_lo + tolerance)))
    hi = float(max(0., delta.max())) if finite else None
    lo = float(max(0., -delta.min())) if finite else None
    relief = config["targets"]["relief_1km_mw_m"]
    limits_match = bool(finite and limit_hi == 2.*relief and limit_lo == 1.55*relief and
                        abs(hi-float(report["observed_max_raise_m"])) <= tolerance and
                        abs(lo-float(report["observed_max_lower_m"])) <= tolerance)
    support_valid = bool(frame_matches and mask_shape_matches and mask_matches and
                         mask_cells and fixed_contributors == mask_difference == 0 and finite)
    measured = (generated_metric_summary(plain, mask, frame, execution_scope=execution)
                if support_valid else None)
    metrics = measured["metrics"] if measured else {}
    gate = assess_generated_morphology(metrics, config["ranges"],
                                       complete_support=bool(measured and measured["complete_contributor_support"]))
    return dict(
        targets=generation["targets"], targets_match_frozen_config=targets_match,
        registered_ranges=config["ranges"], metric_frame=frame, frame_error_max_m=frame_error,
        frame_matches_chart=frame_matches, measure_mask_shape=list(mask.shape),
        measure_mask_dtype=str(mask.dtype), measure_mask_sha256=mask_sha,
        mask_shape_and_dtype_match=mask_shape_matches, mask_digest_matches=mask_matches,
        mask_cells=mask_cells, mask_fixed_cells=fixed_contributors, mask_difference_from_preflight=mask_difference,
        measurement_support_valid=support_valid,
        metrics=metrics, gate=gate, measures_passing=sum(r["inside"] for r in gate["comparisons"].values()),
        slope_cells=measured["slope_cells"] if measured else 0,
        local_context=local_fixed, bound_receiving_cells=int(ports.sum()),
        local_producer_report_consistent=bool(
            local_fixed["total"] == report["context_cells"] and int(ports.sum()) == report["receiving_cells"] and
            report["taper_m"] == config["taper_m"] and report["seed"] == config["seed"] and
            report["form"] == "plains_feathered_graded_follow_level_v1" and
            report["component_drainage_pass"] == (report["constructor"]["interior_minima"] == 0) and
            local_fixed["edited_cells"] == report["changed_cells"]),
        local_producer_report=report,
        height_limits=dict(max_raise_m=limit_hi, max_lower_m=limit_lo,
                           observed_max_raise_m=hi, observed_max_lower_m=lo,
                           above_raise_limit=raise_count, below_lower_limit=lower_count,
                           delta_roundoff_tolerance_m=tolerance, agrees_with_producer=limits_match,
                           passed=bool(limits_match and raise_count == lower_count == 0)),
    )


def count_gate(actual, required):
    return dict(actual=actual, required=required, passed=actual == required)


def assess_partial_front(root, front_path, chart, binding, exterior, native, scope, sanctioned, geom, screening):
    """Audit the retained western panel without using any absent plain height."""
    result = dict(status="DIAGNOSTIC_HELD", whole_grid_verification_performed=False, passed=False,
                  scientific_acceptance=False, reason="Assembled candidate terrain is unavailable")
    west = np.load(front_path, mmap_mode="r", allow_pickle=False)
    front_w = int(np.count_nonzero(chart["owner"][0] == 8))
    h = chart["fixed"].shape[0]
    if west.shape != (h, front_w) or west.dtype != np.float64:
        result["front_partial_refusal"] = dict(shape=list(west.shape), dtype=str(west.dtype))
        return result
    file_sha = digest(front_path)
    producer = read(front_path.with_suffix(".json"))
    parent_halo = chart["parent_halo_m"][:, :front_w+2]
    baseline = parent_halo[1:-1, 1:front_w+1]
    fixed = chart["fixed"][:, :front_w]
    owner = chart["owner"][:, :front_w]
    result["front_fixed"] = fixed_report(west, baseline, fixed)
    result["front"] = dict(
        file_sha256=file_sha, file_identity_matches=file_sha == producer["sha256"],
        shape=list(west.shape), dtype=str(west.dtype), finite_cells=int(np.isfinite(west).sum()),
        changed_cells_match=(result["front_fixed"]["edited_cells"] + result["front_fixed"]["changed"] ==
                             producer["changed"]), producer_report=producer,
    )
    result["d02"] = front_sections(west, baseline, fixed, owner, geom, binding, root, screening)
    result["d02"]["source"] = "FRONT.npy partial diagnostic"
    result["d02"]["source_sha256"] = file_sha
    stats, ids, centers, status = readback_routes(west, parent_halo, binding, exterior, sanctioned, geom, owner,
                                                   front_only=True)
    result["front_routing"] = stats
    result["front_routing"]["frontier_policy"] = (
        "The east edge of the western panel has an incomplete D8 stencil. West-side routes that reach it or "
        "re-enter the absent D09 panel through the pinned exterior are reported as unresolved."
    )
    shape = native["native_ids"].shape
    all_ids = np.full(shape, -1, dtype=np.int64)
    all_centers = np.full(shape, -1, dtype=np.int32)
    all_status = np.full(shape, 5, dtype=np.uint8)
    all_ids[:, :ids.shape[1]] = ids
    all_centers[:, :centers.shape[1]] = centers
    all_status[:, :status.shape[1]] = status
    native_results = trace_native(native, binding, exterior, scope, all_ids, all_centers, all_status)
    result.update(native_results)
    result["partial_gates"] = dict(
        front_file_identity=count_gate(int(result["front"]["file_identity_matches"]), 1),
        front_finite_heights=count_gate(result["front"]["finite_cells"], west.size),
        front_changed_count_matches_report=count_gate(int(result["front"]["changed_cells_match"]), 1),
        front_fixed_heights=count_gate(result["front_fixed"]["bit_exact"], result["front_fixed"]["total"]),
        definite_unintended_sinks=count_gate(stats["unserved_sinks"], 0),
        unresolved_exterior_targets=count_gate(stats["unresolved_exit_targets"], 0),
        checked_immutable_perimeter_destinations=count_gate(
            sum(row["passes"] for row in native_results["immutable_exceptions"]), 2),
    )
    return result


def verify(root):
    rc = root/EVIDENCE/"rc21"
    scope = read(rc/"APPROVAL_SCOPE.json")
    base = scope["basis"]["request"]
    request = read(pinned(rc/base["path"], base["sha256"]))

    def frozen(path):
        source = EVIDENCE/path
        return pinned(root/source, request["inputs"][source.as_posix()])

    binding = read(frozen("rc21/bind_r1/out/C2.json"))
    chart = pack(frozen("rc21/chart_r2/out/CHART.npz"))
    baseline = chart["parent_halo_m"][1:-1, 1:-1]
    fixed, owner = chart["fixed"], chart["owner"]
    geom = sheet_geom("lp", *binding["shape"])
    candidate = root/EVIDENCE/"jp21/candidate_r1/out"
    terrain_path = candidate/"TERRAIN.npy"
    front_path = candidate/"FRONT.npy"
    screening = frozen("fq21/measure_r1/out/MEASURES.json")
    exterior = pack(frozen("rc21/verify_r3/out/OUTSIDE.npz"))
    native = pack(frozen("rc21/bind_r1/out/NATIVE.npz"))
    sink_source = binding["sources"]["sinks"]
    sanctioned = np.load(pinned(root/sink_source["path"], sink_source["sha256"]),
                         mmap_mode="r", allow_pickle=False)
    if not terrain_path.is_file():
        if front_path.is_file():
            return assess_partial_front(root, front_path, chart, binding, exterior, native, scope,
                                        sanctioned, geom, screening)
        return dict(status="DIAGNOSTIC_HELD", whole_grid_verification_performed=False, passed=False,
                    scientific_acceptance=False, reason="No saved candidate terrain or western panel")

    generation = read(candidate/"GENERATION.json")
    terrain_sha = digest(terrain_path)
    terrain = np.load(terrain_path, mmap_mode="r", allow_pickle=False)
    if terrain.shape != baseline.shape or terrain.dtype != np.float64:
        return dict(status="DIAGNOSTIC_HELD", whole_grid_verification_performed=False, passed=False,
                    scientific_acceptance=False, terrain=dict(shape=list(terrain.shape), dtype=str(terrain.dtype),
                                                               file_sha256=terrain_sha),
                    reason="Expected full float64 D-57 candidate height chart")
    routing, ids, center_keys, route_status = readback_routes(
        terrain, chart["parent_halo_m"], binding, exterior, sanctioned, geom, owner)
    native_results = trace_native(native, binding, exterior, scope, ids, center_keys, route_status)
    fixed_result = fixed_report(terrain, baseline, fixed)
    d02 = front_sections(terrain, baseline, fixed, owner, geom, binding, root, screening)
    d02["local_producer_report"] = generation["d02"]
    front_cols = slice(0, d02["toe_chart_col"]+1)
    front_report = fixed_report(terrain[:, front_cols], baseline[:, front_cols], fixed[:, front_cols])
    d02["local_producer_report_consistent"] = bool(
        d02["width_m"] == generation["d02"]["width_m"] and
        d02["toe_chart_col"] == generation["d02"]["toe_col"] and
        [r["axis_chart_row"] for r in d02["candidate"]["profiles"]] == generation["d02"]["axis_rows"] and
        front_report["edited_cells"] + front_report["changed"] == generation["d02"]["changed"] and
        digest(front_path) == generation["d02"]["sha256"] == generation["front_sha256"])
    d02["fixed"] = front_report
    d09 = assess_plain(root, candidate, generation, terrain, baseline, fixed, owner, geom, binding)
    required = scope["required_candidate"]
    specific = required["specific_seam_to_restore"]
    restored = [r for r in native_results["current_seam"] if r["origin_yx"] == specific["donor_yx"] and
                r["candidate_terminal_yx"] == specific["native_target_yx"]]
    gates = dict(
        finite_candidate_heights=count_gate(int(np.isfinite(terrain).sum()), terrain.size),
        identical_fixed_heights=count_gate(fixed_result["bit_exact"], required["exact_fixed_chart_heights"]),
        all_cells_to_sanctioned_sinks=count_gate(routing["sanctioned_cells"], required["all_cells_to_sanctioned_sinks"]),
        unsanctioned_raw_sinks=count_gate(routing["unserved_sinks"], 0),
        unbound_exterior_targets=count_gate(routing["unresolved_exit_targets"], 0),
        unbound_outgoing_arcs=count_gate(routing["unbound_outgoing_arcs"], 0),
        nonterminal_cells=count_gate(routing["nonterminal_cells"], 0),
        current_c2_donors=count_gate(sum(row["passes"] for row in native_results["current_seam"]),
                                    required["native_c2_seam_donors_at_native_destination"]),
        historical_l8_donors=count_gate(sum(row["passes"] for row in native_results["historical_seam"]),
                                       required["historical_donors_at_native_c2_destination"]),
        restored_current_donor=count_gate(len(restored), 1),
        immutable_exceptions=count_gate(sum(row["passes"] for row in native_results["immutable_exceptions"]), 2),
        d55_witnesses=count_gate(sum(row["passes"] for row in native_results["witnesses"]), 2),
        native_center_comparisons=count_gate(native_results["native_centers"]["total"], 1950),
        d02_straight_section_assessments=count_gate(sum(
            len(row["measure"]) for row in d02["candidate"]["profiles"]), 4),
        d02_report_consistency=count_gate(int(d02["local_producer_report_consistent"]), 1),
        d09_registered_morphology=count_gate(d09["measures_passing"], 4),
        d09_local_constructor_drainage=count_gate(int(generation["d09"]["component_drainage_pass"] is True), 1),
        d09_exact_local_context=count_gate(d09["local_context"]["bit_exact"], d09["local_context"]["total"]),
        d09_report_consistency=count_gate(int(d09["local_producer_report_consistent"]), 1),
        d09_height_limits=count_gate(int(d09["height_limits"]["passed"]), 1),
        d09_bound_targets=count_gate(int(d09["targets_match_frozen_config"]), 1),
        pinned_exterior_steps_descend=count_gate(int(routing["pinned_exterior_steps_descend"]), 1),
        unchanged_outgoing_arcs=count_gate(int(routing["outgoing_arcs_same_as_input"]), 1),
        saved_terrain_file_identity=count_gate(int(terrain_sha == generation.get("terrain_sha256")), 1),
    )
    passed = all(gate["passed"] for gate in gates.values())
    return dict(
        status="DIAGNOSTIC_CONDITIONS_MET" if passed else "DIAGNOSTIC_HELD", passed=passed,
        whole_grid_verification_performed=True, scientific_acceptance=False,
        terrain=dict(shape=list(terrain.shape), dtype=str(terrain.dtype), file_sha256=terrain_sha),
        gates=gates, routing=routing, fixed=fixed_result, d02=d02, d09=d09, **native_results,
        limitations=[
            "The exterior uses the verified D-57 immutable 50 m continuation. The readback computes in-pilot receiver choices from the candidate and follows each boundary crossing or re-entry to its physical terminal.",
            "D02 sections use location and support fixed before seeing the candidate. The screening profiles and manufactured controls do not supply qualification thresholds.",
            "D09 morphology uses the actual producer support mask, frozen registered ranges and saved float64 levels. The comparison covers four descriptors.",
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        report = verify(args.root)
        (args.out/"VERIFY.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
