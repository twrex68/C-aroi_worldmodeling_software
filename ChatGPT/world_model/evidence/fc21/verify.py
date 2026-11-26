"""Independently read saved D02 fixtures against the pinned C2 continuation."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np

import cearoi_metric_v1 as metric
import cearoi_s12_sheet_geom_v3 as geometry


EVIDENCE = Path("ChatGPT/world_model/evidence")
PREFLIGHT_SHA256 = "1d1a53d8b445c7c3d9ab539bf85d20221d496a07e8be4de115ab9e509661c1e2"
D8 = tuple((y, x) for y in (-1, 0, 1) for x in (-1, 0, 1) if y or x)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pack(path):
    with np.load(path, allow_pickle=False) as arrays:
        return {key: arrays[key] for key in arrays.files}


def walk(receiver, origin):
    path = [int(origin)]
    while (nxt := int(receiver[path[-1]])) != path[-1]:
        if len(path) >= receiver.size:
            raise ValueError("Raw strict-descent receiver cycle")
        path.append(nxt)
    return path


def first_change(left, right):
    for index, (a, b) in enumerate(zip(left, right)):
        if a != b:
            return index
    if len(left) != len(right):
        return min(len(left), len(right))
    return None


def resolve_terminals(receiver):
    terminal = receiver
    for _ in range(receiver.size.bit_length()):
        following = terminal[terminal]
        if np.array_equal(following, terminal):
            return terminal
        terminal = following
    raise ValueError("No fixed point in independently recomputed raw receiver graph")


class Readback:
    def __init__(self, bound, native, chart, exterior, parent_path, sink_path, scope):
        self.bound = bound
        self.native = native
        self.chart = chart
        self.exterior = exterior
        self.scope = scope
        self.graph = dict(bound["graph"])
        self.geom = geometry.sheet_geom("lp", *bound["shape"])
        self.parent = np.load(parent_path, mmap_mode="r", allow_pickle=False)
        self.sinks = np.load(sink_path, mmap_mode="r", allow_pickle=False)
        self.source_width = self.parent.shape[1]
        assert self.parent.shape == self.sinks.shape == tuple(bound["shape"])
        self.sy, self.sx = bound["subdivisions"]
        self.y0, _, self.x0, _ = bound["window"]
        self.ymin, self.xmin = map(int, exterior["native_origin"])
        self.context_h, self.context_w = map(int, exterior["full_shape"])
        self.cy = (self.y0 - self.ymin) * self.sy
        self.cx = (self.x0 - self.xmin) * self.sx
        self.base = chart["parent_halo_m"]
        self.h, self.w = chart["fixed"].shape
        self.split = int(np.flatnonzero(chart["owner"][0] == 24)[0])
        assert self.split == 390
        assert np.all(chart["owner"][:, :self.split] == 8)
        assert np.all(chart["owner"][:, self.split:] == 24)
        self.center_ids = self.chart_indices((0, self.h, 0, self.w))[self.sy//2::self.sy, self.sx//2::self.sx]
        outside = exterior["node"]
        target = exterior["receiver"]
        assert np.all((outside == target) | (exterior["height_m"] > exterior["receiver_height_m"]))
        self.known = np.zeros(self.context_h * self.context_w, dtype=bool)
        self.known[outside] = True
        self.known[self.chart_indices((0, self.h, 0, self.w))] = True
        self.baseline = np.arange(self.known.size, dtype=np.int32)
        self.baseline[outside] = target
        self.set_local(self.baseline, self.base, (0, self.h, 0, self.w))
        origin = self.chart_indices((0, self.h, 0, self.w))
        destinations = self.baseline[origin]
        next_y, next_x = np.divmod(destinations, self.context_w)
        exits = ((next_y < self.cy) | (next_y >= self.cy + self.h) |
                 (next_x < self.cx) | (next_x >= self.cx + self.w))
        np.testing.assert_array_equal(origin[exits], exterior["outgoing"])
        np.testing.assert_array_equal(destinations[exits], exterior["outgoing_next"])
        np.testing.assert_array_equal(resolve_terminals(self.baseline)[origin], exterior["sink_for_crop"])
        np.testing.assert_array_equal(self.base[1:-1, 1:-1][self.sy//2::self.sy, self.sx//2::self.sx],
                                      self.native["parent_m"])
        np.testing.assert_array_equal(self.parent[self.y0:self.y0+self.center_ids.shape[0],
                                                   self.x0:self.x0+self.center_ids.shape[1]],
                                      self.native["parent_m"])

    def chart_indices(self, bounds):
        y0, y1, x0, x1 = bounds
        return ((np.arange(y0, y1, dtype=np.int32)[:, None] + self.cy) * self.context_w +
                np.arange(x0, x1, dtype=np.int32)[None, :] + self.cx)

    def set_local(self, receiver, halo, bounds):
        """Recompute physical steepest strict D8 with deterministic offset ties."""
        y0, y1, x0, x1 = bounds
        native_x = self.xmin + (np.arange(self.cx+x0, self.cx+x1)[None, :] - self.sx//2) / self.sx
        for a in range(y0, y1, 64):
            b = min(a + 64, y1)
            native_y = self.ymin + (np.arange(self.cy+a, self.cy+b)[:, None] - self.sy//2) / self.sy
            lat, lon = self.geom.latlon(native_y, native_x)
            center = halo[a+1:b+1, x0+1:x1+1]
            best_rate = np.zeros(center.shape)
            choice = self.chart_indices((a, b, x0, x1))
            start = choice.copy()
            for dy, dx in D8:
                nlat, nlon = self.geom.latlon(native_y + dy/self.sy, native_x + dx/self.sx)
                rate = (center - halo[a+1+dy:b+1+dy, x0+1+dx:x1+1+dx]) / metric.gc_km(lat, lon, nlat, nlon)
                take = rate > best_rate
                best_rate[take] = rate[take]
                choice[take] = start[take] + dy*self.context_w + dx
            receiver[start] = choice

    def point(self, identifier):
        y, x = divmod(int(identifier), self.context_w)
        center = y % self.sy == self.sy//2 and x % self.sx == self.sx//2
        native = [self.ymin + y//self.sy, self.xmin + x//self.sx]
        cy, cx = y - self.cy, x - self.cx
        if 0 <= cy < self.h and 0 <= cx < self.w:
            district = "D02" if cx < self.split else "D09"
        else:
            district = "exterior"
        return dict(chart_yx=[cy, cx], context_yx=[y, x], native_footprint_yx=native,
                    exact_native_center=center, district=district)

    def sink_info(self, identifier):
        detail = self.point(identifier)
        is_known = bool(self.known[identifier])
        detail["status"] = (
            "sanctioned_sink" if is_known and detail["exact_native_center"] and
            self.sinks[tuple(detail["native_footprint_yx"])] else
            "unintended_sink" if is_known else "unbound_exterior"
        )
        return detail

    def native_id(self, coords):
        return int(coords[0] * self.source_width + coords[1])

    def native_path(self, start):
        nodes = [start]
        while (nxt := self.graph[nodes[-1]]) >= 0:
            nodes.append(nxt)
        return nodes

    def fine_center(self, native_id):
        y, x = divmod(int(native_id), self.source_width)
        return ((y-self.ymin)*self.sy+self.sy//2)*self.context_w+(x-self.xmin)*self.sx+self.sx//2

    def native_digital_path(self, nodes):
        steps = [self.fine_center(nodes[0])]
        for a, b in zip(nodes, nodes[1:]):
            ay, ax = divmod(a, self.source_width)
            by, bx = divmod(b, self.source_width)
            dy, dx = (by-ay)*self.sy, (bx-ax)*self.sx
            count = max(abs(dy), abs(dx))
            origin = self.fine_center(a)
            for step in range(1, count + 1):
                steps.append(origin + round(step*dy/count)*self.context_w + round(step*dx/count))
        return steps

    def crossing(self, nodes):
        """First exact fine inter-district arc within the registered contact."""
        for a, b in zip(nodes, nodes[1:]):
            ay, ax = divmod(a, self.context_w)
            by, bx = divmod(b, self.context_w)
            if (self.cy <= ay < self.cy+self.h and self.cy <= by < self.cy+self.h and
                    {ax, bx} == {self.cx+self.split-1, self.cx+self.split}):
                return a, b
        return None

    def native_contact(self, nodes):
        """First exact native edge across the contact in the pinned graph."""
        seam_x = self.x0 + self.split//self.sx
        y_end = self.y0 + self.h//self.sy
        for a, b in zip(nodes, nodes[1:]):
            ay, ax = divmod(a, self.source_width)
            by, bx = divmod(b, self.source_width)
            if self.y0 <= ay < y_end and self.y0 <= by < y_end and {ax, bx} == {seam_x-1, seam_x}:
                return [list(divmod(a, self.source_width)), list(divmod(b, self.source_width))]
        return None

    def describe_arc(self, arc):
        if arc is None:
            return None
        return [self.point(cell) for cell in arc]

    def departure(self, expected, actual):
        idx = first_change(expected, actual)
        if idx is None:
            return None
        return dict(
            last_shared=self.point(actual[idx-1]) if idx else None,
            expected_next=self.point(expected[idx]) if idx < len(expected) else None,
            actual_next=self.point(actual[idx]) if idx < len(actual) else None,
        )

    def donor(self, receiver, origin, target, *, lineage=None, fine=None):
        native = self.native_path(origin)
        digital = self.native_digital_path(native)
        start = self.fine_center(origin)
        baseline = walk(self.baseline, start)
        actual = walk(receiver, start)
        native_arc = self.native_contact(native)
        digital_arc, baseline_arc, actual_arc = map(self.crossing, (digital, baseline, actual))
        terminal = self.sink_info(actual[-1])
        fine_terminal = self.sink_info(baseline[-1])
        expected = list(divmod(target, self.source_width))
        requirement = expected if fine is None else fine
        return dict(
            donor_yx=list(divmod(origin, self.source_width)),
            l8_port=lineage,
            native_terminal_yx=expected,
            required_terminal_yx=requirement,
            fine_input_terminal=fine_terminal,
            fixture_terminal=terminal,
            terminal_pass=terminal["status"] == "sanctioned_sink" and terminal["native_footprint_yx"] == requirement,
            fine_input_terminal_retained=actual[-1] == baseline[-1],
            native_c2_first_contact_arc=native_arc,
            native_c2_first_contact_arc_on_digital_spine=self.describe_arc(digital_arc),
            fine_input_first_contact_arc=self.describe_arc(baseline_arc),
            fixture_first_contact_arc=self.describe_arc(actual_arc),
            same_first_contact_arc_as_fine_input=actual_arc == baseline_arc,
            same_first_contact_arc_as_native_digital_spine=actual_arc == digital_arc,
            fixture_contact_footprint_matches_native_arc=(
                None if actual_arc is None or native_arc is None else
                [self.point(cell)["native_footprint_yx"] for cell in actual_arc] == native_arc
            ),
            first_route_departure_from_fine_input=self.departure(baseline, actual),
            fine_input_path_cells=len(baseline),
            fixture_path_cells=len(actual),
        )

    def prescribed_trace(self, receiver):
        special = self.scope["required_candidate"]["specific_seam_to_restore"]
        origin = self.native_id(special["donor_yx"])
        expected = self.native_id(special["native_target_yx"])
        native = self.native_path(origin)
        assert native[-1] == expected
        for a, b in zip(native, native[1:]):
            y, x = divmod(a, self.source_width)
            lat, lon = self.geom.latlon(y, x)
            rates = []
            for dy, dx in D8:
                other_lat, other_lon = self.geom.latlon(y+dy, x+dx)
                rates.append((float(self.parent[y, x])-float(self.parent[y+dy, x+dx])) /
                             metric.gc_km(lat, lon, other_lat, other_lon))
            dy, dx = D8[int(np.argmax(rates))]
            assert max(rates) > 0 and (y+dy)*self.source_width+x+dx == b
        digital = self.native_digital_path(native)
        fine, actual = (walk(graph, self.fine_center(origin)) for graph in (self.baseline, receiver))
        assert self.sink_info(fine[-1])["native_footprint_yx"] == special["fine_input_sink_yx"]
        shared = set(digital)
        last_common = max(i for i, cell in enumerate(fine) if cell in shared)
        fine_arc = self.crossing(fine)
        fine_cross_index = fine.index(fine_arc[0]) if fine_arc else None
        native_centers_reached = [node for node in native if self.fine_center(node) in fine]
        return dict(
            obligation=self.donor(receiver, origin, expected),
            native_path_verified_against_original_physical_d8=True,
            native_path_yx=[list(divmod(cell, self.source_width)) for cell in native],
            fine_input_exact_native_path_centers_reached=[list(divmod(cell, self.source_width)) for cell in native_centers_reached],
            fine_input_first_departure_from_native_digital_spine=self.departure(digital, fine),
            fixture_first_departure_from_native_digital_spine=self.departure(digital, actual),
            fine_input_last_shared_node_with_native_digital_spine=self.point(fine[last_common]),
            fine_input_next_after_last_shared_node=self.point(fine[last_common+1]) if last_common+1 < len(fine) else None,
            fine_input_last_shared_index_is_at_or_after_seam=(
                None if fine_cross_index is None else last_common >= fine_cross_index
            ),
            fine_input_at_native_first_receiver=self.sink_info(walk(self.baseline, self.fine_center(native[1]))[-1]),
            fixture_at_native_first_receiver=self.sink_info(walk(receiver, self.fine_center(native[1]))[-1]),
            fine_input_path=[self.point(cell) for cell in fine],
            fixture_path=[self.point(cell) for cell in actual],
            interpretation=(
                "The first divergence compares sample arcs with the native edge's chart rasterization. "
                "The last shared node identifies the final departure from that reference on the fine path. "
                "A matching seam arc and a subsequent plain departure do not demonstrate a D02-only restoration."
            ),
        )

    def obligations(self, receiver):
        targets = {int(a): int(b) for a, b in zip(self.native["native_ids"].flat, self.native["terminal"].flat)}
        current = [self.donor(receiver, row["from_id"], targets[row["from_id"]]) for row in self.bound["seam"]]
        history = [self.donor(receiver, row["donor"], row["c2_terminal"], lineage=row["l8_port"])
                   for row in self.bound["lineage"]]
        witnesses = [self.donor(receiver, row["c2_trace"][0], self.native_id(row["c2_end_yx"]), lineage=row["l8_port"])
                     for row in self.bound["witnesses"]]
        exceptions = [self.donor(receiver, self.native_id(row["donor_yx"]), self.native_id(row["native_yx"]),
                                 fine=row["fine_yx"])
                      for row in self.scope["proposed_off_seam_policy"]["immutable_refined_bindings"]]
        assert (len(current), len(history), len(witnesses), len(exceptions)) == (60, 62, 2, 2)
        return dict(current_c2=current, historical_l8=history, d55_witnesses=witnesses, perimeter_exceptions=exceptions)

    def fixture(self, path, archive, bounds, prototype):
        y0, y1, x0, x1 = bounds
        assert 0 <= y0 < y1 <= self.h and 0 <= x0 < x1 <= self.split
        region = np.s_[y0:y1, x0:x1]
        height = archive["height"]
        assert height.dtype == np.float64 and height.shape == (y1-y0, x1-x0) and np.isfinite(height).all()
        before = self.base[1:-1, 1:-1][region]
        primary = self.chart["fixed"][region]
        ring = np.zeros(height.shape, dtype=bool)
        ring[[0, -1], :] = True
        ring[:, [0, -1]] = True
        same = height.view(np.uint64) == before.view(np.uint64)
        editable = ~(ring | primary)
        original_delta = prototype[region] - before
        fixture_delta = height - before
        original_uplift = original_delta[editable] > 0
        retained_uplift = fixture_delta[editable][original_uplift]
        halo = self.base.copy()
        halo[1:-1, 1:-1][region] = height
        receiver = self.baseline.copy()
        expanded = (max(y0-1, 0), min(y1+1, self.h), max(x0-1, 0), min(x1+1, self.w))
        self.set_local(receiver, halo, expanded)
        origins = self.chart_indices(bounds)
        next_cell = receiver[origins]
        route_changed = next_cell != self.baseline[origins]
        raw_sinks = origins[next_cell == origins]
        terminal = resolve_terminals(receiver)
        sink_keys, contributing = np.unique(terminal[origins], return_counts=True)
        sinks = [dict(self.sink_info(cell), fixture_contributors=int(count)) for cell, count in zip(sink_keys, contributing)]
        terminal_counts = Counter()
        for row in sinks:
            terminal_counts[row["status"]] += row["fixture_contributors"]
        local_sinks = [self.sink_info(cell) for cell in raw_sinks]
        all_obligations = self.obligations(receiver)
        prescribed = self.prescribed_trace(receiver)
        counts = {
            name: dict(
                total=len(rows),
                terminal_passes=sum(row["terminal_pass"] for row in rows),
                same_fine_first_contact_arc=sum(row["same_first_contact_arc_as_fine_input"] for row in rows),
                same_native_digital_first_contact_arc=sum(row["same_first_contact_arc_as_native_digital_spine"] for row in rows),
                retained_present_fine_contact_arcs=sum(
                    row["fine_input_first_contact_arc"] is not None and row["same_first_contact_arc_as_fine_input"]
                    for row in rows
                ),
                retained_present_native_digital_contact_arcs=sum(
                    row["native_c2_first_contact_arc_on_digital_spine"] is not None and
                    row["same_first_contact_arc_as_native_digital_spine"] for row in rows
                ),
                native_contact_arcs_present=sum(row["native_c2_first_contact_arc"] is not None for row in rows),
                fine_input_contact_arcs_present=sum(row["fine_input_first_contact_arc"] is not None for row in rows),
                fixture_contact_arcs_present=sum(row["fixture_first_contact_arc"] is not None for row in rows),
            )
            for name, rows in all_obligations.items()
        }
        perimeter_untouched = not (
            (y0 == 0 and not same[0, :].all()) or (y1 == self.h and not same[-1, :].all()) or
            (x0 == 0 and not same[:, 0].all()) or (x1 == self.w and not same[:, -1].all())
        )
        gates = dict(
            primary_fixed_bit_exact=bool(same[primary].all()),
            outer_ring_bit_exact=bool(same[ring].all()),
            exterior_boundary_condition_intact=perimeter_untouched,
            zero_local_unintended_sinks=sum(row["status"] == "unintended_sink" for row in local_sinks) == 0,
            all_fixture_cells_reach_sanctioned_sinks=terminal_counts["sanctioned_sink"] == height.size and perimeter_untouched,
            historical_l8_sink_identities=counts["historical_l8"]["terminal_passes"] == 62 and perimeter_untouched,
            current_c2_sink_identities=counts["current_c2"]["terminal_passes"] == 60 and perimeter_untouched,
            witnesses=counts["d55_witnesses"]["terminal_passes"] == 2 and perimeter_untouched,
            exceptions=counts["perimeter_exceptions"]["terminal_passes"] == 2 and perimeter_untouched,
            prescribed_donor_sink_restored=prescribed["obligation"]["terminal_pass"] and perimeter_untouched,
        )
        return {
            "file": path.name, "sha256": sha(path), "bounds": bounds, "cells": height.size,
            "changed_height_cells": int(np.count_nonzero(~same)),
            "primary_fixed_cells": int(primary.sum()), "outer_ring_cells": int(ring.sum()),
            "primary_fixed_mismatches": int(np.count_nonzero(primary & ~same)),
            "outer_ring_mismatches": int(np.count_nonzero(ring & ~same)),
            "changed_raw_receivers_in_window": int(route_changed.sum()),
            "retained_uplift": {
                "editable_cells": int(editable.sum()),
                "attempt24_positive_cells_on_same_editable_support": int(original_uplift.sum()),
                "fixture_positive_cells_on_same_editable_support": int(np.count_nonzero(fixture_delta[editable] > 0)),
                "original_positive_cells_still_above_c2": int(np.count_nonzero(retained_uplift > 0)),
                "attempt24_mean_delta_m": float(original_delta[editable].mean()),
                "fixture_mean_delta_m": float(fixture_delta[editable].mean()),
                "attempt24_peak_delta_m": float(original_delta[editable].max()),
                "fixture_peak_delta_m": float(fixture_delta[editable].max()),
                "fixture_editable_delta_p50_p90_p99_m": np.quantile(fixture_delta[editable], [.5, .9, .99]).tolist(),
            },
            "local_raw_sinks": local_sinks, "full_terminal_counts": dict(terminal_counts),
            "full_terminal_roster": sinks, "obligation_summary": counts, "obligations": all_obligations,
            "prescribed_donor": prescribed, "gates": gates, "all_listed_gates_pass": all(gates.values()),
        }


def main(root, out):
    evidence = root / EVIDENCE
    preflight = evidence / "jp21/PREFLIGHT.json"
    assert sha(preflight) == PREFLIGHT_SHA256
    pre = read(preflight)
    inputs = {preflight.relative_to(root).as_posix(): PREFLIGHT_SHA256}

    def pinned(rel, expected=None):
        expected = pre["pinned"][rel] if expected is None else expected
        path = root / rel
        observed = sha(path)
        assert observed == expected, rel
        inputs[rel] = observed
        return path

    names = {
        key: f"{EVIDENCE.as_posix()}/rc21/{suffix}" for key, suffix in {
            "binding": "bind_r1/out/C2.json", "native": "bind_r1/out/NATIVE.npz",
            "chart_json": "chart_r2/out/CHART.json", "chart": "chart_r2/out/CHART.npz",
            "ext_json": "verify_r3/out/EXTERIOR.json", "ext": "verify_r3/out/OUTSIDE.npz",
            "scope": "APPROVAL_SCOPE.json",
        }.items()
    }
    for module in (metric, geometry):
        matching = f"v3_new_world/modeling/scripts/{Path(module.__file__).name}"
        assert sha(Path(module.__file__)) == sha(pinned(matching))
    binding = read(pinned(names["binding"]))
    sinks = binding["sources"]["sinks"]
    parent = binding["sources"]["parent"]
    assert sinks["sha256"] == pre["pinned"][sinks["path"]] and parent["sha256"] == pre["pinned"][parent["path"]]
    chart_meta = read(pinned(names["chart_json"]))
    ext_meta = read(pinned(names["ext_json"]))
    assert chart_meta["chart_sha256"] == pre["pinned"][names["chart"]]
    assert ext_meta["sha256"] == pre["pinned"][names["ext"]]
    assert binding["native_sha256"] == pre["pinned"][names["native"]]
    readback = Readback(
        binding, pack(pinned(names["native"])), pack(pinned(names["chart"])), pack(pinned(names["ext"])),
        pinned(parent["path"]), pinned(sinks["path"]), read(pinned(names["scope"])),
    )
    assert readback.split == pre["plain_first_col"]
    pilot_control = read(evidence/"jp21/CONTROL.json")
    receipt = read(evidence/"jp21/candidate_r1/out/FRONT.json")
    prototype_name = f"{EVIDENCE.as_posix()}/jp21/candidate_r1/out/FRONT.npy"
    prototype = np.load(pinned(prototype_name, receipt["sha256"]), mmap_mode="r", allow_pickle=False)
    assert pilot_control["attempts_started"] == 1
    assert prototype.shape == (readback.h, readback.split) and prototype.dtype == np.float64
    fixtures = evidence/"fc21/fixtures_r1/out"
    manifest_path = fixtures/"WINDOWS.json"
    inputs[manifest_path.relative_to(root).as_posix()] = sha(manifest_path)
    manifest = read(manifest_path)
    expected_bounds = {"all_seam": [0, 2925, 312, 390], "largest_basin": [289, 610, 0, 390]}
    assert len(manifest["cases"]) == 2
    assert {case["name"]: case["bounds"] for case in manifest["cases"]} == expected_bounds
    records = {}
    for case in manifest["cases"]:
        filename = case["file"]
        assert Path(filename).name == filename and filename.endswith(".npz")
        path = pinned((fixtures/filename).relative_to(root).as_posix(), case["sha256"])
        archive = pack(path)
        assert archive["bounds"].dtype == np.int64 and archive["bounds"].tolist() == case["bounds"]
        records[case["name"]] = readback.fixture(path, archive, case["bounds"], prototype)
    assert read(evidence/"fc21/CONTROL.json")["attempts_started"] == 0
    result = dict(
        schema="fc21-independent-d02-fixture-readback-v1",
        inputs=inputs, cases=records, candidate_attempts_started=0,
        complete_join_evaluated=False, scientific_acceptance=False,
        boundary_condition=(
            "Each case is read separately with its saved D02 window as the sole change to the pinned uncarved "
            "C2 chart. D09, all chart cells outside that window, and the previously verified exterior "
            "continuations are C2. A strict geodesic D8 calculation recomputes the whole fine input and each "
            "saved window plus its geometric neighbor ring. All selected paths follow that recomputed graph."
        ),
        contact_arc_comparisons=(
            "The native C2 first contact edge, its chart digital-spine crossing, the fine-input raw crossing, "
            "and the fixture raw crossing are reported separately. The native footprint comparison maps each "
            "fine arc endpoint to its containing native cell. Equality of two absent arcs is retained in the "
            "overall counts and excluded from retained-present counts. Fidelity is separate from the sink gates."
        ),
    )
    (out/"VERIFY.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    main(args.root, args.out)
