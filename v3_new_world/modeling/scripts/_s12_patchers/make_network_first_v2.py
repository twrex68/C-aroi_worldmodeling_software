"""Build the D-61 opt-in from the pinned attempt 25 constructor."""
from hashlib import sha256
from pathlib import Path

MODEL = Path(__file__).resolve().parents[4] / "ChatGPT/world_model"
SOURCE = MODEL / "network_first.py"
TARGET = MODEL / "network_first_v2.py"


def build():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != "2a7b25bad1462f4bf0f2d0e926a34b48d932c7f1ea930a1a4427cfa45b3630b0":
        raise ValueError("Unexpected frozen network constructor")
    changes = [
        ("texture_share=None):", "texture_share=None, pit_repair_parent_m=None):"),
        ("    Slope, slope spread and hillslope length", """    With pit_repair_parent_m, transport the shaped increments to the supplied native float64
    C2 parent and restore strict D8 drainage inside the translated limits. The returned height and
    bounds then use that same native datum. This pilot option requires a floors-follow surface
    without lowered authored trunks. The default keeps the historical float32 route.

    Slope, slope spread and hillslope length"""),
        ("    if follow or diffusion_m is not None or graded or texture_share is not None:", """    if pit_repair_parent_m is not None:
        from .pit_drainage import repair
        _require(follow and not trunks, 'Native C2 pit repair requires floors-follow terrain without authored trunks')
        height, lower, upper, native_repair = repair(
            pit_repair_parent_m, z0, height.reshape(shape), fixed, outlets, upper, lower, vectors, interior_minima)
        breached = native_repair['lowering_operations']
    elif follow or diffusion_m is not None or graded or texture_share is not None:"""),
        ("np.array_equal(height[fixed], z0[fixed])", "np.array_equal(height[fixed], (z0 if pit_repair_parent_m is None else pit_repair_parent_m)[fixed])"),
        ("    return height, stages, report", """    if pit_repair_parent_m is not None:
        _require(not minima.any(), 'Native C2 pit repair left a nonport minimum')
        report['native_pit_repair'] = native_repair
    return height, stages, report"""),
    ]
    for old, new in changes:
        if raw.count(old.encode()) != 1:
            raise ValueError("Ambiguous patch anchor: " + old)
        raw = raw.replace(old.encode(), new.encode())
    if TARGET.exists():
        if TARGET.read_bytes() != raw:
            raise ValueError("Existing v2 differs from its patch")
        return
    with TARGET.open("xb") as output:
        output.write(raw)


if __name__ == "__main__":
    build()
