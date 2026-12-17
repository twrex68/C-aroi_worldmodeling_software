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
    ref=D.parent/'wide49/build_r3/out/SURFACE.npz'
    with np.load(file) as f:data=dict(f)
    with np.load(ref) as f:prior=dict(f)
    checks={}
    measures={}
    def test(k,v):checks[k]=bool(v)
    test('hash',digest(file)==read(base/'BUILD.json')['surface'])
    for k in prior:
        if k not in ('ground','proposal'):
            test('same_'+k,np.array_equal(data[k],prior[k]))
    test('original',np.array_equal(data['proposal'],prior['ground']))
    pad=int(data['margin'])
    view=np.s_[pad:pad+801,pad:pad+801]
    wet=data['wet']
    seeds=wet|data['edge']
    test('controls',np.array_equal(data['ground'][seeds],prior['ground'][seeds]))
    test('channel_beds',np.array_equal(data['ground'].flat[data['donors']],prior['ground'].flat[data['donors']]))
    test('positive_only',np.all(data['ground']>=prior['ground']))
    test('finite',np.isfinite(data['ground']).all())
    for name,g in [('prior',prior),('restored',data)]:
        h=g['ground']
        rec=route(h)
        s,runs,network,feeds,src,dst,counts=inspect(h,wet,g['edge'],pad)
        s.update(relief(h[view],wet[view]))
        measures[name]=s
        if name=='prior':
            parent=rec
            feeding=feeds
        else:
            test('every_dry_receiver',np.array_equal(rec[~seeds],parent[~seeds]))
            test('river_membership',np.array_equal(feeds,feeding))
            test('full_limit',s['full_runs']==0)
            test('connections',s['incoming']==31 and s['outgoing']==33)
            test('graph',all(np.array_equal(data[l],v) for l,v in zip(('donors','receivers','counts'),(src,dst,counts))))
        rgb=np.array(paint(h))
        rgb[wet]=[96,137,141]
        Image.fromarray(rgb[view]).save(out/(name+'.png'))
        if name=='restored':Image.fromarray(rgb).save(out/'context.png')
        rgb[network]=[32,95,134]
        Image.fromarray(rgb[view]).save(out/(name+'_network.png'))
    test('same_parent_render',digest(out/'prior.png')==digest(D.parent/'wide49/verify_r3/out/wide.png'))
    prior_se=measures['prior']['southeast']
    final_se=measures['restored']['southeast']
    test('less_flat',final_se['below5_pct']<prior_se['below5_pct'] and final_se['median_m']>prior_se['median_m'])
    canvas=Image.new('RGB',(1662,904),'#f5f3eb')
    pen=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
    for x,key,caption in [(20,'prior','C-049   /   Connected drainage'),(841,'restored','C-050   /   Valley relief')]:
        canvas.paste(Image.open(out/(key+'.png')),(x,57))
        pen.text((x,15),caption,fill='#20392f',font=font)
    pen.text((20,867),'LP-E031   •   40 km across each panel   /   50 m per pixel   /   north up   /   normal NW light',fill='#20392f',font=font)
    canvas.save(out/'COMPARISON.png')
    claim=dict(candidate='C-050',changed='Restore low-relief shoulders on the complete connected panel.',
        expect_visible=[dict(where='Southeast',what='More visible tributary valleys on previously flat ground.')],
        expect_measured=[dict(measure='Southeast median 1 km elevation range in metres',parent=prior_se['median_m'],candidate=final_se['median_m'])],
        protected_kept=['C-049 channel beds, water levels, outer perimeter and dry drainage links'],
        not_claimed='Whole district, physical calibration or visual acceptance.',plate_sha256=digest(out/'COMPARISON.png'))
    save('CLAIMS.json',claim)
    item=read(out/'CLAIMS.json')['expect_measured'][0]
    save('VERIFY.json',dict(candidate='C-050',passed=all(checks.values()),checks=checks,measures=measures,
         claims_supported=bool(item['parent']==prior_se['median_m'] and item['candidate']==final_se['median_m'] and checks['every_dry_receiver']),
         surface_sha256=digest(file),claims_sha256=digest(out/'CLAIMS.json'),
         summary='Local relief increased with exact dry receivers and protected controls.' if all(checks.values()) else str([k for k,v in checks.items() if not v]),tokens=0))
