"""Serial bounded Carrand input inventory; never a terrain or water solve.

Large control JSON is decoded one feature at a time. Native raster observations
use bounded rows and the approved affine closed form. Historical names/ports do
not create separate lake masks. See world_model/CARRAND_INPUT_CONTRACT.md.
"""
import argparse
from collections import Counter
from contextlib import ExitStack
from dataclasses import asdict
from datetime import datetime, timezone
import gc
import io
import json
import math
import os
from pathlib import Path
import shutil
import sys
import time
import traceback
import zipfile

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / 'ChatGPT/world_model'
sys.path.insert(0, str(PKG.parent))
from world_model.safe_io import load_json, file_identity, write_new_json, _unique_object, _finite_float, _reject_constant
from world_model.contracts import GridSpec, WorldSpec
from world_model.registration import NativeRegistrationChain
from world_model.cell_area import degree_cell_frame_from_world_pixels, finite_cell_area, AreaLimits
from world_model.supervisor import JobLimits, directory_usage
from world_model.windows_job import WindowsJob, ExclusiveRunLock
from world_model.provenance import snapshot_source, snapshot_config

RF = 'v3_new_world/modeling/intermediates/rf1/'
COMP = 'Review/overlays and ai output/S13_compositions/'
PROFILE = PKG / 'profiles/carrand_inventory_v4.json'


class JsonStream:
    """Bounded strict JSON values; the only streamed array is top-level features."""
    def __init__(self, stream, chunk=65536, cap=4*1024*1024):
        self.stream, self.chunk, self.cap = stream, chunk, cap
        self.buf, self.eof = '', False
        self.decoder = json.JSONDecoder(object_pairs_hook=_unique_object,
            parse_float=_finite_float, parse_constant=_reject_constant)

    def more(self):
        raw = self.stream.read(self.chunk)
        self.eof = not raw
        self.buf += raw
        if len(self.buf) > self.cap: raise ValueError('Control object exceeds buffer cap')

    def peek(self):
        self.buf = self.buf.lstrip()
        while not self.buf and not self.eof:
            self.more(); self.buf = self.buf.lstrip()
        return self.buf[:1]

    def eat(self, c):
        if self.peek() != c: raise ValueError('Expected JSON delimiter '+repr(c))
        self.buf = self.buf[1:]

    def value(self):
        self.peek()
        while True:
            try:
                value, end = self.decoder.raw_decode(self.buf)
                # A number may end at a chunk boundary before more digits arrive.
                if end == len(self.buf) and not self.eof:
                    self.more(); continue
                if end < len(self.buf) and self.buf[end] not in ' \t\r\n,]}:':
                    if not self.eof: self.more(); continue
                    raise ValueError('Invalid JSON value suffix')
                self.buf = self.buf[end:]
                return value
            except json.JSONDecodeError:
                if self.eof: raise
                self.more()

    def events(self):
        self.eat('{'); seen = set()
        if self.peek() != '}':
            while True:
                key = self.value()
                if not isinstance(key, str) or key in seen: raise ValueError('Invalid/duplicate control key')
                seen.add(key); self.eat(':')
                if key == 'features':
                    self.eat('[')
                    if self.peek() != ']':
                        while True:
                            yield key, self.value()
                            if self.peek() == ']': break
                            self.eat(',')
                    self.eat(']')
                else: yield key, self.value()
                if self.peek() == '}': break
                self.eat(',')
        self.eat('}')
        if self.peek(): raise ValueError('Trailing control content')


def selfcheck():
    text = '{"a":12345,"features":[{"id":"a","x":"é\\\""},{"id":"b","v":[1,2]}],"z":true}'
    expected = [('a',12345),('features',{'id':'a','x':'é"'}),('features',{'id':'b','v':[1,2]}),('z',True)]
    for chunk in (1,2,7,65536):
        if list(JsonStream(io.StringIO(text),chunk=chunk).events()) != expected: raise AssertionError('Stream boundary')
    refused = 0
    for text in ('{"a":1,"a":2}', '{"features":[{"x":1,"x":2}]}', '{"features":[{}', '{"x":NaN}', '{}x', '{"features":[{},]}'):
        try: list(JsonStream(io.StringIO(text),chunk=2).events())
        except (ValueError, RuntimeError): refused += 1
    if refused != 6: raise AssertionError('Malformed JSON not refused')
    return {'chunk_boundary_cases':4,'malformed_refusals':refused}


def resolve_inputs(cfg, mode):
    """Only original location or exact documented cold move; no version search."""
    ledger = load_json(ROOT / cfg['ledger'])['entries']
    paths = {}
    authority = {}
    for name in cfg['mode_inputs'][mode]:
        rel = cfg['inputs'][name]
        p = ROOT / rel
        original = p
        if not p.exists():
            entry = ledger.get(str(p.parent))
            if not entry or entry['status'] != 'moved': raise ValueError('No authorized relocation: '+rel)
            p = Path(entry['dst']) / p.name
            if p.name not in entry['sha256']: raise ValueError('Missing relocation member identity')
            authority[name] = entry['sha256'][p.name]
        if not p.is_file(): raise ValueError('Missing input '+str(p))
        paths[name] = p
        if name in cfg.get('expected_sha256',{}): authority[name] = cfg['expected_sha256'][name]
    return paths, authority


def geometry(cfg):
    profile = load_json(ROOT / cfg['inputs']['registration_profile'])
    ref = profile['references']['lp']; b = profile['world_bounds_deg']
    world = WorldSpec.from_dict(load_json(ROOT / cfg['inputs']['world']))
    grid = GridSpec('native-lp',world.world_id,tuple(ref['shape']),'geographic_degrees',ref['registration_asset_id'],'center')
    frame = degree_cell_frame_from_world_pixels(NativeRegistrationChain.from_dict(ref['metadata']).world_pixels(grid),
        world_shape=tuple(ref['metadata']['world_shape']), north_deg=b['north'],south_deg=b['south'],west_deg=b['west'],east_deg=b['east'])
    return world, frame


def length_km(course, world, frame):
    t = frame.transform
    pts = [(math.radians(t[3]+t[4]*x+t[5]*y),math.radians(t[0]+t[1]*x+t[2]*y)) for y,x in course]
    def segment(a,b):
        h=math.sin((b[0]-a[0])/2)**2+math.cos(a[0])*math.cos(b[0])*math.sin((b[1]-a[1])/2)**2
        return 2*world.planet.radius_m*math.asin(math.sqrt(min(1,max(0,h))))/1000
    return math.fsum(segment(a,b) for a,b in zip(pts,pts[1:]))


def control_inventory(paths,cfg):
    meta={}; features={}; tiers=Counter(); examples=[]
    with paths['control'].open(encoding='utf-8') as stream:
        for key,value in JsonStream(stream).events():
            if key!='features':
                if key in cfg['control_metadata']: meta[key]=value
                continue
            fid=value['id']
            if fid in features: raise ValueError('Duplicate feature '+fid)
            rc=value.get('r136_2c',{})
            parent=value.get('joins')
            if parent is not None and not isinstance(parent,str): raise ValueError('Unexpected joins schema '+fid)
            if rc.get('parent_id') is not None and rc.get('parent_id')!=parent: raise ValueError('Parent representations disagree '+fid)
            features[fid]=(parent,rc.get('receiving_level_m'),rc.get('receiving_kind'),bool(value.get('lake_draining')))
            tiers[value.get('tier','UNSPECIFIED')]+=1
            if len(examples)<2 or fid in cfg['named_features']:
                examples.append({k:value[k] for k in value if k not in {'centreline_native','stations'}})
    # Inspect every chain; a label-only match cannot exclude inherited children.
    roots={}; failures=[]
    for fid in features:
        cur=fid; chain=[]; active=set()
        while cur not in roots:
            if cur in active: raise ValueError('Control parent cycle at '+cur)
            if cur not in features: raise ValueError('Missing parent '+cur)
            active.add(cur); chain.append(cur)
            parent=features[cur][0]
            if parent is None: roots[cur]=cur; break
            cur=parent
        root=roots[cur]
        for child in chain: roots[child]=root
    lake_roots={fid for fid,(parent,level,kind,lake) in features.items() if parent is None and (lake or 'LAKE' in str(kind).upper())}
    receiving=Counter(); lake_features=[]
    for fid,(parent,level,kind,lake) in features.items():
        if roots[fid] in lake_roots:
            receiving[json.dumps(level,ensure_ascii=False,sort_keys=True)]+=1
            lake_features.append(fid)
            if level != cfg['receiving_marker']: failures.append({'id':fid,'level':level})
    world,frame=geometry(cfg)
    falls=meta['r138_falls_create']; course=[(p['y'],p['x']) for p in falls['course_native']]
    segment_lengths=[length_km([a,b],world,frame) for a,b in zip(course,course[1:])]
    return {'feature_count':len(features),'tiers':dict(tiers),'metadata':meta,'feature_schema_examples':examples,
        'root_count':sum(p is None for p,_,_,_ in features.values()),'lake_roots':sorted(lake_roots),
        'lake_rooted_features':len(lake_features),'receiving_values':dict(receiving),'marker_mismatches':failures[:50],
        'marker_mismatch_count':len(failures),'parent_graph_acyclic':True,'all_parents_resolved':True,
        'falls_registered_course_km':math.fsum(segment_lengths),'falls_segment_lengths_km':segment_lengths,
        'note':'Control topology only; not a catchment flow graph or proof of realized beds'}


def npy_header(stream,np):
    version=np.lib.format.read_magic(stream)
    if version==(1,0): shape,order,dtype=np.lib.format.read_array_header_1_0(stream)
    elif version==(2,0): shape,order,dtype=np.lib.format.read_array_header_2_0(stream)
    else: raise ValueError('Unsupported NPY version')
    if order or dtype.hasobject or dtype.fields: raise ValueError('Unsupported payload')
    return tuple(shape),dtype


def spatial_inventory(paths,cfg,sample=False):
    import numpy as np
    world,frame=geometry(cfg); t=frame.transform; H,W=frame.shape
    factor=world.planet.radius_m**2*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*float(np.sinc(t[4]/360)*np.sinc(t[5]/360))
    counts=Counter(); areas={k:[] for k in range(1,6)}; bbox={}; levels={}; inside=Counter(); support=Counter(); raise_areas=[]
    ry0,ry1,rx0,rx1=cfg['raise_mask_bbox_y0_y1_x0_x1']
    with paths['raise_mask'].open('rb') as maskstream:
        mask_shape,mask_dtype=npy_header(maskstream,np)
        if mask_shape!=(ry1-ry0,rx1-rx0) or mask_dtype.str!='|b1': raise ValueError('Raise crop header mismatch')
        raw=maskstream.read((ry1-ry0)*(rx1-rx0))
        if len(raw)!=(ry1-ry0)*(rx1-rx0) or maskstream.read(1): raise ValueError('Raise payload size mismatch')
        if np.any(np.frombuffer(raw,dtype=np.uint8)>1): raise ValueError('Nonboolean raise bytes')
        raise_crop=np.frombuffer(raw,dtype=bool).reshape(mask_shape)
    thumbnail=np.zeros(((H+7)//8,(W+7)//8),np.uint8)
    shade=np.zeros_like(thumbnail,dtype=np.uint8)
    raise_thumb=np.zeros_like(thumbnail,dtype=np.uint8)
    samples=[]; sample_values=[]
    with ExitStack() as stack:
        archive=stack.enter_context(zipfile.ZipFile(paths['partition']))
        streams={k:stack.enter_context(archive.open(k+'.npy')) for k in ('lake_id','cls','land_final')}
        streams['terrain']=stack.enter_context(paths['terrain'].open('rb'))
        types={}
        for key,stream in streams.items():
            shape,dtype=npy_header(stream,np)
            if shape!=(H,W): raise ValueError('Shape mismatch '+key)
            expected={'lake_id':'<i2','cls':'|u1','land_final':'|b1','terrain':'<f4','raise':'|b1'}[key]
            if dtype.str!=expected: raise ValueError('Unexpected dtype '+key+': '+dtype.str)
            types[key]=dtype
        def read(key,n):
            raw=streams[key].read(n*W*types[key].itemsize)
            if len(raw)!=n*W*types[key].itemsize: raise ValueError('Truncated '+key)
            if key=='land_final' and np.any(np.frombuffer(raw,dtype=np.uint8)>1): raise ValueError('Nonboolean bytes')
            return np.frombuffer(raw,dtype=types[key]).reshape(n,W)
        ystart,yend=cfg['sample_rows'] if sample else (0,H)
        # A sample reads only its prefix and makes no complete CRC claim.
        for y0 in range(0,ystart,64):
            n=min(64,ystart-y0)
            for key in streams: read(key,n)
        start=time.perf_counter()
        for y0 in range(ystart,yend,64):
            n=min(64,yend-y0); data={k:read(k,n) for k in streams}
            lake=data['lake_id']; z=data['terrain']; raise_=np.zeros((n,W),dtype=bool)
            lo,hi=max(y0,ry0),min(y0+n,ry1)
            if lo<hi: raise_[lo-y0:hi-y0,rx0:rx1]=raise_crop[lo-ry0:hi-ry0]
            phi=t[3]+t[4]*np.arange(W,dtype=np.float64)[None,:]+t[5]*np.arange(y0,y0+n,dtype=np.float64)[:,None]
            a=factor*np.cos(np.radians(phi)); valid=np.abs(phi)+(abs(t[4])+abs(t[5]))/2<=90
            if np.any((lake>0)&~valid): raise ValueError('Off-sphere lake cell')
            if np.any((lake<0)|(lake>5)): raise ValueError('Unknown lake ID')
            if not np.isfinite(z).all(): raise ValueError('Nonfinite terrain')
            support['raise_cells']+=int(raise_.sum()); raise_areas.append(float(np.sum(a,where=raise_,dtype=np.float64)))
            for k in range(1,6):
                m=lake==k; count=int(m.sum()); counts[k]+=count
                if not count: continue
                areas[k].append(float(np.sum(a,where=m,dtype=np.float64)))
                yy,xx=np.nonzero(m); ylo,yhi=int(yy.min())+y0,int(yy.max())+y0
                old=bbox.get(k,[H,W,-1,-1]); bbox[k]=[min(old[0],ylo),min(old[1],int(xx.min())),max(old[2],yhi),max(old[3],int(xx.max()))]
                zl=z[m]; old=levels.get(k,[math.inf,-math.inf]); levels[k]=[min(old[0],float(zl.min())),max(old[1],float(zl.max()))]
                inside[k]+=int(np.count_nonzero(m&raise_))
                if not any(v['lake_id']==k for v in samples):
                    r,c=int(yy[0])+y0,int(xx[0]); ref=finite_cell_area(frame,r,c,world=world,limits=AreaLimits(32,1e-5,1e-12,256))
                    fast=float(a[yy[0],xx[0]])
                    samples.append({'lake_id':k,'row':r,'column':c,'fast_area_m2':fast,'reference':ref,
                        'passed':ref['lower_bound_m2']<=fast<=ref['upper_bound_m2'] or abs(fast-ref['area_m2'])<=1e-12*ref['area_m2']})
                support['lake_'+str(k)+'_outside_land_final']+=int(np.count_nonzero(m&~data['land_final']))
                for cls in np.unique(data['cls'][m]): support[f'lake_{k}_cls_{int(cls)}']+=int(np.count_nonzero(m&(data['cls']==cls)))
            if not sample:
                thumbnail[y0//8:(y0+n+7)//8]=lake[::8,::8]
                shade[y0//8:(y0+n+7)//8]=np.where(data['land_final'][::8,::8],1,0)
                raise_thumb[y0//8:(y0+n+7)//8]=raise_[::8,::8]
        if not sample:
            for stream in streams.values():
                if stream.read(1): raise ValueError('Unexpected payload suffix')
    support['raise_area_m2_blocks']=math.fsum(raise_areas)
    obs=[{'lake_id':k,'cells':counts[k],'area_km2':math.fsum(areas[k])/1e6,'bbox_yxyx_inclusive':bbox.get(k),
        'surface_range_m':levels.get(k),'raise_mask_cells':inside[k]} for k in range(1,6)]
    result={'shape':[H,W],'rows':[ystart,yend],'full_member_crc_checked':not sample,'lakes':obs,'support':dict(support),
        'reference_spots':samples,'measurement_seconds':time.perf_counter()-start,
        'fraction_semantics':'Binary full coordinate-linear pixel footprints; no subpixel shoreline inferred',
        'reduction':'Float64 row-major 64-row block sums, then math.fsum; relative comparison tolerance 1e-12',
        'unique_membership':'Each integer lake_id raster cell visited once; no named-lobe partition exists here'}
    if not sample: result['_thumbnails']=(thumbnail,shade,raise_thumb)
    return result


def graph_inventory(paths,cfg):
    world,frame=geometry(cfg)
    g=load_json(paths['graph']); gaz=load_json(paths['gazetteer'])
    edges=[]
    for e in g['edges']:
        if e['src'] in {'lake:1','lake:3'} or e['dst'] in {'lake:1','lake:3'}:
            edges.append(dict(e,measured_spherical_length_km=length_km(e['course_yx'],world,frame)))
    return {'nodes':{k:g['nodes'][k] for k in ('lake:1','lake:3','sea:0')},'edges':edges,
        'ports':[p for p in g['ports'] if p['lake_id'] in {1,3}],
        'named_points':{k:v for k,v in gaz['lp'].items() if k.startswith('LP-CARRAND') or k in {'LP-LAKE-03','LP-FALLS-01'}},
        'graph_authority':g['authority'],'label_authority':gaz['authority'],
        'status':'Historical topology; current R138/R139 falls/raise not realized by this graph'}


def detail_inventory(paths,cfg,report):
    """Native crop inspection only: semantic split is a separately reviewed proposal."""
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont
    world,frame=geometry(cfg); H,W=frame.shape
    y0,y1,x0,x1=cfg['detail_crop_y0_y1_x0_x1']; crop={}
    with zipfile.ZipFile(paths['partition']) as archive:
        for key in ('lake_id','cls','land_final'):
            with archive.open(key+'.npy') as stream:
                shape,dtype=npy_header(stream,np)
                if shape!=(H,W): raise ValueError('Wrong native shape')
                out=np.zeros((y1-y0,x1-x0),dtype=np.uint8)
                for row in range(0,H,64):
                    n=min(64,H-row); raw=stream.read(n*W*dtype.itemsize)
                    if len(raw)!=n*W*dtype.itemsize: raise ValueError('Truncated member')
                    lo,hi=max(row,y0),min(row+n,y1)
                    if lo<hi: out[lo-y0:hi-y0]=np.frombuffer(raw,dtype=dtype).reshape(n,W)[lo-row:hi-row,x0:x1]
                if stream.read(1): raise ValueError('Payload suffix')
                crop[key]=out
    # Save native categorical data, not a resampled analysis mask.
    artifact=report.with_name('native_crop.npz')
    with artifact.open('xb') as out: np.savez_compressed(out,**crop)
    f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',27)
    scale=2; top=95; left=70
    cols=np.full((y1-y0,x1-x0,3),[226,220,197],dtype=np.uint8)
    cols[crop['land_final']==0]=[208,224,236]
    cols[crop['cls']==3]=[38,164,186]
    cols[crop['lake_id']>0]=[68,135,189]
    im=Image.new('RGB',((x1-x0)//scale+left+30,(y1-y0)//scale+top+70),'white')
    im.paste(Image.fromarray(cols[::scale,::scale]),(left,top)); d=ImageDraw.Draw(im)
    d.text((left,12),'Carrand system | inherited mask inspection',font=title,fill='black')
    d.text((left,47),'Native v17d geometry. Blue union is an inherited ID, not one hydraulic lake.',font=f,fill='black')
    def xy(y,x): return (left+(x-x0)/scale,top+(y-y0)/scale)
    for x in range(2200,x1,200):
        u,v=xy(y0,x); d.line((u,top,u,im.height-70),fill=(185,180,166),width=1); d.text((u-19,top-21),str(x),font=small,fill='black')
    for y in range(1200,y1,200):
        u,v=xy(y,x0); d.line((left,v,im.width-30,v),fill=(185,180,166),width=1); d.text((10,v-7),str(y),font=small,fill='black')
    g=graph_inventory(paths,cfg)
    for k,(x,y,*name) in g['named_points'].items():
        u,v=xy(y,x); text=name[0] if name else 'Falls label'
        bb=d.textbbox((u+8,v-20),text,font=f); d.rectangle(bb,fill='white'); d.text((u+8,v-20),text,font=f,fill='black'); d.ellipse((u-4,v-4,u+4,v+4),fill=(210,35,35))
    for e in g['edges']:
        points=[xy(y,x) for y,x in e['course_yx']]
        d.line(points,fill=(208,97,27),width=3)
    d.text((left,im.height-45),'Axes: native columns / rows. Labels: R16/R17. Orange: historical graph courses. North up.',font=small,fill='black')
    plate=report.with_name('native_inspection.png'); im.save(plate)
    return {'crop_y0_y1_x0_x1':[y0,y1,x0,x1],'artifacts':{p.name:file_identity(p) for p in (artifact,plate)},
        'status':'Inspection only; inherited shared ID is explicitly not an individual-lake mask'}


def worker(mode,report):
    cfg=load_json(PROFILE); paths,expected=resolve_inputs(cfg,mode)
    result={'selfcheck':selfcheck()}; identities={}
    # Actual complete-file hash work remains below the declared cap per job.
    if 2*sum(p.stat().st_size for p in paths.values())>cfg['max_hash_bytes']: raise ValueError('Hash budget exceeded')
    for name,p in paths.items():
        identities[name]={'path':str(p),'identity':file_identity(p)}
        if name in expected and identities[name]['identity']['sha256']!=expected[name]: raise ValueError('Authority mismatch '+name)
    if mode=='control': result['control']=control_inventory(paths,cfg)
    elif mode=='detail': result['detail']=detail_inventory(paths,cfg,report)
    elif mode in {'sample','spatial'}:
        result['spatial']=spatial_inventory(paths,cfg,mode=='sample')
        if mode=='spatial':
            import numpy as np
            thumbs=result['spatial'].pop('_thumbnails')
            with report.with_name('map_samples.npz').open('xb') as out: np.savez_compressed(out,lake_id=thumbs[0],land=thumbs[1],raise_mask=thumbs[2])
            result['map_samples_identity']=file_identity(report.with_name('map_samples.npz'))
        result['historical_graph']=graph_inventory(paths,cfg)
    for name,p in paths.items():
        if file_identity(p)!=identities[name]['identity']: raise ValueError('Input changed '+name)
    write_new_json(report,dict(schema='carrand-inventory-worker-v1',mode=mode,passed=True,solve_ready=False,
        identities=identities,result=result,scope='Read-only current masks/control and historical graph; no new terrain or forcing'))
    return 0


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--mode',choices=['sample','control','spatial','detail'],required=True)
    ap.add_argument('--report',type=Path,required=True)
    ap.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=ap.parse_args()
    if args.report.exists(): ap.error('Fresh report required')
    if args.worker:
        try: return worker(args.mode,args.report)
        except Exception:
            write_new_json(args.report,dict(passed=False,error=traceback.format_exc(),mode=args.mode)); return 1
    cfg=load_json(PROFILE); policy=load_json(ROOT/cfg['policy']); limits=asdict(JobLimits(**policy['limits']))
    if not policy['serial_jobs'] or policy['automatic_retry'] or limits['max_attempts']!=1: ap.error('Invalid policy')
    report=args.report.resolve(); work=report.with_suffix('.work')
    work.mkdir(parents=True,exist_ok=False)
    if shutil.disk_usage(work).free<limits['min_free_bytes']: ap.error('Free disk floor')
    sources=[Path(__file__)]+sorted(PKG.glob('*.py'))
    configs=[PROFILE,ROOT/cfg['policy'],ROOT/cfg['ledger'],ROOT/cfg['inputs']['world'],ROOT/cfg['inputs']['registration_profile']]
    ids=[{'path':str(p.relative_to(ROOT)),**file_identity(p)} for p in sources+configs]
    snapshots=[snapshot_source(p,PKG/'evidence/source_store') for p in sources]+[snapshot_config(p,PKG/'evidence/config_store') for p in configs]
    argv=[sys.executable,'-B',str(Path(__file__).resolve()),'--worker','--mode',args.mode,'--report',str(work/'worker.json')]
    env={k:v for k,v in os.environ.items() if k.upper() not in {'PYTHONPATH','PYTHONHOME','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'}}
    env.update(PYTHONNOUSERSITE='1',PYTHONHASHSEED='0',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    runtime={'python':sys.version,'executable':str(Path(sys.executable)),'executable_identity':file_identity(Path(sys.executable))}
    write_new_json(work/'start.json',dict(argv=argv,identities=ids,snapshots=snapshots,limits=limits,runtime=runtime))
    started=time.perf_counter(); reason=None
    with ExclusiveRunLock(PKG/'evidence/host_serial.lock'), WindowsJob(memory_bytes=limits['memory_bytes'],process_limit=limits['process_limit'],cpu_count=limits['cpu_count']) as job:
        job.start(argv,cwd=ROOT,environment=env)
        while True:
            accounting=job.accounting(); code=job.exit_code()
            if code is not None and accounting['active_processes']==0: break
            if time.perf_counter()-started>limits['wall_seconds']: reason='Wall budget exceeded'
            elif directory_usage(work,max_files=limits['max_files'])>limits['output_bytes']: reason='Output budget exceeded'
            elif shutil.disk_usage(work).free<limits['min_free_bytes']: reason='Free disk floor'
            if reason: job.terminate(); break
            time.sleep(limits['poll_seconds'])
        if reason: job.wait_stopped(seconds=5)
        accounting=job.accounting(); code=job.exit_code()
    changed=[r['path'] for r in ids if file_identity(ROOT/r['path'])!={k:r[k] for k in ('sha256','bytes')}]
    result=load_json(work/'worker.json') if (work/'worker.json').exists() else None
    passed=code==0 and not reason and not changed and accounting['active_processes']==0 and result and result.get('passed') is True
    write_new_json(report,dict(schema='bounded-carrand-inventory-v1',written_utc=datetime.now(timezone.utc).isoformat(),mode=args.mode,
        passed=bool(passed),solve_ready=False,exit_code=code,reason=reason,accounting=accounting,seconds=time.perf_counter()-started,
        limits=limits,identities=ids,changed=changed,runtime=runtime,result=result))
    print(json.dumps({'passed':bool(passed),'seconds':time.perf_counter()-started,'reason':reason,'active':accounting['active_processes']}))
    return 0 if passed else 1


if __name__=='__main__': raise SystemExit(main())
