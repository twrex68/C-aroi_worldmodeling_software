import numpy as np

RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"
part_dir = RF + r"\partition_20260925_v17e_ela_tarem"
P = np.load(part_dir + r"\ela_tarem_partition.npz")
field_dir = RF + r"\uplift_field_20261003_m1_ela_tarem"
F = np.load(field_dir + r"\ela_tarem_uplift_field.npz")

Y0, X0, H, W = 7186, 3691, 400, 400   # core, full-sheet coords
cls = P["cls"][Y0:Y0+H, X0:X0+W]
prot = F["protect"][Y0:Y0+H, X0:X0+W]
upl = F["upl_type"][Y0:Y0+H, X0:X0+W]
zs = F["z_start"][Y0:Y0+H, X0:X0+W]

FORBIDDEN = {0, 1, 2, 3, 4, 5}   # ocean, fjord, lake, channel, range, lone (water classes + range + lone)
forb_mask = np.isin(cls, list(FORBIDDEN)) | prot

def sample_line_buffer(p0, p1, half_w_cells, n=400):
    """p0,p1 in core-local (row,col) float coords. Returns whether buffer hits forbidden mask, and max/min values."""
    ys = np.linspace(p0[0], p1[0], n)
    xs = np.linspace(p0[1], p1[1], n)
    bad = 0
    for dy in np.linspace(-half_w_cells, half_w_cells, int(2*half_w_cells)+1):
        for dx in np.linspace(-half_w_cells, half_w_cells, int(2*half_w_cells)+1):
            yy = np.clip((ys+dy).round().astype(int), 0, H-1)
            xx = np.clip((xs+dx).round().astype(int), 0, W-1)
            bad += forb_mask[yy, xx].sum()
    return bad

# print z_start and cls along a few candidate rows/cols to understand terrain
print("cls at col=320 varying row:")
for r in range(0, 400, 10):
    print(r, int(cls[r, 320]), round(float(zs[r, 320]),1), int(upl[r,320]))
