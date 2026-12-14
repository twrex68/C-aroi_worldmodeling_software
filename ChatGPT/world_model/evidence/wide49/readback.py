import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from analysis_grid import inspect


def verify(D,out,save,read,digest):
    sys.path.insert(0,str(D.parents[1]/'loop/canyon_references'))
    from measure import paint
    base=D/read(D/'run.json')['build']/'out'
    file=base/'SURFACE.npz'
    passed=file.exists()
    if not passed:file=base/'REJECTED.npz'
    ref=D.parent/'plain48/build_r3/out/REJECTED.npz'
    assert digest(ref)=='ccc13a1c20d102f07c2842e2e258d9bc5c16c1618517d097a719a96c2e78076d'
    with np.load(file) as f:data=dict(f)
    with np.load(ref) as f:prior=dict(f)
    checks={}
    measures={}
    def test(k,v):checks[k]=bool(v)
    pad=int(data['margin'])
    view=np.s_[pad:pad+801,pad:pad+801]
    wet=data['wet']
    edge=data['edge']
    stage=data['stage']
    axis=data['axis']
    test('same_location',pad==240 and wet.shape==(1281,1281) and list(data['center'])==[5844,5316])
    test('same_axis',np.array_equal(axis-pad,prior['axis']))
    test('same_water',np.array_equal(wet[view],prior['wet']) and wet.sum()==prior['wet'].sum())
    test('same_levels',np.array_equal(stage,prior['stage']) and np.array_equal(data['ground'][view][prior['wet']],prior['ground'][prior['wet']]))
    test('edge_outside',not edge[view].any() and edge.sum()==5120)
    test('protected',np.array_equal(data['proposal'][edge|wet],data['ground'][edge|wet]))
    test('finite',np.isfinite(data['ground']).all())
    for name,g,k,m in [('prior',prior,'ground',0),('input',data,'proposal',pad),('wide',data,'ground',pad)]:
        h=g[k]
        s,runs,network,feeds,src,dst,counts=inspect(h,g['wet'],g['edge'],m)
        measures[name]=s
        save(name+'_runs.json',runs)
        if name=='input':
            feeding=feeds
            continue
        if name=='wide':
            test('full_limit',s['full_runs']==0)
            test('crop_limit',s['touching']==0)
            test('connections',s['incoming']>0 and s['outgoing']>0)
            s['river_membership_changes']=int((feeding!=feeds).sum())
            if passed:
                test('surface_hash',digest(file)==read(base/'BUILD.json')['surface'])
                test('graph',all(np.array_equal(data[l],v) for l,v in zip(('donors','receivers','counts'),(src,dst,counts))))
        crop=np.s_[m:m+801,m:m+801]
        rgb=np.array(paint(h))
        rgb[g['wet']]=[96,137,141]
        Image.fromarray(rgb[crop]).save(out/(name+'.png'))
        rgb[network]=[32,95,134]
        Image.fromarray(rgb[crop]).save(out/(name+'_network.png'))
        if m:
            context=Image.fromarray(rgb)
            ImageDraw.Draw(context).rectangle((m-1,m-1,m+801,m+801),outline='#a8492b')
            context.save(out/'context.png')
    test('passed_generator',passed)
    test('original_measure',measures['prior']['full_runs']==38)
    ok=all(checks.values())
    canvas=Image.new('RGB',(1662,904),'#f5f3eb')
    pen=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
    for x,key,caption in [(20,'prior','C-048   /   40 km drainage domain'),(841,'wide','C-049   /   64 km drainage domain')]:
        canvas.paste(Image.open(out/(key+'.png')),(x,57))
        pen.text((x,15),caption,fill='#20392f',font=font)
    pen.text((20,867),'LP-E031   •   40 km across each panel   /   50 m per pixel   /   north up   /   normal NW light'+('' if ok else '   /   rejected diagnostic'),fill='#20392f',font=font)
    canvas.save(out/'COMPARISON.png')
    claim=dict(candidate='C-049',changed='Generate the wider terrain and drainage before cropping.',
        expect_visible=[dict(where='Eastern plain',what='Reduced alignment to the old frame.')],
        expect_measured=[dict(measure='Straight runs at least 1 km within view',parent=measures['prior']['visible_runs'],candidate=measures['wide']['visible_runs'])],
        protected_kept=['C-048 centre, water, stages, axis and grid spacing'],
        not_claimed='Full district, downstream outlet beyond the outer frame or visual acceptance.',plate_sha256=digest(out/'COMPARISON.png'))
    save('CLAIMS.json',claim)
    item=read(out/'CLAIMS.json')['expect_measured'][0]
    save('VERIFY.json',dict(candidate='C-049',passed=ok,checks=checks,measures=measures,
         claims_supported=bool(item['parent']==measures['prior']['visible_runs'] and item['candidate']==measures['wide']['visible_runs'] and checks['same_levels']),
         surface_sha256=digest(file),claims_sha256=digest(out/'CLAIMS.json'),
         summary='All dry samples reach the fixed river or outer perimeter.' if ok else str([k for k,v in checks.items() if not v]),tokens=0))
