"""Read-only S5 audit. Writes only new audit JSON; never imports production main routines.

Authority: physical master, R3-R12 (R12 confirmed by author in audit task).
This is validation, not a terrain rebuild or empirical-constant sweep.
Use the bundled CPython 3.12 runtime and existing project packages. No installation.
"""
from pathlib import Path
import sys, json, ast, hashlib, datetime, argparse, gc

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / 'ChatGPT/.python-packages'))
import numpy as np
from scipy import ndimage as ndi

RF = PROJECT / 'v3_new_world/modeling/intermediates/rf1'
SCRIPTS = PROJECT / 'v3_new_world/modeling/scripts'
RANGES = RF / 'ranges_20260918_v3'
SLUGS = ['lp','karas_guran','alturasia','arisca_ulthwain','ela_tarem','kethara',
         'kal_ushar','kal_torith','sironia','maris','polnaria']
OUT = PROJECT / 'ChatGPT/physical_model/outputs/s5_audit_20260919_01'
S8 = np.ones((3,3), bool)

def info(p):
    s = p.stat()
    return {'path': str(p.relative_to(PROJECT)), 'bytes': s.st_size, 'mtime_ns': s.st_mtime_ns}

def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))

def save(name, data):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / (name + '.json')
    data = {'audit_producer': str(Path(__file__).relative_to(PROJECT)),
            'audit_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'numpy': np.__version__, **data}
    with p.open('x', encoding='utf-8') as f: json.dump(data, f, indent=2)
    print('SAVED', name, flush=True)

def metadata():
    inventory = {}
    for version in (8,9,10):
        d = RF / f'heights_r7_20260918_v{version}'
        rows = []
        for s in SLUGS:
            p = d / f'{s}_elev_r7.npy'
            row = {'slug':s,'complete_triplet':all((d / (s + suffix)).exists() for suffix in
                    ('_elev_r7.npy','_elev_r7.json','_elev_r7_aux.npz'))}
            if p.exists():
                h=np.load(p,mmap_mode='r'); row.update(info(p)); row.update(shape=list(h.shape),dtype=str(h.dtype))
            rows.append(row)
        inventory[str(version)] = rows
    reports=[]
    for s in SLUGS:
        r=readj(RANGES / f'{s}_ranges.json')
        h=readj(RF / 'heights_r7_20260918_v9' / f'{s}_elev_r7.json')['stats']
        reports.append({'slug':s, 'range_circles':r['counts']['ranges_drawn'],
                        'measured_passes':sum(x['passes'] for x in r['ranges']),
                        'measured_valleys':sum(x['valleys'] for x in r['ranges']),
                        'height_passes':h['saddle_passes']+h['narrow_passes'],
                        'highest_range_ceiling_m':max(x['range_ceiling_m'] for x in h['ranges']),
                        'sheet_max_m':h['max_m'], 'km_per_px':h['km_per_px']})
    scripts={}
    for p in SCRIPTS.glob('*.py'):
        if p.name.startswith(('c1_','l3_heights_r7','l3_ranges_from','l3_polnaria','l3_render_heights')):
            text=p.read_text(encoding='utf-8-sig'); ast.parse(text)
            scripts[p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),**info(p)}
    save('inventory', {'inventory':inventory,'range_vs_height_reports':reports,'scripts':scripts})

def range_audit(slug):
    rp=RANGES / f'{slug}_ranges.npz'
    hp=RF / 'heights_r7_20260918_v9' / f'{slug}_elev_r7.npy'
    before=[info(p) for p in (rp,hp)]
    h=np.load(hp,mmap_mode='r')
    with np.load(rp) as z:
        rid=z['range_id']; rm=z['range_mnt']; lone=z['lone_mnt']; amb=z['amb_mnt']; owner=z['owner']
        meta=json.loads(str(z['_meta']))
    outside=rm & (rid==0)
    wrong=rm & (rid>0) & (owner!=rid)
    maximum=float(np.max(h))
    def values(mask):
        x=h[mask]
        return {'pixels':int(mask.sum()),'min_m':float(x.min()) if x.size else None,
                'mean_m':float(x.mean()) if x.size else None,'max_m':float(x.max()) if x.size else None,
                'below_500_px':int((x<500).sum()),'below_1500_px':int((x<1500).sum())}
    result={'slug':slug,'inputs':before,'shape':list(h.shape),'dtype':str(h.dtype),
            'range_pixels':int(rm.sum()),'range_members_outside_all_circles':values(outside),
            'range_members_inside_other_owner_circle_px':int(wrong.sum()),
            'max_by_class':{k:values(m) for k,m in [('range',rm),('lone',lone),('ambiguous',amb)]},
            'sheet_max_m':maximum,'ceiling_px_by_class':{k:int(((h>=8423.99)&m).sum()) for k,m in
                [('range',rm),('lone',lone),('ambiguous',amb)]}}
    if slug=='polnaria':
        mp=RF/'polnaria_20260918_v5/polnaria_rf1_masks.npz'
        with np.load(mp) as z: land=z['land']
    else:
        mp=PROJECT/'ChatGPT/physical_model/outputs'/meta['generation']/slug/'resolved_fields.npz'
        with np.load(mp) as z: land=z['land']
    result['land_px']=int(land.sum()); result['negative_land_px']=int(((h<0)&land).sum())
    result['zero_land_px']=int(((h==0)&land).sum())
    result['nonzero_outside_land_px']=int(((h!=0)&~land).sum())
    result['nonfinite_px']=sum(int((~np.isfinite(h[i:i+256])).sum()) for i in range(0,h.shape[0],256))
    result['inputs_unchanged'] = before==[info(p) for p in (rp,hp)]
    save('range_'+slug,result)

def lakes():
    slug='lp'; d=RF/'heights_r7_20260918_v10'; hp=d/'lp_elev_r7.npy'
    paths=[hp,d/'lp_elev_r7_aux.npz',PROJECT/'ChatGPT/physical_model/outputs/inner_foothills_v4_20260918_01/lp/resolved_fields.npz']
    before=[info(p) for p in paths]
    h=np.load(hp,mmap_mode='r')
    with np.load(paths[1]) as z: lake=z['lakes']
    with np.load(paths[2]) as z: land=z['land']; original=z['lakes']; drain=z['drain']
    lab,n=ndi.label(lake,S8); objects=ndi.find_objects(lab)
    rm=readj(RANGES/'lp_ranges.json'); rw=max(4,int(.25*rm['characteristic_stamp_width_px']))
    bodies=[]
    for i,sl in enumerate(objects,1):
        if sl is None: continue
        sl=tuple(slice(max(0,v.start-rw-2),min(h.shape[k],v.stop+rw+2)) for k,v in enumerate(sl))
        body=lab[sl]==i; hs=h[sl]
        ring=ndi.binary_dilation(body,S8,iterations=rw)&land[sl]&~lake[sl]
        shore=ndi.binary_dilation(body,S8)&land[sl]&~lake[sl]
        x=hs[body]; level=float(x.mean())
        bodies.append({'body':i,'pixels':int(body.sum()),'surface_min_m':float(x.min()),
            'surface_max_m':float(x.max()),'ring_actual_mean_m':float(hs[ring].mean()),
            'surface_below_actual_ring_mean_m':float(hs[ring].mean()-level),
            'immediate_shore_min_m':float(hs[shore].min()),
            'immediate_shore_below_lake_px':int((hs[shore]<level).sum())})
    direct=lake & ndi.binary_dilation(~land,S8)
    ch=drain&land&~lake; clab,cn=ndi.label(ch,S8); cobjects=ndi.find_objects(clab)
    st=readj(PROJECT/'ChatGPT/physical_model/outputs/inner_foothills_v4_20260918_01/lp/intermediates/rf1/lp_rf1_stats.json')
    fx,fy=st['falls_xy']; channels=[]
    for i,sl in enumerate(cobjects,1):
        yy,xx=np.where(clab[sl]==i); yy=yy+sl[0].start; xx=xx+sl[1].start
        if len(yy)<50:continue
        dd=np.hypot(yy-fy,xx-fx); order=np.argsort(-dd); vals=h[yy[order],xx[order]]
        dif=np.diff(vals)
        channels.append({'component':i,'pixels':len(yy),'height_min_m':float(vals.min()),
                         'height_max_m':float(vals.max()),'radial_order_uphill_steps':int((dif>1e-4).sum()),
                         'radial_order_largest_uphill_m':float(max(0,dif.max()))})
    save('lp_lakes_v10', {'inputs':before,'inputs_unchanged':before==[info(p) for p in paths],
          'original_lake_px':int(original.sum()),'remaining_lake_px':int(lake.sum()),
          'lake_ocean_d8_contacts':int(direct.sum()),'surrounding_ring_width_px':rw,
          'bodies':bodies,'drawn_channel_components_ge50px':channels})

def erosion():
    p=SCRIPTS/'l3_fluvial_rf1.py'; tree=ast.parse(p.read_text(encoding='utf-8'))
    fns=[]
    for node in tree.body:
        if isinstance(node,ast.FunctionDef) and node.name in ('priority_flood','d8_route'):
            node.decorator_list=[];fns.append(node)
    ns={'np':np};exec(compile(ast.Module(body=fns,type_ignores=[]),str(p),'exec'),ns)
    h=np.zeros((7,7),np.float32);land=np.zeros((7,7),np.uint8)
    land[1:-1,1:-1]=1; h[1:-1,1:-1]=10;h[2:-2,2:-2]=1
    filled=ns['priority_flood'](h,land)
    order=np.argsort(-filled.ravel()).astype(np.int32)
    acc,rec,ln=ns['d8_route'](filled,land,order)
    save('erosion_synthetic', {'source':info(p),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
          'case':'7x7 raster; 25 land cells; central 3x3 at 1m, surrounding rim at 10m, ocean at 0m',
          'unrouted_land_cells_after_fill':int(((rec<0)&(land>0)).sum()),
          'filled_dem':filled.tolist(),'receivers':rec.tolist(),
          'droplet_speed_example':{'speed_before':1,'dh_m':-10,'grav_in_code':9,
                                   'speed_after_code':float(np.sqrt(max(0,1-10*9)))}})

def polar_metric():
    p=RF/'polnaria_20260918_v4/world_filled/polnaria_on_world.npz'
    with np.load(p) as z: land=z['final_land']; fill=z['world_wins']; elev=z['final_elev']; meta=json.loads(str(z['_meta']))
    ny,nx=land.shape;lat=84.375-(np.arange(ny)+.5)*168.75/ny;lon=(np.arange(nx)+.5)*360/nx
    # Exact spherical nearest opposite-mask cell center; same cell-center convention as EDT.
    from scipy.spatial import cKDTree
    def xyz(yy,xx):
        la=np.deg2rad(lat[yy]);lo=np.deg2rad(lon[xx]);c=np.cos(la)
        return np.column_stack([c*np.cos(lo),c*np.sin(lo),np.sin(la)])
    oy,ox=np.where(~land);fy,fx=np.where(fill)
    dist,_=cKDTree(xyz(oy,ox)).query(xyz(fy,fx));km=2*10509*np.arcsin(np.clip(dist/2,0,1))
    expected=90+240*(1-np.exp(-km/450)); actual=elev[fill]; delta=actual-expected
    save('polar_fill_metric', {'source':info(p),'cells':int(fill.sum()),
          'method':'great-circle nearest ocean cell center on sphere R=10509km; validation only',
          'actual_mean_m':float(actual.mean()),'spherical_mean_m':float(expected.mean()),
          'error_mean_m':float(delta.mean()),'error_abs_p95_m':float(np.percentile(np.abs(delta),95)),
          'error_min_m':float(delta.min()),'error_max_m':float(delta.max())})

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('part',choices=['metadata','ranges','lakes','erosion','polar']);a=ap.parse_args()
    if a.part=='metadata':metadata()
    elif a.part=='ranges':
        for slug in SLUGS:range_audit(slug);gc.collect()
    elif a.part=='lakes':lakes()
    elif a.part=='erosion':erosion()
    elif a.part=='polar':polar_metric()
