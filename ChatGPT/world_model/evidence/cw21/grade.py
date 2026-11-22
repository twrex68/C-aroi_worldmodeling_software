"""Test the selected valley's measurement support against the original feature footprints."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.windows import Window
from rasterio.warp import transform_geom, transform_bounds

D=Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def pin(p,d):
    with p.open("rb") as stream:
        assert hashlib.file_digest(stream,"sha256").hexdigest()==d, p
    return p


def bounded_median(samples,invalid):
    low=np.median(np.where(invalid,-np.inf,samples))
    high=np.median(np.where(invalid,np.inf,samples))
    return [float(low) if np.isfinite(low) else None,float(high) if np.isfinite(high) else None]


def run(root):
    scope=read(D.parent/"cv21/NATIVE_SCOPE.json")
    wfile=pin(root/scope["witness_file"],scope["witness_sha256"])
    w=next(v for v in read(wfile)["witnesses"] if v["candidate_id"]==scope["candidate_id"])
    obs=w["observations"]
    points=np.array([r["dem_25m_origin_row_col"] for r in obs],int)
    t,l=points.min(axis=0)
    b,r=points.max(axis=0)+2
    with rasterio.open(pin(root/w["source_dem"],w["source_dem_sha256"])) as ds:
        tf=ds.window_transform(Window(l,t,r-l,b-t))
        crs=ds.crs
    records={}
    for row in w["consultation"]:
        if row.get("status")=="RETAINED" and row.get("format")=="wfs_json" and row["semantic"] in ("water","works"):
            records[row["key"]]=row
    for file in sorted(D.glob("acquire_r*/out/ACQUISITION.json")):
        for row in read(file)["responses"]:
            if row["status"]=="RETAINED" and row["format"]=="wfs_json" and row["semantic"] in ("water","works"):
                records[row["key"]]=row
    matched={}
    for key,row in records.items():
        raw=read(pin(root/row["path"],row["sha256"]))
        complete=raw.get("numberMatched")==len(raw["features"]) if "numberMatched" in raw else False
        marks=[]
        cover=[]
        for col in obs:
            left,bottom,right,top=transform_bounds(crs,f"EPSG:{row['epsg']}",*col["contributing_25m_cell_bbox"])
            a,bmin,c,d=row["bbox"]
            cover.append(bool(complete and left>=a and bottom>=bmin and right<=c and top<=d))
        used={}
        for feat in raw["features"]:
            if not feat.get("geometry"):
                continue
            geom=transform_geom(f"EPSG:{row['epsg']}",crs,feat["geometry"])
            bb=rasterio.features.bounds(geom)
            win_bounds=rasterio.transform.array_bounds(b-t,r-l,tf)
            if bb[2]<win_bounds[0] or bb[0]>win_bounds[2] or bb[3]<win_bounds[1] or bb[1]>win_bounds[3]:
                continue
            mask=rasterize([(geom,1)],out_shape=(b-t,r-l),transform=tf,all_touched=True,dtype="uint8")
            where=[i for i,(y,x) in enumerate(points) if mask[y-t:y-t+2,x-l:x-l+2].any()]
            if where:
                used[feat["id"]]=dict(indices=where,properties=feat["properties"])
                marks.extend(where)
        matched[key]=dict(coverage=cover,marks=sorted(set(marks)),features=used,role=row["semantic"],sha256=row["sha256"])
    masks={}
    for role in ("water","works"):
        ids=set(i for row in matched.values() if row["role"]==role for i in row["marks"])
        masks[role]=np.array([i in ids for i in range(len(obs))])
    def covered(names):
        return np.logical_or.reduce([np.array(matched[n]["coverage"]) for n in names if n in matched] or [np.zeros(81,bool)])
    hydro=covered(["water_areas","ign_water"]) & covered(["water_segments","water_axes","ign_water_lines"])
    works=covered(["roads","ign_road_recovered"]) & covered(["buildings","ign_buildings"]) & covered(["linear_works","ign_linear_works"]) & covered(["surface_works","ign_surface_works"])
    problem=masks["water"]|masks["works"]
    x=np.array([r["offset_m"] for r in obs])
    z=np.array([r["elevation_m"] for r in obs])
    reports=[]
    for item in w["span_reports"]:
        half=item["half_span_m"]
        f=item["floor_sample_index"]
        banks=item["width_bracketing_sample_indices"]
        central=abs(x)<=400
        between=(np.arange(81)>=banks[0]) & (np.arange(81)<=banks[3])
        shoulders=[(s*x>=.75*half)&(s*x<=half) for s in (-1,1)]
        contributing=central|between|shoulders[0]|shoulders[1]
        missing=~(hydro&works)
        damage=problem|missing
        bands=[bounded_median(z[s],damage[s]) for s in shoulders]
        lo=[v[0] for v in bands]
        hi=[v[1] for v in bands if v[1] is not None]
        # If one shoulder is wholly unknown it can lower the weaker-shoulder median.
        depth=[min(lo)-z[f] if None not in lo else None, min(hi)-z[f] if hi else None]
        floor_clear=not bool(damage[f])
        brackets_clear=not bool(damage[banks].any())
        invariant=bool(floor_clear and not damage[central|between].any() and depth[0] is not None and
                       depth[1] is not None and abs(depth[1]-depth[0])<1.e-7)
        reports.append(dict(full_span_m=2*half,measurement=item["measurement"],floor_index=f,bank_indices=banks,
            floor_mapped_ground_clear=floor_clear,banks_mapped_ground_clear=brackets_clear,
            water_on_floor=bool(masks["water"][f]),works_on_floor=bool(masks["works"][f]),
            marked_bank_indices=[int(i) for i in banks if problem[i]],
            missing_coverage_samples=int(missing[contributing].sum()),critical_mapped_water_samples=int(masks["water"][contributing].sum()),
            critical_mapped_works_samples=int(masks["works"][contributing].sum()),weaker_shoulder_incision_interval_if_floor_fixed_m=depth,
            numerically_invariant_under_mapped_exclusions=invariant))
    native=read(D.parent/"cv21/coverage_r1/out/NATIVE.json")
    station_xy=w["station_en"]
    lon,lat=Transformer.from_crs(crs,4326,always_xy=True).transform(*station_xy)
    a,b=np.array(w["structural_role_evidence"]["first_downstream_mapped_structural_crossing"]["trace_segment_en"])
    to_utm=Transformer.from_crs(2154,crs,always_xy=True)
    line=np.column_stack(to_utm.transform(*np.array(native["native_catchment"]["downstream_path_2154"]).T))
    def det(x,y):
        return x[...,0]*y[...,1]-x[...,1]*y[...,0]
    hits=[]
    for start,end in zip(line,line[1:]):
        u,v=end-start,b-a
        den=det(u,v)
        if abs(den)<1e-12:
            continue
        s,t=det(a-start,v)/den,det(a-start,u)/den
        if 0<=s<=1 and 0<=t<=1:
            hits.append((start+s*u).tolist())
    laser=[bool(row) and all("laser" in attrs.get("ORIGINE","").lower() for attrs in row.values())
           for row in native["source_polygons_by_sample"]]
    return dict(candidate=w["candidate_id"],station_wgs84_lon_lat=[lon,lat],
                native_5m_intersections_with_exact_50m_thrust_segment=hits,laser_provenance_samples=sum(laser),
                grade_scope="Mapped water and works completeness and constituent elevation sensitivity; source provenance, exposure and tectonic role are separate.",records=matched,spans=reports)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"):
        p.add_argument("--"+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        (args.out/"GRADE.json").write_text(json.dumps(run(args.root),indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
