"""Geographic drainage handoff for experimental terrain. No raster edits."""
import numpy as np

UNRESOLVED, EDGE, TRAP, CHANGED, ACCEPTED = range(5)

def audit_handoff(source, routed):
    """Keep unresolved and changed stations out of connected runoff totals."""
    if source.shape != routed.shape or (source < 0).any() or (routed < 0).any():
        raise ValueError("invalid station coverage")
    status = np.select(
        [source == 0, (source == 9) | (routed == 9), routed == 0, source != routed],
        [UNRESOLVED, EDGE, TRAP, CHANGED], default=ACCEPTED).astype(np.uint8)
    return status, np.where(status == ACCEPTED, routed, -1)

def assign_channels(q, target, cells, outlet):
    """Return independently owned graph-routing arrays. The local mesh stays intact."""
    if cells.shape != outlet.shape or np.any((outlet <= 0) | (outlet == 9)):
        raise ValueError("unknown downstream connection")
    if np.any((cells < 0) | (cells >= len(q))) or np.any(target[cells] != 0):
        raise ValueError("invalid contact or collision with protected receiver")
    if not np.all(np.diff(cells) > 0):
        raise ValueError("duplicate or unordered contacts")
    links, labels = q.copy(), target.copy()
    links[cells] = cells
    labels[cells] = outlet
    return links, labels

def partition(incoming, shares):
    weights=np.array(shares, dtype=float)
    if not np.isfinite(incoming) or incoming<0 or np.any(weights<=0) or not np.isclose(weights.sum(),1.,atol=1e-12,rtol=0):
        raise ValueError("invalid fork")
    return weights*incoming
