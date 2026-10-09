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
RUN=BASE/"hill_art_v3_20260918_01"
OUT=RUN/"review"
OUT.mkdir(parents=True,exist_ok=False)
world_path=PROJECT/"v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
world=np.load(world_path)
composite=np.full((*world.shape,3),(232,237,241),np.uint8)
composite[world]=(180,184,181)
coverage=np.zeros(world.shape,np.uint8)
records=[]; thumbs=[]; cards=[]
colors={"land":(111,161,102),"foot":(239,203,110),"ranges":(190,52,55),"lone":(174,69,188),
        "hill":(224,143,46),"rift":(111,83,116),"sil":(32,25,40),"lakes":(58,136,227),
        "drain":(40,224,232),"passes":(40,234,145),"manual":(255,240,60),"contact_review":(80,80,80)}
colors["foot"]=(202,161,169)
legend="Red dense mountains | purple small groups | pink ink fringe (not foothills) | orange rough-country stamps | grey unresolved brown contacts"
for slug,(base,hill) in SHEETS.items():
    root=RUN/slug
    directory=root/"intermediates/rf1"
    mask_path=directory/f"{slug}_rf1_masks.npz"
    hill_path=root/"completed_layers/rough_country_ink.npz"
    pass_path=root/"completed_layers/passes.npz"
    source=PROJECT/"Review"/hill
    with np.load(mask_path,allow_pickle=False) as z:
        fields={k:z[k] for k in z.files if not k.startswith("_")}
    with np.load(hill_path,allow_pickle=False) as z:
        fields["hill"]=z["hill"]; fields["contact_review"]=z["contact_review"]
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
    draw.text((12,8),f"{slug}: authoritative HILL ART / R3 extraction - awaiting review",fill="black")
    draw.text((12,30),legend,fill="black")
    panel.paste(art,(0,60)); panel.paste(Image.fromarray(rgb),(art.width,60))
    panel.save(OUT/f"{slug}_review.jpg",quality=94)
    thumb=panel.copy(); thumb.thumbnail((700,570)); thumbs.append((slug,thumb))
    rd=root/"placement"
    if not (rd/"report.json").exists():
        options=[p for p in sorted(root.glob("placement_attempt*")) if p.is_dir() and (p/"report.json").exists()]
        if not options: raise ValueError(f"No completed placement for {slug}")
        rd=options[-1]
    report=json.loads((rd/"report.json").read_text(encoding="utf-8"))
    t=Transform(**json.loads((rd/"candidate_transform.json").read_text(encoding="utf-8")))
    placed={k:t.apply(v) for k,v in fields.items() if k in colors}
    coverage+=placed["land"]
    for k,col in colors.items(): composite[placed[k]]=col
    record["registration"]={"freshwater_excluded_iou":report["results"]["candidate"]["iou_freshwater_excluded_fixed_transform"],
                            "boundary_hit":report["search_boundary_hit"],"report":str(rd/"report.json")}
    np.savez_compressed(OUT/f"{slug}_placed_review_fields.npz",**placed,
                        _meta=np.array(json.dumps({"producer":"review_hill_art_v3.py","status":"R3 review-grid fields only; foot is ink fringe, hill is rough-country evidence, contacts unclassified; not terrain or approved geography","transform":str(rd/"candidate_transform.json")})))
    density_path=directory/f"{slug}_mountain_density_v3.npz"
    with np.load(density_path,allow_pickle=False) as z:
        d=z["density"]
        assert np.isfinite(d).all() and float(d.min())>=0 and float(d.max())<=1.00001
        small=nearest_resize(d,shape)
        heat=np.stack([255-40*small,255-210*small,255-200*small],axis=-1).astype(np.uint8)
        Image.fromarray(heat).save(OUT/f"{slug}_density.jpg",quality=94)
        record["density_max"]=float(d.max()); record["inputs"][str(density_path)]=sha256(density_path)
        del d
    records.append(record)
    cards.append(f'<section><h2>{slug}</h2><a href="{slug}_review.jpg"><img src="{slug}_review.jpg"></a><p>Native hill-art frame {land.shape[1]} × {land.shape[0]}. Placement overlap {record["registration"]["freshwater_excluded_iou"]:.1%}; search bound hit: {report["search_boundary_hit"]}.</p><p><a href="{slug}_density.jpg">Mountain-ink density (white 0, red 1)</a> · <a href="{rd.as_uri()}/placement_review.png">Placement comparison</a> · <a href="{(root/"glyphs").as_uri()}/glyph_class_review.jpg">Glyph separation</a></p></section>')
    print(slug,record["registration"],flush=True)
montage=Image.new("RGB",(1400,600*5),"#f4f1e9")
for i,(slug,thumb) in enumerate(thumbs): montage.paste(thumb,((i%2)*700,(i//2)*600))
montage.save(OUT/"ALL_FRESH_EXTRACTIONS.jpg",quality=93)
comp=Image.fromarray(composite).resize((2048,962),Image.Resampling.NEAREST)
canvas=Image.new("RGB",(2048,1042),"#f4f1e9")
draw=ImageDraw.Draw(canvas)
draw.text((12,12),"ALL TEN HILL-ART SHEETS - R3 extraction composite; proposed registrations; NOT terrain / NOT approved",fill="black")
draw.text((12,34),legend,fill="black")
draw.text((12,54),"Grey: world-art land outside placed detail; unprocessed southern land remains grey. Coordinates follow world equirectangular frame.",fill="black")
canvas.paste(comp,(0,80)); canvas.save(OUT/"WORLD_EXTRACTION_REVIEW.png")
summary={"_meta":"R3 all-hill-art extraction validation; visual approval pending", "sheets":records,
         "cross_sheet_overlap_review_cells":int((coverage>1).sum()),"no_elevation_arrays_loaded":True}
(OUT/"validation.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
(OUT/"index.html").write_text('<!doctype html><meta charset="utf-8"><title>Cëaroi hill-art review R3</title><style>body{font:17px system-ui;margin:32px;background:#f4f1e9;color:#252525}img{max-width:100%;height:auto}section{border-top:1px solid #999;margin-top:28px}p{max-width:1000px}</style><h1>All ten continents: authoritative hill art</h1><p>Hill art supplies coast, water, mountains and rough-country stamps on every continent. Orange ink locates the extent of rough country; it is not a collection of isolated physical hill footprints. Dense mountains form ranges; small groups and lone mountains rise from locally indicated rough land. Unstamped approaches stay smoother. Pink is only diagnostic ink fringe, not physical foothills. Grey marks unresolved brown contacts with mountain ink.</p><p>These are extraction fields, not heights. Mountain density and connected glyph geometry are saved; individual-stamp sizing inside merged ranges remains necessary before size-dependent terrain. The world composite is provisional: LP reaches a fit bound and world-mask sampling/cleanup remains under review.</p><a href="WORLD_EXTRACTION_REVIEW.png"><img src="WORLD_EXTRACTION_REVIEW.png"></a>'+''.join(cards),encoding="utf-8")
