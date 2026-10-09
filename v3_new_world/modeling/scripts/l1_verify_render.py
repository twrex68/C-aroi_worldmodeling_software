"""Render mask for visual verification (skill: never trust silent output)."""
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS = None

SRC = "/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Cëaroi New World Map no grid.png"
im = Image.open(SRC).convert("RGB")
im4 = im.reduce(8)   # ~1024 wide for viewing
a = np.asarray(im4).astype(np.float32)
h, w, _ = a.shape
R, G, B = a[:,:,0], a[:,:,1], a[:,:,2]
BmG = B - G
mx = a.max(2); mn = a.min(2); sat = mx-mn; bright = a.mean(2)

ICE   = (bright > 200) & (sat < 30)
OCEAN = (~ICE) & (BmG > -20)
LAND  = (~ICE) & (~OCEAN)

# classified image
out = np.zeros((h,w,3), np.uint8)
out[OCEAN] = (30,60,120)
out[LAND]  = (70,140,60)
out[ICE]   = (240,240,255)
Image.fromarray(out).save("/tmp/l1_mask.png")

# side-by-side: original (reduced) | mask
orig = np.asarray(im4).astype(np.uint8)
combo = np.concatenate([orig, out], axis=0)
Image.fromarray(combo).save("/tmp/l1_combo.png")
print("saved /tmp/l1_mask.png and /tmp/l1_combo.png", (w,h))

# also: how many "ocean" pixels are actually grey (potential misclassified mountains)?
# grey = low saturation but not bright (not ice), classified ocean
greyish = OCEAN & (sat < 25) & (bright < 190) & (bright > 90)
print(f"ocean pixels that are low-sat mid-bright (possible grey mountains): {greyish.mean()*100:.3f}% of image")
# sample some ocean colors
print("sample ocean RGB (median):", [int(np.median(c[OCEAN])) for c in (R,G,B)])
print("sample land  RGB (median):", [int(np.median(c[LAND])) for c in (R,G,B)])
if ICE.any():
    print("sample ice   RGB (median):", [int(np.median(c[ICE])) for c in (R,G,B)])
else:
    print("NO ICE detected - check bottom (Polnaria) strip")
# bottom strip brightness
print("bottom 8% of rows mean brightness:", bright[int(h*0.92):].mean())
