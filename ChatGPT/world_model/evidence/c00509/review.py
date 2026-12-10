"""Compare final native surfaces and trace a locked rim-to-river transect."""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity

def read(p): return json.loads(p.read_bytes())

def endpoints(j):
    # One upstream sample from every C-003 construction path group that
    # cuts the bank and extends behind the old rim. Same nodes on all runs.
    rec=j['receiver'].ravel()
    root=np.arange(rec.size); ok=rec>=0; root[ok]=rec[ok]
    for _ in range(20): root=root[root]
    root=root.reshape(j['corridor'].shape)
    core=np.zeros_like(root,bool); core[64:-64,64:-64]=True
    back=distance_transform_edt(~(j['cap']-j['source_bed']>10))*50
    dist=distance_transform_edt(~j['corridor'])*50
    loss=j['changed_by_branch_m']>10
    head=core&(back>=250)&loss&(j['area_km2']>=.30)
    mouth=core&(dist>0)&(dist<=300)&loss
    ids=np.intersect1d(root[head],root[mouth])
    return [int(np.argmax(np.where(head&(root==v),back,-1))) for v in ids]

def trace(f,heads,corridor):
    rec=f['hydraulic_receiver'].ravel()
    hits=[]
    for n in heads:
        seen=set()
        while n not in seen and n>=0 and not corridor.flat[n]:
            seen.add(n); n=int(rec[n])
        hits.append(bool(n>=0 and corridor.flat[n]))
    return hits

def main(a):
    assert declared.record()['declaration']['no_world_region']
    d=Path(__file__).resolve().parent
    p3=d.parent/'c00309'
    p4=d.parent/'c00409'
    c3=p3/'finish_r4/out'
    c4=p4/'candidate_r2/out'
    c5=d/'candidate_r1/out'
    with np.load(p3/'candidate_r1/out/JUNCTION.npz') as j, np.load(p3/'candidate_r1/out/INITIAL-FULL.npz') as f,np.load(c5/'INITIAL.npz') as s:
        cor=j['corridor']; fixed=f['fixed']
        chan=cor|(j['area_km2']>=.30)
        np.testing.assert_array_equal(f['bedrock'][chan|fixed],s['bed'][chan|fixed])
        heads=endpoints(j)
        assert cor[515,384] and fixed[515,384] and j['cap'][560,384]-f['bedrock'][560,384]<7
    stages=read(c4/'STEPS.json')
    assert read(c5/'COMPLETE.json')['passed']
    data={}; branches={}
    for key,path in [('C-003',c3),('C-004',c4),('C-005',c5)]:
        seq=read(path/'STEPS.json'); latest=path/'LATEST-COMPLETE-50m.npz'
        assert len(seq)==24 and [s['update'] for s in seq]==list(range(1,25))
        assert [s['wall']['seed'] for s in seq]==[s['wall']['seed'] for s in stages]
        assert seq[-1]['time_years']==108000 and seq[-1]['checkpoint']['identity']==file_identity(latest)
        assert all(s['checkpoint']['physical_and_rng_readback_exact'] for s in seq)
        routes=read(path/'CONNECTIONS.json')['candidate']
        assert len(routes)==2 and all(r['reaches_west_receiver'] for r in routes)
        with np.load(latest) as f,np.load(path/'SURFACES.npz') as surf:
            z=f['bedrock_m']+f['cover_m']
            np.testing.assert_array_equal(f['fixed'],fixed)
            if key=='C-003': control=z[fixed]; ports=f['outlets']
            np.testing.assert_array_equal(z[fixed],control)
            np.testing.assert_array_equal(f['outlets'],ports)
            np.testing.assert_array_equal(z[64:-64,64:-64],surf['candidate'])
            branches[key]=trace(f,heads,cor)
            data[key]=z
    section={k:z[515:561,384][::-1].copy() for k,z in data.items()}
    dist=np.arange(46)*50
    table='distance_from_rim_m,C004_surface_m,C005_surface_m\n'+''.join(
        f'{x},{y:.12f},{z:.12f}\n' for x,y,z in zip(dist,section['C-004'],section['C-005']))
    (a.out/'PROFILE.csv').write_text(table,encoding='ascii')
    check=np.loadtxt(a.out/'PROFILE.csv',delimiter=',',skiprows=1)
    for i,k in enumerate(['C-004','C-005']):
        np.testing.assert_allclose(check[:,i+1],section[k],rtol=0,atol=1.e-10)
    def stats(z):
        slope=np.diff(z)/50.
        shallow=np.abs(slope)<=.20
        padded=np.r_[False,shallow,False].astype(int)
        runs=np.flatnonzero(np.diff(padded)==-1)-np.flatnonzero(np.diff(padded)==1)
        return dict(rim_minus_river_m=float(z[0]-z[-1]),gentle_span_m=int(shallow.sum()*50),
                    longest_gentle_span_m=int(max(runs,default=0)*50),steep_span_m=int((np.abs(slope)>=1.).sum()*50))
    metrics={k:stats(v) for k,v in section.items()}
    # Matched windows share pixel size and orientation. Markers occupy only the section.
    canvas=Image.new('RGB',(1376,2008),'#f6f4ed')
    draw=ImageDraw.Draw(canvas)
    def txt(x,y,s,size=18,color='#263b38',bold=False):
        face='arialbd.ttf' if bold else 'arial.ttf'
        draw.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+face,size),fill=color)
    txt(28,18,'Canyon walls at 108,000 years',38,bold=True)
    txt(29,73,'24 native updates   /   32 km windows   /   50 m per pixel   /   identical lighting and colour scale')
    for x,key,path,title in [(28,'C-004',c4,'C-004   Incision on steep beds'),(707,'C-005',c5,'C-005   Bedded walls on connected tributaries')]:
        txt(x,117,title,22,bold=True)
        with Image.open(path/'CANDIDATE-FULL-50m.png') as pic:
            assert pic.size==(641,641)
            canvas.paste(pic,(x,155))
        px=x+320
        y0=155+640-(560-64); y1=y0+45
        draw.line((px,y0,px,y1),fill='#ffffff',width=3)
        draw.line((px,y0,px,y1),fill='#20292e',width=1)
        for y,t in [(y0,'A'),(y1,'B')]:
            draw.ellipse((px-3,y-3,px+3,y+3),fill='#ffbc49',outline='#232323')
            draw.text((px+6,y-8),t,fill='white',stroke_width=2,stroke_fill='#222222',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',15))
        draw.line((x,811,x+100,811),fill='#243b38',width=3)
        txt(x+110,799,'5 km',16)
    txt(28,852,'A to B   /   Rim to river',25,bold=True)
    txt(29,892,'Local x = 16.0 km. Both profiles follow the same 46 native surface samples. Vertical axis in metres.')
    colors={'C-004':'#9e4c29','C-005':'#006d78'}
    lo=100*np.floor(min(section[k].min() for k in colors)/100)
    hi=100*np.ceil(max(section[k].max() for k in colors)/100)
    xL,xR,yT,yB=109,1300,959,1214
    def yy(z): return yB-(z-lo)/(hi-lo)*(yB-yT)
    for val in np.arange(lo,hi+1,200):
        y=yy(val);draw.line((xL,y,xR,y),fill='#d4d3cb');txt(35,y-10,f'{val:.0f}',16)
    for val in (0,500,1000,1500,2000,2250):
        x=xL+val/2250*(xR-xL);draw.line((x,yB,x,yB+5),fill='#263b38');txt(x-15,yB+8,f'{val/1000:g}',16)
    txt(617,1251,'Distance from rim (km)',17)
    for i,(key,color) in enumerate(colors.items()):
        txt(980+142*i,923,key,18,color,True)
        pts=[(xL+x/2250*(xR-xL),yy(z)) for x,z in zip(dist,section[key])]
        draw.line(pts,fill=color,width=3)
        if key=='C-004':
            for x,y in pts[::2]:draw.ellipse((x-3,y-3,x+3,y+3),fill=color)
    txt(28,1310,'Park comparators',24,bold=True)
    txt(28,1349,'Two 10 km windows from NPS geologic units. Colours distinguish units within each map. They do not encode elevation.',18)
    park=d/'parks_r2/out'
    for x,key,title in [(28,'CANY','Canyonlands'),(382,'CALN','Dinosaur / Lodore North')]:
        txt(x,1393,title,19,bold=True)
        with Image.open(park/(key+'.png')) as im:canvas.paste(im,(x,1431))
        ref=read(park/'SOURCES.json')[key]
        for i,(_,symbol,rgb) in enumerate(ref['legend']):
            left=x+104*i
            draw.rectangle((left,1768,left+13,1781),fill=tuple(rgb))
            txt(left+18,1762,symbol,15)
        txt(x,1795,'Median mapped bed dip: %g deg (n=%d)'%
            (ref['median_observed_dip_deg'],ref['inclined_bed_observations']),15)
    for x,num,title in [(749,2,'Grand Canyon'),(1054,3,'Bryce Canyon')]:
        txt(x,1393,title,19,bold=True)
        with Image.open(p4/('AUTHOR-MAP-'+str(num)+'.png')) as im:
            im=im.convert('RGB')
            if num==2:im=im.crop((260,166,1093,754))
            im.thumbnail((278,320)); canvas.paste(im,(x,1431))
    txt(749,1763,'Stepped rim-to-river walls',16);txt(1054,1763,'Branching amphitheater heads',16)
    txt(28,1838,'Reading the section',21,bold=True)
    txt(28,1874,'At this crossing, gentle spans (absolute rise/run at most 0.20) total %d m in C-004 and %d m in C-005.'%
        (metrics['C-004']['gentle_span_m'],metrics['C-005']['gentle_span_m']))
    txt(28,1910,'Compare bench continuity around adjacent spurs on the maps. A single section cannot establish the whole valley shape.')
    txt(28,1951,'Geology sources: NPS GRI Canyonlands and Canyon of Lodore North quadrangle. Relief maps supplied by the author.',16)
    out=a.out/'C-005-REVIEW.png';canvas.save(out)
    with Image.open(out) as im:
        for x,path in [(28,c4),(707,c5)]:
            with Image.open(path/'CANDIDATE-FULL-50m.png') as pic:
                p=np.asarray(pic.convert('RGB')); q=np.asarray(im.crop((x,155,x+641,796)))
                diff=np.any(p!=q,axis=2)
                diff[130:213,312:350]=False
                assert not diff.any()
    write(a.out/'READBACK.json',dict(passed=True,years=[108000,108000],completed_updates=24,
            protected_heights=int(fixed.sum()),profile_full_grid_row_col=[[560,384],[515,384]],
            section_metrics=metrics,profile=file_identity(a.out/'PROFILE.csv'),plate=file_identity(out),
            inherited_heads_flat=heads,final_dominant_route_enters_corridor=branches,
            native_panels_exact_outside_section_markers=True))
if __name__=='__main__':
    dispatch(main)
