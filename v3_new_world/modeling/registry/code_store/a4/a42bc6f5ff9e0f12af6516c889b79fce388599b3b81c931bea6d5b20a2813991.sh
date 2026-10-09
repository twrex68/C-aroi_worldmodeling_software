#!/usr/bin/env bash
# Scratch (2026-09-26): D22 starburst tests on window 5090/3770/340x360 (driver v13, the ET v3 field = Stage C v13):
#   S0 = as built (v3); S1 = rough start (60 m, 12/6/3 km) + erodibility noise 0.5 on the enclosed margin patch and a
#   15 km ring (make_field_variant --upl-type is not the selector here: a mask file is used via --family 11 on class 11)
cd "/c/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts"
SP="C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/31d7423c-c4ff-481c-9b79-35b6f854226e/scratchpad/star_tests"
mkdir -p "$SP"
FLD=../intermediates/rf1/uplift_field_20260926_v3_ela_tarem
python - "$FLD" "$SP/f_s1" <<'PY'
import sys, json, shutil
import numpy as np
from pathlib import Path
from scipy import ndimage
fld, out = Path(sys.argv[1]), Path(sys.argv[2])
if (out / "ela_tarem_uplift_field.npz").exists():
    sys.exit(0)
out.mkdir(parents=True, exist_ok=True)
F = np.load(fld / "ela_tarem_uplift_field.npz"); A = {k: F[k] for k in F.files}
cls = np.load(Path("../intermediates/rf1/partition_20260925_v17e_ela_tarem/ela_tarem_partition.npz"))["cls"]
y0, x0, h, w = 5090, 3770, 340, 360
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
c = cls[sw]; m = c == 11
lab, n = ndimage.label(m, np.ones((3, 3), bool))
ring = np.isin(c, (4,)) & ~np.zeros_like(m)
enc = np.zeros_like(m)
for i in range(1, n + 1):
    comp = lab == i
    rg = ndimage.binary_dilation(comp, np.ones((3, 3), bool)) & ~comp
    if np.all(np.isin(c[rg], (4, 5, 6))):
        enc |= comp
zone = ndimage.binary_dilation(enc, iterations=8) & np.isin(c, (4, 5, 6, 11))
rng = np.random.default_rng(61)
def unit(scales, step=1.6):
    acc = np.zeros((h, w)); wt = 0
    for i, sc in enumerate(scales):
        f = ndimage.gaussian_filter(rng.standard_normal((h, w)), max(1.0, sc / step)); f = (f - f.mean()) / f.std()
        acc += 0.5 ** i * f; wt += 0.25 ** i
    return np.clip(acc / np.sqrt(wt), -2.5, 2.5)
zs = A["z_start"].astype(np.float64); zw = zs[sw].copy(); zw[zone] += 60.0 * unit((12, 6, 3))[zone]; zs[sw] = zw; A["z_start"] = zs.astype(F["z_start"].dtype)
km = A["k_mult"].astype(np.float64); kw = km[sw].copy(); kw[zone] *= np.exp(0.5 * unit((16, 8, 4)))[zone]; km[sw] = kw; A["k_mult"] = km.astype(F["k_mult"].dtype)
np.savez_compressed(out / "ela_tarem_uplift_field.npz", **A)
shutil.copy(fld / "ela_tarem_uplift_table.json", out / "ela_tarem_uplift_table.json")
(out / "variant.json").write_text(json.dumps(dict(zone_px=int(zone.sum()), enclosed_px=int(enc.sum()), z_noise_m=60, k_noise=0.5)))
print("zone", int(zone.sum()), "enclosed", int(enc.sum()))
PY
COMMON="--slug ela_tarem --iso-mode fine --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 --workers 2 --upland-steps 300 --family-rough --family-rough-v 2 --upl-t 2:25,3:12 --window 5090 3770 340 360"
[ -f "$SP/S0/ela_tarem_lem.npy" ] || python l3_mountain_lem_v13.py $COMMON --field "$FLD" --out "$SP/S0" --work "$SP/_wS0" > "$SP/S0.log" 2>&1 &
[ -f "$SP/S1/ela_tarem_lem.npy" ] || python l3_mountain_lem_v13.py $COMMON --field "$SP/f_s1" --out "$SP/S1" --work "$SP/_wS1" > "$SP/S1.log" 2>&1 &
wait
echo "star tests done"
