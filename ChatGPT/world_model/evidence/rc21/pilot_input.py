"""D-57 pilot input and precision-preserving interface for the two float32 carvers."""
import hashlib
from pathlib import Path
import numpy as np


def load_chart(path, expected_sha256):
    path=Path(path)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=expected_sha256:
            raise ValueError("Pilot chart identity mismatch")
    with np.load(path,allow_pickle=False) as pack:
        parent=pack["parent_halo_m"][1:-1,1:-1]
        fixed=pack["fixed"]
        owner=pack["owner"]
    if parent.dtype!=np.float64 or fixed.dtype!=bool or parent.shape!=fixed.shape or owner.shape!=fixed.shape:
        raise ValueError("Invalid pilot control chart")
    if set(np.unique(owner))!={8,24} or not np.isfinite(parent).all():
        raise ValueError("Invalid pilot owners or elevations")
    return parent,fixed,owner


def apply_carver_delta(parent, shaped, fixed):
    """Preserve the C2 subcell datum while applying the existing producer's change in metres."""
    if parent.dtype!=np.float64 or shaped.dtype!=np.float32 or fixed.dtype!=bool:
        raise ValueError("Expected a float64 parent, float32 producer result and boolean control mask")
    if parent.shape!=shaped.shape or parent.shape!=fixed.shape:
        raise ValueError("Control shape mismatch")
    if not np.isfinite(parent).all() or not np.isfinite(shaped).all():
        raise ValueError("Nonfinite pilot terrain")
    producer_input=parent.astype(np.float32)
    if not np.array_equal(shaped[fixed],producer_input[fixed]):
        raise ValueError("Producer changed a fixed control")
    delta=shaped.astype(np.float64)-producer_input
    result=parent+delta
    # Preserve signed zeros and every unmodified parent bit on replay.
    np.copyto(result,parent,where=delta==0.)
    return result
