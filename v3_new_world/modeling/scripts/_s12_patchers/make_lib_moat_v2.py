"""Parent-pinned H13 helper extension for bounded H7 morphology diagnostics.

REUSE CHECK: code inventory, scripts and the H7 control register point to
lib_moat_v1 as the existing radial/octant implementation. Extend its same line:
remove its import-time machine path and allow a caller-owned component slice.
The default H13 path and its numerical method are unchanged.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "lib_moat_v1.py"
TARGET = HERE / "lib_moat_v2.py"
EXPECTED = "a5f75a7216d9de32fa30f8f2fadc54cb9e58f097d667780f86866f4df2cffff5"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected H13 parent patch point")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: H13 helper differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, "lib_moat_v1.py -- [PROPOSED, builder_D47 scratch]", "lib_moat_v2.py -- parent-pinned v1 extension; [PROPOSED, builder_D47 scratch]")
    body = once(body, '''import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\\Users\\Zakalwe\\Documents\\Claude\\Projects\\Cëaroi Worldbuilding\\v3_new_world\\modeling\\scripts")
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import cearoi_sheet_geom_v2 as SG  # noqa: E402

RF = Path(r"C:\\Users\\Zakalwe\\Documents\\Claude\\Projects\\Cëaroi Worldbuilding\\v3_new_world\\modeling\\intermediates\\rf1")''', '''from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_sheet_geom_v2 as SG

RF = Path(__file__).resolve().parents[3] / "v3_new_world/modeling/intermediates/rf1"''')
    body = once(body, '''                                pad_km=25.0):''', '''                                pad_km=25.0, component_slice=None):''')
    body = once(body, '''    pad_px = int(np.ceil(pad_km / min(dy, dx))) + 2
    y0, y1, x0, x1 = component_slices_bbox(lab, comp_id, pad_px)''', '''    pad_px = int(np.ceil(pad_km / min(dy, dx))) + 2
    if component_slice is None:  # unchanged H13 path
        y0, y1, x0, x1 = component_slices_bbox(lab, comp_id, pad_px)
    else:
        sy, sx = component_slice
        if sy.start is None or sy.stop is None or sx.start is None or sx.stop is None:
            raise ValueError("component_slice needs bounded slices")
        y0, y1 = max(0, sy.start - pad_px), min(lab.shape[0], sy.stop + pad_px)
        x0, x1 = max(0, sx.start - pad_px), min(lab.shape[1], sx.stop + pad_px)
        if not np.any(lab[y0:y1, x0:x1] == comp_id):
            raise ValueError("component_slice misses component")''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: H13 v2 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: H13 v2 temporary readback")
        os.replace(temporary, TARGET)
    print(hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
