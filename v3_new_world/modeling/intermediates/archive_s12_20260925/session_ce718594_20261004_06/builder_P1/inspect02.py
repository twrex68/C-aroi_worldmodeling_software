import numpy as np, json, os

RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"
MOD = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling"

field_dir = RF + r"\uplift_field_20261003_m1_ela_tarem"
F = np.load(field_dir + r"\ela_tarem_uplift_field.npz")
part_dir = RF + r"\partition_20260925_v17e_ela_tarem"
P = np.load(part_dir + r"\ela_tarem_partition.npz")
fj_dir = RF + r"\fjord_regions_20261003_m1_ela_tarem"
FJ = np.load(fj_dir + r"\ela_tarem_fjord_regions.npz")

core = (slice(7186, 7186+400), slice(3691, 3691+400))
ctx  = (slice(6556, 6556+1297), slice(2365, 2365+1968))

cls_core = P["cls"][core]
vals, counts = np.unique(cls_core, return_counts=True)
print("CLS core histogram:", dict(zip(vals.tolist(), counts.tolist())))

upl_core = F["upl_type"][core]
vals, counts = np.unique(upl_core, return_counts=True)
print("upl_type core histogram:", dict(zip(vals.tolist(), counts.tolist())))

prot_core = F["protect"][core]
print("protect core sum:", prot_core.sum(), "/", prot_core.size)

outl_core = F["outlets"][core]
print("outlets core sum:", outl_core.sum())

zs_core = F["z_start"][core]
print("z_start core min/max/mean:", zs_core.min(), zs_core.max(), zs_core.mean())

upeak_core = F["upl_peak"][core]
print("upl_peak core min/max/mean (where upl_type==1):", end=" ")
m1 = upl_core == 1
if m1.any():
    print(upeak_core[m1].min(), upeak_core[m1].max(), upeak_core[m1].mean())
else:
    print("none")

fj_region_core = FJ["region"][core]
vals, counts = np.unique(fj_region_core, return_counts=True)
print("fjord region core histogram:", dict(zip(vals.tolist(), counts.tolist())))

# Water classes per brief: ocean0, fjord1, lake2, channel3
water_core = np.isin(cls_core, (0,1,2,3))
print("water-class share of core:", water_core.mean())

# Now the full context stats
cls_ctx = P["cls"][ctx]
vals, counts = np.unique(cls_ctx, return_counts=True)
print("\nCLS context histogram:", dict(zip(vals.tolist(), counts.tolist())))
water_ctx = np.isin(cls_ctx, (0,1,2,3))
print("water-class share of context:", water_ctx.mean())

outl_ctx = F["outlets"][ctx]
print("outlets in context sum:", outl_ctx.sum())

# where is water within context relative to core -- find nearest ocean cell direction from core centre
ocean_mask_full = P["cls"] == 0
yy, xx = np.nonzero(ocean_mask_full[ctx])
if len(yy):
    # coordinates relative to context origin
    print("ocean present in context: yes, count=", len(yy))
    print("ocean bbox within context (rel):", yy.min(), yy.max(), xx.min(), xx.max())
else:
    print("NO ocean in context!")
