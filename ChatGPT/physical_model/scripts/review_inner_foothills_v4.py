"""Deliver R4 resolved feature masks and review maps with explicit hill priority."""
import argparse
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageDraw
from audit_native_v1 import SHEETS
from c1_registration_review_v1 import PROJECT,sha256,nearest_resize,Transform

Image.MAX_IMAGE_PIXELS=None
cv2.setNumThreads(1)
ap=argparse.ArgumentParser(); ap.add_argument("--root",type=Path,required=True)
ap.add_argument("--previous",type=Path,required=True)
a=ap.parse_args()
out=a.root/"review"; out.mkdir(exist_ok=False)
records=[]; cards=[]
world=np.load(PROJECT/"v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy")
comp=np.full((*world.shape,3),(235,239,241),np.uint8); comp[world]=(180,184,181)
colors={"land":(111,161,102),"foot":(202,161,169),"ranges":(190,52,55),"lone":(174,69,188),
        "hill":(224,143,46),"inner_foothills":(255,194,35),"rift":(111,83,116),"sil":(32,25,40),
        "lakes":(58,136,227),"drain":(40,224,232),"passes":(40,234,145),"manual":(250,249,190)}
legend="Red ranges | purple small groups | orange rough-country ink | gold CONFIRMED INNER FOOTHILLS | blue freshwater"
for slug,(_,hill_art) in SHEETS.items():
    root=a.root/slug; previous=a.previous/slug
    mask_path=root/f"intermediates/rf1/{slug}_rf1_masks.npz"
    with np.load(mask_path,allow_pickle=False) as z:
        fields={k:z[k] for k in z.files if not k.startswith("_")}
    with np.load(root/"rough_country_ink.npz",allow_pickle=False) as z:
        fields["hill"]=z["hill"]; fields["inner_foothills"]=z["inner_foothills"]
    inner=fields["inner_foothills"]
    # Neighborhood density can span a foothill mark. Author classes take priority.
    removed={}
    for key in ("ranges","lone","foot","stamp"):
        removed[key]=int((fields[key]&inner).sum())
        fields[key]&=~inner
    assert removed["stamp"]==0,"Confirmed hill ink still contributed to mountain density"
    assert not np.any(inner&~fields["hill"])
    assert not np.any(inner&~fields["land"])
    assert not np.any(inner&fields["lakes"])
    with np.load(previous/f"intermediates/rf1/{slug}_rf1_masks.npz",allow_pickle=False) as z:
        land_changes=int(np.count_nonzero(fields["land"]!=z["land"]))
    pid=np.zeros(inner.shape,np.uint8)
    if slug in ("lp","alturasia"):
        path=PROJECT/f"v3_new_world/modeling/intermediates/rf1/{slug}_manual_passes.json"
        for p in json.loads(path.read_text(encoding="utf-8"))["passes"]:
            polys=[np.array(poly,np.int32) for poly in p["arms"].values()] if p.get("kind")=="junction" else [cv2.convexHull(np.array(p["hull_xy"],np.int32))]
            cv2.fillPoly(pid,[poly.reshape(-1,1,2) for poly in polys],int(p["id"]))
        pid[~fields["land"]]=0
    fields["manual"]=pid>0
    record={"slug":slug,"ruling":"R4: all marked contacts are confirmed inner foothills",
            "inner_foothill_pixels":int(inner.sum()),"hill_pixels":int(fields["hill"].sum()),
            "priority_removed_from_mountain_classes":removed,"land_mask_changes_from_R3":land_changes,
            "source_sha256":sha256(PROJECT/"Review"/hill_art),"raw_extraction_sha256":sha256(mask_path),
            "rough_country_sha256":sha256(root/"rough_country_ink.npz"),"height_status":"not generated"}
    assert not np.any(inner&fields["stamp"])
    assert not np.any(inner&(fields["ranges"]|fields["lone"]))
    resolved=root/"resolved_fields.npz"
    np.savez_compressed(resolved,**fields,author_pass_id=pid,_meta=np.array(json.dumps(record)))
    record["resolved_sha256"]=sha256(resolved)
    art=Image.open(PROJECT/"Review"/hill_art).convert("RGB"); art.thumbnail((1000,1300))
    shape=(art.height,art.width)
    rgb=np.full((*shape,3),(75,146,184),np.uint8)
    for k,col in colors.items(): rgb[nearest_resize(fields[k],shape)]=col
    panel=Image.new("RGB",(art.width*2,art.height+60),"#f4f1e9")
    d=ImageDraw.Draw(panel);d.text((12,8),f"{slug}: HILL ART / R4 - marked contacts resolved as inner foothills",fill="black")
    d.text((12,30),legend,fill="black");panel.paste(art,(0,60));panel.paste(Image.fromarray(rgb),(art.width,60))
    panel.save(out/f"{slug}_review.jpg",quality=94)
    # Native crop centered on the densest cluster of author-resolved marks.
    density=cv2.boxFilter(inner.astype(np.float32),-1,(600,600))
    y,x=np.unravel_index(int(density.argmax()),density.shape); del density
    y0=max(0,min(inner.shape[0]-900,int(y)-450));x0=max(0,min(inner.shape[1]-900,int(x)-450))
    sl=(slice(y0,y0+900),slice(x0,x0+900))
    source_crop=np.asarray(Image.open(PROJECT/"Review"/hill_art).convert("RGB").crop((x0,y0,x0+900,y0+900)))
    overlay=source_crop.copy(); overlay[fields["hill"][sl]]=(224,143,46);overlay[inner[sl]]=(255,194,35)
    Image.fromarray(np.concatenate([source_crop,overlay],axis=1)).save(out/f"{slug}_inner_foothills_native.png")
    record["native_review_crop_xywh"]=[x0,y0,900,900]
    placement=previous/"placement/candidate_transform.json"
    if not placement.exists():
        placement=sorted(previous.glob("placement_attempt*/candidate_transform.json"))[-1]
    transform=Transform(**json.loads(placement.read_text(encoding="utf-8")))
    record["placement"]={"path":str(placement),"sha256":sha256(placement),"status":"R3 proposal reused in identical source frame; not a new fit"}
    for k,col in colors.items(): comp[transform.apply(fields[k])]=col
    (root/"validation.json").write_text(json.dumps(record,indent=2),encoding="utf-8")
    records.append(record)
    cards.append(f'<section><h2>{slug}</h2><a href="{slug}_review.jpg"><img src="{slug}_review.jpg"></a><p><a href="{slug}_inner_foothills_native.png">Native inner-foothill crop</a> · {record["inner_foothill_pixels"]:,} marked pixels resolved; no unresolved contact class remains.</p></section>')
    print(slug,record["inner_foothill_pixels"],"land changes",land_changes,flush=True)
Image.fromarray(comp).resize((2048,962),Image.Resampling.NEAREST).save(out/"WORLD_R4_REVIEW.png")
summary={"ruling":"R4","sheets":records,"inner_foothill_pixels_total":sum(r["inner_foothill_pixels"] for r in records),"unresolved_marked_contact_pixels":0}
(out/"validation.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
(out/"index.html").write_text('<!doctype html><meta charset="utf-8"><title>R4 inner foothills</title><style>body{font:17px system-ui;margin:32px;background:#f4f1e9;color:#252525}img{max-width:100%}section{border-top:1px solid #999;margin-top:28px}</style><h1>Marked contacts resolved as inner foothills</h1><p>Gold marks are author-confirmed hills touching mountains: the innermost foothills where the true mountains begin and rise above them. Orange marks are the other rough-country hill ink. All former grey contact marks are now classified; their ink is excluded from mountain density. These are feature masks, not elevation fields. Geographic placements remain the provisional R3 proposals.</p><img src="WORLD_R4_REVIEW.png">'+''.join(cards),encoding="utf-8")
