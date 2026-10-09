"""Small numerical smoke check; records package versions and import locations."""
import json
from pathlib import Path
import sys
import cv2
import numpy as np
import scipy
from scipy.ndimage import uniform_filter, binary_fill_holes

def main():
    a = np.arange(81, dtype=np.float32).reshape(9, 9)
    actual = cv2.boxFilter(a, -1, (5, 5), borderType=cv2.BORDER_REFLECT)
    np.testing.assert_allclose(actual, uniform_filter(a, size=5, mode="reflect"), atol=1e-5)
    ring = np.zeros((9, 9), dtype=bool)
    ring[2:7, 2:7] = True
    ring[3:6, 3:6] = False
    assert int(binary_fill_holes(ring).sum()) == 25
    count, _, stats, _ = cv2.connectedComponentsWithStats(ring.astype(np.uint8), connectivity=8)
    assert count == 2 and int(stats[1, 4]) == 16
    result = {"_meta": "User-authorized project-local PyPI installation; numerical smoke check, not a full extraction validation",
              "python": sys.version, "status": "pass", "packages": {
                  name: {"version": module.__version__, "path": module.__file__}
                  for name, module in (("numpy", np), ("scipy", scipy), ("opencv-python-headless", cv2))}}
    output = Path(__file__).resolve().parents[1] / "dependency_verification_20260918.json"
    with output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
