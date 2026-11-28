"""Bounded source lookup for the 24/74 gap on two independent native geographic grids."""
import argparse,json,os,sys,traceback
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window,from_bounds
from rasterio.transform import from_origin
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
OUTLETS='drainage/northeastern-lake/fine-grades-v1/both-marked-outlet-grades-50m.npz'
from world_model.evidence.la33.location import POLICY

HERE=Path(__file__).resolve().parent
EV=HERE.parent
STORE=Path('F:/LP-terrain')
BANK='terrain/northeastern-drawn-river/river-banks-v1/river-and-banks.vrt'
WATER='water/northeastern-drawn-river/lake-to-estuary-v1/river.vrt'
TARGET='b24_74_00'
NOD=-9999.

def save(p,data):
    p.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def dispatch(fn):
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:fn(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise

def context():
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    site=next(r for r in load_json(EV/'le34/survey_r1/out/CONTACTS.json')['contacts'] if r['id']==TARGET)
    declared.require_inside('lp',site['owner'],root=root)
    check=load_json(EV/'le34/survey_r1/out/COURSES.json')
    assert check['exact'][TARGET]==[50] and file_identity(STORE/OUTLETS)==check['divergent_outlets_source']
    fr=site['source']['frame'];w=site['width'];h=site['height']
    a=from_origin(fr['lon_w']-w*fr['dlon_deg'],fr['lat_n'],fr['dlon_deg'],fr['dlat_deg'])
    bounds=(a.c,a.f+h*a.e,a.c+w*a.a,a.f)
    for rel,mf in [(BANK,'northeastern-river-dry-banks-v1'),(WATER,'northeastern-lake-to-existing-estuary-50m-v1')]:
        assert file_identity(STORE/rel)==load_json(STORE/'releases'/(mf+'.json'))['files'][rel]
    return site,fr,a,bounds

def extent(src,bounds,halo=0):
    win=from_bounds(*bounds,src.transform)
    l=max(0,int(np.floor(win.col_off+.00000001))-halo);t=max(0,int(np.floor(win.row_off+.00000001))-halo)
    r=min(src.width,int(np.ceil(win.col_off+win.width-.00000001))+halo);b=min(src.height,int(np.ceil(win.row_off+win.height-.00000001))+halo)
    return Window(l,t,max(0,r-l),max(0,b-t))

def physical(src,bounds,halo=0):
    win=extent(src,bounds,halo)
    if win.width<=0 or win.height<=0:return None,None,None
    raw=src.read([1,2],window=win,masked=True).astype('float64').filled(np.nan)
    return raw,src.window_transform(win),win

def aligned_cells(src,aff,h,w):
    yy,xx=np.mgrid[0:h,0:w];x=aff.c+(xx+.5)*aff.a;y=aff.f+(yy+.5)*aff.e
    row=np.floor((y-src.transform.f)/src.transform.e).astype(int);col=np.floor((x-src.transform.c)/src.transform.a).astype(int)
    valid=(row>=0)&(col>=0)&(row<src.height)&(col<src.width)
    out=np.full((2,h,w),np.nan)
    if valid.any():
        i=int(row[valid].min());j=int(col[valid].min())
        win=Window(j,i,int(col[valid].max()-j+1),int(row[valid].max()-i+1))
        pair=src.read([1,2],window=win,masked=True).astype('float64').filled(np.nan)
        out[:,valid]=pair[:,row[valid]-i,col[valid]-j]
    return out
