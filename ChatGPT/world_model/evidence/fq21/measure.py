"""Matched section tests on retained D02 references and the frozen D-55 terrain."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
import rasterio
from pyproj import Transformer

SITES = {
    "pallars_prepyrenees": (25831,338115.,4683745.,"IGME CAT11902, Collegats gorge"),
    "bauges": (4326,6.0563,45.7648,"CAUE 74 viewpoint UP2-PE01, Cheran at the outer thrust"),
    "canterbury_foothills": (27200,2401484.,5742398.,"NZMG monitoring station, Rakaia River at the Gorge below the bridge"),
}
AXIAL_STATIONS = (-750,-500,-250,250,500,750)
OFFSETS = np.arange(-2000.,2001.,50.)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def section(elev, span):
    """Observable incision below bilateral shoulders, width at half this relief."""
    z = elev[np.abs(OFFSETS)<=span]
    x = OFFSETS[np.abs(OFFSETS)<=span]
    if not np.isfinite(z).all():
        return dict(status="incomplete_numeric_support")
    core = np.flatnonzero(abs(x)<=400)
    floor = core[np.argmin(z[core])]
    if abs(x[floor])==400:
        return dict(status="uncertain_axis_at_search_limit")
    # Use the weaker shoulder so both valley sides can actually enclose the section.
    left = np.median(z[x<=-.75*span])
    right = np.median(z[x>=.75*span])
    depth = min(left,right)-z[floor]
    if depth<=0:
        return dict(status="no_bilateral_relief")
    half = z[floor]+depth/2
    lo = np.flatnonzero(z[:floor]>=half)
    hi = np.flatnonzero(z[floor+1:]>=half)
    if not len(lo) or not len(hi):
        return dict(status="open_section")
    i,j = lo[-1],floor+1+hi[0]
    xl=x[i]+(half-z[i])*(x[i+1]-x[i])/(z[i+1]-z[i])
    xr=x[j-1]+(half-z[j-1])*(x[j]-x[j-1])/(z[j]-z[j-1])
    return dict(status="measured",width_m=float(xr-xl),incision_m=float(depth),floor_offset_m=float(x[floor]),
                floor_m=float(z[floor]),shoulders_m=[float(left),float(right)],half_height_m=float(half))


def agg(samples):
    result={}
    for span in (1000,2000):
        rows=[v["measure"][str(span)] for v in samples if v["measure"][str(span)]["status"]=="measured"]
        result[str(span)] = dict(count=len(rows),attempted=len(samples))
        for key in ("width_m","incision_m"):
            result[str(span)][key]=np.quantile([r[key] for r in rows],[0,.5,1]).tolist() if rows else None
    return result


def add_row(elev, **details):
    return dict(**details,elev_m=[float(v) if np.isfinite(v) else None for v in elev],
                measure={str(span):section(elev,span) for span in (1000,2000)})


def earth(root,candidate):
    name=candidate["candidate_id"]
    rec=candidate["retained_evidence"]
    path=root/rec["grid"]
    assert sha(path)==rec["grid_sha256"] and sha(root/rec["path"])==rec["sha256"]
    epsg,x,y,label=SITES[name]
    with rasterio.open(path) as ds:
        assert ds.res==(25.,25.) and ds.transform.b==ds.transform.d==0
        e,n=Transformer.from_crs(epsg,ds.crs,always_xy=True).transform(x,y)
        raw=ds.read(1)
        ok=(ds.read_masks(1)>0)&np.isfinite(raw)&~np.isin(raw,(-9999,-32768,-32767))
        h,w=raw.shape
        grouped=raw.reshape(h//2,2,w//2,2)
        grid=grouped.mean(axis=(1,3),dtype=float)
        grid[~ok.reshape(grouped.shape).all(axis=(1,3))]=np.nan
        def sample(east,north):
            iy=np.floor((ds.transform.f-north)/50).astype(int)
            ix=np.floor((east-ds.transform.c)/50).astype(int)
            vals=grid[iy.clip(0,len(grid)-1),ix.clip(0,grid.shape[1]-1)].copy()
            vals[(iy<0)|(iy>=len(grid))|(ix<0)|(ix>=grid.shape[1])]=np.nan
            return vals
        # Estimate reach direction before measuring by fitting low ground within
        # a single 900 m circle about the published map point.
        dy,dx=np.mgrid[-900:901:50,-900:901:50]
        disk=(dx*dx+dy*dy)<=900**2
        low=sample(e+dx[disk],n+dy[disk])
        assert np.isfinite(low).all()
        pts=np.column_stack((dx[disk],dy[disk]))[low<=np.quantile(low,.10)]
        eig,basis=np.linalg.eigh(np.cov(pts.T))
        along=basis[:,-1]
        if along[1]<0: along=-along
        cross=np.array([along[1],-along[0]])
        lat,lon=candidate["centre_latlon"]
        tx=Transformer.from_crs(ds.crs,f"+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m",always_xy=True)
        rows=[]
        for station in AXIAL_STATIONS:
            ex=e+station*along[0]+OFFSETS*cross[0]
            ny=n+station*along[1]+OFFSETS*cross[1]
            u,v=tx.transform(ex,ny)
            # Allow 100 m inward for the complete 2x2 source footprints.
            assert max(np.max(np.abs(u)),np.max(np.abs(v)))<24900
            rows.append(add_row(sample(ex,ny),station_m=station))
        return dict(id=name,label=label,source=rec["grid"],sha256=rec["grid_sha256"],station_input=[epsg,x,y],
            projected_epsg=ds.crs.to_epsg(),origin_en=[e,n],along_unit=along.tolist(),cross_unit=cross.tolist(),
            axis_eigenvalue_ratio=float(eig[-1]/eig[0]),profiles=rows,summary=agg(rows),qualified=False)


def run(root,out):
    # The V-section has exactly linear sides. Its two outer shoulder medians
    # for a 2 km half-span sit at 1750 m, giving a 175 m incision and 1750 m width.
    v=section(.1*abs(OFFSETS),2000)
    assert v["incision_m"]==175 and v["width_m"]==1750
    assert section(OFFSETS,2000)["status"]!="measured"
    missing=abs(OFFSETS).copy()
    missing[8]=np.nan
    assert section(missing,2000)["status"]=="incomplete_numeric_support"
    ev=root/"ChatGPT/world_model/evidence"
    cat=ev/"ncr13/catalogue_r1/out/catalogue/D02-front/LONG_LIST.json"
    cases=[earth(root,row) for row in json.loads(cat.read_text(encoding="utf-8-sig"))["candidates"] if row["candidate_id"] in SITES]
    assert len(cases)==3
    # Apply the same statistic to actual saved mountain panels across their two
    # known eastward valley axes at the upstream edge (full structural uplift).
    from cearoi_metric_v1 import KM_PER_DEG
    frame=json.loads((ev/"bf14/baseline_r1/out/CONFIG.json").read_text(encoding="utf8"))["frame"]
    dy=frame["dlat_deg"]*.999999*KM_PER_DEG*1000
    runs=json.loads((ev/"mj21/probe_r1/out/RUNS.json").read_text(encoding="utf8"))
    fixture={}
    for size in (193,257):
        rows=[]
        ident=f"{size}_LP-E008"
        info=next(v for v in runs if v["case"]==ident)
        with np.load(ev/f"mj21/probe_r1/out/{ident}.npz") as data:
            z=data["height_m"]
        assert hashlib.sha256(z.tobytes()).hexdigest()==info["hashes"]["height_m"]
        for port in info["outlets"]:
            y=port["fixture_outlet"][0]
            xp=(np.arange(size)-y)*dy
            assert xp[0]<=-2000 and xp[-1]>=2000
            rows.append(add_row(np.interp(OFFSETS,xp,z[:,0]),axis_row=y,reservoir=port["reservoir"]))
        fixture[str(size)]=dict(profiles=rows,summary=agg(rows))
    report=dict(analytic_checks_pass=True,offsets_m=OFFSETS.tolist(),reference=cases,manufactured=fixture,
                bank_qualification=False,eligible_front_cores=0,source_admissions=0)
    (out/"MEASURES.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,required=True,type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        run(args.root,args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
