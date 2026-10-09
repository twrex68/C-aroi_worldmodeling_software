"""Bounded whole-sheet similarity refits; proposals only, with every trial retained."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import time
import numpy as np
from PIL import Image, ImageDraw
import c1_registration_review_v1 as geom


def stamp(a, shape, offset):
    out=np.zeros(shape,bool); oy,ox=offset
    y0=max(0,oy); y1=min(shape[0],oy+a.shape[0])
    if y1>y0:
        x=(np.arange(a.shape[1])+ox)%shape[1]
        out[y0:y1,x]=a[y0-oy:y1-oy]
    return out


def overlap_score(a,target,offset):
    """Penalty includes source land outside the latitude frame (never reward clipping)."""
    oy,ox=offset; y0=max(0,oy); y1=min(target.shape[0],oy+a.shape[0])
    if y1<=y0: return 0.
    if 0<=ox and ox+a.shape[1]<=target.shape[1]:
        b=target[y0:y1,ox:ox+a.shape[1]]
    else:
        b=target[y0:y1,(np.arange(a.shape[1])+ox)%target.shape[1]]
    intersection=int((a[y0-oy:y1-oy]&b).sum())
    return intersection/max(1,int(a.sum())+int(target.sum())-intersection)


def search(reduced, full_source_shape, target, baseline, stream):
    _, holes=geom.ocean_and_inland(target)
    target_silhouette=target|holes
    anchor=geom.centroid(target)
    lo_angle=baseline.rotation_deg-10; hi_angle=baseline.rotation_deg+10
    best=None; trials=0
    # One transform for the whole sheet. Native masks are never re-extracted here.
    def sweep(angles, factors, deltas, stage):
        nonlocal best,trials
        for angle in angles:
            rotated=geom.rotate_nearest(reduced[:,::-1] if baseline.reflect else reduced, float(angle))
            box=geom.bbox(rotated); y0,y1,x0,x1=box; cropped=rotated[y0:y1,x0:x1]
            for factor in factors:
                scale=baseline.nominal_scale*float(factor)
                shape=tuple(max(1,round(n*scale)) for n in cropped.shape)
                a=geom.nearest_resize(cropped,shape)
                center_offset=np.rint(anchor-geom.centroid(a)).astype(int)
                for dy,dx in deltas:
                    offset=(int(center_offset[0]+dy),int(center_offset[1]+dx))
                    score=overlap_score(a,target_silhouette,offset)
                    trial={"stage":stage,"rotation_deg":float(angle),"scale_factor":float(factor),
                           "translation_from_centroid_yx":[int(dy),int(dx)],"offset_yx":offset,
                           "silhouette_iou":score}
                    stream.write(json.dumps(trial)+"\n"); trials+=1
                    # Stable ties favor less deviation from the accepted baseline.
                    deviation=abs(angle-baseline.rotation_deg)+100*abs(factor-1)+abs(dy)+abs(dx)
                    rank=(score,-deviation)
                    if best is None or rank>best[0]:
                        transform=geom.Transform(tuple(full_source_shape),tuple(reduced.shape),baseline.reflect,
                            float(angle),box,shape,offset,baseline.world_shape,scale)
                        best=(rank,transform,trial)
    sweep(np.arange(lo_angle,hi_angle+.01,2),np.arange(.94,1.061,.02),
          [(y,x) for y in range(-4,5) for x in range(-4,5)],"coarse")
    b=best[2]; cy,cx=b["translation_from_centroid_yx"]
    sweep(np.arange(max(lo_angle,b["rotation_deg"]-1),min(hi_angle,b["rotation_deg"]+1)+.001,.5),
          np.arange(max(.94,b["scale_factor"]-.01),min(1.06,b["scale_factor"]+.01)+.0001,.005),
          [(y,x) for y in range(max(-4,cy-2),min(4,cy+2)+1) for x in range(max(-4,cx-2),min(4,cx+2)+1)],"fine")
    return best[1],best[2],trials


def run(slug, output):
    start=time.perf_counter(); project=geom.PROJECT; model=project/"v3_new_world/modeling"; rf=model/"intermediates/rf1"
    world_path=rf/"c1/_world_land_red8.npy"; world=np.load(world_path)
    labels_land=world.copy(); labels_land[int(112/120*world.shape[0]):]=False
    labels,_=geom.components(labels_land)
    comp_path=model/"intermediates/registration_components.json"; fits_path=model/"intermediates/rotate_fits.json"
    comps=json.loads(comp_path.read_text()); fits=json.loads(fits_path.read_text()); f=fits[slug]
    target=np.isin(labels,comps[slug]["world_components"])
    native_path=rf/f"{slug}_rf1_masks.npz"; land,lakes=geom.checked_masks(native_path)
    baseline=geom.baseline_transform(land,target,f["reflect"],f["rot"])
    reduced=geom.nearest_resize(land,baseline.reduced_shape)
    with (output/f"{slug}_trials.jsonl").open("x",encoding="utf-8") as stream:
        candidate,best,trials=search(reduced,land.shape,target,baseline,stream)
    constants=project/"v3_new_world/CEAROI_V3_CONSTANTS.md"; geometry=geom.read_geometry(constants)
    report={"_meta":"refit_registration_v1: bounded silhouette registration proposal; not accepted or applied to terrain",
            "slug":slug,"objective":"IoU of full-land detail silhouette and world target with enclosed holes filled; no lake-derived rescaling",
            "search_bounds":{"angle_delta_deg":10,"scale_factor":[.94,1.06],"centroid_offset_px":4},
            "trials":trials,"best_trial":best,"geometry":geometry,"results":{},
            "source_hashes":{str(p):geom.sha256(p) for p in (native_path,world_path,comp_path,fits_path,constants,Path(__file__))}}
    overlays=[]
    placed=[]
    for name,t in (("baseline",baseline),("candidate",candidate)):
        (output/f"{slug}_{name}_transform.json").write_text(json.dumps(asdict(t),indent=2),encoding="utf-8")
        a=t.apply(land); lake=t.apply(lakes); placed.append(a)
        stats,_,_=geom.evaluate(a,lake,target,world,geometry)
        report["results"][name]=stats
        image=np.full((*world.shape,3),(242,239,233),np.uint8)
        image[world]=(185,192,177)
        image[target]=(80,120,200); image[a]=(215,70,55); image[a&target]=(65,100,65)
        image[lake]=(145,95,180)
        overlays.append(image)
    union=target|placed[0]|placed[1]; y0,y1,x0,x1=geom.bbox(union)
    y0=max(0,y0-8); y1=min(world.shape[0],y1+8); x0=max(0,x0-8); x1=min(world.shape[1],x1+8)
    images=[Image.fromarray(a[y0:y1,x0:x1]).resize(((x1-x0)*3,(y1-y0)*3),Image.Resampling.NEAREST) for a in overlays]
    width=max(1100,images[0].width*2); height=images[0].height+100
    panel=Image.new("RGB",(width,height),"#f2efe9"); draw=ImageDraw.Draw(panel)
    draw.text((12,10),f"{slug}: APPROVED BASELINE (left) / REFIT PROPOSAL (right)",fill="black")
    draw.text((12,30),"Green overlap | red detail only | blue world only | purple known freshwater | grey other land",fill="black")
    draw.text((12,50),f"Rotation {baseline.rotation_deg:g} -> {candidate.rotation_deg:g} deg; scale x{best['scale_factor']:.3f}; no island-specific changes",fill="black")
    draw.text((12,70),"Review-grid preview only. Neither transform has changed the native topographic data.",fill="black")
    for index,im in enumerate(images): panel.paste(im,(index*images[0].width,100))
    panel.save(output/f"{slug}_before_after.png")
    dlat=(geometry["north"]-geometry["south"])/world.shape[0]; dlon=360/world.shape[1]
    report["offset_change_degrees_xy"]=[(candidate.offset_yx[1]-baseline.offset_yx[1])*dlon,
                                        -(candidate.offset_yx[0]-baseline.offset_yx[0])*dlat]
    report["search_boundary_hit"]=bool(abs(candidate.rotation_deg-baseline.rotation_deg)>=9.99 or
        best["scale_factor"]<=.94001 or best["scale_factor"]>=1.05999 or max(map(abs,best["translation_from_centroid_yx"]))==4)
    report["elapsed_seconds"]=time.perf_counter()-start
    (output/f"{slug}_refit_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    before=report["results"]["baseline"]["iou_freshwater_excluded_fixed_transform"]
    after=report["results"]["candidate"]["iou_freshwater_excluded_fixed_transform"]
    print(f"{slug}: IoU {before:.3f}->{after:.3f}, angle {candidate.rotation_deg:g}, scale {best['scale_factor']:.3f}, bound={report['search_boundary_hit']}, {report['elapsed_seconds']:.1f}s",flush=True)


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--slug",required=True);ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=False);run(args.slug,args.output)


if __name__=="__main__":main()
