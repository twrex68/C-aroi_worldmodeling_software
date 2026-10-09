"""R135 carve speedup: crop each sheet's FULL-SHEET Stage-D LEM output (lem.npy + lem_domain.npy) to the fjord
district + an inland margin, with a new report.json whose 'window' field carries the GLOBAL (uncropped-sheet)
offsets -- l3_glacial_v7.py slices the FULL uplift_field array using exactly that window, so --field keeps
pointing at the original (uncropped) field dir; only --lem points at this new cropped copy. Same mechanism as
ET's pre-existing outD_b crop (builder_P1), just built here for LP and Kal Torith.
"""
import json
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
OUT = RET / "cropped_lem"
OUT.mkdir(exist_ok=True)

MARGIN_PX = 60  # [PROPOSED] inland/lateral margin beyond the marking-plate window union


def crop_one(slug, src_gen, crop_y0, crop_x0, crop_h, crop_w, out_name):
    src = RF / src_gen
    rep = json.loads((src / "report.json").read_text(encoding="utf-8"))
    y0f, x0f, Hf, Wf = rep["window"]
    assert (y0f, x0f) == (0, 0), "expected a full-sheet Stage-D source"
    y0 = max(0, crop_y0 - MARGIN_PX); x0 = max(0, crop_x0 - MARGIN_PX)
    y1 = min(Hf, crop_y0 + crop_h + MARGIN_PX); x1 = min(Wf, crop_x0 + crop_w + MARGIN_PX)
    out_dir = OUT / out_name
    out_dir.mkdir(parents=True, exist_ok=True)
    lem = np.load(src / f"{slug}_lem.npy", mmap_mode="r")
    dom = np.load(src / f"{slug}_lem_domain.npy", mmap_mode="r")
    print(f"{slug}: full {lem.shape} {lem.dtype} -> crop y{y0}-{y1} x{x0}-{x1} ({y1-y0}x{x1-x0})")
    np.save(out_dir / f"{slug}_lem.npy", np.array(lem[y0:y1, x0:x1]))
    np.save(out_dir / f"{slug}_lem_domain.npy", np.array(dom[y0:y1, x0:x1]))
    new_rep = dict(rep)
    new_rep["window"] = [int(y0), int(x0), int(y1 - y0), int(x1 - x0)]
    new_rep["_cropped_from"] = src_gen
    new_rep["_crop_note"] = "R135 carve speedup: cropped from the full-sheet Stage-D LEM to the fjord district + margin; --field stays the original full-sheet uplift field (sliced internally by l3_glacial_v7.py using this window)."
    (out_dir / "report.json").write_text(json.dumps(new_rep, indent=1), encoding="utf-8")
    print(f"  wrote {out_dir}")
    return dict(slug=slug, window=new_rep["window"], out_dir=str(out_dir))


def main():
    # LP: union of the 5 marking-plate windows
    info_lp = crop_one("lp", "mountain_lem_20260929_r1_lp", crop_y0=83, crop_x0=72, crop_h=3186, crop_w=8007, out_name="lp_cropped")
    # KT: single plate window
    info_kt = crop_one("kal_torith", "mountain_lem_20260929_r1_kal_torith", crop_y0=94, crop_x0=329, crop_h=2739, crop_w=2812, out_name="kt_cropped")
    print(json.dumps([info_lp, info_kt], indent=1))


if __name__ == "__main__":
    main()
