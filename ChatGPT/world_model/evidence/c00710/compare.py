"""Read both final checkpoints and C-005's predetermined section and head locations."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared

D=Path(__file__).resolve().parent
P=D.parent/'c00509'
sys.path.insert(0,str(P))
from review import trace

def read(p): return json.loads(p.read_bytes())

def main(a):
    assert declared.record()['declaration']['no_world_region']
    parent=read(P/'review_r1/out/READBACK.json')
    heads=parent['inherited_heads_flat']
    p6=D.parent/'c00609'
    old=p6/'finish_r2/out'
    new=D/'candidate_r1/out'
    first=D/'candidate_r1/out'

    src=D.parent/'c00309/candidate_r1/out'
    with np.load(src/'JUNCTION.npz') as j,np.load(src/'INITIAL-FULL.npz') as initial:
        corridor=j['corridor']; protect=corridor|(j['area_km2']>=.30)|initial['fixed']
        initial_bed=initial['bedrock']
        incision=j['cap']-initial_bed
        walls=(incision>8)&~protect
    with np.load(p6/'candidate_r1/out/INITIAL.npz') as f,np.load(first/'INITIAL.npz') as g:
        np.testing.assert_array_equal(g['bed'][protect],initial_bed[protect])
        delta=np.abs(g['bed']-f['bed'])
        changed=int(np.count_nonzero(delta>1.e-8))
        assert changed and delta.max()<155.
    z=[]; hits=[]; seeds=[]
    for path in (old,new):
        assert read(path/'COMPLETE.json')['passed']
        seq=read(path/'STEPS.json')
        latest=path/'LATEST-COMPLETE-50m.npz'
        assert [s['update'] for s in seq]==list(range(1,25)) and seq[-1]['time_years']==108000
        assert seq[-1]['checkpoint']['identity']==file_identity(latest)
        assert all(s['checkpoint']['physical_and_rng_readback_exact'] for s in seq)
        assert read(path/'DISPLAY.json')['f3_unequal_pixels']==0
        routes=read(path/'CONNECTIONS.json')['candidate']
        assert len(routes)==2 and all(r['reaches_west_receiver'] for r in routes)
        seeds.append([s['wall']['seed'] for s in seq])
        with np.load(latest) as f,np.load(path/'SURFACES.npz') as s:
            zz=f['bedrock_m']+f['cover_m']
            if not z: fixed=f['fixed']; ports=f['outlets']; control=zz[fixed]
            np.testing.assert_array_equal(f['fixed'],fixed)
            np.testing.assert_array_equal(f['outlets'],ports)
            np.testing.assert_array_equal(zz[fixed],control)
            np.testing.assert_array_equal(zz[64:-64,64:-64],s['candidate'])
            hits.append(trace(f,heads,corridor))
            z.append(zz)
    assert seeds[0]==seeds[1] and hits[0]==read(p6/'review_r1/out/READBACK.json')['head_hits'][1]
    core=np.s_[64:-64,64:-64]
    contact=(delta[core]>1.e-8)&walls[core]
    away=(delta[core]<=1.e-8)&walls[core]
    def local_relief(v):
        return v[core]-(v[63:-65,64:-64]+v[65:-63,64:-64]+v[64:-64,63:-65]+v[64:-64,65:-63])/4
    residuals=[local_relief(v) for v in z]
    detail={}
    for group,mask in [('initial_contact',contact),('other_wall',away)]:
        pair=[v[mask] for v in residuals]
        detail[group]=dict(samples=int(mask.sum()),abs_relief_p90_m=[float(np.percentile(abs(v),90)) for v in pair],
                           signed_relief_correlation=float(np.corrcoef(*pair)[0,1]))
    # Across the northern bank, fix the endpoints from the inherited valley.
    # At 250 m intervals select the northernmost protected principal course
    # cell and its first plateau sample at least 180 m above the channel.
    sections=[]
    for col in range(344,425,5):
        river=np.flatnonzero(corridor[64:-64,col]&fixed[64:-64,col])
        if not river.size: continue
        b=int(river[-1]+64)
        r=np.arange(b+1,min(705,b+101))
        rim=r[(incision[r,col]<7)&(initial_bed[r,col]-initial_bed[b,col]>180)&(~corridor[r,col])]
        if not rim.size: continue
        end=int(rim[0])
        spans=[]
        for v in z:
            gentle=abs(np.diff(v[b:end+1,col]))<=10.
            e=np.diff(np.r_[False,gentle,False].astype(int))
            spans.append(int(max(np.flatnonzero(e==-1)-np.flatnonzero(e==1),default=0)*50))
        sections.append(dict(col=col,river_row=b,rim_row=end,longest_gentle_m=spans))
    assert len(sections)>=3
    broader=sum(t['longest_gentle_m'][1]>t['longest_gentle_m'][0] for t in sections)
    narrower=sum(t['longest_gentle_m'][1]<t['longest_gentle_m'][0] for t in sections)
    profiles=[v[515:561,384][::-1] for v in z]
    measured=np.loadtxt(p6/'review_r1/out/PROFILE.csv',delimiter=',',skiprows=1)
    np.testing.assert_allclose(measured[:,2],profiles[0],rtol=0,atol=1e-10)
    dist=np.arange(46)*50
    np.savetxt(a.out/'PROFILE.csv',np.column_stack([dist,*profiles]),fmt='%.12f',delimiter=',',header='distance_m,C006_m,C007_m',comments='')
    canvas=Image.new('RGB',(1380,1500),'#f6f4ed')
    draw=ImageDraw.Draw(canvas)
    def label(x,y,s,size=20,bold=False,color='#263b38'):
        font=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)
        draw.text((x,y),s,font=font,fill=color)
    label(24,18,'Canyon bench widths at 108,000 years',34,True)
    label(24,68,'Same tributary floors at initialization, same seed sequence, same native 50 m grid and lighting.')
    for x,path,name in [(24,old,'C-006   Rounded contacts'),(710,new,'C-007   Benches vary along the walls')]:
        label(x,111,name,23,True)
        with Image.open(path/'CANDIDATE-FULL-50m.png') as im:
            assert im.size==(641,641)
            canvas.paste(im,(x,150))
            chip=im.crop((256,106,384,234)).resize((256,256),Image.Resampling.NEAREST)
            canvas.paste(chip,(x,1184))
        draw.line((x+320,294,x+320,339),fill='white',width=3)
        draw.line((x+320,294,x+320,339),fill='#333333',width=1)
        draw.line((x,806,x+100,806),fill='#263b38',width=3)
        label(x+110,793,'5 km',16)
    label(24,839,'Rim to river   /   46 samples along the marked 2.25 km section',22,True)
    lo=np.floor(min(z.min() for z in profiles)/100)*100
    hi=np.ceil(max(z.max() for z in profiles)/100)*100
    def yy(z): return 1085-177*(z-lo)/(hi-lo)
    for h in np.arange(lo,hi+1,200):
        y=yy(h);draw.line((95,y,1310,y),fill='#cccccc'); label(26,y-9,f'{h:.0f}',16)
    label(24,879,'Elevation (m)',14)
    for i,(v,color,name) in enumerate(zip(profiles,['#93452b','#006b78'],['C-006','C-007'])):
        label(1035+135*i,869,name,19,True,color)
        draw.line([(95+1215*t/2250,yy(u)) for t,u in zip(dist,v)],fill=color,width=3)
    for t in [0,500,1000,1500,2000,2250]:
        label(83+1215*t/2250,1090,f'{t/1000:g}',15)
    label(536,1115,'Distance from rim (km)',16)
    metrics=[]
    for i,(v,x) in enumerate(zip(profiles,(24,710))):
        slope=np.diff(v)/50
        gentle=np.abs(slope)<=.20
        edges=np.diff(np.r_[False,gentle,False].astype(int))
        lengths=np.flatnonzero(edges==-1)-np.flatnonzero(edges==1)
        m=dict(gentle_m=int(sum(gentle)*50),longest_gentle_m=int(max(lengths,default=0)*50),
            grade_change_p90=float(np.percentile(abs(np.diff(slope)),90)),dominant_route_hits=sum(hits[i]))
        metrics.append(m)
        label(x,1147,'Matched wall detail   /   6.4 km across at 2x',18,True)
        label(x+275,1196,f"Gentle spans: {m['gentle_m']} m total",17)
        label(x+275,1231,f"Longest: {m['longest_gentle_m']} m",17)
        label(x+275,1266,f"Dominant paths to corridor: {sum(hits[i])}/23",17)
        label(x+275,1301,f"Profile grade change, p90: {m['grade_change_p90']:.2f}",17)
        label(x+275,1336,f"Other wall detail, p90: {detail['other_wall']['abs_relief_p90_m'][i]:.1f} m",17)
    retained=sum(a and b for a,b in zip(*hits))
    label(985,1371,f"Original paths retained: {retained}/{sum(hits[0])}",17)
    label(24,1442,f'Northern bank, {len(sections)} matched profiles: longest gentle span wider in {broader}, narrower in {narrower}, unchanged in {len(sections)-broader-narrower}.',17)
    label(24,1471,'Gentle = absolute grade at most 0.20. Dominant routes are a sample of final drainage; other branches may carry flow.',16)
    out=a.out/'C-007-REVIEW.png';canvas.save(out)
    with Image.open(out) as plate:
        for x,path in ((24,old),(710,new)):
            with Image.open(path/'CANDIDATE-FULL-50m.png') as im:
                dif=np.any(np.asarray(plate.crop((x,150,x+641,791)))!=np.asarray(im.convert('RGB')),axis=2)
                dif[142:192,318:323]=False
                assert not dif.any()
    write(a.out/'READBACK.json',dict(passed=True,age=108000,source_changed_cells=changed,
        protected_heights=int(fixed.sum()),profile_metrics=metrics,head_hits=hits,local_relief=detail,parallel_sections=sections,broader=broader,narrower=narrower,
        retained_parent_hits=sum(a and b for a,b in zip(*hits)),plate=file_identity(out)))

if __name__=='__main__': dispatch(main)
