"""Parent-pinned H7 v3 window-support guard; no terrain or profile-math edit.

REUSE CHECK: the installed saved-file H7 v2 already measures depth and calls
the unchanged H13 exterior helper. Extend that same assessor line to mark
incomplete 20 km collars; keep every other measurement and source contract.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "c1_s13_lone_h7_v2.py"
TARGET = HERE / "c1_s13_lone_h7_v3.py"
EXPECTED = "ad816fb1b53f3d5daa66448765211ce84495dacb8d00b92f0f4302bb25ef1c67"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected H7 v2 patch point")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: H7 v2 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '''PARENT_SHA256 = "a5b58765cbe0d57313f37882b3c50ad7ea78616cc13e9dddf6917a0aff7ce530"
SCHEMA = "cearoi_h7_saved_shape_v2"''', '''PARENT_SHA256 = "a5b58765cbe0d57313f37882b3c50ad7ea78616cc13e9dddf6917a0aff7ce530"
PARENT_V2_SHA256 = "ad816fb1b53f3d5daa66448765211ce84495dacb8d00b92f0f4302bb25ef1c67"
SCHEMA = "cearoi_h7_saved_shape_v3"''')
    body = once(body, '''def _exterior_profile(z, cls, lab, component, sll, dy, dx, origin):
    reading = MOAT.ring_metrics_for_component(z, cls, lab, component, dy, dx,
                                               component_slice=sll)''', '''def _exterior_profile(z, cls, lab, component, sll, dy, dx, origin):
    # The H13 collar is a physical 20 km from the component edge. A bounded
    # saved window may have enough cells for a plausible partial profile while
    # omitting another direction entirely; do not return that as measured.
    collar_km = 20.0
    clearance = {"top": float(sll[0].start * dy),
                 "bottom": float((z.shape[0] - sll[0].stop) * dy),
                 "left": float(sll[1].start * dx),
                 "right": float((z.shape[1] - sll[1].stop) * dx)}
    support = {"required_collar_km": collar_km,
               "edge_clearance_km": {k: round(v, 3) for k, v in clearance.items()},
               "minimum_edge_clearance_km": round(min(clearance.values()), 3)}
    if min(clearance.values()) < collar_km:
        return {"status": "window_clipped", "h13_proposed_limits": True,
                "support": support}
    reading = MOAT.ring_metrics_for_component(z, cls, lab, component, dy, dx,
                                               component_slice=sll)''')
    body = once(body, '''return {"status": "insufficient_land_annulus", "h13_proposed_limits": True}''', '''return {"status": "insufficient_land_annulus", "h13_proposed_limits": True,
                "support": support}''')
    body = once(body, '''return {"status": "measured", "h13_proposed_limits": True,
            "collar_km": 20.0''', '''return {"status": "measured", "h13_proposed_limits": True,
            "support": support, "collar_km": 20.0''')
    body = once(body, '''    if hashlib.sha256(Path(PARENT.__file__).read_bytes()).hexdigest() != PARENT_SHA256:
        raise ValueError("H7 v1 parent changed; requalify v2")''', '''    if hashlib.sha256(Path(PARENT.__file__).read_bytes()).hexdigest() != PARENT_SHA256:
        raise ValueError("H7 v1 parent changed; requalify v3")
    if hashlib.sha256(Path(__file__).with_name("c1_s13_lone_h7_v2.py").read_bytes()).hexdigest() != PARENT_V2_SHA256:
        raise ValueError("H7 v2 parent changed; requalify v3")''')
    body = once(body, '''    base["morphology_coverage"] = {"measured": len(chosen), "total": len(rows),
                                   "selected_lones": sorted(chosen),''', '''    base["morphology_coverage"] = {"measured": len(chosen), "total": len(rows),
                                   "exterior_window_clipped": sum(
                                       r.get("exterior_profile", {}).get("status") == "window_clipped" for r in rows),
                                   "selected_lones": sorted(chosen),''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: H7 v3 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: H7 v3 temporary readback")
        os.replace(temporary, TARGET)
    print(hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
