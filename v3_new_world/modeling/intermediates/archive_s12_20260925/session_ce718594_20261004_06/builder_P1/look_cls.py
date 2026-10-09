import numpy as np
from pathlib import Path
from PIL import Image

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
p = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")
cls = p["cls"]

y0c, x0c, hc, wc = 7186, 3691, 400, 400
core = cls[y0c:y0c+hc, x0c:x0c+wc]

# palette: 0 ocean blue, 5 lone red, 6 hill orange, 12 plain green, else gray
pal = {0: (40, 70, 160), 5: (200, 30, 30), 6: (230, 150, 40), 12: (140, 190, 110)}
img = np.zeros((hc, wc, 3), np.uint8)
img[:] = (120, 120, 120)
for k, c in pal.items():
    img[core == k] = c
Image.fromarray(img, "RGB").save(Path(__file__).parent / "m1_core_cls.png")
print(np.unique(core, return_counts=True))
