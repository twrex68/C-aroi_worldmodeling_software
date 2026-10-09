"""Assemble audit/refit review and quantify outstanding geography/code questions."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import c1_registration_review_v1 as g

ROOT=g.PROJECT; OUT=ROOT/"ChatGPT/physical_model/outputs"; REVIEW=OUT/"review_20260918_01"


def put(name,obj):
    (REVIEW/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding="utf-8")


def islands():
    model=ROOT/"v3_new_world/modeling"; rf=model/"intermediates/rf1"
    world=np.load(rf/"c1/_world_land_red8.npy"); w=world.copy(); w[int(112/120*w.shape[0]):]=False
    labels,sizes=g.components(w)
    comps=json.loads((model/"intermediates/registration_components.json").read_text())
    t=g.Transform(**json.loads((OUT/"refit_kethara_20260918_01/kethara_candidate_transform.json").read_text()))
    with np.load(rf/"kethara_rf1_masks.npz") as z: placed=t.apply(z["land"])
    own=set(comps["kethara"]["world_components"])
    rows=[]
    for lab in np.unique(labels[placed]):
        if not lab or lab in own: continue
        m=labels==lab; y,x=np.where(m); overlap=int((m&placed).sum())
        owners=[name for name,c in comps.items() if int(lab) in c["world_components"]]
        rows.append({"component":int(lab),"world_pixels":int(m.sum()),"overlap_pixels":overlap,
                     "assigned_to":owners,"centroid_lon":float((x.mean()+.5)*360/world.shape[1]),
                     "centroid_lat":float(84.375-(y.mean()+.5)*168.75/world.shape[0])})
    rows.sort(key=lambda r:-r["overlap_pixels"])
    y0,y1,x0,x1=g.bbox(placed); y0=max(0,y0-10); y1=min(world.shape[0],y1+15);x0=max(0,x0-12);x1=min(world.shape[1],x1+12)
    rgb=np.full((*world.shape,3),(242,239,233),np.uint8);rgb[world]=(180,180,180)
    rgb[np.isin(labels,list(own))]=(70,115,190);rgb[placed&~world]=(220,100,90)
    rgb[placed&world]=(50,135,75)
    scale=4;im=Image.fromarray(rgb[y0:y1,x0:x1]).resize(((x1-x0)*scale,(y1-y0)*scale),Image.Resampling.NEAREST)
    canvas=Image.new("RGB",(max(900,im.width),im.height+85),"#f2efe9");canvas.paste(im,(0,85));d=ImageDraw.Draw(canvas)
    d.text((10,10),"Kethara: world islands overlapped by detail, but excluded from saved target",fill="black")
    d.text((10,30),"Blue: saved target | grey: other world land | green: detail/world overlap | red: detail-only",fill="black")
    d.text((10,50),"Numbers are cached world component IDs. No island has been reassigned.",fill="black")
    for row in rows:
        if row["world_pixels"]<8:continue
        yy,xx=np.where(labels==row["component"])
        px=int((xx.mean()-x0)*scale);py=int((yy.mean()-y0)*scale)+85
        d.rectangle((px-3,py-2,px+29,py+12),fill="white");d.text((px,py),str(row["component"]),fill="black")
    canvas.save(REVIEW/"kethara_excluded_islands.png")
    put("kethara_excluded_islands.json",{"_meta":"summarize_review_v1; correspondence candidates, not author rulings", "components":rows})


def clamp_audit():
    rf=ROOT/"v3_new_world/modeling/intermediates/rf1"; slug="lp"
    paths=sorted((rf/"b1").glob("lp_eroded_K200*_b2.npy"),key=lambda p:p.stat().st_mtime)
    raw_path=paths[-1]; raw=np.load(raw_path,mmap_mode="r"); final=np.load(rf/"cont_elev_lp_rf1.npy",mmap_mode="r")
    with np.load(rf/"lp_rf1_masks.npz") as z:land=z["land"];lakes=z["lakes"]
    reg=json.loads((rf.parent/"registration_all.json").read_text())[slug]
    count=0;up=0;down=0;sum_delta=0.;max_up=0.;max_down=0.;validn=0
    for y in range(0,raw.shape[0],128):
        a=raw[y:y+128]; old=final[y:y+128]; valid=land[y:y+128]&~lakes[y:y+128]&(a>=0)
        lat=reg["lat_deg"][1]-np.arange(y,y+a.shape[0])/raw.shape[0]*abs(np.diff(reg["lat_deg"])[0])
        t=np.clip((abs(lat)-50)/30,0,1);ceil=8424-t*t*(3-2*t)*(8424-2950)
        delta=np.minimum(a,ceil[:,None])-old
        vals=delta[valid];validn+=vals.size;changed=np.abs(vals)>1e-3
        count+=int(changed.sum());up+=int((vals>1e-3).sum());down+=int((vals< -1e-3).sum())
        sum_delta+=float(vals.sum());max_up=max(max_up,float(vals.max()));max_down=min(max_down,float(vals.min()))
    put("lp_clamp_audit.json",{"_meta":"Counterfactual clamp only, reproducing R-B1-7c from l3_continent_rf1.py; not a new terrain product or approved correction",
        "raw_source":str(raw_path),"raw_sha256":g.sha256(raw_path),"compared_nonnegative_nonlake_land_cells":validn,
        "changed_cells":count,"raised_cells":up,"lowered_cells":down,"sum_delta_m":sum_delta,
        "mean_delta_over_compared_cells_m":sum_delta/validn,"max_raise_m":max_up,"max_lower_m":max_down,
        "limitations":"Uses saved pre-refit latitude convention, excludes negative raw cells/pit-fill, no erosion rerun; final correction must be re-finalized from preserved source."})


def main():
    REVIEW.mkdir(exist_ok=False)
    islands();clamp_audit()
    reports=[]
    for path in OUT.glob("refit_*/*_refit_report.json"):
        reports.append((path,json.loads(path.read_text())))
    lines=["# Physical-model review — 2026-09-18", "", "Native RF1/v6 data audited; registrations below are proposals, not adopted.", "",
        "| Sheet | Fixed baseline IoU | Candidate IoU | Angle | Scale factor | Search boundary | Review |",
        "|---|---:|---:|---:|---:|---|---|"]
    for path,r in reports:
        slug=r["slug"];b=r["results"]["baseline"];c=r["results"]["candidate"];trial=r["best_trial"]
        link=(path.parent/f"{slug}_before_after.png").as_posix()
        lines.append(f"| {slug} | {b['iou_freshwater_excluded_fixed_transform']:.3f} | {c['iou_freshwater_excluded_fixed_transform']:.3f} | {trial['rotation_deg']:g} | {trial['scale_factor']:.3f} | {r['search_boundary_hit']} | [Before/after](<{link}>) |")
    lines += ["", "IoU is a pixel-overlap diagnostic, not physical area or proof of geographic correctness. Baselines use a fixed transform, so they differ from the defective pass-2 scores.",
        "", "## Extraction and terrain review", "", "All ten source/mask comparisons were visually inspected. Art and fields align at overview scale; fine stamp and sub-pixel coastal detail remain native-resolution review questions.", ""]
    for path in sorted((OUT/"native_audit_20260918_01").glob("*_extraction_review.jpg")):
        slug=path.name.replace("_extraction_review.jpg","")
        relief=path.parent/f"{slug}_approved_v6_relief.jpg"
        lines.append(f"- {slug}: [source and extraction](<{path.as_posix()}>) · [approved v6 relief](<{relief.as_posix()}>)")
    lines += ["", "## Decisions before stitching", "",
        "1. Kethara target omits offshore world components overlapped by the detailed sheet. Review labelled islands before assigning them or accepting a fit optimized against an incomplete target.",
        "2. Candidates at search bounds are unresolved, not converged optima. All trials and transforms are retained.",
        "3. LP finalizer has an abrupt polar cap inconsistent with the stated taper. The audit quantifies a counterfactual correction; current v6 remains untouched.",
        "4. Adopted registrations affect physical scale/latitude. Check terrain dependencies before treating existing native elevations as correctly georeferenced under a refit.",
        "5. Choose treatment of residual coastline differences after registration review; the prior choice 'refit first' did not yet authorize either map to replace the other.",
        "", "No stitched topography, bathymetry or climate output has been produced at this gate."]
    (REVIEW/"REVIEW.md").write_text("\n".join(lines),encoding="utf-8")
    print(REVIEW)


if __name__=="__main__":main()
