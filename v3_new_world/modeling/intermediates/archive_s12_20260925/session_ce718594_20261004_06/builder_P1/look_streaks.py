import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage

here = Path(__file__).parent
raw = np.load(here / "m1_core_raw.npy")

# high-pass: raw minus a wide gaussian-smoothed envelope -> isolates fine texture (where streaks live)
env = ndimage.gaussian_filter(raw, sigma=8.0)
hp = raw - env
# normalize for display
lo, hi = np.percentile(hp, [1, 99])
disp = np.clip((hp - lo) / max(hi - lo, 1e-6), 0, 1)
Image.fromarray((disp * 255).astype(np.uint8), "L").save(here / "m1_core_hp_texture.png")

# directional variance via gradient orientation histogram per 50x50 block to locate streaky blocks
gy, gx = np.gradient(hp)
ang = (np.arctan2(gy, gx) * 180 / np.pi) % 180
mag = np.hypot(gy, gx)
H, W = hp.shape
block = 40
rows = H // block
cols = W // block
coherence = np.zeros((rows, cols))
for r in range(rows):
    for c in range(cols):
        a = ang[r*block:(r+1)*block, c*block:(c+1)*block].ravel()
        m = mag[r*block:(r+1)*block, c*block:(c+1)*block].ravel()
        if m.sum() < 1e-6:
            continue
        # circular variance of 2*angle (orientation, mod 180 -> double angle for circular stats)
        theta2 = np.deg2rad(2 * a)
        C = np.sum(m * np.cos(theta2)) / np.sum(m)
        S = np.sum(m * np.sin(theta2)) / np.sum(m)
        R = np.hypot(C, S)
        coherence[r, c] = R
print("coherence block stats: min", coherence.min(), "max", coherence.max(), "mean", coherence.mean())
# save as heatmap upsampled by repeat (no interpolation, just nearest/block repeat -> not real "upsampling")
heat = np.kron(coherence, np.ones((block, block)))
lo, hi = heat.min(), heat.max()
disp2 = (heat - lo) / max(hi - lo, 1e-9)
Image.fromarray((disp2 * 255).astype(np.uint8), "L").save(here / "m1_core_coherence.png")

# report top coherent blocks (most streak-like) with center coordinates (local core px)
flat = [(coherence[r, c], r, c) for r in range(rows) for c in range(cols)]
flat.sort(reverse=True)
print("Top coherent (streaky) blocks (coherence, local_y, local_x center):")
for val, r, c in flat[:15]:
    cy = r * block + block // 2
    cx = c * block + block // 2
    print(f"  R={val:.3f} local(y,x)=({cy},{cx})")
