"""Fixtures for cearoi_channels_v1 (S7-02 + R25-4). Run: python test_cearoi_channels_v1.py

t01 network extraction on a synthetic two-lake channel; t02 meander shape contract
(endpoints pinned, corridor bound, actually sinuous, deterministic); t03 terrain
response (bends toward lower ground); t04 the Saral->Carrand profile acceptance shape
(starts at source surface, monotone, ends EXACTLY at receiving surface — the v12
defect made this end 25 m BELOW it); t05 rasterization; t06 drainage-mark downhill
extension reaches water; t07 real-LP extraction smoke (4 channels with the measured
attachments, fragments classified).
"""

import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cearoi_channels_v1 as CH

FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAIL.append(name)


SEED = 20260919

# ---- t01: synthetic extraction ---------------------------------------------------
H, W = 200, 320
lake = np.zeros((H, W), np.int32)
yy, xx = np.mgrid[0:H, 0:W]
lake[(yy - 100) ** 2 + (xx - 40) ** 2 < 20 ** 2] = 1
lake[(yy - 100) ** 2 + (xx - 280) ** 2 < 20 ** 2] = 2
chan = np.zeros((H, W), bool)
for x in range(60, 262):
    y = int(100 + 18 * np.sin((x - 60) / 30.0))
    chan[y - 1:y + 2, x] = True
marine = np.zeros((H, W), bool)
net = CH.extract_network(chan, lake, marine)
ch = [r for r in net if r["kind"] == "channel"]
ok = (len(net) == 1 and len(ch) == 1 and ch[0]["lakes"] == [1, 2]
      and ch[0]["path"] is not None and len(ch[0]["path"]) > 150)
check("t01_extraction", ok,
      f"kinds={[r['kind'] for r in net]} lakes={ch[0]['lakes'] if ch else None}")

# ---- t02: meander contract -------------------------------------------------------
straight = np.column_stack([np.full(400, 100.0), np.arange(400, dtype=float)])
c1 = CH.meander_course(straight, SEED, ("t", "m", 1), corridor_px=30.0, width_px=3.0)
c2 = CH.meander_course(straight, SEED, ("t", "m", 1), corridor_px=30.0, width_px=3.0)
c3 = CH.meander_course(straight, SEED, ("t", "m", 2), corridor_px=30.0, width_px=3.0)
dev = np.abs(c1[:, 0] - 100.0)
seg = np.hypot(*np.diff(c1, axis=0).T).sum()
sinuosity = seg / np.hypot(*(c1[-1] - c1[0]))
end_err = max(np.abs(c1[0] - straight[0]).max(), np.abs(c1[-1] - straight[-1]).max())
check("t02_meander", np.array_equal(c1, c2) and not np.array_equal(c1, c3)
      and end_err < 1e-6 and dev.max() <= 30.0 + 1e-6 and sinuosity > 1.005
      and dev.max() > 5.0,
      f"max_dev={dev.max():.1f} sinuosity={sinuosity:.4f} end_err={end_err:.2e}")

# ---- t03: terrain response -------------------------------------------------------
terr = np.zeros((220, 420), np.float32)
terr += np.abs(np.arange(220)[:, None] - 130.0) * 10.0   # valley along y=130
cT = CH.meander_course(straight, SEED, ("t", "tr", 1), corridor_px=40.0, width_px=3.0,
                       terrain=terr)
m = len(cT)
interior = slice(m // 5, -(m // 5))
mean_shift = float(np.mean(cT[interior, 0] - 100.0))
check("t03_terrain_pull", mean_shift > 8.0, f"mean_shift_toward_valley={mean_shift:.1f}")

# ---- t04: Saral->Carrand profile acceptance --------------------------------------
n = 500
course = np.column_stack([np.full(n, 5.0), np.arange(n, dtype=float)])
terrain = np.linspace(400.0, 60.0, n)[None, :].repeat(11, 0).astype(np.float32)
terrain[:, 200:220] = 500.0                               # a ridge the water cannot climb
SARAL, CARRAND = 287.15, 85.08
prof = CH.solve_profile(course, terrain, SARAL, CARRAND, incision=30.0)
mono = np.all(np.diff(prof) <= 1e-9)
vals, cnts = np.unique(np.round(prof, 1), return_counts=True)
check("t04_profile", prof[0] == SARAL and prof[-1] == CARRAND and mono
      and prof.min() >= CARRAND - 1e-9 and cnts.max() / len(prof) < 0.30,
      f"start={prof[0]:.2f} end={prof[-1]:.2f} mono={mono} "
      f"flat_frac={cnts.max() / len(prof):.2f}")
try:
    CH.solve_profile(course, terrain, 50.0, 85.08)
    check("t04_direction_guard", False)
except ValueError:
    check("t04_direction_guard", True)
pf = CH.solve_profile(course, terrain, SARAL, CARRAND, incision=30.0, falls=(250, 60.0))
check("t04_falls", pf[251] <= pf[249] - 60.0 and np.all(np.diff(pf) <= 1e-9)
      and pf[-1] == CARRAND)

# ---- t05: rasterization ----------------------------------------------------------
mask, elev = CH.rasterize_channel((11, n), course, prof, width_px=3.0)
my, mx = np.nonzero(mask)
check("t05_raster", mask[5, 250] and abs(float(elev[5, n - 1]) - CARRAND) < 1e-3
      and mask.sum() > 2.5 * n, f"px={int(mask.sum())}")

# ---- t06: drainage-mark extension ------------------------------------------------
bowl = ((np.arange(300)[:, None] - 150.0) ** 2
        + (np.arange(300)[None, :] - 150.0) ** 2).astype(np.float32) / 100.0
water = bowl < 4.0
ext = CH.extend_downhill((40.0, 40.0), bowl, water, SEED, ("t", "ext", 1))
ext2 = CH.extend_downhill((40.0, 40.0), bowl, water, SEED, ("t", "ext", 1))
tail = ext[-1].astype(int)
check("t06_extend", water[tail[0], tail[1]] and np.array_equal(ext, ext2)
      and len(ext) < 500, f"steps={len(ext)}")

# ---- t06b: fragment chaining -----------------------------------------------------
def frag(cid, pts):
    return dict(comp_id=cid, path=np.asarray(pts, float), n_px=len(pts),
                width_px=2.0, kind="fragment", lakes=[], sea=False)


f1 = frag(1, [[100, 100], [100, 130]])
f2 = frag(2, [[102, 150], [104, 180]])          # 20 px gap to f1's end
f3 = frag(3, [[106, 200], [108, 230]])          # 20 px gap to f2's end
f4 = frag(4, [[400, 400], [400, 430]])          # far away: stays alone
chains = CH.chain_fragments([f1, f2, f3, f4], link_px=40.0)
sizes = sorted(len(c["comp_ids"]) for c in chains)
big = max(chains, key=lambda c: len(c["comp_ids"]))
span = np.hypot(*(big["path"][-1] - big["path"][0]))
check("t06b_chaining", sizes == [1, 3] and span > 120,
      f"sizes={sizes} span={span:.0f}")

# ---- t07: real-LP smoke ----------------------------------------------------------
RF = HERE.parents[1] / "modeling/intermediates/rf1"
part = np.load(RF / "partition_20260919_v2/lp_partition.npz", allow_pickle=False)
cls, lake_id = part["cls"], part["lake_id"]
t0 = time.perf_counter()
net = CH.extract_network(cls == 3, lake_id, (cls == 0) | (cls == 1))
dt = time.perf_counter() - t0
chans = {tuple(sorted(r["lakes"])) + (("sea",) if r["sea"] else ()):
         r for r in net if r["kind"] == "channel"}
frags = [r for r in net if r["kind"] == "fragment"]
expect = {(1, 3), (2, "sea"), (4, "sea"), (5, "sea")}
got = set(chans.keys())
paths_ok = all(r["path"] is not None and len(r["path"]) > 20 for r in chans.values())
check("t07_lp_smoke", got == expect and paths_ok and len(frags) >= 20,
      f"channels={sorted(got, key=str)} frags={len(frags)} "
      f"orphans={sum(r['kind'] == 'orphan' for r in net)} t={dt:.1f}s")

# multi-stroke marks collapse into few watercourses (west/east clusters chain up)
lp_chains = CH.chain_fragments(frags, link_px=80.0)
n_multi = sum(len(c["comp_ids"]) >= 3 for c in lp_chains)
check("t07_lp_chaining", len(lp_chains) <= 12 and n_multi >= 2,
      f"chains={len(lp_chains)} sizes={sorted(len(c['comp_ids']) for c in lp_chains)}")

print(("ALL GREEN" if not FAIL else "FAILURES: " + ", ".join(FAIL)))
sys.exit(1 if FAIL else 0)
