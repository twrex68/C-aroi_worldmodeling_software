"""agent_J: where do the straight lines in the Polnaria window come from? Render the field layers and each stage on the window."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

J = Path(__file__).resolve().parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
Y0, X0, H, W = 3700, 3200, 1560, 950
sw = (slice(Y0, Y0 + H), slice(X0, X0 + W))
F = np.load(J / "runs/uplift_field_v21_polnaria/polnaria_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_polnaria/polnaria_partition.npz")
zr = np.load(RF / "partition_20260925_v17e_polnaria/polnaria_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
cls = P["cls"][sw]


def hs(z):
    gy, gx = np.gradient(z.astype(np.float64), 1231.0)
    a, h = np.radians(315.0), np.radians(45.0)
    return np.clip((np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)


def save(name, arr):
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(J / f"probe_{name}.png")


save("record_hs", hs(zr))
save("zstart_hs", hs(F["z_start"][sw]))
u = F["u_shape"][sw]; save("u", u / max(float(u.max()), 1e-6))
save("upl_type", F["upl_type"][sw] / 4.0)
save("protect", F["protect"][sw].astype(float))
save("outlets", F["outlets"][sw].astype(float))
save("cls", cls / 12.0)
zd = np.load(J / "runs/D34_polnaria_w1/polnaria_lem.npy")
save("stageD_hs", hs(zd))
zs = np.load(J / "runs/D34_polnaria_w1/polnaria_lem_start.npy")
save("stageD_start_hs", hs(zs))
dom = np.load(J / "runs/D34_polnaria_w1/polnaria_lem_domain.npy")
save("domain", dom.astype(float))
zv = np.load(J / "runs/V17_polnaria_w1/polnaria_elev_v17.npy")
save("v17_hs", hs(zv))
zi = np.load(J / "runs/INT_polnaria_w1/polnaria_elev_integrity.npy")
save("int_hs", hs(zi))
d = zv - np.load(J / "runs/GLA_polnaria_w1/polnaria_glacial.npy")
print("F change p1/p50/p99", np.percentile(d, (1, 50, 99)))
save("F_minus_E", 0.5 + d / 200.0)
print("cls counts", {int(k): int(v) for k, v in zip(*np.unique(cls, return_counts=True))})
