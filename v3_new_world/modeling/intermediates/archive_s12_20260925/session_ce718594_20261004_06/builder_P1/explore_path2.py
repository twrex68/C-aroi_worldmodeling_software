import numpy as np

RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"
P = np.load(RF + r"\partition_20260925_v17e_ela_tarem\ela_tarem_partition.npz")
F = np.load(RF + r"\uplift_field_20261003_m1_ela_tarem\ela_tarem_uplift_field.npz")
Y0, X0, H, W = 7186, 3691, 400, 400
cls = P["cls"][Y0:Y0+H, X0:X0+W]
zs = F["z_start"][Y0:Y0+H, X0:X0+W]
upk = F["upl_peak"][Y0:Y0+H, X0:X0+W]
upl = F["upl_type"][Y0:Y0+H, X0:X0+W]
prot = F["protect"][Y0:Y0+H, X0:X0+W]

print("z_start stats where cls==12 (plain):", zs[cls == 12].min(), zs[cls == 12].max(), zs[cls == 12].mean())
print("z_start stats where cls==6 (hill):", zs[cls == 6].min(), zs[cls == 6].max(), zs[cls == 6].mean())

# Highest z_start among NON-forbidden cells only (exclude lone=5, range=4, water 0/1/2/3, protect)
forb = np.isin(cls, (0, 1, 2, 3, 4, 5)) | prot
zs_ok = np.where(forb, -1e9, zs)
idx = np.argsort(zs_ok.ravel())[::-1][:20]
print("\nTop z_start among allowed (non-forbidden) cells:")
for i in idx:
    r, c = np.unravel_index(i, zs.shape)
    print(r, c, round(float(zs[r, c]), 1), int(cls[r, c]), int(upl[r, c]), round(float(upk[r, c]), 1))
