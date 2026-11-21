"""Build the D-59 opt-in front from the exact D-55 producer bytes."""
from pathlib import Path
from hashlib import sha256

SCRIPTS = Path(__file__).resolve().parents[1]
MODEL = SCRIPTS.parents[2] / "ChatGPT/world_model"
SOURCE = MODEL / "collision_front.py"
TARGET = MODEL / "collision_front_v2.py"
APPEND = '''

def carve_front_on_parent(parent_m, toe_distance_m, valley_distance_m, fixed, *,
                          width_m, wavelength_m, relief_m, enabled=False,
                          reference_receiver=None):
    """Apply the frozen front's metre increments to a float64 parent.

    An optional reference D8 forest limits the increment at a receiver to
    the smallest increment delivered from upstream. Every baseline descent
    retains its drop within float64 roundoff. A fixed donor hence preserves
    its entire original downhill path when the surrounding changes are raises.

    Indices address the local rectangle in row-major order. A value of -1
    designates a fixed externally verified exit or sanctioned sink. The caller
    provides the reference forest and owns its boundary and sink identities.
    """
    parent = np.asarray(parent_m)
    if parent.ndim != 2 or parent.dtype != np.float64 or not np.isfinite(parent).all():
        raise ValueError("Finite float64 parent required")
    if not enabled:
        return parent.copy()
    keep = np.asarray(fixed)
    base32 = parent.astype(np.float32)
    nominal = carve_front(base32, toe_distance_m, valley_distance_m, keep,
                          width_m=width_m, wavelength_m=wavelength_m,
                          relief_m=relief_m, enabled=True)
    increment = nominal.astype(np.float64) - base32
    result = np.ascontiguousarray(parent + increment)
    np.copyto(result, parent, where=increment == 0.)
    if reference_receiver is None:
        return result

    receiver = np.asarray(reference_receiver)
    if receiver.shape != parent.shape or not np.issubdtype(receiver.dtype, np.signedinteger):
        raise ValueError("Signed integer D8 receiver array required")
    receiver = receiver.ravel()
    if np.any(receiver < -1) or np.any(receiver >= parent.size):
        raise ValueError("Invalid D8 receiver index")
    linked = np.flatnonzero(receiver >= 0)
    target = receiver[linked]
    width = parent.shape[1]
    source_y, source_x = np.divmod(linked, width)
    target_y, target_x = np.divmod(target, width)
    base = parent.ravel()
    if (np.any(np.abs(source_y-target_y) > 1) or np.any(np.abs(source_x-target_x) > 1)
            or np.any(base[linked] <= base[target]) or not keep.ravel()[receiver < 0].all()):
        raise ValueError("Strict neighboring reference descent to fixed endpoints required")

    # Process donors before receivers. A reduced receiver becomes an upstream
    # constraint in turn. Never dig below the reference or raise a fixed cell.
    height = result.ravel()
    for donor in linked[np.argsort(base[linked], kind="stable")[::-1]]:
        dest = receiver[donor]
        allowed = base[dest] + (height[donor] - base[donor])
        if height[dest] > allowed:
            height[dest] = allowed
        if height[dest] >= height[donor]:
            height[dest] = np.nextafter(height[donor], -np.inf)
    if np.any(height < base) or not np.array_equal(result[keep].view(np.uint64), parent[keep].view(np.uint64)):
        raise ValueError("Front drainage limit violated reference heights")
    return result
'''


def build():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != "6909ba96cf1526424d186b1337a77639904a65460061a952c468fed70b3f45fb":
        raise ValueError("Frozen D-55 front changed")
    result = raw + APPEND.encode("utf8")
    if TARGET.exists():
        if TARGET.read_bytes() != result:
            raise ValueError("Existing front v2 differs from this patch")
        return
    with TARGET.open("xb") as stream:
        stream.write(result)


if __name__ == "__main__":
    build()
