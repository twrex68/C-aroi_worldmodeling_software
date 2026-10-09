import numpy as np
from PIL import Image
from scipy import ndimage

im = Image.open(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\images\2.webp").convert("RGB")
arr = np.array(im)
print("image size (w,h):", im.size)

r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
# yellow: high R, high G, low B
yellow = (r > 180) & (g > 150) & (b < 120) & (np.abs(r - g) < 80)
print("yellow px total:", yellow.sum())

lab, n = ndimage.label(yellow, structure=np.ones((3, 3), int))
print("n yellow components:", n)
for i in range(1, n + 1):
    ys, xs = np.nonzero(lab == i)
    if len(ys) < 5:
        continue
    print(f"  comp {i}: n={len(ys)} y=({ys.min()}-{ys.max()}) x=({xs.min()}-{xs.max()}) centroid=({ys.mean():.0f},{xs.mean():.0f})")
