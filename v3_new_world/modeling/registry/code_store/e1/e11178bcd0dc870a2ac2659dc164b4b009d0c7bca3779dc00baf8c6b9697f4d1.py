"""Bounded audit experiment: exact production erosion kernels, interpreted.

Read-only production inputs. Never writes to production, never adopts results.
The NumPy/SciPy runtime lacks Numba; an explicit decorator-only shim imports the
unchanged Python kernel bodies. The compiled-signature assertion is disabled for
this audit ONLY, and every report says interpreted/unvalidated against JIT.
Usage: python terrain_pilot_v1.py prepare|run [case]
"""
from pathlib import Path
import os, sys, json, time, hashlib, types, argparse
ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'ChatGPT/s12v2 audit'
OUT = BASE / 'experiments/terrain_pilot_v1'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'ChatGPT/.python-packages'))
sys.path.insert(0, str(ROOT / 'v3_new_world/modeling/scripts'))
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
shim = types.ModuleType('numba')
def njit(*args, **kwargs):
    if args and callable(args[0]): return args[0]
    return lambda f: f
shim.njit = njit
sys.modules['numba'] = shim
import cearoi_erosion_v6 as engine
import cearoi_s12_sheet_geom_v1 as geometry
engine.require_compiled = lambda kernels: None
RF = ROOT / 'v3_new_world/modeling/intermediates/rf1'
CASES = [
 dict(id='kt_fjord', slug='kal_torith', cy=972,cx=1157,field='20260927_v1',label='KT fjord upland x quantile 0.5'),
 dict(id='lp_volcanic', slug='lp',cy=5627,cx=7981,field='20260927_v2',label='LP largest volcanic range / island'),
 dict(id='lp_himalayan',slug='lp',cy=4259,cx=3460,field='20260927_v2',label='LP largest Himalayan range'),
 dict(id='et_canyon',slug='ela_tarem',cy=1535,cx=2326,field='20260927_v2',label='ET canyon plateau 30000'),
]
META = dict(producer='terrain_pilot_v1.py',status='AUDIT_ONLY_NOT_CANON',
 implementation='unchanged erosion_v6/v4 Python kernel bodies, no Numba; compiled assertion bypassed; not JIT-equivalence validated',
 model='late-stage no-uplift continuation, not replay of full driver v33',
 constants=dict(native_size=128,rim_cells=16,coast_hold_cells=3,summit_filter_cells=9,
    dt_years=100000,n_steps=12,total_Myr=1.2,K_base=0.00125,D_base_m2_per_year=0.3,
    uplift_m_per_year=0,refinement_factor=2,initial_refinement='bilinear, no added noise'),
 limitations=['Crop boundary drainage area is truncated; global routing is unproven.',
 '2x interpolated initial data creates numerical degrees of freedom, not independent source information.',
 'No glacial, sediment/delta reconfiguration, seam, or integrity pipeline rerun follows these tests.',
 'No production fields are overwritten or accepted.'])

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_json(p,obj):
    with Path(p).open('x',encoding='utf8') as f: json.dump(obj,f,indent=2)
def save_npz(p,**kw):
    if p.exists(): raise FileExistsError(p)
    np.savez_compressed(p,_meta=json.dumps(META),**kw)
def metrics(z,geom,mask):
    dy=float(np.median(np.hypot(geom['gyy'],geom['gxy'])))
    dx=float(np.median(np.hypot(geom['gyx'],geom['gxx'])))
    if not mask.any(): return dict(cells=0)
    mins=(z<=ndi.minimum_filter(z,size=3,mode='nearest')) & mask
    hp=z-ndi.gaussian_filter(z,sigma=(3/dy,3/dx))
    dyz,dxz=np.gradient(z.astype(float))
    det=geom['gyy']*geom['gxx']-geom['gxy']*geom['gyx']
    gy=(dyz*geom['gxx']-dxz*geom['gxy'])/det
    gx=(-dyz*geom['gyx']+dxz*geom['gyy'])/det
    hpdy,hpdx=np.gradient(hp)
    txx=ndi.gaussian_filter(hpdx**2,(8/dy,8/dx)); tyy=ndi.gaussian_filter(hpdy**2,(8/dy,8/dx))
    txy=ndi.gaussian_filter(hpdx*hpdy,(8/dy,8/dx))
    coherence=np.sqrt((txx-tyy)**2+4*txy**2)/np.maximum(txx+tyy,1e-9)
    return dict(cells=int(mask.sum()),local_minima_count=int(mins.sum()),
      elevation_p01_p50_p99_m=np.percentile(z[mask],[1,50,99]).tolist(),
      highpass_3km_std_m=float(hp[mask].std()),
      slope_p50_p95_m_per_km=np.percentile(np.hypot(gx,gy)[mask],[50,95]).tolist(),
      directional_coherence_8km_mean=float(coherence[mask].mean()),
      metric_note='Coherence is raster-axis tensor: useful within-grid diagnostic, not exact rotation-invariant on skew grid.')

def shade(z,geom,water,lo,hi):
    dyz,dxz=np.gradient(z.astype(float))
    det=geom['gyy']*geom['gxx']-geom['gxy']*geom['gyx']
    gy=(dyz*geom['gxx']-dxz*geom['gxy'])/det/1000
    gx=(-dyz*geom['gyx']+dxz*geom['gyy'])/det/1000
    # Fixed physical slope and illumination; display is identical in all variants.
    illum=np.zeros(z.shape)
    for az,w in [(315,0.6),(45,0.2),(270,0.2)]:
        a=np.deg2rad(az); elev=np.deg2rad(40)
        illum+=w*np.clip((-gx*np.sin(a)*np.cos(elev)-gy*np.cos(a)*np.cos(elev)+np.sin(elev))/np.sqrt(1+gx*gx+gy*gy),0,1)
    pal=np.array([[193,210,172],[208,200,146],[167,153,127],[151,143,137],[232,230,218]],float)
    u=np.clip((z-lo)/max(hi-lo,1)*4,0,3.999)
    i=u.astype(int); a=u-i
    col=pal[i]*(1-a[...,None])+pal[i+1]*a[...,None]
    col*= (0.5+0.7*illum[...,None])
    col[water]=[34,66,87]
    return Image.fromarray(np.uint8(np.clip(col,0,255)))

def panel(case,pack,variants):
    z=pack['z']; g={k:pack[k] for k in ['gyy','gxy','gyx','gxx','area_km2']}
    lo,hi=np.percentile(z[~pack['water']],[1,99]) if (~pack['water']).any() else (0,1)
    ims=[('Unchanged baseline',shade(z,g,pack['water'],lo,hi))]
    for name,v,gv in variants:
        water=ndi.zoom(pack['water'].astype(np.uint8),v.shape[0]/z.shape[0],order=0).astype(bool) if v.shape!=z.shape else pack['water']
        ims.append((name,shade(v,gv,water,lo,hi)))
    canvas=Image.new('RGB',(512*len(ims),610),(247,245,238));d=ImageDraw.Draw(canvas)
    try: font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    except OSError: font=ImageFont.load_default()
    for i,(label,im) in enumerate(ims):
        canvas.paste(im.resize((512,512),Image.Resampling.NEAREST),(i*512,60))
        d.text((i*512+12,32),label,fill=(30,30,30),font=font)
    d.text((12,7),case['label']+' | identical physical hillshade + elevation scale',fill=(30,30,30),font=font)
    d.text((12,579),'AUDIT ONLY | 128 native cells, 16-cell held rim | 1.2 Myr erosion, zero uplift | no new source detail',fill=(30,30,30),font=font)
    return canvas

def prepare():
    OUT.mkdir(parents=True,exist_ok=False)
    provenance=dict(META,python=sys.version,modules={m:str(sys.modules[m].__file__) for m in ['numpy','scipy']},
       source_hashes={n:sha(ROOT/'v3_new_world/modeling/scripts'/n) for n in ['cearoi_erosion_v6.py','cearoi_erosion_v4.py','cearoi_s12_sheet_geom_v1.py']},script_hash=sha(__file__),cases=[])
    previews=[]
    for c in CASES:
        print('PREPARE',c['id'],flush=True)
        slug=c['slug']; hpath=RF/f'drainage_integrity_20260929_r1_{slug}/{slug}_elev_integrity.npy'
        fpath=RF/f'uplift_field_{c["field"]}_{slug}/{slug}_uplift_field.npz'
        a=np.load(hpath,mmap_mode='r');y0=c['cy']-64;x0=c['cx']-64
        sl=(slice(y0,y0+128),slice(x0,x0+128)); z=np.array(a[sl],np.float32)
        field=np.load(fpath)
        def crop(k): return np.array(field[k][sl])
        protect=crop('protect').astype(bool);water=crop('outlets').astype(bool)
        # Source outlets are sea/lake seeds, not inferred solely from height.
        rim=np.minimum.reduce(np.broadcast_arrays(np.arange(128)[:,None],np.arange(128)[None,:],127-np.arange(128)[:,None],127-np.arange(128)[None,:]))
        coast=ndi.binary_dilation(water,iterations=3)
        summits=(z==ndi.maximum_filter(z,size=9)) & ((z-ndi.minimum_filter(z,size=9))>1)
        held=protect|coast|summits|(rim<16)
        taper=np.clip((rim-16)/16,0,1)
        movable=~held
        outlets=water.copy();outlets[0,:]=True;outlets[-1,:]=True;outlets[:,0]=True;outlets[:,-1]=True
        geom=geometry.sheet_geom(slug,*a.shape).geom_grid(np.arange(y0,y0+128),np.arange(x0,x0+128))
        data=dict(z=z,protect_source=protect,water=water,held=held,outlets=outlets,movable=movable,
          K=crop('k_mult')*0.00125*taper,D=crop('d_mult')*0.3*taper,acc=crop('acc_crit_km2'),taper=taper,**geom)
        save_npz(OUT/f'{c["id"]}_baseline.npz',**data)
        info=dict(c,source_height=str(hpath.relative_to(ROOT)),source_field=str(fpath.relative_to(ROOT)),
          source_height_bytes=hpath.stat().st_size,source_height_mtime_ns=hpath.stat().st_mtime_ns,
          origin_yx=[y0,x0],window_shape=[128,128],
          native_crop_sha256=hashlib.sha256(z.tobytes()).hexdigest(),movable_cells=int(movable.sum()),
          water_cells=int(water.sum()),protected_source_cells=int(protect.sum()),held_summits=int(summits.sum()),
          baseline_metrics=metrics(z,geom,movable),metric_cell_lengths_km=[float(np.median(np.hypot(geom['gyy'],geom['gxy']))),float(np.median(np.hypot(geom['gyx'],geom['gxx'])))])
        provenance['cases'].append(info)
        preview=panel(c,data,[]); preview.save(OUT/f'{c["id"]}_baseline.png')
        print(json.dumps(info),flush=True)
    write_json(OUT/'provenance.json',provenance)

def refine_pack(pack,c):
    coords=np.linspace(0,127,255); yy,xx=np.meshgrid(coords,coords,indexing='ij')
    def resample(a,order): return ndi.map_coordinates(a.astype(float),[yy,xx],order=order,mode='nearest')
    p={k:resample(pack[k],0).astype(bool) for k in ['water','held','outlets','movable']}
    p.update({k:resample(pack[k],1) for k in ['z','K','D','acc']})
    y0=c['cy']-64;x0=c['cx']-64
    g=geometry.sheet_geom(c['slug']).geom_grid(y0+coords,x0+coords)
    for k in ['gyy','gxy','gyx','gxx']:g[k]/=2
    g['area_km2']/=4
    p.update(g)
    return p

def run(case_id):
    c=next(c for c in CASES if c['id']==case_id)
    pack=dict(np.load(OUT/f'{case_id}_baseline.npz'))
    variants=[]; reports=[]
    for name,p in [('native',pack),('refined2x',refine_pack(pack,c))]:
        dest=OUT/f'{case_id}_{name}.npz'
        if dest.exists(): raise FileExistsError(dest)
        geom={k:p[k] for k in ['gyy','gxy','gyx','gxx','area_km2']}
        t=time.perf_counter();print('START',case_id,name,p['z'].shape,flush=True)
        out,rep=engine.erode(p['z'],geom=geom,protect=p['held'],outlets=p['outlets'],
          params=dict(K=p['K'],D=p['D'],n_steps=12,dt=100000),
          uplift=np.zeros(p['z'].shape),acc_crit_km2=p['acc'],track_mask=p['movable'],fill_mode='drain')
        rep['interpreted_kernels']=rep.pop('compiled'); rep['compilation_status']='NOT_COMPILED'
        delta=out-p['z']; m=p['movable']; b=metrics(p['z'],geom,m); after=metrics(out,geom,m)
        assessment=dict(variant=name,seconds_wall=time.perf_counter()-t,
          delta_p01_p50_p99_m=np.percentile(delta[m],[1,50,99]).tolist(),
          delta_min_max_m=[float(delta[m].min()),float(delta[m].max())],
          held_max_abs_change_m=float(np.max(np.abs(delta[p['held']]))),
          water_max_abs_change_m=float(np.max(np.abs(delta[p['water']]))) if p['water'].any() else 0,
          local_minima_count_change=after['local_minima_count']-b['local_minima_count'],baseline=b,after=after,
          new_height_detail_claim='none: any difference comes from numerical evolution of interpolated baseline',
          engine_report=rep)
        save_npz(dest,z=out,z_initial=p['z'],delta=delta,held=p['held'],water=p['water'],movable=m,**geom)
        write_json(OUT/f'{case_id}_{name}_report.json',dict(_meta=META,**assessment))
        reports.append(assessment);variants.append((name+' 1.2 Myr',out,geom))
        print('DONE',case_id,name,json.dumps({k:v for k,v in assessment.items() if k not in ['baseline','after','engine_report']}),flush=True)
        panel(c,pack,variants).save(OUT/f'{case_id}_{name}_comparison.png')
    write_json(OUT/f'{case_id}_summary.json',dict(_meta=META,case=c,variants=reports))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare','run']);ap.add_argument('case',nargs='?');args=ap.parse_args()
    if args.mode=='prepare':prepare()
    else:run(args.case)
