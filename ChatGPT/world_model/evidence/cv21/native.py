"""Reopen the historical French 5 m MNT and its source polygons at one candidate."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import traceback
import zipfile

import numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import from_origin

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"sq21"))
from references import shape_records
from world_model.evidence.jp21 import sections

D8=[(y,x) for y in (-1,0,1) for x in (-1,0,1) if (y,x)!=(0,0)]


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def sha(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def transformed(xy,tx):
    return np.column_stack(tx.transform(*np.asarray(xy).T))


def overlap(a,b):
    return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]


def upstream_area(z, transform, station, station_box):
    h,w=z.shape
    valid=np.isfinite(z)
    yy,xx=np.indices(z.shape)
    pad=np.pad(z,1,constant_values=np.nan)
    edge=np.zeros(z.shape,dtype=bool)
    best=np.zeros(z.shape)
    ids=np.arange(z.size).reshape(z.shape)
    receiver=ids.copy()
    for dy,dx in D8:
        neighbor=pad[1+dy:h+1+dy,1+dx:w+1+dx]
        edge|=~np.isfinite(neighbor)
        grade=(z-neighbor)/math.hypot(dx,dy)
        take=grade>best
        receiver[take]=ids[take]+dy*w+dx
        best[take]=grade[take]
    target=receiver.ravel()
    count=np.ones(z.size,dtype=np.int32)
    exposed=edge.ravel().copy()
    for k in np.argsort(-z.ravel(),kind="stable")[:valid.sum()]:
        j=target[k]
        if j!=k:
            count[j]+=count[k]
            exposed[j]|=exposed[k]
    gx,gy=transform*(xx+.5,yy+.5)
    # Winding test in the original transformed 50 m station quadrilateral.
    corners=np.array(station_box)
    signs=[]
    for a,b in zip(corners,np.roll(corners,-1,axis=0)):
        signs.append((b[0]-a[0])*(gy-a[1])-(b[1]-a[1])*(gx-a[0]))
    inside=(np.min(signs,axis=0)>=0)|(np.max(signs,axis=0)<=0)
    options=np.flatnonzero((inside&valid).ravel())
    if not len(options):
        raise ValueError("No native ground in prior 50 m station footprint")
    delta=np.hypot(gx.ravel()[options]-station[0],gy.ravel()[options]-station[1])
    # Physical channel witness follows maximum accumulation inside the existing coarse cell.
    outlet=int(options[np.lexsort((options,delta,-count[options]))[0]])
    central=int(options[delta.argmin()])
    def describe(k):
        return dict(center_2154=[float(gx.ravel()[k]),float(gy.ravel()[k])],cells=int(count[k]),
                    area_km2=float(count[k]*25.e-6),native_graph_touches_boundary_or_nodata=bool(exposed[k]))
    trace=[outlet]
    while target[trace[-1]]!=trace[-1] and len(trace)<4500:
        trace.append(int(target[trace[-1]]))
    return dict(maximum_accumulation_in_original_cell=describe(outlet),nearest_cell=describe(central),
                downstream_path_2154=np.column_stack((gx.ravel()[trace],gy.ravel()[trace])).tolist(),
                chart_resolution_m=5)


def run(root,out):
    scope=read(HERE/"NATIVE_SCOPE.json")
    witness_path=root/scope["witness_file"]
    assert sha(witness_path)==scope["witness_sha256"]
    selected=next(w for w in read(witness_path)["witnesses"] if w["candidate_id"]==scope["candidate_id"])
    assert selected["station_en"]==scope["station_en"]
    obs=selected["observations"]
    assert len(obs)==81
    tx=Transformer.from_crs(scope["projected_epsg"],2154,always_xy=True)
    points=transformed([r["exact_projected_xy"] for r in obs],tx)
    center=transformed([scope["station_en"]],tx)[0]
    xmin,ymin,xmax,ymax=obs[40]["contributing_25m_cell_bbox"]
    box=transformed([(xmin,ymin),(xmax,ymin),(xmax,ymax),(xmin,ymax)],tx)
    # An independent upstream area test uses a 4.8 km window on the provider's lattice.
    west=math.floor((center[0]-2400+2.5)/5)*5-2.5
    north=math.ceil((center[1]+2400-2.5)/5)*5+2.5
    transform=from_origin(west,north,5,5)
    n=962
    limits=(west,north-5*n,west+5*n,north)
    z=np.full((n,n),np.nan,np.float32)
    base=root/"ChatGPT/world_model/evidence/LP_R04_20261025"
    dem_meta=read(base/"district_france_mosaic_20261110/out/bauges.READBACK.json")
    sources=[]
    footprints=[dict() for _ in obs]
    used_tiles=[]
    for part in dem_meta["inputs"]:
        dirpath=(root/part["readback"]).parent
        catalog=next(v for v in read(dirpath/"NATIVE_TILES.json") if v["department"]==part["department"])
        tiles=[t for t in catalog["native_tiles"] if overlap(t["bounds"],limits) and t["valid_cells"]]
        if not tiles:
            continue
        archive=root/part["native_archive"]
        assert sha(archive)==part["native_archive_sha256"]==catalog["archive_sha256"]
        wanted={t["sha256"]:t for t in tiles}
        proc=subprocess.Popen(["tar.exe","-xOf",str(archive),*[t["member"] for t in tiles]],stdout=subprocess.PIPE)
        try:
            for _ in tiles:
                head=[proc.stdout.readline() for _ in range(6)]
                fields={row.split()[0].decode().lower():float(row.split()[1]) for row in head}
                raw=b"".join(proc.stdout.readline() for _ in range(int(fields["nrows"])))
                key=hashlib.sha256(b"".join(head)+raw).hexdigest()
                t=wanted.pop(key)
                assert fields==t["header"] and fields["cellsize"]==5
                a=np.loadtxt(io.BytesIO(raw),dtype=np.float32,ndmin=2)
                left,bottom,right,top=t["bounds"]
                row,col=round((north-top)/5),round((left-west)/5)
                assert abs(north-top-row*5)<1e-3 and abs(left-west-col*5)<1e-3
                ys,xs=max(0,row),max(0,col)
                ye,xe=min(n,row+a.shape[0]),min(n,col+a.shape[1])
                piece=a[ys-row:ye-row,xs-col:xe-col]
                dest=z[ys:ye,xs:xe]
                ok=np.isfinite(piece)&(piece!=fields["nodata_value"])&~np.isfinite(dest)
                dest[ok]=piece[ok]
                used_tiles.append(dict(archive=part["department"],member=t["member"],sha256=key,cells=int(ok.sum())))
            assert not wanted and not proc.stdout.read(1) and proc.wait()==0
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
        folder=archive.parent
        lines=(folder/(part["department"]+".listing.txt")).read_text(encoding="utf8").splitlines()
        # Read the provider's original source polygon and attributes, retaining geometry directions.
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as pack:
            for ext in ("shp","dbf","prj"):
                end="source."+ext
                members=[l for l in lines if l.casefold().endswith("/"+end)]
                assert len(members)==1
                data=subprocess.check_output(["tar.exe","-xOf",str(archive),members[0]])
                pack.writestr(end,data)
        with zipfile.ZipFile(buf) as pack:
            for feature,crs in shape_records(pack,"source.shp",limits):
                geom=feature["geometry"]
                hits=rasterize([(geom,1)],out_shape=z.shape,transform=transform,all_touched=True,dtype="uint8")
                ident=part["department"]+"/"+feature["id"]
                for j,row in enumerate(obs):
                    l,b,r,t=row["contributing_25m_cell_bbox"]
                    polygon=transformed([(l,b),(r,b),(r,t),(l,t)],tx)
                    px,py=(~transform)*tuple(polygon.T)
                    i0,i1=int(py.min()),math.ceil(py.max())
                    j0,j1=int(px.min()),math.ceil(px.max())
                    values=hits[i0:i1,j0:j1]
                    if values.any():
                        footprints[j][ident]=feature["properties"]
        sources.append(dict(department=part["department"],sha256=part["native_archive_sha256"]))
    ij=(~transform)*tuple(points.T)
    sampled=z[np.floor(ij[1]).astype(int),np.floor(ij[0]).astype(int)]
    assert np.isfinite(sampled).all()
    area=upstream_area(z,transform,center,box)
    np.savez_compressed(out/"NATIVE_5M.npz",height=z,transform=np.array(tuple(transform)[:6]),section_xy=points)
    return dict(station_en=scope["station_en"],station_2154=center.tolist(),source=scope["witness_sha256"],
                original_ground_archives=sources,verified_tiles=used_tiles,source_polygons_by_sample=footprints,
                raw_5m_heights=sampled.tolist(),point_profile_measure=sections.add_row(sampled.astype(float))["measure"],
                native_catchment=area,valid_native_cells=int(np.isfinite(z).sum()),
                limitations="5 m point samples measure posting sensitivity. Production comparisons use 50 m support. Source polygon overlap is reported for the bounding box surrounding each transformed block.")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        res=run(args.root,args.out)
        (args.out/"NATIVE.json").write_text(json.dumps(res,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
