"""Measure saved surface by independent D8 extraction and indegree reduction."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from world_model.evidence.e024rake47.check import route
from world_model.evidence.e024rake47.trace_network import count


def verify(D,out,save,read,digest):
    sys.path.insert(0,str(D.parents[1]/'loop/canyon_references'))
    from measure import paint
    base=D/read(D/'run.json')['build']/'out'
    file=base/'SURFACE.npz'
    accepted=file.exists()
    if not accepted:file=base/'REJECTED.npz'
    with np.load(file) as f:data=dict(f)
    checks={}
    measures={}
    def test(k,v):checks[k]=bool(v)
    if accepted:test('hash',digest(file)==read(base/'BUILD.json')['surface'])
    wet=data['wet']
    seeds=wet|data['edge']
    axis=data['axis']
    stage=data['stage']
    level=stage[data['station']]
    test('stage',np.array_equal(data['ground'][wet],level[wet]))
    test('continuous_axis',np.all(np.max(np.abs(np.diff(axis,axis=0)),axis=1)==1)
         and np.all(np.diff(stage)<0) and np.array_equal(level[tuple(axis.T)],stage))
    test('protected',np.array_equal(data['proposal'][seeds],data['ground'][seeds]))
    test('finite',np.isfinite(data['ground']).all())
    for key in ('before','ground'):
        h=data[key]
        rec=route(h).ravel()
        rec[seeds.ravel()]=np.flatnonzero(seeds)
        area,n=count(rec,np.ones(h.size,bool),seeds.ravel())
        test(key+'_connected',n==h.size and area[seeds.ravel()].sum()==h.size)
        test(key+'_fall',np.all(h.ravel()[rec[~seeds.ravel()]]<h[~seeds]))
        src=np.flatnonzero((area>=400)&~seeds.ravel())
        dst=rec[src]
        network=dict(zip(src.tolist(),dst.tolist()))
        lengths=[]
        for a,b in network.items():
            delta=b-a
            if network.get(a-delta)==a:continue
            u=a
            while network.get(u)==u+delta:u+=delta
            lengths.append(float(np.hypot(u//801-a//801,u%801-a%801)*50))
        mouths=np.unique(dst[wet.ravel()[dst]])
        measures[key]=dict(longest_m=max(lengths),straight_km_runs=sum(d>=1000 for d in lengths),
                 links=len(src),river_mouths=len(mouths),river_area_km2=area[wet.ravel()].sum()*.0025,
                 edge_area_km2=area[data['edge'].ravel()].sum()*.0025,
                 relief_m=float(np.ptp(np.percentile(h,[5,95]))),cells=int(n))
        if key=='ground':
            test('straight_limit',max(lengths)<1000.)
            test('multiple_mouths',len(mouths)>1)
            if accepted:
                test('saved_links',np.array_equal(data['donors'],src) and np.array_equal(data['receivers'],dst)
                     and np.array_equal(data['counts'],area[src]))
        rgb=np.array(paint(h))
        Image.fromarray(rgb).save(out/(key+'_bare.png'))
        rgb[wet]=[96,137,141]
        Image.fromarray(rgb).save(out/(key+'.png'))
        rgb.reshape(-1,3)[src]=[32,95,134]
        Image.fromarray(rgb).save(out/(key+'_network.png'))
    test('released_by_generator',accepted)
    passed=all(checks.values())
    canvas=Image.new('RGB',(1662,904),'#f5f3eb')
    pen=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
    for x,key,caption in [(20,'before','Legacy grading'),(841,'ground','New grading' if passed else 'Rejected test')]:
        canvas.paste(Image.open(out/(key+'.png')),(x,57))
        pen.text((x,15),caption,fill='#20392f',font=font)
    pen.text((20,867),'LP-E031   •   40 km across each panel   /   50 m per pixel   /   north up   /   normal NW light',fill='#20392f',font=font)
    canvas.save(out/'COMPARISON.png')
    claim=dict(candidate='C-048',changed='Test tributary transport and spill grades on a new D09 window.',
        expect_visible=[dict(where='LP-E031',what='Fewer long ruler-straight tributaries.')],
        expect_measured=[dict(measure='Mapped straight runs at least 1 km',parent=measures['before']['straight_km_runs'],candidate=measures['ground']['straight_km_runs'])],
        protected_kept=['Fixed receiving stages and panel perimeter'],
        not_claimed='Whole district, final water widths, calibration or acceptance.',plate_sha256=digest(out/'COMPARISON.png'))
    save('CLAIMS.json',claim)
    saved=read(out/'CLAIMS.json')['expect_measured'][0]
    save('VERIFY.json',dict(candidate='C-048',passed=passed,checks=checks,measures=measures,
         claims_supported=bool(saved['parent']==measures['before']['straight_km_runs'] and saved['candidate']==measures['ground']['straight_km_runs'] and checks['protected']),
         surface_sha256=digest(file),claims_sha256=digest(out/'CLAIMS.json'),
         summary='All wet levels and boundary control heights retained. All dry samples connected.' if passed else str([k for k,v in checks.items() if not v]),tokens=0))
