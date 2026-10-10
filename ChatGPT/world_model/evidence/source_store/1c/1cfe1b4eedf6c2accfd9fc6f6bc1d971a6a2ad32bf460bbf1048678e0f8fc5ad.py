"""Compact complete functional-graph validation with constant-size path storage.

One receiver per cell; negative values are endpoints, not array indices. The
caller separately verifies domain/sentinel semantics. No recursive DFS or
per-path list may grow with graph depth. Storage budgets are explicit.
"""
from array import array

from .contracts import ContractError, positive_int


def compact_receivers(chunks, *, total_cells, endpoint_sentinels, max_receiver_bytes):
    positive_int(total_cells,"total_cells")
    positive_int(max_receiver_bytes,"max_receiver_bytes")
    if total_cells > 2**31-1 or array("i").itemsize != 4 or total_cells*4 > max_receiver_bytes:
        raise ContractError("cycles: compact int32 receiver storage exceeds range/budget")
    if not isinstance(endpoint_sentinels,tuple) or not endpoint_sentinels or any(type(v) is not int or not -2**31 <= v < 0 for v in endpoint_sentinels):
        raise ContractError("cycles: explicit negative int32 sentinels required")
    endpoints = set(endpoint_sentinels)
    values = array("i",[0])*total_cells
    next_offset = 0
    for offset, block in chunks:
        if type(offset) is not int or offset != next_offset or offset+len(block)>total_cells:
            raise ContractError("cycles: noncontiguous/excess stream")
        if any(type(v) is not int or not (v in endpoints or 0<=v<total_cells) for v in block):
            raise ContractError("cycles: invalid receiver value")
        values[offset:offset+len(block)] = array("i",block)
        next_offset += len(block)
    if next_offset != total_cells:
        raise ContractError("cycles: incomplete receiver stream")
    return values


def check_global_cycles(receivers, *, max_state_bytes, max_cycle_examples):
    positive_int(max_state_bytes,"max_state_bytes")
    positive_int(max_cycle_examples,"max_cycle_examples")
    if not isinstance(receivers,array) or receivers.typecode != "i" or receivers.itemsize != 4 or not receivers:
        raise ContractError("cycles: nonempty compact int32 array required")
    total = len(receivers)
    if total > max_state_bytes or max_cycle_examples > 128 or max(receivers) >= total:
        raise ContractError("cycles: state/example/range budget invalid")
    state = bytearray(total)
    cycle_count, cyclic_nodes, finished = 0,0,0
    examples = []
    for start in range(total):
        if state[start] == 2:
            continue
        if receivers[start] < 0:
            state[start] = 2
            finished += 1
            continue
        current = start
        while current >= 0 and state[current] == 0:
            state[current] = 1
            current = receivers[current]
        if current >= 0 and state[current] == 1:
            length, node, minimum = 1,receivers[current],current
            while node != current:
                length += 1
                minimum = min(minimum,node)
                node = receivers[node]
            cyclic_nodes += length
            cycle_count += 1
            if len(examples)<max_cycle_examples:
                node, prefix = minimum,[]
                for _ in range(min(length,32)):
                    prefix.append(node)
                    node = receivers[node]
                examples.append({"representative":minimum,"length":length,"first_nodes":prefix,"truncated":length>32})
        current = start
        while current >= 0 and state[current] == 1:
            state[current] = 2
            finished += 1
            current = receivers[current]
    if finished != total:
        raise ContractError("cycles: traversal did not finish all cells")
    return {"passed":cycle_count==0,"global_acyclicity_verified":cycle_count==0,"total_cells":total,
            "visited_cells":finished,"cycle_components":cycle_count,"cyclic_nodes":cyclic_nodes,"examples":examples,
            "receiver_storage_bytes":total*4,"state_storage_bytes":total,"path_storage":"constant; examples capped to 32 nodes each"}
