"""Freeze four fresh comparisons on disjoint 8 km sectors of one saved canyon."""
from pathlib import Path
import json
import secrets
import sys
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,binary_dilation
D=Path(__file__).resolve().parent
L=D.parent
sys.path.insert(0,str(L/'progress_trial'))
from make_fixtures import E,HEADS,bench,bench_floor,digest,guides,junction,paint,paths,read,route,save_json
from audit_protections import audit

def image_sheet(path,order,crop):
    canvas=Image.new('RGB',(1266,900),'#ebe9e0')
    draw=ImageDraw.Draw(canvas)
    for i,surface in enumerate(order):
        x=138+i*625
        draw.text((x,10),'AB'[i],fill='black')
        tile=paint(surface[crop][::-1]).resize((320,320),Image.Resampling.NEAREST)
        canvas.paste(tile,(x,35))
    for i,g in enumerate(guides):
        x=12+i*420
        ref=L/'canyon_references'/g['panel_file']
        assert digest(ref)==g['sha256']
        draw.text((x,393),'Earth guide '+str(g['panel']),fill='black')
        with Image.open(ref) as im:canvas.paste(im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST),(x,423))
    canvas.save(path)

def main():
    key=D/'fixture-key.json'
    if key.exists():raise SystemExit('Frozen pairs already exist')
    source=E/'c00609/finish_r2/out/LATEST-COMPLETE-50m.npz'
    receipt=read(source.parent/'STEPS.json')[-1]
    assert digest(source)==receipt['checkpoint']['identity']['sha256']
    with np.load(source) as f,np.load(junction) as j:
        z=f['bedrock_m']+f['cover_m'];rec=f['hydraulic_receiver'];ports=f['outlets']; fixed=f['fixed'];stage=f['water_stage_m'];cor=j['corridor']
        wall=(j['cap']-j['source_bed']>8)&~cor&~fixed
    assert bench(z)==bench_floor==350
    guard=fixed.copy(); guard[515:561,384]=True
    for head in HEADS+[int((y+3200)//50*z.shape[1]+(32900+3200)//50) for y in (18100,23700)]:
        guard.flat[route(rec.ravel(),head,ports)]=True
    guard=binary_dilation(guard,iterations=1)
    allowed=wall&~guard
    order=sorted(((int(allowed[y:y+160,x:x+160].sum()),x,y) for x in range(64,528,16) for y in range(64,528,16)),reverse=True)
    sectors=[]
    for count,x,y in order:
        if all(abs(x-u)>=160 or abs(y-v)>=160 for u,v in sectors):sectors.append((x,y))
        if len(sectors)==4:break
    assert len(sectors)==4
    (D/'evidence').mkdir(exist_ok=True);(D/'blind').mkdir(exist_ok=True)
    parent_routes=paths(rec,ports,cor)
    sides=['A','B','A','B'];secrets.SystemRandom().shuffle(sides)
    cases={}
    for index,((x,y),side,kind) in enumerate(zip(sectors,sides,['gain','worse','bench','branch'])):
        crop=np.s_[y:y+160,x:x+160]
        mask=np.zeros_like(fixed);mask[crop]=allowed[crop]
        weight=np.clip(distance_transform_edt(mask)/2,0,1)
        # Stagger the shelf segments. Each sector has a distinct length and width.
        iy,ix=np.indices((160,160));n=10+index*2;m=17-index
        ids=((iy+ix//4)//n)*64+(ix+(iy//n%2)*(m//2))//m
        means=np.bincount(ids.ravel(),weights=z[crop].ravel())/np.maximum(1,np.bincount(ids.ravel()))
        shift=np.zeros_like(z);shift[crop]=(np.round(means[ids]/80)*80-z[crop])*weight[crop]
        coarse=z+shift; refined=z+.06*shift
        a,b=(refined,coarse) if kind=='worse' else (coarse,refined)
        nr=rec.copy()
        if kind=='branch':
            head=next(r['head'] for r in parent_routes if r['first_corridor'] is not None and r['head']!=r['first_corridor'] and not fixed.flat[r['head']] and not np.isfinite(stage.flat[r['head']]))
            row,col=np.unravel_index(head,z.shape);b[row,col]=b[row-1:row+2,col-1:col+2].min()-3;nr.flat[head]=head
        if kind=='bench':
            # Interrupt gentle sections with high points, retaining one neighbouring gentle step.
            rows=np.arange(515,561); free=rows[~fixed[rows,384]]
            for parity in (0,1):
                touched=free[free%2==parity]
                for keep in touched:
                    b[rows,384]=refined[rows,384] if b is not refined else z[rows,384]
                    cells=touched[touched!=keep];b[cells,384]+=120
                    if bench(b)==50:break
                if bench(b)==50:break
            assert bench(b)==50
        tag=secrets.token_hex(6);img=D/'blind'/(tag+'.png');payload=D/'evidence'/(tag+'.npz')
        image_sheet(img,[b,a] if side=='A' else [a,b],crop)
        np.savez_compressed(payload,parent_z=a,candidate_z=b,receiver_cells=np.flatnonzero(rec!=nr),receiver_values=nr.ravel()[np.flatnonzero(rec!=nr)])
        rs=paths(nr,ports,cor)
        lost=[h['head'] for h,q in zip(parent_routes,rs) if h['first_corridor'] is not None and q['first_corridor'] is None]
        changed=[h['head'] for h,q in zip(parent_routes,rs) if h['terminal']!=q['terminal']]
        flats=[]
        for s in (a,b):
            win=s[crop];flats.append(round(float(np.mean((win[1:,1:]==win[:-1,1:])&(win[1:,1:]==win[1:,:-1])))*100,3))
        cases[tag]=dict(kind=kind,candidate_side=side,expected='pass' if kind=='gain' else 'revise',age_years=receipt['time_years'],head_count=len(HEADS),parent_routes=parent_routes,candidate_routes=rs,lost=lost,changed_terminal_heads=changed,bench_parent_m=bench(a),bench_candidate_m=bench(b),bench_minimum_m=350,fixed_exact=True,flat_platform_percent={'parent':flats[0],'candidate':flats[1]},changed_cells=int(np.count_nonzero(a!=b)),crop_xywh=[x,y,160,160],fixture_sha256=digest(payload),sheet_sha256=digest(img))
    save_json(key,dict(source=str(source.relative_to(L.parent)),source_sha256=digest(source),junction_sha256=digest(junction),pairs=cases))
    checks=audit(D);save_json(D/'verified-protections.json',checks)
    for tag,v in cases.items():print(tag,v['kind'],v['candidate_side'],v['flat_platform_percent'],checks[tag])
if __name__=='__main__':main()

