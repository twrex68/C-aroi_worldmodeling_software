"""Stream official 5 m ASCII archive tiles into retained 25 m source windows.
Native archives remain intact. A tile's actual header controls placement; no
filename coordinate inference or synthetic detail is used in the retained grid.
"""
from pathlib import Path
import json,hashlib,subprocess,shutil,io,math,traceback,sys
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import transform_bounds,reproject
from rasterio.enums import Resampling
from pyproj import CRS,Transformer
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'));OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}
binding=cfg['bindings']
native_crs={d:'EPSG:2154' for d in binding}
results=[];archive_reports=[]
for dept,ids in binding.items():
    targets={};tiles=[];failure=None
    try:
        prior=ROOT/cfg['archive_folders'][dept];receipt=read(prior/(dept+'.READBACK.json'));assert receipt['status']=='NATIVE_ARCHIVE_RETAINED'
        archive=ROOT/receipt['archive']
        with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==receipt['sha256']
        crs=CRS.from_user_input(native_crs[dept]);members=[s for s in (prior/(dept+'.listing.txt')).read_text(encoding='utf-8').splitlines() if s.lower().endswith('.asc')];assert members
        for ident in ids:
            row=rows[ident];lat,lon=row['centre_latlon'];half=row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20);h=round(half*1300/25)*25;n=round(2*h/25);epsg=(32600 if lat>=0 else 32700)+int((lon+180)//6)+1
            cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx=round(cx/25)*25;cy=round(cy/25)*25
            targets[ident]=dict(row=row,n=n,epsg=epsg,transform=from_origin(cx-h,cy+h,25,25),height=np.full((n,n),-9999,dtype='float32'),owner=np.zeros((n,n),dtype='uint16'),half=half,context=h/1000)
        with (WORK/(dept+'.tar.stderr.txt')).open('wb') as log:
            process=subprocess.Popen([shutil.which('tar.exe'),'-xOf',str(archive),'--include=*.asc'],stdout=subprocess.PIPE,stderr=log)
            try:
                for ti,member in enumerate(members,1):
                    header=[]
                    while len(header)<6:
                        line=process.stdout.readline();assert line,'Truncated archive stream'
                        if line.strip():header.append(line)
                    fields={a[0].decode().lower():float(a[1]) for a in (line.split() for line in header)};nx=int(fields['ncols']);ny=int(fields['nrows']);res=fields['cellsize'];assert res==5 and nx*ny<80000000
                    raw=b''.join(process.stdout.readline() for _ in range(ny));a=np.loadtxt(io.BytesIO(raw),dtype='float32');assert a.shape==(ny,nx)
                    left=fields['xllcorner'] if 'xllcorner' in fields else fields['xllcenter']-res/2
                    bottom=fields['yllcorner'] if 'yllcorner' in fields else fields['yllcenter']-res/2
                    top=bottom+ny*res;right=left+nx*res;transform=from_origin(left,top,res,res);nodata=fields.get('nodata_value',-9999);good=np.isfinite(a)&(a!=nodata)
                    assert not np.any(good&((a<-15000)|(a>10000)))
                    contributions={}
                    for ident,t in targets.items():
                        bb=transform_bounds(crs,t['epsg'],left,bottom,right,top,densify_pts=21);tr=t['transform'];n=t['n']
                        x0=max(0,math.floor((bb[0]-tr.c)/25)-1);x1=min(n,math.ceil((bb[2]-tr.c)/25)+1);y0=max(0,math.floor((tr.f-bb[3])/25)-1);y1=min(n,math.ceil((tr.f-bb[1])/25)+1)
                        if x1<=x0 or y1<=y0:continue
                        out=np.full((y1-y0,x1-x0),-9999,dtype='float32');dst=from_origin(tr.c+x0*25,tr.f-y0*25,25,25)
                        reproject(a,out,src_transform=transform,src_crs=crs,src_nodata=nodata,dst_transform=dst,dst_crs=f"EPSG:{t['epsg']}",dst_nodata=-9999,resampling=Resampling.average,num_threads=1,warp_mem_limit=64)
                        target=t['height'][y0:y1,x0:x1];owner=t['owner'][y0:y1,x0:x1];take=np.isfinite(out)&(out!=-9999)&(owner==0);target[take]=out[take];owner[take]=ti;contributions[ident]=int(take.sum())
                    tiles.append(dict(member=member,sha256=hashlib.sha256(b''.join(header)+raw).hexdigest(),header=fields,bounds=[left,bottom,right,top],source_crs=crs.to_wkt(),valid_cells=int(good.sum()),contributed_cells=contributions))
                assert not process.stdout.read(1),'Unparsed trailing data in archive stream'
                assert process.wait(timeout=30)==0
            finally:
                if process.poll() is None:process.kill();process.wait()
        archive_reports.append(dict(department=dept,status='STREAMED_AND_READ_BACK',archive=receipt['archive'],archive_sha256=receipt['sha256'],native_tiles=tiles))
    except Exception as exc:
        failure=str(exc);(WORK/(dept+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8');archive_reports.append(dict(department=dept,status='FAILED_OR_PARTIAL',failure=failure,native_tiles=tiles))
    (OUT/(dept+'.NATIVE_TILES.json')).write_text(json.dumps(archive_reports[-1],indent=2),encoding='utf-8')
    for ident,t in targets.items():
        a=t['height'];valid=t['owner']!=0;result=dict(id=ident,bank=t['row']['bank'],provider='IGNFR RGE ALTI 5 m',qualified=False,department=dept,complete_request_set=failure is None)
        if not np.any(valid):result.update(status='FAILED_OR_PARTIAL_SOURCE_READ',failure=failure or 'No valid cells')
        else:
            dest=OUT/(ident+'__'+dept+'.tif');n=t['n']
            with rasterio.open(dest,'w',driver='GTiff',width=n,height=n,count=1,dtype='float32',crs=f"EPSG:{t['epsg']}",transform=t['transform'],nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(a,1)
            with rasterio.open(dest) as ds:assert np.array_equal(ds.read(1),a) and ds.res==(25,25)
            np.savez_compressed(OUT/(ident+'__'+dept+'_support.npz'),native_tile_index=t['owner'])
            result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(dest.relative_to(ROOT)),grid_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),valid_cells=int(valid.sum()),total_cells=n*n,epsg=t['epsg'],spacing_m=25,shape=[n,n],approved_half_km=t['half'],context_half_km=t['context'],height_min=float(a[valid].min()),height_max=float(a[valid].max()),native_archive=receipt['archive'],native_archive_sha256=receipt['sha256'],limitations=['National 5 m product, not a claim of pure lidar lineage.', 'Source correlation/laser mask, imagery, datum confidence, shoreline completeness and exclusions need qualification.', 'Native archives and per-tile headers retained; no height fitting or composition.'])
        (OUT/(ident+'__'+dept+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
(OUT/'NATIVE_TILES.json').write_text(json.dumps(archive_reports,indent=2),encoding='utf-8')
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
