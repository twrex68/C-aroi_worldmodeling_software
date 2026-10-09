import numpy as np
from PIL import Image

nogrid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side texture and passes no grid.jpg").convert("RGB"))
grid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side- texture and passes grid.jpg").convert("RGB"))

print("nogrid shape", nogrid.shape)
print("grid shape", grid.shape)

# find grid lines: grid image has dark line overlay on top of nogrid image content
diff = grid.astype(int) - nogrid.astype(int)
# grid lines likely darker (subtract negative) or add gray overlay
mag = np.abs(diff).sum(2)
print("diff stats", mag.mean(), mag.max())

# Look at rows/cols with high diff variance -> grid lines
row_profile = mag.mean(axis=1)
col_profile = mag.mean(axis=0)
np.save("row_profile.npy", row_profile)
np.save("col_profile.npy", col_profile)
print("row profile sample", row_profile[:20])
print("col profile sample", col_profile[:20])
