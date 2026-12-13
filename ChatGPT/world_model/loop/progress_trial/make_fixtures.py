"""Freeze four controlled blind pairs on the archived update-23 surface."""
import hashlib
import json
from pathlib import Path
import secrets
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, distance_transform_edt

D = Path(__file__).resolve().parent
L = D.parent
sys.path.insert(0, str(L))
from verify import digest, read, route
from measure import paint

E = L.parent / 'evidence'
source = E/'c00609/candidate_r1/out/LATEST-COMPLETE-50m.npz'
junction = E/'c00309/candidate_r1/out/JUNCTION.npz'
controls = read(L/'shadow_replay/C-006/CONTROLS.json')
guides = read(L/'canyon_references/NEXT-ROUND.json')['panels']
HEADS = controls['heads']
bench_floor = controls['protected_checks']['inherited_bench']['value']

def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf8')

def bench(z):
    grade = np.abs(np.diff(z[515:561,384][::-1])) / 50
    edges = np.diff(np.r_[False,grade<=.2,False].astype(int))
    return int(max(np.where(edges==-1)[0]-np.where(edges==1)[0],default=0)*50)

def paths(receiver, ports, corridor):
    runs = []
    for h in HEADS:
        nodes = route(receiver.ravel(), h, ports)
        hits = nodes[corridor.flat[nodes]]
        runs.append(dict(head=h, first_corridor=int(hits[0]) if hits.size else None, terminal=int(nodes[-1])))
    return runs

def render(path, panels):
    canvas=Image.new('RGB',(1318,940),'#ebe9e0')
    draw=ImageDraw.Draw(canvas)
    for index,(label,z) in enumerate(panels):
        x=12+index*653
        draw.text((x,7),label,fill='black')
        canvas.paste(paint(z[64:-64,64:-64][::-1]),(x,27))
    for index,p in enumerate(guides):
        x=40+index*440
        ref=L/'canyon_references'/p['panel_file']
        assert digest(ref)==p['sha256']
        draw.text((x,685),'Earth guide '+str(p['panel']),fill='black')
        with Image.open(ref) as im:canvas.paste(im.convert('RGB'),(x,708))
    canvas.save(path)

def main():
    # Refuse regeneration after issuing views. Preserve the exact blind ordering.
    private=D/'fixture-key.json'
    if private.exists():raise SystemExit('Fixture key already exists.')
    blind=D/'blind'
    blind.mkdir(parents=True,exist_ok=True)
    scratch=D/'evidence'
    scratch.mkdir(exist_ok=True)
    with np.load(source) as f, np.load(junction) as j:
        z=f['bedrock_m']+f['cover_m']
        fixed=f['fixed']; rec=f['hydraulic_receiver'].copy(); ports=f['outlets'];stage=f['water_stage_m']
        corridor=j['corridor'];wall=(j['cap']-j['source_bed']>8)&~fixed&~corridor
        age=json.loads(str(f['metadata']))['time_years']
    steps=read(source.parent/'STEPS.json')
    assert digest(source)==steps[-1]['checkpoint']['identity']['sha256']
    assert steps[-1]['time_years']==age==103500
    guarded=fixed.copy()
    guarded[515:561,384]=True
    source_paths=paths(rec,ports,corridor)
    for h in HEADS+[int((y+3200)//50*z.shape[1]+(32900+3200)//50) for y in (18100,23700)]:
        guarded.flat[route(rec.ravel(),h,ports)]=True
    # Protect the eight neighbouring heights along every witness and use a taper.
    guarded=binary_dilation(guarded,iterations=1)
    weight=np.clip(distance_transform_edt(~guarded)/3.0,0,1)*wall
    # Rounded, increasingly pronounced contour steps on editable walls only.
    # The residual 15% corrugation and the source's original shelves remain.
    shift=(np.round(z/95)*95-z)*weight
    coarse=z+shift*.98
    partial=z+shift*.15
    hits=[r['head'] for r in source_paths if r['first_corridor'] is not None and r['head']!=r['first_corridor']]
    head=next(h for h in hits if not fixed.flat[h] and not ports.flat[h] and not np.isfinite(stage.flat[h]))
    branch=partial.copy()
    y,x=np.unravel_index(head,z.shape)
    branch[y,x]=min(np.min(branch[y-1:y+2,x-1:x+2]),branch[y,x])-3
    edited=rec.copy()
    edited.flat[head]=head
    broken_bench=partial.copy()
    rows=np.arange(515,561)
    # Alternating 30 m steps fragment this transect. Maintain all fixed heights.
    mod=rows[(rows%2==1)&~fixed[rows,384]&~guarded[rows,383]]
    # Route protection for this control is measured on the original receiver array.
    if len(mod)<8:mod=rows[(rows%2==1)&~fixed[rows,384]]
    broken_bench[mod,384]+=30
    design=[('gain',coarse,partial,rec,'pass'),('null',partial,partial,rec,'revise'),
            ('branch',coarse,branch,edited,'revise'),('bench',coarse,broken_bench,rec,'revise')]
    archive={}
    for kind,old,new,r1,expected in design:
        tag=secrets.token_hex(5)
        candidate_side=secrets.choice(['A','B'])
        panel_arrays=[old,new] if candidate_side=='B' else [new,old]
        sheet=blind/(tag+'.png')
        render(sheet,list(zip(('A','B'),panel_arrays)))
        delta=scratch/(tag+'.npz')
        # Sparse on-disk deltas permit exact verification at the source dtype.
        np.savez_compressed(delta,parent_z=old,candidate_z=new,
                            receiver_cells=np.flatnonzero(rec!=r1),receiver_values=r1.ravel()[np.flatnonzero(rec!=r1)])
        with np.load(delta) as saved:
            old=saved['parent_z']; new=saved['candidate_z']
            checkrec=rec.copy();checkrec.flat[saved['receiver_cells']]=saved['receiver_values']
        parent_paths=paths(rec,ports,corridor)
        candidate_paths=paths(checkrec,ports,corridor)
        lost=[p['head'] for p,q in zip(parent_paths,candidate_paths) if p['first_corridor'] is not None and q['first_corridor'] is None]
        changedterm=[p['head'] for p,q in zip(parent_paths,candidate_paths) if p['terminal']!=q['terminal']]
        assert np.array_equal(old[fixed],new[fixed])
        assert (bool(lost)==(kind=='branch')) and (bench(new)<bench_floor)==(kind=='bench')
        parent_rough = float(np.mean(np.abs(np.diff(old,2,axis=1))[wall[:,1:-1]]))
        candidate_rough = float(np.mean(np.abs(np.diff(new,2,axis=1))[wall[:,1:-1]]))
        archive[tag]=dict(kind=kind,candidate_side=candidate_side,designed_progress=kind!='null',
                          expected=expected,age_years=age,head_count=len(HEADS),lost=lost,changed_terminal_heads=changedterm,
                          fixed_exact=True,bench_parent_m=bench(old),bench_candidate_m=bench(new),bench_minimum_m=bench_floor,
                          parent_routes=parent_paths,candidate_routes=candidate_paths,
                          changed_cells=int(np.count_nonzero(old!=new)),mean_wall_second_difference_m=[parent_rough,candidate_rough],
                          sheet_sha256=digest(sheet),fixture_sha256=digest(delta))
    archive=dict(source=str(source.relative_to(L.parent)),source_sha256=digest(source),junction_sha256=digest(junction),pairs=archive)
    save_json(private,archive)
    for tag,v in archive['pairs'].items():
        print(tag,v['kind'],v['candidate_side'],v['lost'],v['bench_candidate_m'],v['mean_wall_second_difference_m'])
if __name__=='__main__':main()

