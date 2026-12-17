"""Independent height, network and local relief comparison on the joined grid."""
import sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
from analysis_grid import inspect,route


def relief(h,wet):
    y,x=np.indices(h.shape)
    keep=(y>=10)&(x>=10)&(y<=790)&(x<=790)&~wet
    span=nd.maximum_filter(h,21)-nd.minimum_filter(h,21)
    slope=np.degrees(np.arctan(np.hypot(*np.gradient(h,50.))))
    fine=np.abs(h-nd.gaussian_filter(h,1.))
    results={}
    for label,mask in [('all',keep),('southeast',keep&(y>400)&(x>400)),('northwest',keep&(y<400)&(x<400))]:
        results[label]=dict(median_m=float(np.median(span[mask])),below5_pct=float((span[mask]<5.).mean()*100),
            slope_deg=np.percentile(slope[mask],[50,90,99,100]).tolist(),fine_m=np.percentile(fine[mask],[50,90,99]).tolist())
    return results


def verify(D,out,save,read,digest):
    sys.path.insert(0,str(D.parents[1]/'loop/canyon_references'))
    from measure import paint
    base=D/read(D/'run.json')['build']/'out'
    file=base/'SURFACE.npz'
    ref=D.parent/'profiles53/build_r2/out/SURFACE.npz'
    with np.load(file) as f:data=dict(f)
    with np.load(ref) as f:prior=dict(f)
    control_path=D/read(D/'run.json')['control']/'out'
    with np.load(control_path/'SURFACE.npz') as f:control=dict(f)
    checks={}
    measures={}
    def test(k,v):checks[k]=bool(v)
    test('hash',digest(file)==read(base/'BUILD.json')['surface'])
    for k in prior:
        if k not in ('ground','proposal'):
            test('same_'+k,np.array_equal(data[k],prior[k]))
    test('profile',np.isfinite(data['proposal']).all() and not np.array_equal(data['proposal'],data['ground']))
    test('same_target',np.array_equal(data['proposal'],prior['proposal']) and np.array_equal(control['proposal'],data['proposal']))
    test('control_hash',digest(control_path/'SURFACE.npz')==read(control_path/'BUILD.json')['surface'])
    pad=int(data['margin'])
    view=np.s_[pad:pad+801,pad:pad+801]
    wet=data['wet']
    seeds=wet|data['edge']
    test('controls',np.array_equal(data['ground'][seeds],prior['ground'][seeds]))
    test('channel_beds',np.array_equal(data['ground'].flat[data['donors']],prior['ground'].flat[data['donors']]))
    from sections import sections, breaks, continuity
    test('finite',np.isfinite(data['ground']).all())
    for name,g in [('prior',prior),('control',control),('restored',data)]:
        h=g['ground']
        rec=route(h)
        s,runs,network,feeds,src,dst,counts=inspect(h,wet,g['edge'],pad)
        s.update(relief(h[view],wet[view]))
        s['minor']=sections(h,rec,seeds,pad)
        s['breaks']=breaks(h,rec,seeds,pad)
        measures[name]=s
        if name=='prior':
            parent=rec
            feeding=feeds
        elif name=='control':
            test('control_links',np.array_equal(rec[~seeds],parent[~seeds]))
            test('control_fixed',np.array_equal(h[seeds],prior['ground'][seeds]) and np.array_equal(h.flat[data['donors']],prior['ground'].flat[data['donors']]))
        else:
            test('every_dry_receiver',np.array_equal(rec[~seeds],parent[~seeds]))
            test('river_membership',np.array_equal(feeds,feeding))
            test('full_limit',s['full_runs']==0)
            test('connections',s['incoming']==31 and s['outgoing']==33)
            test('graph',all(np.array_equal(data[l],v) for l,v in zip(('donors','receivers','counts'),(src,dst,counts))))
        rgb=np.array(paint(h))
        rgb[wet]=[96,137,141]
        Image.fromarray(rgb[view]).save(out/(name+'.png'))
        s['continuity']=continuity(h,rec,seeds,pad,np.asarray(Image.fromarray(rgb[view]).convert('L'),float))
        if name=='restored':Image.fromarray(rgb).save(out/'context.png')
        rgb[network]=[32,95,134]
        Image.fromarray(rgb[view]).save(out/(name+'_network.png'))
    test('same_parent_render',digest(out/'prior.png')==digest(D.parent/'profiles53/verify_r2/out/restored.png'))
    h=data['proposal']
    protected=seeds.copy()
    protected.flat[data['donors']]=True
    test('proposal_controls',np.array_equal(h[protected],prior['ground'][protected]))
    rgb=np.asarray(paint(h)).copy()
    rgb[wet]=[96,137,141]
    Image.fromarray(rgb[view]).save(out/'unconstrained.png')
    measures['proposal']=dict(breaks=breaks(h,parent,seeds,pad),minor=sections(h,parent,seeds,pad),
        changed_links=int(np.count_nonzero((route(h)!=parent)&~seeds)),
        continuity=continuity(h,parent,seeds,pad,np.asarray(Image.fromarray(rgb[view]).convert('L'),float)),
        **relief(h[view],wet[view]))
    prior_se=measures['prior']['southeast']
    final_se=measures['restored']['southeast']
    for region in ('all','southeast','northwest'):
        a,b=[measures[k][region] for k in ('prior','restored')]
        test(region+'_relief',abs(b['median_m']/a['median_m']-1)<.05)
    with np.load(D.parent/'relief50/build_r3/out/SURFACE.npz') as ref50:
        original=ref50['ground']
        test('C050_links',np.array_equal(route(original)[~seeds],parent[~seeds]))
        test('C050_beds',np.array_equal(original.flat[data['donors']],data['ground'].flat[data['donors']]))
        for key,stats in relief(original[view],wet[view]).items():
            test(key+'_C050_span',abs(measures['restored'][key]['median_m']/stats['median_m']-1)<.05)
    with np.load(D.parent/'sides51/build_r2/out/SURFACE.npz') as src:
        ref51=relief(src['ground'][view],wet[view])
    test('texture',final_se['fine_m'][0]<=1.02*ref51['southeast']['fine_m'][0])
    def grade(name):return measures[name]['breaks']['southeast']['median_grade_change_pct']
    test('breaks',grade('restored')>grade('prior'))
    test('shoulders',measures['restored']['minor']['southeast']['mean_side_m']>measures['prior']['minor']['southeast']['mean_side_m'])
    canvas=Image.new('RGB',(1662,904),'#f5f3eb')
    pen=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
    for x,key,caption in [(20,'prior','C-053   /   Continuous profiles'),(841,'restored','C-054   /   Joint bank fit')]:
        canvas.paste(Image.open(out/(key+'.png')),(x,57))
        pen.text((x,15),caption,fill='#20392f',font=font)
    pen.text((20,867),'LP-E031   •   40 km across each panel   /   50 m per pixel   /   north up   /   normal NW light',fill='#20392f',font=font)
    canvas.save(out/'COMPARISON.png')
    claim=dict(candidate='C-054',changed='Fit both banks and their shared floor during drainage projection.',
        expect_visible=[dict(where='Southeast',what='More distinct breaks on small valley sides.')],
        expect_measured=[dict(measure='Southeast median decrease in grade across the shoulder in percentage points',parent=grade('prior'),candidate=grade('restored'))],
        protected_kept=['C-053 channel beds, water levels, outer perimeter and dry drainage links'],
        not_claimed='Whole district, physical calibration or visual acceptance.',plate_sha256=digest(out/'COMPARISON.png'))
    save('CLAIMS.json',claim)
    item=read(out/'CLAIMS.json')['expect_measured'][0]
    save('VERIFY.json',dict(candidate='C-054',passed=all(checks.values()),checks=checks,measures=measures,
         claims_supported=bool(item['parent']==grade('prior') and item['candidate']==grade('restored') and checks['every_dry_receiver']),
         surface_sha256=digest(file),claims_sha256=digest(out/'CLAIMS.json'),
         summary='Stronger minor valley slope breaks with retained texture reduction and unchanged drainage.' if all(checks.values()) else str([k for k,v in checks.items() if not v]),tokens=0))
