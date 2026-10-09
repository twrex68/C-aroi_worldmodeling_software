"""Validate and render all fresh extraction fields; no terrain generation."""
import json
from pathlib import Path
import html
import numpy as np
from PIL import Image, ImageDraw
from audit_native_v1 import SHEETS
from c1_registration_review_v1 import PROJECT, sha256, nearest_resize, Transform

Image.MAX_IMAGE_PIXELS=None
BASE=PROJECT/"ChatGPT/physical_model/outputs"
OUT=BASE/"fresh_review_20260918_01"
OUT.mkdir(parents=True,exist_ok=False)
world_path=PROJECT/"v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
world=np.load(world_path)
composite=np.full((*world.shape,3),(232,237,241),np.uint8)
composite[world]=(180,184,181)
coverage=np.zeros(world.shape,np.uint8)
records=[]; thumbs=[]; cards=[]
colors={"land":(111,161,102),"foot":(239,203,110),"ranges":(190,52,55),"lone":(174,69,188),
        "hill":(224,143,46),"rift":(111,83,116),"sil":(32,25,40),"lakes":(58,136,227),
        "drain":(40,224,232),"passes":(40,234,145),"manual":(255,240,60)}
legend="Red ranges | purple lone peaks | pale gold foothills | orange hill ink | blue freshwater | green auto passes | yellow author passes"
for slug,(base,hill) in SHEETS.items():
    directory=BASE/("fresh_ela_20260918_01" if slug=="ela_tarem" else "fresh_extraction_20260918_01")/"intermediates/rf1"
    mask_path=directory/f"{slug}_rf1_masks.npz"
    hill_path=(BASE/"kal_ushar_hill_registration_20260918_02/intermediates/rf1" if slug=="kal_ushar" else directory)/f"{slug}_hill_ink_v2.npz"
    pass_path=directory/f"{slug}_passes_v2.npz"
    source=PROJECT/"Review"/(hill if slug=="ela_tarem" else base)
    with np.load(mask_path,allow_pickle=False) as z:
        fields={k:z[k] for k in z.files if not k.startswith("_")}
    with np.load(hill_path,allow_pickle=False) as z: fields["hill"]=z["hill"]
    with np.load(pass_path,allow_pickle=False) as z: fields["manual"]=z["pass_id"]>0
    land=fields["land"]; lakes=fields["lakes"]
    with Image.open(source) as im:
        assert land.shape==(im.height,im.width)
        art=im.convert("RGB"); art.thumbnail((1000,1300))
    for key,field in fields.items():
        assert field.shape==land.shape and field.dtype==bool,(slug,key)
    assert not np.any(lakes&~land),slug
    assert not np.any(fields["ocean"]&land),slug
    assert not np.any(fields["ranges"]&fields["lone"]),slug
    assert np.all(land|fields["ocean"]),slug
    record={"slug":slug,"native_shape":list(land.shape),"counts":{k:int(v.sum()) for k,v in fields.items()},
            "inputs":{str(p):sha256(p) for p in (mask_path,hill_path,pass_path,source)},"structural_checks":"pass"}
    shape=(art.height,art.width)
    rgb=np.full((*shape,3),(75,146,184),np.uint8)
    for k,col in colors.items(): rgb[nearest_resize(fields[k],shape)]=col
    panel=Image.new("RGB",(art.width*2,art.height+60),"#f4f1e9")
    draw=ImageDraw.Draw(panel)
    draw.text((12,8),f"{slug}: source art / FRESH EXTRACTION - awaiting review",fill="black")
    draw.text((12,30),legend,fill="black")
    panel.paste(art,(0,60)); panel.paste(Image.fromarray(rgb),(art.width,60))
    panel.save(OUT/f"{slug}_review.jpg",quality=94)
    thumb=panel.copy(); thumb.thumbnail((700,570)); thumbs.append((slug,thumb))
    rd=BASE/("fresh_refit_kethara_20260918_01" if slug=="kethara" else f"fresh_refits_20260918_{'01' if slug=='lp' else '03'}/{slug}")
    report=json.loads((rd/"report.json").read_text(encoding="utf-8"))
    t=Transform(**json.loads((rd/"candidate_transform.json").read_text(encoding="utf-8")))
    placed={k:t.apply(v) for k,v in fields.items() if k in colors}
    coverage+=placed["land"]
    for k,col in colors.items(): composite[placed[k]]=col
    record["registration"]={"freshwater_excluded_iou":report["results"]["candidate"]["iou_freshwater_excluded_fixed_transform"],
                            "boundary_hit":report["search_boundary_hit"],"report":str(rd/"report.json")}
    np.savez_compressed(OUT/f"{slug}_placed_review_fields.npz",**placed,
                        _meta=np.array(json.dumps({"producer":"review_fresh_extraction_v2.py","status":"review-grid fields only; not terrain or approved geography","transform":str(rd/"candidate_transform.json")})))
    records.append(record)
    cards.append(f'<section><h2>{slug}</h2><a href="{slug}_review.jpg"><img src="{slug}_review.jpg"></a><p>Native frame {land.shape[1]} × {land.shape[0]}. Placement overlap {record["registration"]["freshwater_excluded_iou"]:.1%}; search bound hit: {report["search_boundary_hit"]}.</p><a href="{rd.as_uri()}/placement_review.png">Placement comparison</a></section>')
    print(slug,record["registration"],flush=True)
montage=Image.new("RGB",(1400,600*5),"#f4f1e9")
for i,(slug,thumb) in enumerate(thumbs): montage.paste(thumb,((i%2)*700,(i//2)*600))
montage.save(OUT/"ALL_FRESH_EXTRACTIONS.jpg",quality=93)
comp=Image.fromarray(composite).resize((2048,962),Image.Resampling.NEAREST)
canvas=Image.new("RGB",(2048,1042),"#f4f1e9")
draw=ImageDraw.Draw(canvas)
draw.text((12,12),"Fresh extraction composite - proposed registrations; NOT terrain / NOT approved",fill="black")
draw.text((12,34),legend,fill="black")
draw.text((12,54),"Grey: world-art land outside placed detail; unprocessed southern land remains grey. Coordinates follow world equirectangular frame.",fill="black")
canvas.paste(comp,(0,80)); canvas.save(OUT/"WORLD_EXTRACTION_REVIEW.png")
summary={"_meta":"Fresh source extraction validation; visual approval pending", "sheets":records,
         "cross_sheet_overlap_review_cells":int((coverage>1).sum()),"no_elevation_arrays_loaded":True}
(OUT/"validation.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
(OUT/"index.html").write_text('<!doctype html><meta charset="utf-8"><title>Cëaroi fresh extraction review</title><style>body{font:17px system-ui;margin:32px;background:#f4f1e9;color:#252525}img{max-width:100%;height:auto}section{border-top:1px solid #999;margin-top:28px}p{max-width:1000px}</style><h1>Fresh extraction review</h1><p>All ten sheets re-extracted from art. Ela Tarëm uses its hill-art sheet; Kal Ushar hill art is explicitly registered. These are feature masks, not elevations. Visual approval is required before terrain generation. LP placement reaches a search bound and needs further alignment work.</p><a href="WORLD_EXTRACTION_REVIEW.png"><img src="WORLD_EXTRACTION_REVIEW.png"></a>'+''.join(cards),encoding="utf-8")
