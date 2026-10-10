"""Portable sparse-index and explicitly partial receiver-graph validation.

Receivers may jump to distant reservoir exits. Boundary-crossing window edges
remain unresolved; they never become invented outlets or an acyclicity proof.
"""
from array import array

from .contracts import ContractError, positive_int


def validate_sparse_indices(chunks, *, total_cells, expected_count, max_bitmap_bytes, max_index_bytes,
                            require_increasing=False):
    positive_int(total_cells, "total_cells")
    positive_int(max_bitmap_bytes, "max_bitmap_bytes")
    positive_int(max_index_bytes, "max_index_bytes")
    if type(expected_count) is not int or not 0 <= expected_count <= total_cells or type(require_increasing) is not bool:
        raise ContractError("indices: invalid count/order contract")
    if (total_cells + 7) // 8 > max_bitmap_bytes or expected_count * array("q").itemsize > max_index_bytes:
        raise ContractError("indices: uniqueness bitmap exceeds budget")
    seen, indices = bytearray((total_cells + 7) // 8), array("q")
    previous = -1
    for offset, values in chunks:
        if type(offset) is not int or offset != len(indices) or len(indices) + len(values) > expected_count:
            raise ContractError("indices: noncontiguous/excess stream")
        for value in values:
            if type(value) is not int or not 0 <= value < total_cells:
                raise ContractError("indices: noninteger/out-of-range index")
            byte, bit = value >> 3, 1 << (value & 7)
            if seen[byte] & bit:
                raise ContractError("indices: duplicate index")
            if require_increasing and value <= previous:
                raise ContractError("indices: expected increasing C-flat order")
            seen[byte] |= bit
            indices.append(value)
            previous = value
    if len(indices) != expected_count:
        raise ContractError("indices: incomplete stream")
    return indices


def validate_receiver_stream(chunks, domain, *, outside_sentinel, sea_sentinel,
                             terminal_sentinel, selected_cells, max_selected_cells):
    """Validate every edge against the exact supplied domain; retain bounded edges.

    Negative sentinels are explicit and distinct. Returns diagnostics even for
    bad data; malformed/truncated streams refuse. Domain must be canonical bytes.
    """
    positive_int(max_selected_cells, "max_selected_cells")
    sentinels = (outside_sentinel, sea_sentinel, terminal_sentinel)
    if any(type(v) is not int or v >= 0 for v in sentinels) or len(set(sentinels)) != 3:
        raise ContractError("receivers: three distinct negative sentinels required")
    if not isinstance(domain, (bytes, bytearray)) or not domain or any(v not in (0, 1) for v in domain):
        raise ContractError("receivers: canonical full domain bytes required")
    total = len(domain)
    if not isinstance(selected_cells, (list, tuple, set, frozenset)) or len(selected_cells) > max_selected_cells:
        raise ContractError("receivers: bounded selected-cell collection required")
    selected = set(selected_cells)
    if len(selected) > max_selected_cells or any(type(v) is not int or not 0 <= v < total for v in selected):
        raise ContractError("receivers: selected edge budget/range invalid")
    counts = {k: 0 for k in ("outside", "sea", "terminal", "edges", "invalid_outside", "invalid_inside",
                            "out_of_range", "target_outside_domain", "self_loops")}
    saved, next_offset = {}, 0
    examples = []
    for offset, values in chunks:
        if type(offset) is not int or offset != next_offset or offset + len(values) > total:
            raise ContractError("receivers: noncontiguous/excess stream")
        for j, target in enumerate(values):
            i = offset + j
            if type(target) is not int:
                raise ContractError("receivers: integer indices required")
            if i in selected:
                saved[i] = target
            error = None
            if not domain[i]:
                counts["outside"] += 1
                if target != outside_sentinel:
                    error = "invalid_outside"
            elif target == sea_sentinel:
                counts["sea"] += 1
            elif target == terminal_sentinel:
                counts["terminal"] += 1
            elif target < 0:
                error = "invalid_inside"
            elif target >= total:
                error = "out_of_range"
            elif not domain[target]:
                error = "target_outside_domain"
            else:
                counts["edges"] += 1
                if target == i:
                    error = "self_loops"
            if error:
                counts[error] += 1
                if len(examples) < 16:
                    examples.append({"cell": i, "receiver": target, "error": error})
        next_offset += len(values)
    if next_offset != total or len(saved) != len(selected):
        raise ContractError("receivers: incomplete stream")
    errors = sum(counts[k] for k in ("invalid_outside", "invalid_inside", "out_of_range", "target_outside_domain", "self_loops"))
    return {"passed": errors == 0, "counts": counts, "error_examples": examples,
            "global_acyclicity_verified": False}, saved


def analyze_subgraph(receivers, domain, *, sea_sentinel, terminal_sentinel, max_nodes):
    """Classify paths entirely within supplied nodes, leaving all exits unresolved."""
    positive_int(max_nodes, "max_nodes")
    if not isinstance(receivers, dict) or len(receivers) > max_nodes or not isinstance(domain, (bytes, bytearray)):
        raise ContractError("graph: explicit bounded node dictionary/domain required")
    if type(sea_sentinel) is not int or type(terminal_sentinel) is not int or sea_sentinel >= 0 or terminal_sentinel >= 0 or sea_sentinel == terminal_sentinel:
        raise ContractError("graph: distinct negative endpoints required")
    for i, target in receivers.items():
        if type(i) is not int or not 0 <= i < len(domain) or type(target) is not int or not 0 <= domain[i] <= 1:
            raise ContractError("graph: invalid node/edge")
        if domain[i] and (target < 0 and target not in (sea_sentinel, terminal_sentinel)
                          or target >= len(domain) or target >= 0 and not domain[target]):
            raise ContractError("graph: invalid domain edge")
    states, cycles = {}, []
    nodes = {i for i in receivers if domain[i]}
    for start in sorted(nodes):
        if start in states:
            continue
        path, positions, current = [], {}, start
        while current in nodes and current not in states and current not in positions:
            positions[current] = len(path)
            path.append(current)
            current = receivers[current]
        if current in positions:
            cycle = path[positions[current]:]
            minimum = cycle.index(min(cycle))
            cycles.append(cycle[minimum:] + cycle[:minimum])
            state = "cycle"
        elif current in states:
            state = states[current]
        elif current == sea_sentinel:
            state = "sea"
        elif current == terminal_sentinel:
            state = "terminal"
        else:
            state = "unresolved_boundary"
        states.update((i, state) for i in path)
    counts = {kind: sum(v == kind for v in states.values()) for kind in ("sea", "terminal", "cycle", "unresolved_boundary")}
    return {"nodes": len(nodes), "path_resolution_counts": counts, "cycles": sorted(cycles),
            "internal_cycle_free": not cycles, "complete_path_closure": counts["unresolved_boundary"] == 0,
            "global_acyclicity_verified": False}
