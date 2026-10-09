"""Independent source-to-GeoTIFF read-back; does not import exporter or its adapter."""
from __future__ import annotations
import argparse
import csv
import json
import math
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode=True
import numpy as np
from pyproj import CRS,Transformer
import rasterio

from prepare_inputs import PROJECT,read_json,sha256,write_json


def same_values(expected,actual):
    if expected.dtype != actual.dtype or expected.shape != actual.shape:
        return False
    if expected.dtype.kind=="f":
        good=np.isfinite(expected)
        return bool(np.array_equal(np.isnan(expected),np.isnan(actual)) and
                    np.array_equal(expected[good].view(np.uint32),actual[good].view(np.uint32)))
    return bool(np.array_equal(expected,actual))


def master_expected(master,index,window,field):
    y,x,h,w=window
    result=None
    count=np.zeros((h,w),np.uint8)
    for t in index["tiles"]:
        y0,y1=max(y,t["y0"]),min(y+h,t["y1"])
        x0,x1=max(x,t["x0"]),min(x+w,t["x1"])
        if y0>=y1 or x0>=x1:
            continue
        with np.load(master/t["file"],allow_pickle=False) as archive:
            a=archive[field]
            if result is None:
                result=np.empty((h,w),a.dtype)
            result[y0-y:y1-y,x0-x:x1-x]=a[y0-t["y0"]:y1-t["y0"],x0-t["x0"]:x1-t["x0"]]
            count[y0-y:y1-y,x0-x:x1-x]+=1
    if not np.all(count==1):
        raise ValueError("Independent read found missing/overlapping master coverage")
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    out=args.output.resolve()
    if (out/"VALIDATION.json").exists():
        raise FileExistsError("Preserve prior validation; use a new output run")
    manifest=read_json(out/"PRODUCT_MANIFEST.json")
    lock_path=Path(manifest["source_lock"])
    if sha256(lock_path)!=manifest["source_lock_sha256"]:
        raise ValueError("Source lock hash changed")
    lock=read_json(lock_path)
    records=lock_path.parent/"records"
    grid=read_json(records/"grid_and_datum.json")
    contract=read_json(records/"PILOT_CONTRACT.json")
    index=read_json(records/"index.json")
    sources={s["slug"]:s for s in read_json(records/"stitch_input_manifest.json")["sources"]}
    sys.path.insert(0,str(PROJECT/"v3_new_world/modeling/scripts"))
    import cearoi_metric_v1 as metric
    import cearoi_native_geom_v1 as native
    geo=CRS.from_wkt((out/"crs/cearoi_geographic.wkt").read_text())
    geod=geo.get_geod()
    measurement_error=abs(geod.inv(0,0,1,0)[2]-grid["km_per_deg"]*1000)
    rows=[]
    controls=[]
    partition_slug=None
    classes=None
    coordinates={}
    for product in manifest["products"]:
        path=Path(product["path"])
        source=product["source"]
        kind=source["kind"]
        if kind=="native":
            slug=source["slug"]
            s=sources[slug]
            y,x,h,w=source["window_yxhw"]
            if partition_slug!=slug:
                classes=None
                with np.load(s["partition"]["path"],allow_pickle=False) as z:
                    classes=z["cls"]
                partition_slug=slug
            cls=classes[y:y+h,x:x+w]
            if source["field"]=="cls":
                expected=cls.copy()
                mask=np.ones(expected.shape,bool)
            else:
                z=np.load(s["heights"]["path"],mmap_mode="r",allow_pickle=False)
                expected=np.array(z[y:y+h,x:x+w],copy=True)
                del z
                mask=(cls>=2)&np.isfinite(expected)
        elif kind=="master":
            expected=master_expected(Path(source["master"]),index,source["window_yxhw"],source["field"])
            mask=np.isfinite(expected) if expected.dtype.kind=="f" else np.ones(expected.shape,bool)
        else:
            expected=np.load(source["expected_npy"],allow_pickle=False)
            mask=np.isfinite(expected) if expected.dtype.kind=="f" else np.ones(expected.shape,bool)
        with rasterio.open(path) as ds:
            actual=ds.read(1)
            masks=ds.read_masks(1)>0
            crs=CRS.from_wkt(ds.crs.to_wkt())
            sphere_ok=abs(crs.ellipsoid.semi_major_metre-grid["radius_km"]*1000)<1e-7 and abs(crs.ellipsoid.inverse_flattening)<1e-12
            to_geo=Transformer.from_crs(crs,geo,always_xy=True)
            rr=np.linspace(0,ds.height-1,5)
            cc=np.linspace(0,ds.width-1,5)
            yy,xx=np.meshgrid(rr,cc,indexing="ij")
            xx,yy=xx.ravel(),yy.ravel()
            px=ds.transform.c+ds.transform.a*(xx+.5)+ds.transform.b*(yy+.5)
            py=ds.transform.f+ds.transform.d*(xx+.5)+ds.transform.e*(yy+.5)
            lon,lat=to_geo.transform(px,py)
            if kind=="native":
                record=read_json(records/"transforms"/(source["slug"]+".json"))
                native_y,native_x=yy+y,xx+x
                if source["slug"]=="polnaria":
                    fit=record["fitted"]
                    ref=native.PolnariaAzeq(fit)
                    ref_lat=ref.lat(native_y,native_x)
                    ref_x,ref_y=metric.azeq_south_px(lat,lon,fit["center_xy"],fit["px_per_deg_colat"],fit["lon_rotation_deg"],fit["lon_flipped"])
                    error=np.maximum(np.hypot(ref_x-native_x,ref_y-native_y)*ref.radial_km*1000,
                                     np.abs(ref_lat-lat)*grid["km_per_deg"]*1000)
                    ref_lon=(np.degrees(np.arctan2(native_y-fit["center_xy"][1],native_x-fit["center_xy"][0]))-fit["lon_rotation_deg"])
                    if fit["lon_flipped"]:
                        ref_lon=-ref_lon
                else:
                    ref_lat,ref_lon=native.NativeTransform(record).latlon(native_y,native_x)
                    error=metric.gc_km(ref_lat,ref_lon,lat,lon)*1000
            elif kind=="master":
                wy,wx,_,_=source["window_yxhw"]
                g=grid["grids"]["master"]
                ref_lat=metric.WORLD_LAT_MAX-(wy+yy+.5)*(2*metric.WORLD_LAT_MAX/g["H"])
                ref_lon=(wx+xx+.5)*360/g["W"]
                error=metric.gc_km(ref_lat,ref_lon,lat,lon)*1000
            else:
                ref_lon,ref_lat=lon,lat
                error=np.zeros_like(lat)
            finite_error=np.asarray(error)[np.isfinite(error)]
            max_error=float(finite_error.max()) if finite_error.size==len(error) else None
            coord_ok=max_error is not None and max_error<=contract["coordinate_tolerance_m"]
            exact=same_values(expected,actual)
            mask_ok=bool(np.array_equal(mask,masks))
            nodata_ok=math.isnan(ds.nodata) if expected.dtype.kind=="f" else ds.nodata is None
            units_ok=ds.units[0]==source.get("units","1")
            cog_ok=(ds.tags(ns="IMAGE_STRUCTURE").get("LAYOUT")=="COG") if product.get("layout")=="COG" else True
            ok=exact and mask_ok and coord_ok and sphere_ok and nodata_ok and units_ok and cog_ok and sha256(path)==product["sha256"]
            rows.append({"file":str(path.relative_to(out)),"passed":ok,"values_bitexact":exact,"mask_exact":mask_ok,
                         "coordinate_error_m":max_error,"sphere_exact":sphere_ok,"nodata_contract":nodata_ok,
                         "units_preserved":units_ok,
                         "cog_layout":cog_ok,"valid_zero_cells":int(((actual==0)&masks).sum()),
                         "valid_negative_cells":int(((actual<0)&masks).sum()),
                         "valid_255_cells":int(((actual==255)&masks).sum()) if actual.dtype==np.uint8 else None})
            # Desktop validation controls are actual pixel-centre positions and source values.
            iy,ix=int(ds.height//2),int(ds.width//2)
            candidate=np.argwhere(masks)
            if candidate.size:
                iy,ix=map(int,candidate[len(candidate)//2])
                cx,cy=ds.transform*(ix+.5,iy+.5)
                clon,clat=to_geo.transform(cx,cy)
                controls.append({"file":str(path.relative_to(out)).replace("\\","/"),"x":cx,"y":cy,
                                 "longitude":clon,"latitude":clat,"row":iy,"col":ix,
                                 "expected":float(expected[iy,ix]),"dtype":str(expected.dtype)})
        print(f"{'PASS' if ok else 'FAIL'} {path.name}",flush=True)
    classes=None
    with rasterio.open(out/"vrt/join.vrt") as vrt,rasterio.open(out/"master/tile_join_z_dry.tif") as tiff:
        vrt_ok=same_values(tiff.read(1),vrt.read(1)) and np.array_equal(tiff.read_masks(1),vrt.read_masks(1)) and vrt.transform==tiff.transform
    relocated=out/"relocation_check"
    shutil.copytree(out/"vrt",relocated)
    with rasterio.open(relocated/"join.vrt") as moved,rasterio.open(out/"master/tile_join_z_dry.tif") as tiff:
        relocate_ok=same_values(tiff.read(1),moved.read(1))
    magic=(out/"synthetic_only/SYNTHETIC_bed.tif").read_bytes()[:4]
    bigtiff_ok=magic in (b"II+\x00",b"MM\x00+")
    sources_ok=all(sha256(item["path"])==item["sha256"] for item in lock["files"] if item["role"]!="authority")
    snapshots_ok=all(sha256(lock_path.parent/item["snapshot"])==item["sha256"] for item in lock["files"] if item.get("snapshot"))
    tiles_ok=all(sha256(item["path"])==item["sha256"] for item in manifest["master_tiles_used"])
    synthetic_zero=any(r["file"].endswith("SYNTHETIC_bed.tif") and r["valid_zero_cells"]>0 for r in rows)
    negative_land=any("sil_eterna_negative_land_surface" in r["file"] and r["valid_negative_cells"]>0 for r in rows)
    owner255=any(r["file"].endswith("SYNTHETIC_ids.tif") and r["valid_255_cells"]>0 for r in rows)
    gates={"all_rasters":all(r["passed"] for r in rows),"same_grid_vrt":vrt_ok,"relative_path_relocation":relocate_ok,
           "bigtiff":bigtiff_ok,"source_files_unchanged":sources_ok,"master_tiles_unchanged":tiles_ok,
           "frozen_metadata_unchanged":snapshots_ok,
           "valid_zero":synthetic_zero,"negative_land":negative_land,"owner_255_is_valid":owner255,
           "sphere_measurement":measurement_error<1e-6}
    with (out/"CONTROL_POINTS.csv").open("x",encoding="utf-8",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(controls[0]))
        writer.writeheader()
        writer.writerows(controls)
    write_json(out/"VALIDATION.json",{"schema":"cearoi_gis_pilot_validation_v1","programmatic_passed":all(gates.values()),
               "production_ready":False,"gates":gates,"rasters":rows,
               "source_geometry_checks":manifest["geometry_checks"],"equator_one_degree_error_m":measurement_error,
               "desktop_tests":{"QGIS":"not_run","ArcGIS_Pro":"not_run"},
               "source_terrain_acceptance":lock["source_gates"],"real_bathymetry":"not_available",
               "verifier_sha256":sha256(__file__)})
    print("PROGRAMMATIC_PASSED" if all(gates.values()) else "PROGRAMMATIC_FAILED",json.dumps(gates),flush=True)
    raise SystemExit(0 if all(gates.values()) else 1)


if __name__=="__main__":
    main()
