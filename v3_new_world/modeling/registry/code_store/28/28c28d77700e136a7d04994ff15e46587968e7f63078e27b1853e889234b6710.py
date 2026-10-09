"""Compare registration's inherited world mask directly with the flat world art."""
import json
import numpy as np
from PIL import Image
from c1_registration_review_v1 import PROJECT, sha256, nearest_resize

Image.MAX_IMAGE_PIXELS=None
source=PROJECT/"Review/Cëaroi New World Map flat no grid.png"
cached=PROJECT/"v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
out=PROJECT/"ChatGPT/physical_model/outputs/world_source_check_20260918_01"
out.mkdir(parents=True,exist_ok=False)
rgb=np.asarray(Image.open(source).convert("RGB"))
native=rgb[...,2].astype(np.int16)-rgb[...,0].astype(np.int16)<=15
world=np.load(cached,allow_pickle=False)
fresh=nearest_resize(native,world.shape)
report={"_meta":"Direct source color-threshold check of registration world mask; no cleanup or new canonical geography",
        "source":str(source),"source_sha256":sha256(source),"cached_sha256":sha256(cached),
        "native_shape":list(native.shape),"review_shape":list(world.shape),
        "differing_cells":int(np.count_nonzero(fresh!=world)),
        "iou":float((fresh&world).sum()/max(1,(fresh|world).sum()))}
np.savez_compressed(out/"fresh_world_color_mask.npz",land=native,review_land=fresh,_meta=np.array(json.dumps(report)))
(out/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
