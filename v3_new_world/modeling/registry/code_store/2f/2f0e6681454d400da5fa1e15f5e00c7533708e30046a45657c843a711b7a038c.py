"""agent_A scratch (2026-09-26): where did the landscape model raise the released pass cells above their saddle start
(raw - start > 0)? Prints the distribution per complex and a small ASCII map of the complex bbox (class / raise).

    python probe_deposit.py <driver.py> <run dir> <slug> <field> <y0> <x0> <h> <w>
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"


def main():
    drv, rd, slug, fld = sys.argv[1:5]
    y0, x0, h, w = (int(v) for v in sys.argv[5:9])
    spec = importlib.util.spec_from_file_location("d19", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz"); cls = P["cls"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    rows = D.pass_geometry(cls, F["protect"][sw], F["pass_col"][sw], z_rec, F["z_start"][sw].astype(np.float32), nt, y0, x0)
    rd = Path(rd)
    zs = np.load(rd / f"{slug}_lem_start.npy").astype(np.float64); raw = np.load(rd / f"{slug}_lem_raw.npy").astype(np.float64)
    z = np.load(rd / f"{slug}_lem.npy").astype(np.float64)
    for r in rows:
        if r["skip"]:
            continue
        bs = r["bs"]; rel = r["cx"] & ~r["crest"]
        up = (raw - zs)[bs]
        print(f"complex {r['id']}: released {int(rel.sum())} px; raw-start p10/50/90/max",
              np.percentile(up[rel], (10, 50, 90, 100)).round(1).tolist(), " final-start p10/50/90",
              np.percentile((z - zs)[bs][rel], (10, 50, 90)).round(1).tolist(), " cells raised > 100 m:", int((up[rel] > 100).sum()))
        sub = np.where(rel, up, np.nan)
        ys, xs = np.nonzero(rel)
        ya, yb, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        chars = []
        for yy in range(ya, yb):
            line = ""
            for xx in range(xa, xb):
                if r["crest"][yy, xx]:
                    line += "C"
                elif r["spur"][yy, xx]:
                    line += "S"
                elif rel[yy, xx]:
                    v = sub[yy, xx]
                    line += "#" if v > 300 else "+" if v > 100 else "." if v > 0 else "-"
                else:
                    line += " " if cls[bs][yy, xx] not in (4, 5) else "^"
            chars.append(line)
        print("\n".join(chars))


main()
