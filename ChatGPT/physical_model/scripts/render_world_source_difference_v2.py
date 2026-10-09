"""Show the direct world-source check differences without adopting either mask."""
import json
import numpy as np
from PIL import Image
from c1_registration_review_v1 import PROJECT, nearest_resize

out=PROJECT/"ChatGPT/physical_model/outputs/world_source_check_20260918_01"
with np.load(out/"fresh_world_color_mask.npz") as z: fresh=z["review_land"]
cached=np.load(PROJECT/"v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy")
rgb=np.full((*fresh.shape,3),(235,238,239),np.uint8)
rgb[fresh&cached]=(95,140,90)
rgb[fresh&~cached]=(230,65,55)
rgb[cached&~fresh]=(70,100,235)
Image.fromarray(rgb).resize((2048,962)).save(out/"difference.png")
print("Source-only red",int((fresh&~cached).sum()),"cached-only blue",int((cached&~fresh).sum()))
