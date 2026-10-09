"""Read-only district v6 audit; see derivations/district_transition_audit_20260920.md.

Only NumPy and Pillow are required. Streams native masks in 96-row strips.
Writes an immutable evidence generation under ChatGPT; never changes production.
No terrain generation, parameter sweep, or geological reclassification occurs.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, deque
import csv
import hashlib
import json
from pathlib import Path
import shutil
import time
from types import SimpleNamespace
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
RF = ROOT / 'v3_new_world/modeling/intermediates/rf1'
SCRIPTS = ROOT / 'v3_new_world/modeling/scripts'
BLOCK = 96
CODES = {1:'D01',2:'D04',3:'D05',4:'D07',5:'D08',6:'D09',7:'D13',
         8:'D15',9:'D16',10:'D02',11:'D03',12:'D11',13:'D12',14:'D14',
         15:'D17',16:'D06'}
COLORS = {0:(219,230,236),1:(140,90,60),2:(185,125,75),3:(196,168,120),
          4:(150,60,130),5:(220,170,90),6:(188,208,150),7:(110,170,200),
          8:(90,130,170),9:(150,150,130),10:(110,60,50),11:(150,110,45),
          12:(214,194,150),13:(170,196,160),14:(60,150,150),
          15:(205,215,120),16:(175,130,110)}
META = ('Audit only: districts_20260920_v6 on partition_20260920_v3 / '
        'heights_v13_20260920_v3; no new terrain or adopted district classes. '
        'Block-centre physical metrics are diagnostic approximations; native '
        'occupancy counts are exact. Counts do not prove impossible terrain.')


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for buf in iter(lambda: f.read(1024*1024), b''):
            h.update(buf)
    return h.hexdigest()


def components(mask, diagonals=True):
    seen = np.zeros(mask.shape, bool)
    parts = []
    neighbors = [(-1,0),(1,0),(0,-1),(0,1)]
    if diagonals:
        neighbors += [(-1,-1),(-1,1),(1,-1),(1,1)]
    h,w = mask.shape
    for y,x in zip(*np.nonzero(mask)):
        if seen[y,x]:
            continue
        q = deque([(int(y),int(x))]); seen[y,x] = True; part = []
        while q:
            cy,cx = q.popleft(); part.append((cy,cx))
            for dy,dx in neighbors:
                ny,nx = cy+dy,cx+dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny,nx] and not seen[ny,nx]:
                    seen[ny,nx] = True; q.append((ny,nx))
        parts.append(part)
    return sorted(parts, key=len, reverse=True)


def source_definitions(path, names, env):
    """Execute precisely selected source definitions, without imports/decorators.

    Used for source-level numerical probes, never claimed as compiled execution.
    """
    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    nodes = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names:
            if isinstance(node, ast.FunctionDef):
                node.decorator_list = []
            nodes.append(node)
    assert len(nodes) == len(names), (path, names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), env)


def geometry(slug, shape):
    env = dict(np=np, json=json, Path=Path,
               M=SimpleNamespace(WORLD_LAT_MAX=84.375, KM_PER_DEG=2*np.pi*10509.0/360))
    source_definitions(SCRIPTS/'cearoi_native_geom_v1.py', ['NativeTransform','PolnariaAzeq'], env)
    y,x = np.indices(shape, dtype=float)
    y=(y+.5)*BLOCK-.5; x=(x+.5)*BLOCK-.5
    if slug == 'polnaria':
        g = env['PolnariaAzeq'].from_json(RF/'polnaria_20260918_v4/fit2/polnaria_fit.json')
        lat=g.lat(y,x); sy,sx=g.step_km(y,x); area=g.cell_area_km2(y,x)*BLOCK**2
        return lat,sy*BLOCK,sx*BLOCK,area,np.full(shape,-75.),None
    g = env['NativeTransform'].from_json(RF/f'c1/refit_drymatched_20260918/{slug}/candidate_transform.json')
    lat=g.latlon(y,x)[0]; sy,sx=g.step_km(lat); area=g.cell_area_km2(lat)*BLOCK**2
    c0,cy,cx=g.lat_affine()
    rowlat=c0+cy*(y+.5)+cx*(g.source[1]/2)
    J=g.jacobian(); ns,ew=g.world_px_km(lat)
    plus=np.hypot(ns*(J[0,0]+J[0,1]),ew*(J[1,0]+J[1,1]))
    minus=np.hypot(ns*(J[0,0]-J[0,1]),ew*(J[1,0]-J[1,1]))
    assumed=np.hypot(sy,sx)
    diag_error=np.maximum(abs(assumed/plus-1),abs(assumed/minus-1))*100
    return lat,sy*BLOCK,sx*BLOCK,area,rowlat,diag_error


def stream_counts(path, member, tests):
    """Count exact native cells in each block without loading a full native field."""
    with zipfile.ZipFile(path) as zz, zz.open(member+'.npy') as f:
        version=np.lib.format.read_magic(f)
        if version == (1,0):
            shape,fortran,dtype=np.lib.format.read_array_header_1_0(f)
        else:
            shape,fortran,dtype=np.lib.format.read_array_header_2_0(f)
        assert len(shape)==2 and not fortran and not dtype.hasobject
        h,w=shape; hb,wb=h//BLOCK,w//BLOCK
        out={key:np.zeros((hb,wb),np.int64) for key in tests}
        tails={key:0 for key in tests}
        for y in range(0,h,BLOCK):
            nr=min(BLOCK,h-y)
            raw=f.read(nr*w*dtype.itemsize)
            assert len(raw)==nr*w*dtype.itemsize
            a=np.frombuffer(raw,dtype).reshape(nr,w)
            for key,test in tests.items():
                m=test(a)
                if nr==BLOCK:
                    out[key][y//BLOCK]=m[:,:wb*BLOCK].reshape(BLOCK,wb,BLOCK).sum((0,2))
                    tails[key]+=int(m[:,wb*BLOCK:].sum())
                else:
                    tails[key]+=int(m.sum())
    return out,tails,shape


def boundary_expectation(ca, cb):
    pair={ca,cb}
    if ca==cb:
        return 'same-family subdivision: share structure, graph and continuous parameter field; no new scarp'
    if pair & {'D13','D14','D17'}:
        return 'water-connected transition: explicit shared body/outlet IDs, protected margins and legal ports'
    if pair & {'D15','D16'}:
        return 'coastal transition: preserve coast and water identity; grade landward relief; no automatic new inlets'
    if pair & {'D06','D07'}:
        return 'structure-dependent transition: shared fault/block model and explicit basin outlets; no automatic closed basin'
    if pair & {'D04','D08'}:
        return 'structure-dependent transition: coherent bedding/ridges or supported scarp; shared cross-boundary drainage'
    return 'ordinary transition: follow existing slope/apron, blend permitted detail amplitude, preserve trunks/divides'


def plot(slug,d,inst,missing,disconnected,unclassified,out):
    scale=9; h,w=d.shape
    rgb=np.zeros((h,w,3),np.uint8)
    for c,color in COLORS.items(): rgb[d==c]=color
    base=Image.fromarray(rgb).resize((w*scale,h*scale),Image.Resampling.NEAREST)
    canvas=Image.new('RGB',(w*scale+390,h*scale+85),(249,247,241)); canvas.paste(base,(0,70))
    dr=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
    bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',19)
    dr.text((12,8),f'{slug.upper()} | district transition audit',font=bold,fill='black')
    dr.text((12,36),'Coarse review map; flags are contract/topology gaps, not terrain faults.',font=font,fill='black')
    for y,x in zip(*np.nonzero(unclassified)):
        dr.rectangle((x*scale,y*scale+70,(x+1)*scale-1,(y+1)*scale+69),outline=(220,60,170),width=2)
    for y,x in zip(*np.nonzero(missing)):
        dr.rectangle((x*scale,y*scale+70,(x+1)*scale-1,(y+1)*scale+69),fill=(235,20,40))
    for y,x in disconnected:
        dr.rectangle((x*scale,y*scale+70,(x+1)*scale-1,(y+1)*scale+69),outline=(0,0,0),width=2)
    for axis in (0,1):
        if axis==0:
            edge=(inst[:-1]!=inst[1:])&(inst[:-1]>0)&(inst[1:]>0)
        else:
            edge=(inst[:,:-1]!=inst[:,1:])&(inst[:,:-1]>0)&(inst[:,1:]>0)
        for y,x in zip(*np.nonzero(edge)):
            if axis==0: dr.line((x*scale,(y+1)*scale+70,(x+1)*scale,(y+1)*scale+70),fill=(70,70,70))
            else: dr.line(((x+1)*scale,y*scale+70,(x+1)*scale,(y+1)*scale+70),fill=(70,70,70))
    for ident in np.unique(inst[inst>0]):
        cells=np.argwhere(inst==ident); center=cells.mean(0)
        y,x=cells[np.argmin(((cells-center)**2).sum(1))]
        dr.text((x*scale,y*scale+70),f'E{ident:03}',font=font,fill='black',stroke_width=1,stroke_fill='white')
    lx=w*scale+14
    for i,text in enumerate(['Red fill: class has no instance','Magenta: native land in class 0 block','Black box: disconnected fragment','Grey line: instance boundary','Every boundary still lacks a contract']):
        dr.text((lx,80+22*i),text,font=font,fill='black')
    for i,(c,code) in enumerate(CODES.items()):
        yy=220+i*23
        dr.rectangle((lx,yy,lx+16,yy+14),fill=COLORS[c]);dr.text((lx+24,yy-2),code,font=font,fill='black')
    path=out/f'{slug}_boundary_audit.png';canvas.save(path)
    return path


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);a=ap.parse_args()
    out=Path(a.out).resolve()
    assert out.is_relative_to(ROOT/'ChatGPT'),out
    out.mkdir(parents=True,exist_ok=False)
    snap=out/'source_snapshot';snap.mkdir()
    tracked=[Path(__file__),SCRIPTS/'l3_districts_v1.py',SCRIPTS/'l3_districts_v2.py',
             SCRIPTS/'cearoi_erosion_v3.py',SCRIPTS/'test_cearoi_erosion_v3.py',
             SCRIPTS/'cearoi_native_geom_v1.py',ROOT/'CEAROI_CURRENT_STATE_MANIFEST.md',
             ROOT/'CEAROI_S8_HANDOFF_2026-09-20.md',ROOT/'CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md',
             ROOT/'AUTHOR_RULINGS_2026-09-20_R31.md',RF/'district_author_corrections_v1.json']
    for p in tracked: shutil.copy2(p,snap/p.name)
    inputs=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p)) for p in tracked]
    records=[];adjacencies=[];corrections=[];thumbs=[];t0=time.perf_counter()
    corr=json.loads((RF/'district_author_corrections_v1.json').read_text(encoding='utf-8'))
    for jp in sorted((RF/'districts_20260920_v6').glob('*_districts.json')):
        slug=jp.name.removesuffix('_districts.json');zpath=jp.with_suffix('.npz')
        rep=json.loads(jp.read_text(encoding='utf-8'))
        with np.load(zpath,allow_pickle=False) as z: d=z['district'];inst=z['instance']
        inputs.extend(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)) for p in (jp,zpath))
        for p in (jp,zpath): shutil.copy2(p,snap/p.name)
        lat,sy,sx,area,rowlat,diag_error=geometry(slug,d.shape)
        lc,lt,native_shape=stream_counts(RF/f'partition_20260920_v3/{slug}_partition.npz','land_final',{'land':lambda q:q!=0})
        lakes,_,_=stream_counts(RF/f'partition_20260920_v3/{slug}_partition.npz','lake_id',{'lake':lambda q:q>0})
        terrain,_,_=stream_counts(RF/f'heights_v13_20260920_v3/{slug}_elev_v13_aux.npz','treat',
                                  {'mountain':lambda q:(q==4)|(q==5),'hill':lambda q:q==6})
        land=lc['land'];lake=lakes['lake'];active=d>0
        # Archive ZIP central directory member CRCs to identify large fields without copying them.
        for rel,members in [(f'partition_20260920_v3/{slug}_partition.npz',['land_final.npy','lake_id.npy']),
                            (f'heights_v13_20260920_v3/{slug}_elev_v13_aux.npz',['treat.npy'])]:
            p=RF/rel
            with zipfile.ZipFile(p) as zz:
                inputs.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,
                                   members=[dict(name=m,crc32=zz.getinfo(m).CRC,bytes=zz.getinfo(m).file_size) for m in members]))
        fragments=[];fragment_cells=[];missing=active&(inst==0)
        for rec in rep['instances']:
            ident=int(rec['district_instance_id'].split('-E')[-1]);m=inst==ident
            parts=components(m)
            if len(parts)>1:
                fragments.append(dict(id=rec['district_instance_id'],parts=[len(p) for p in parts]))
                fragment_cells.extend(v for part in parts[1:] for v in part)
        class_of={int(r['district_instance_id'].split('-E')[-1]):r['class_id'] for r in rep['instances']}
        pairs=Counter()
        for aa,bb in [(inst[:-1],inst[1:]),(inst[:,:-1],inst[:,1:])]:
            sel=(aa>0)&(bb>0)&(aa!=bb)
            for ia,ib in zip(aa[sel],bb[sel]):pairs[tuple(sorted((int(ia),int(ib))))]+=1
        for (ia,ib),count in sorted(pairs.items()):
            ca,cb=class_of[ia],class_of[ib]
            adjacencies.append(dict(sheet=slug,a=f'{slug.upper()}-E{ia:03}',b=f'{slug.upper()}-E{ib:03}',
                                    class_a=ca,class_b=cb,shared_block_faces=count,
                                    status='contract_missing',required_relation=boundary_expectation(ca,cb)))
        for key,gen,field in [('instance_overrides',1,'v1_instance'),('v3_instance_overrides',3,'v3_instance'),('v4_instance_overrides',4,'v4_instance')]:
            for o in corr.get(key,[]):
                if o['sheet']!=slug or o.get('superseded'):continue
                with np.load(RF/f'districts_20260920_v{gen}/{slug}_districts.npz') as prev:m=prev['instance']==o[field]
                present=Counter(CODES.get(int(c),'water') for c in d[m])
                corrections.append(dict(sheet=slug,source_round_field=key,source_instance=o[field],expected=o['class'],
                                        actual_class_blocks=dict(present),source_blocks=int(m.sum()),note=o['note']))
        cold_d13=[]
        for r in rep['instances']:
            if r['class_id']!='D13':continue
            ident=int(r['district_instance_id'].split('-E')[-1]);m=inst==ident
            true_cold=m&(abs(lat)>55);glacial='glacial' in (r['note'] or '')
            cold_d13.append(dict(id=r['district_instance_id'],glacial=glacial,blocks=int(m.sum()),
                                 cold_blocks=int(true_cold.sum()),cold_lake_pixels=int(lake[true_cold].sum()),
                                 cold_lake_km2_approx=float((lake[true_cold]*area[true_cold]/BLOCK**2).sum()),
                                 lat_min=float(lat[m].min()),lat_max=float(lat[m].max())))
        mountain_plain=(d==6)&(terrain['mountain']>0)
        row_mismatch=active&((abs(lat)>55)!=(abs(rowlat)>55))
        rec=dict(sheet=slug,shape=list(d.shape),native_shape=list(native_shape),instances=len(rep['instances']),
                 class_counts=rep['class_counts'],missing_contracts={field:sum(r.get(field) is None for r in rep['instances']) for field in
                    ('physical_parameters','structure','water_contract','boundary_contract','validation')},
                 adjacency_pairs=len(pairs),same_class_adjacencies=sum(class_of[a]==class_of[b] for a,b in pairs),
                 missing_instance_blocks=int(missing.sum()),missing_instance_class_counts=dict(Counter(CODES[int(c)] for c in d[missing])),
                 disconnected_instances=fragments,unclassified_land_pixels=int(land[d==0].sum()),
                 unclassified_land_blocks=int(((land>0)&(d==0)).sum()),cropped_land_pixels=lt['land'],
                 total_land_pixels=int(land.sum())+lt['land'],
                 quiet_plain_mountain_pixels=int(terrain['mountain'][d==6].sum()),
                 quiet_plain_blocks_with_mountains=int(mountain_plain.sum()),
                 district_block_y_km_range=[float(sy[active].min()),float(sy[active].max())],
                 district_block_x_km_range=[float(sx[active].min()),float(sx[active].max())],
                 row_latitude_max_error_deg=float(abs(lat-rowlat)[active].max()),
                 cold_threshold_mismatch_blocks=int(row_mismatch.sum()),
                 cold_threshold_mismatch_D13_blocks=int((row_mismatch&(d==7)).sum()),
                 orthogonal_diagonal_max_error_pct=None if diag_error is None else float(diag_error[active].max()),
                 cold_D13=cold_d13)
        records.append(rec)
        # Small reusable intermediates; native rasters are referenced, not copied.
        np.savez_compressed(out/f'{slug}_audit_fields.npz',district=d,instance=inst,land_pixels=land,lake_pixels=lake,
                            mountain_pixels=terrain['mountain'],hill_pixels=terrain['hill'],latitude=lat,
                            area_km2_approx=area,missing_instance=missing,row_cold_mismatch=row_mismatch,
                            _meta=np.array(META))
        thumbs.append(plot(slug,d,inst,missing,fragment_cells,(land>0)&(d==0),out))
        print(slug, len(rep['instances']), 'missing blocks',int(missing.sum()),'fragmented',len(fragments),flush=True)
    report=dict(_meta=META,seconds=round(time.perf_counter()-t0,2),sheets=records,
                totals=dict(instances=sum(r['instances'] for r in records),adjacency_pairs=len(adjacencies),
                            missing_instance_blocks=sum(r['missing_instance_blocks'] for r in records),
                            disconnected_instances=sum(len(r['disconnected_instances']) for r in records)),
                source_corrections=corrections)
    dump(out/'audit_results.json',report);dump(out/'input_provenance.json',inputs)
    dump(out/'boundary_worklist.json',dict(_meta=META,boundaries=adjacencies))
    with (out/'boundary_worklist.csv').open('w',newline='',encoding='utf-8-sig') as f:
        wr=csv.DictWriter(f,fieldnames=list(adjacencies[0]));wr.writeheader();wr.writerows(adjacencies)
    # Three contact pages, with links to legible full-size maps in the review.
    for start in range(0,len(thumbs),4):
        page=Image.new('RGB',(1500,1250),(249,247,241))
        for i,path in enumerate(thumbs[start:start+4]):
            with Image.open(path) as img:
                img.thumbnail((745,620));page.paste(img,((i%2)*750,(i//2)*625))
        page.save(out/f'contact_{start//4+1:02}.png')
    print(json.dumps(report['totals']),flush=True)


if __name__=='__main__':main()
