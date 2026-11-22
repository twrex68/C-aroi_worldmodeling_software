"""Measure actual bed coverage and preserve paired elevations on the SHOALS grid."""
import hashlib
import io
import json
import subprocess
from pathlib import Path
import sys

import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.windows import from_bounds
from scipy.ndimage import distance_transform_edt

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'bh21'))
from acquire import HOST, outdir, save
from support import pdal


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def check(out):
    stations=read(D/'stations_r2/out/STATIONS.json')
    assert stations['all_supported']
    old=read(D.parent/'sc21/support_r1/out/SUPPORT.json')
    prev=read(D.parent/'hs22/verify_r2/out/READBACK.json')
    sonar_dir=D.parent/'hs22/acquire_r5/out'
    box=read(sonar_dir/'WINDOW.json')['box']
    sonar_file=sonar_dir/'nodes.npz'
    assert hashlib.sha256(sonar_file.read_bytes()).hexdigest()==prev['nodes_sha256']
    with np.load(sonar_file) as f:
        sonar=f['elevation']
    nr,nc=sonar.shape
    ypix,xpix=np.indices(sonar.shape)
    x,y=box[0]+xpix+.5,box[3]-ypix-.5
    tile=D/'stations_r1/out'/stations['source_tile']
    p=[dict(type='readers.las',filename=str(tile)),dict(type='filters.expression',expression='Classification == 40 && Withheld == 0'),
       dict(type='writers.text',filename='STDOUT',order='X,Y',keep_unspecified=False,precision=6)]
    pts=np.loadtxt(io.BytesIO(pdal(['pipeline','--stdin'],input=json.dumps(p).encode())),delimiter=',',skiprows=1)
    assert len(pts)==stations['nonwithheld_class40']
    # Include all neighbors required by the previous two-metre bin rule.
    pad=3
    occupied=np.zeros((nr+2*pad,nc+2*pad),bool)
    r=(box[3]-np.ceil(pts[:,1])).astype(int)+pad
    c=(np.floor(pts[:,0])-box[0]).astype(int)+pad
    inside=(r>=0)&(r<occupied.shape[0])&(c>=0)&(c<occupied.shape[1])
    occupied[r[inside],c[inside]]=True
    distance=distance_transform_edt(~occupied)[pad:pad+nr,pad:pad+nc]
    url=HOST+'dem/ME_Blue_Hill_Bay_SHOALS_DEM_2017_8528/shoals_dtm.tif'
    # Retain the native window and hash of the complete response, within the small retention budget.
    raw=subprocess.run(['C:/Windows/System32/curl.exe','-fsS','--proto','=https','--max-time','50','--max-filesize','18646281',url],
                       check=True,capture_output=True).stdout
    save(out/'RECEIPTS.json',[dict(url=url,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),name='SHOALS DEM, retained as native window')])
    assert len(raw)==18646281
    with MemoryFile(raw) as mem, mem.open() as ds:
        assert ds.res==(2.,2.)
        rows=np.floor((ds.transform.f-y)/2).astype(int)
        cols=np.floor((x-ds.transform.c)/2).astype(int)
        ro,co=rows.min(),cols.min()
        win=rasterio.windows.Window(int(co),int(ro),int(cols.max()-co+1),int(rows.max()-ro+1))
        a=ds.read(1,window=win,masked=True).filled(np.nan)
        tr=ds.window_transform(win)
        np.savez_compressed(out/'shoals_native.npz',z=a,transform=list(tr)[:6],crs=ds.crs.to_wkt())
    rr,cc=rows-ro,cols-co
    shoal=a[rr,cc]
    shoal_ok=np.isfinite(shoal)&(distance<=2)
    bh=D.parent/'bh21'
    with rasterio.open(bh/'acquire_r2/out/rielg_dtm.tif') as dem, rasterio.open(bh/'measure_r2/out/class40.tif') as bed:
        riegl=dem.read(1,window=from_bounds(*box,dem.transform),masked=True).filled(np.nan)
        br,bc=int(bed.transform.f-box[3]),int(box[0]-bed.transform.c)
        riesup=np.isfinite(riegl)&(distance_transform_edt(bed.read(1)==0)[br:br+nr,bc:bc+nc]<=2)
    sonok=np.isfinite(sonar)
    sx,sy=old['survey_origin_xy']
    dy,dx=old['axis_rc_per_m']
    pitch=old['pitch_m']
    along=(x-sx)*dx-(y-sy)*dy
    cross=(x-sx)*dy+(y-sy)*dx
    wet=np.zeros_like(sonok)
    cells=[]
    for prior in prev['wet']:
        i,j=prior['rc']
        zone=(along>=i*pitch)&(along<(i+1)*pitch)&(cross>=(j-.5)*pitch)&(cross<(j+.5)*pitch)
        holes=zone&~riesup&~sonok
        assert int(holes.sum())==prior['neither']
        wet|=zone
        cells.append(dict(rc=[i,j],previous_gaps=int(holes.sum()),filled=int((holes&shoal_ok).sum()),
                          remaining=int((holes&~shoal_ok).sum())))
    def station(s,t):
        xc,yc=sx+s*dx+t*dy,sy-s*dy+t*dx
        i,j=int(np.floor(box[3]-yc)),int(np.floor(xc-box[0]))
        return dict(s=float(s),t=float(t),shoals=bool(shoal_ok[i,j]),riegl=bool(riesup[i,j]),
                    sonar=bool(sonok[i,j]),shoals_z=float(shoal[i,j]) if shoal_ok[i,j] else None)
    line=[station(s,0) for s in range(116,251)]
    face=[station(5*pitch,(j-.5+(k+.5)/50)*pitch) for j in range(5) for k in range(50)]
    assert sum(v['sonar'] for v in face)==249
    # Require all four one-metre constituent bins for each paired two-metre mean.
    ids=rr*a.shape[1]+cc
    pairs={}
    for name,other,ok in [('riegl',riegl,riesup),('sonar',sonar,sonok)]:
        eligible=wet&ok&shoal_ok
        key=ids[eligible]
        n=np.bincount(key,minlength=a.size)
        used=np.flatnonzero(n==4)
        ri,ci=np.unravel_index(used,a.shape)
        pairs[name+'_xy']=np.stack(tr*(ci+.5,ri+.5),axis=-1)
        pairs[name+'_heights']=np.column_stack((a.ravel()[used],np.bincount(key,weights=other[eligible],minlength=a.size)[used]/4))
    np.savez_compressed(out/'pairs.npz',**pairs)
    save(out/'GAPS.json',dict(cells=cells,wet_bins=int(wet.sum()),stations=line,face=face,
        shoals_riegl_overlap=int((wet&shoal_ok&riesup).sum()),shoals_sonar_overlap=int((wet&shoal_ok&sonok).sum()),
        complete_pairs={name:len(pairs[name+'_xy']) for name in ('riegl','sonar')},source_vertical='NAVD88 Geoid12B'))


if __name__=='__main__':
    check(outdir())
