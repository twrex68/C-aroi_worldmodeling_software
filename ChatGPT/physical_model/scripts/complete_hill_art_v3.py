"""Retain small hill ink, flag touching-color candidates, and re-rasterize author passes."""
import argparse
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from audit_native_v1 import SHEETS
from c1_registration_review_v1 import PROJECT,sha256,nearest_resize

Image.MAX_IMAGE_PIXELS=None
cv2.setNumThreads(1)
ap=argparse.ArgumentParser(); ap.add_argument("--root",type=Path,required=True)
a=ap.parse_args()
for slug,(base,hill) in SHEETS.items():
    directory=a.root/slug
    target=directory/"completed_layers"
    target.mkdir(exist_ok=False)
    with np.load(directory/"glyphs/glyph_classes.npz",allow_pickle=False) as z:
        raw=z["raw_brown"]; support=z["mountain_support"]; cleaned=z["hill"]
    with np.load(directory/f"intermediates/rf1/{slug}_rf1_masks.npz",allow_pickle=False) as z:
        land=z["land"]; lakes=z["lakes"]; rift=z["rift"]; auto=z["passes"]
    # Do not erase small authored hill marks with the historical 200px filter.
    retained=cv2.morphologyEx(raw.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(bool)&land&~lakes&~rift
    rgb=np.asarray(Image.open(PROJECT/"Review"/hill).convert("RGB"))
    r,g,b=[rgb[...,i].astype(np.int16) for i in range(3)]
    brown=(r>b+25)&(g>b+8)&(r>g)&(r<215)&(r>55)&(b<125)
    del r,g,b,rgb
    n,labels,stats,_=cv2.connectedComponentsWithStats(brown.astype(np.uint8),connectivity=8)
    # Flat brown regions attached to mountain ink may be hill glyphs OR mountain
    # shading. Preserve a review field; do not silently make either interpretation.
    flat=(stats[:,2]>=2*stats[:,3])&(stats[:,4]>=20); flat[0]=False
    contact=flat[labels]&support&land&~lakes&~rift
    meta={"producer":"complete_hill_art_v3.py","ruling":"R3",
          "method":"Retain brown rough-country ink at all component sizes outside mountain support; close5px; clip land excluding lakes/rift. Broad brown contacts inside mountain support are unclassified review candidates (width>=2height, area>=20px), not confirmed hill extent.",
          "retained_hill_px":int(retained.sum()),"additional_px_beyond_old_filter":int((retained&~cleaned).sum()),
          "contact_review_px":int(contact.sum()),"status":"extraction evidence; visual review pending",
          "inputs":{str(directory/"glyphs/glyph_classes.npz"):sha256(directory/"glyphs/glyph_classes.npz")}}
    np.savez_compressed(target/"rough_country_ink.npz",hill=retained,contact_review=contact,_meta=np.array(json.dumps(meta)))
    pid=np.zeros(land.shape,np.uint8)
    if slug in ("lp","alturasia"):
        base_rgb=np.asarray(Image.open(PROJECT/"Review"/base).convert("RGB"))
        hill_rgb=np.asarray(Image.open(PROJECT/"Review"/hill).convert("RGB"))
        if base_rgb.shape!=hill_rgb.shape: raise ValueError("Author pass coordinates need explicit frame conversion")
        masks=[]
        for rgb in (base_rgb,hill_rgb):
            mask=rgb[...,2].astype(np.int16)-rgb[...,0].astype(np.int16)<=15
            masks.append(nearest_resize(mask,(700,700)))
        iou=float((masks[0]&masks[1]).sum()/max(1,(masks[0]|masks[1]).sum()))
        if iou<.99: raise ValueError(f"Author pass frame check needs registration: {slug} {iou}")
        meta["author_pass_frame_color_mask_iou"]=iou
        path=PROJECT/f"v3_new_world/modeling/intermediates/rf1/{slug}_manual_passes.json"
        meta["author_pass_source_sha256"]=sha256(path)
        for p in json.loads(path.read_text(encoding="utf-8"))["passes"]:
            polygons=[np.array(poly,np.int32) for poly in p["arms"].values()] if p.get("kind")=="junction" else [cv2.convexHull(np.array(p["hull_xy"],np.int32))]
            cv2.fillPoly(pid,[poly.reshape(-1,1,2) for poly in polygons],int(p["id"]))
        pid[~land]=0
    np.savez_compressed(target/"passes.npz",pass_auto=auto,pass_id=pid,
                        _meta=np.array(json.dumps({"producer":"complete_hill_art_v3.py","method":"Re-rasterized recorded author polygons in checked hill-art frame plus fresh automatic passes","provenance":meta})))
    (target/"report.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    print(slug,meta,flush=True)
