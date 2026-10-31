"""Read-only resolution screen; not imported or used to generate Cëaroi terrain.
REUSE CHECK: c1_dem_anchors_v1, cearoi_f5_metrics_v1, cearoi_render_v1.
Reuse F5 and renderer; adapt native point-sample geometry from retained TIFFs.
No bare-earth qualification, subclass acceptance or network proof is inferred.
"""
import hashlib,io,json,sys,time,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
import cearoi_f5_metrics_v1 as F5
import cearoi_render_v1 as RD

root=Path(__file__).resolve().parents[4];src=Path(sys.argv[1]);out=Path(sys.argv[2]);assert not out.exists()
out.mkdir();started=time.perf_counter();manifest=json.loads((src/'manifest.json').read_text())
page=Image.new('RGB',(1800,2160),'#f5f7f9');draw=ImageDraw.Draw(page)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
draw.text((35,20),'Earth data resolution diagnosis — three 60 × 60 km contexts',font=font,fill='#172e42')
draw.text((35,56),'GLO-30 DSM; fixed renderer and vertical exaggeration 2×. Samples are not qualified terrain subclasses.',font=small,fill='#26394c')
records=[];row=0
with zipfile.ZipFile(src/'earth_reference_raw.zip') as bundle:
    for rec in manifest['examples']:
        data=bundle.read(rec['id']+'.tif');assert hashlib.sha256(data).hexdigest()==rec['sha256']
        with Image.open(io.BytesIO(data)) as im:
            z=np.asarray(im).copy();scale=im.tag_v2[33550]
        dy=scale[1]*111.195;dx=scale[0]*111.195*np.cos(np.radians(rec['south']+.5))
        # Area-average four native point samples per axis for bounded analysis cost.
        z=z.reshape(z.shape[0]//4,4,z.shape[1]//4,4).mean(axis=(1,3));dy*=4;dx*=4
        H,W=z.shape;extent=(H*dy,W*dx);entry=dict(id=rec['id'],continent=rec['continent'],source_sha256=rec['sha256'],scales={})
        for step in (.25,1.,2.):
            sigma=[.5*np.sqrt(max((step/v)**2-1,0)) for v in (dy,dx)]
            filtered=nd.gaussian_filter(z,sigma)
            yy=np.arange(step/2,extent[0],step);xx=np.arange(step/2,extent[1],step)
            iy,ix=np.meshgrid((yy-dy/2)/dy,(xx-dx/2)/dx,indexing='ij')
            a=nd.map_coordinates(filtered,[iy,ix],order=1,mode='nearest')
            Y,X=np.meshgrid(yy,xx,indexing='ij');mask=(Y>=16)&(Y<=extent[0]-16)&(X>=16)&(X<=extent[1]-16)
            n=max(3,int(round(10/step))|1);relief=nd.maximum_filter(a,n)-nd.minimum_filter(a,n)
            gy,gx=np.gradient(a,step*1000);slope=np.degrees(np.arctan(np.hypot(gy,gx)))
            entry['scales'][str(step)]=dict(n_cells=int(mask.sum()),band_rms_m=F5.band_rms(a,step,[(6,15)],mask),
                local_relief_10km_m=float(np.median(relief[mask])),slope_deg_p50_p90=np.percentile(slope[mask],[50,90]).tolist())
            if rec['id'] in ('kansas_east','brazil_interior','highveld') and step in (.25,2.):
                length=int(60/step);cy,cx=np.array(a.shape)//2;crop=a[cy-length//2:cy+length//2,cx-length//2:cx+length//2]
                rgb=Image.fromarray(RD.render(crop,step,exag=2.0)).resize((600,600),Image.Resampling.NEAREST)
                left=40 if step==.25 else 910;top=170+row*660
                page.paste(rgb,(left,top));draw.text((left,top-36),f"{rec['id']} — {step:g} km grid",font=font,fill='#172e42')
                draw.text((left+615,top+10),f"{rec['south']} to {rec['south']+1}°N\n{rec['west']} to {rec['west']+1}°E\n\n60 km square\nNorth up",font=small,fill='#26394c')
                draw.line((left+20,top+570,left+120,top+570),fill='black',width=3);draw.text((left+20,top+540),'10 km',font=small,fill='black')
        if rec['id'] in ('kansas_east','brazil_interior','highveld'):row+=1
        records.append(entry);print(rec['id'],entry['scales']['2.0']['band_rms_m'],flush=True)
image_path=out/'earth_resolution_screen.png';page.save(image_path)
report=dict(purpose='Read-only resolution diagnosis, not morphology acceptance',records=records,
    method='4x4 native sample averaging, physical anisotropic Gaussian antialias, linear sampling to 0.25/1/2 km; 16 km edge inset; F5 6–15 km band; no sea inference from negative DSM heights.',
    caveats=['Approximate latitude-center metric, not geodesic reprojection.','DSM artifacts and land use remain unqualified.','One-degree windows truncate drainage; no connectivity certification.','2 km band values are diagnostics; no 2–6 km fidelity claim.','Fixed 2x vertical exaggeration; raster display uses nearest-neighbor enlargement.'],
    source_manifest_sha256=hashlib.sha256((src/'manifest.json').read_bytes()).hexdigest(),
    code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),image_sha256=hashlib.sha256(image_path.read_bytes()).hexdigest(),seconds=time.perf_counter()-started)
with (out/'READBACK.json').open('x',encoding='utf8') as f:json.dump(report,f,indent=2)
print('completed',report['seconds'],flush=True)
