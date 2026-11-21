"""Run two D02 fixtures at C2 spacing. Each crop reads its native exterior halo."""
import argparse
import importlib.util
from pathlib import Path

import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom
import l3_plains_stage_v153 as plains
from world_model import collision_front_v2 as producer
from world_model.manufactured_join import inputs
from diagnose import D, JP, RC, read, sha, write


def reference_d8(halo, binding, bounds, sanctioned):
    y0,y1,x0,x1=bounds
    ny,_,nx,_=binding["window"]
    sy,sx=binding["subdivisions"]
    g=sheet_geom("lp",*binding["shape"])
    y=ny+(np.arange(y0,y1)[:,None]-sy//2)/sy
    x=nx+(np.arange(x0,x1)[None,:]-sx//2)/sx
    lat,lon=g.latlon(y,x)
    z=halo[y0+1:y1+1,x0+1:x1+1]
    best=np.zeros(z.shape)
    # The signed index -1 means that the registered route ends at a local
    # sanctioned sink or crosses the rectangle's supplied immutable boundary.
    dest=np.full(z.shape,-1,np.int32)
    iy,ix=np.indices(z.shape)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dy or dx): continue
            neighbor=halo[y0+1+dy:y1+1+dy,x0+1+dx:x1+1+dx]
            slope=(z-neighbor)/gc_km(lat,lon,*g.latlon(y+dy/sy,x+dx/sx))
            use=slope>best
            linked=(iy+dy>=0)&(iy+dy<z.shape[0])&(ix+dx>=0)&(ix+dx<z.shape[1])
            target=(iy+dy)*z.shape[1]+ix+dx
            dest[use]=np.where(linked,target,-1)[use]
            best[use]=slope[use]
    if not np.array_equal(best==0,sanctioned):
        raise ValueError("Reference minima differ from sanctioned C2 cells")
    return dest


def generate(root,out):
    pre=read(JP/"PREFLIGHT.json")
    cfg=inputs(root)["contact"]
    binding=read(RC/"bind_r1/out/C2.json")
    source=RC/"chart_r2/out/CHART.npz"
    front=JP/"candidate_r1/out/FRONT.npy"
    assert sha(source)==read(RC/"chart_r2/out/CHART.json")["chart_sha256"]
    assert sha(front)==read(JP/"candidate_r1/out/FRONT.json")["sha256"]
    diagnosis=read(D/"diagnose_r1/out/DIAGNOSIS.json")
    peak=diagnosis["largest"]
    assert peak["chart_yx"]==[449,194]
    old=np.load(front,mmap_mode="r")
    with np.load(source) as chart:
        halo=chart["parent_halo_m"]
        fixed=chart["fixed"]
        sanctioned=chart["sanctioned"]
        owner=chart["owner"]
    base=halo[1:-1,1:-1]
    geom,_=plains.district_latlon_geometry(pre["full_frame"],base.shape)
    cut=pre["plain_first_col"]
    cases=[]
    for name,bounds in (("all_seam",[0,2925,312,cut]),("largest_basin",[289,610,0,cut])):
        y0,y1,x0,x1=bounds
        crop=np.s_[y0:y1,x0:x1]
        parent=base[crop]
        original_fixed=fixed[crop]
        assert (owner[crop]==8).all() and parent.size<=262144
        hold=original_fixed.copy()
        hold[[0,-1],:]=True
        hold[:,[0,-1]]=True
        y,x=np.ogrid[y0:y1,x0:x1]
        lat,lon=geom.latlon(y,x)
        toe=1000.*gc_km(lat,lon,*geom.latlon(y,cut-1))
        toe[:,-1]=0.
        valley=np.minimum.reduce([1000.*gc_km(lat,lon,*geom.latlon(row,x))
                                  for row in pre["front_axis_rows"]])
        args=dict(width_m=1000.*cfg["width_km"][0], wavelength_m=1000.*cfg["front"]["fabric_wavelength_km"],
                  relief_m=cfg["front"]["fabric_amp_m"], enabled=True)
        old_method=producer.carve_front_on_parent(parent,toe,valley,original_fixed,**args)
        assert old_method.tobytes()==old[crop].tobytes()
        rec=reference_d8(halo,binding,bounds,sanctioned[crop])
        z=producer.carve_front_on_parent(parent,toe,valley,hold,reference_receiver=rec,**args)
        assert z.dtype==np.float64 and z[hold].tobytes()==parent[hold].tobytes()
        delta=z-parent
        assert np.all(delta>=0.) and np.any(delta>0)
        # Paired control isolates the effect of the new lever from the extra
        # immutable fixture perimeter. Crop the unchanged D-58 panel separately.
        control=producer.carve_front_on_parent(parent,toe,valley,hold,**args)
        legacy_drops=[]
        control_drops=[]
        for r in diagnosis["minima"]:
            cy,cx=r["chart_yx"]
            if y0<cy<y1-1 and x0<cx<x1-1:
                iy,ix=cy-y0,cx-x0
                for field,tally in ((old_method,legacy_drops),(control,control_drops)):
                    if field[iy-1:iy+2,ix-1:ix+2].min()>=field[iy,ix]:
                        tally.append(r["chart_yx"])
        file=out/(name+".npz")
        np.savez_compressed(file,height=z,bounds=np.asarray(bounds,dtype=np.int64))
        cases.append(dict(name=name,file=file.name,sha256=sha(file),bounds=bounds,cells=z.size,
            fixed_primary=int(original_fixed.sum()),fixed_fixture=int(hold.sum()),
            saved_legacy_exact_cells=z.size,known_legacy_sinks_inside=len(legacy_drops),
            known_sinks_with_fixture_perimeter=len(control_drops),changed_cells=int(np.count_nonzero(delta)),
            positive_uplift_median_m=float(np.median(delta[delta>0])),maximum_uplift_m=float(delta.max()),
            nominal_volume_fraction=float(delta.sum()/(control-parent).sum()),
            unchanged_nominal_editable=int(np.count_nonzero((~hold)&(z==control))),
            limits_and_fixed_pass=True))
    assert all(c["known_sinks_with_fixture_perimeter"]>0 for c in cases)
    write(out/"WINDOWS.json",dict(cases=cases,source_chart=sha(source),saved_d02=sha(front),
        producer=sha(Path(producer.__file__)),full_real_attempt=False,layout=False))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"): p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    generate(a.root,a.out)
