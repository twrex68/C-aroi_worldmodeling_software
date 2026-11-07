"""Extend existing inspector18/renderer2 for connected-neighbourhood review.
REUSE CHECK: frozen twelve correspondence cases, existing cell-area sampler,
source eligibility/imagery, F5 band metrics and shared fixed-light renderer.
No fabricated terrain, new source selection, local contrast or amplitude gain.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'_scratch/earth_source_inspection_20261031_v18.py').read_text(encoding='utf-8')
fun='''
def inspect_neighbourhood_review():
    import os
    import l3_plains_stage_v69 as F
    import cearoi_s12_sheet_geom_v3 as G
    import cearoi_metric_v1 as M
    import cearoi_f5_metrics_v1 as FM
    ap=argparse.ArgumentParser();ap.add_argument('--neighbourhood-review',required=True);ap.add_argument('--out',required=True);args=ap.parse_args()
    method=Path(args.neighbourhood_review);ev=method.parent;out=Path(args.out);out.mkdir()
    read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    check=read(method/'READBACK.json');assert sha(method/'diagnostic_maps.npz')==check['payload_sha256']
    plan=read(ev/'earth_placement_20261101/PLACEMENT.json');assert sha(ev/'earth_placement_20261101/PLACEMENT.json')==check['source_manifest_sha256']
    eligibility=read(ev/'source_eligibility_20261031/INSPECTION.json');assert sha(ev/'source_eligibility_20261031/source_masks.npz')==eligibility['payload_sha256']
    byid={r['spec']['id']:r for r in eligibility['references']}
    records={str(r['placement_id']):r for r in check['records']};assert len(records)==12 and all(r['status']=='GEOMETRY_PASS_NOT_ADMISSION' for r in records.values())
    geom=G.sheet_geom('lp',frame=plan['frame']);lat,_=geom.latlon(np.arange(plan['frame']['H'],dtype=float),np.zeros(plan['frame']['H']))
    dx=1000*M.ew_km_per_deg(lat)*plan['frame']['dlon_deg'];dy=plan['north_step_m']
    page=Image.new('RGB',(2260,3340),'white');draw=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    lines=['Connected terrain neighbourhoods | six approved GIS references | SOURCE-METHOD REVIEW',
           'Same source footprint before/after deformation. Valleys, ridges and interfluves move together; no relief multiplier or added noise.',
           'Matched 2.85 x 2.85 km / 75 m area means; light 315/45, vertical x2, fixed shade [0,1]. Datum shift for colour only.',
           'Two preselected former repeat cases per reference. NOT the Cëaroi pilot: placement joins, full drainage and final novelty remain pending.']
    for j,line in enumerate(lines):draw.text((20,12+j*30),line,font=font if j==0 else small,fill='black')
    for x,label in zip((20,470,920,1370),('Earth GIS neighbourhood','Adapted neighbourhood A','Adapted neighbourhood B','Scientific imagery / source locator')):draw.text((x,140),label,font=small,fill='black')
    outputs={};metrics=[]
    with np.load(method/'diagnostic_maps.npz') as data,np.load(ev/'source_eligibility_20261031/source_masks.npz') as images:
      for i,pair in enumerate(check['pairs']):
        ident=pair['reference_id'];ra=records[pair['first']];rb=records[pair['second']];pa=ra['placement'];pb=rb['placement'];ref=byid[ident];view=Path(ref['spec']['views']);vr=read(view/'READBACK.json');assert sha(view/'views.npz')==vr['payload_sha256']
        with np.load(view/'views.npz') as v:height=v[ref['spec']['key'].replace('_0.075','_0.03125')].astype(float)
        y,x=np.indices(height.shape);east=-9000+(x+.5)*31.25;north=9000-(y+.5)*31.25;e0,n0,e1,n1=np.asarray(ref['spec']['include_boxes_km'][0])*1000
        eligible=(east>=e0)&(east<e1)&(north>=n0)&(north<n1)
        y0,y1,x0,x1=pa['bbox_yxyx'];h=y1-y0;w=x1-x0;rowsteps=dx[y0-1:y1+1]
        tx=np.arange(w+2)-(w+1)*.5;ty=-((np.arange(h+2)-(h+1)*.5)*dy)
        target=np.stack((np.broadcast_to(tx,(h+2,w+2))*rowsteps[:,None],np.broadcast_to(ty[:,None],(h+2,w+2))),axis=-1)
        tc=np.asarray(pa['target_controls_m'])[:4];sc=np.asarray(pa['source_controls_m'])[:4];affine=np.linalg.lstsq(np.column_stack((tc,np.ones(4))),sc,rcond=None)[0]
        rigid=np.concatenate((target,np.ones((*target.shape[:2],1))),axis=-1)@affine
        original,sample=F.sample_earth_cell_means(height,31.25,eligible,target,rigid)
        a=data[pair['first']];b=np.rot90(data[pair['second']],(pb['quarter_turn']-pa['quarter_turn'])%4)
        assert original.shape==a.shape==b.shape==(40,40)
        # Reproject all three panels identically onto the same 75-m support.
        # These frozen repeat pairs differ by two quarter turns; reverse B's
        # row metric as well as its values. No source-axis stretching for display.
        assert (pb['quarter_turn']-pa['quarter_turn'])%4==2
        yy,xx=np.indices((40,40));physical=np.stack((xx*75.,-yy*75.),axis=-1)
        def matched(field,steps):
            sy=19.5+(yy-19.5)*75./dy
            ex=np.interp(sy[:,0],np.arange(40),steps)
            mapped=np.stack(((19.5+(xx-19.5)*75./ex[:,None])*75.,-sy*75.),axis=-1)
            z,registration=F.sample_earth_cell_means(field,75.,np.ones(field.shape,bool),physical,mapped)
            assert z.shape==(38,38)
            return z,registration
        original,oreg=matched(original,dx[y0:y1]);a,areg=matched(a,dx[y0:y1])
        by0,by1,_,_=pb['bbox_yxyx'];b,breg=matched(b,dx[by0:by1][::-1])
        step=.075;shift=float(original.mean())-300.
        top=190+i*515;draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | whole connected source neighbourhood | A {pair["first"]}, B {pair["second"]}',font=font,fill='black')
        mask=np.zeros((38,38),bool);mask[16:-16,16:-16]=True;row={}
        for name,field,col in (('earth',original,0),('adapted_a',a,1),('adapted_b',b,2)):
            rgb=RD.render(field-shift,step,exag=2.,shade_transfer=(0.,1.))
            page.paste(Image.fromarray(rgb).resize((420,420),Image.Resampling.NEAREST),(20+450*col,top+34))
            row[name]=dict(band_rms_m=FM.band_rms(field,step,[(.3,.6),(.6,1.2)],mask),relief_p95_p05_m=float(np.percentile(field,95)-np.percentile(field,5)))
            outputs[ident+'_'+name]=field
        # Locator rather than pretending an approximate imagery crop is exact.
        pic=Image.fromarray(images[ident+'_imagery_rgb']).resize((420,420),Image.Resampling.LANCZOS);pd=ImageDraw.Draw(pic)
        bx0=(float(sc[:,0].min())+15.625)/18000*420;bx1=(float(sc[:,0].max())+15.625)/18000*420
        by0=(-float(sc[:,1].max())+15.625)/18000*420;by1=(-float(sc[:,1].min())+15.625)/18000*420
        pd.rectangle((bx0,by0,bx1,by1),outline='#ff00cc',width=3);page.paste(pic,(1370,top+34))
        info=['All 12 maps: embedding/support pass','Every stored triangle <=75 m effective',f'A/B max pitch: {ra["report"]["adaptation"]["retained_resolution_guard"]["effective_source_spacing_m_min_max"][1]:.1f} / {rb["report"]["adaptation"]["retained_resolution_guard"]["effective_source_spacing_m_min_max"][1]:.1f} m',f'A/B aligned correlation: {pair["correlation"]:.3f}','Correlation is NOT acceptance.','Full neighbourhood, not isolated trees.','Minor source human works remain.','Imagery locator spans 18 km.','No donor geology assigned.']
        for j,line in enumerate(info):draw.text((1820,top+48+j*30),line,font=small,fill='black')
        draw.line((20,top+475,20+420/2.85,top+475),fill='black',width=3);draw.text((180,top+463),'1 km | identical 2.85 km support and transfer; no local contrast normalization',font=small,fill='black')
        metrics.append(dict(reference_id=ident,pair=pair,measures=row,source_registration=sample,comparison_registrations=[oreg,areg,breg],pitch_m=[75.,75.]))
    draw.text((20,3295),'Review question: does the adapted field preserve connected valleys, ridges, interfluves and source-level variety?',font=font,fill='black')
    path=out/'comparison.png';page.save(path)
    with (out/'comparison_samples.npz').open('xb') as f:np.savez_compressed(f,**outputs);f.flush();os.fsync(f.fileno())
    receipt=dict(status='CONNECTED_NEIGHBOURHOOD_SOURCE_METHOD_PENDING_VISUAL_REVIEW',plate_sha256=sha(path),samples_sha256=sha(out/'comparison_samples.npz'),input_sha256=check['payload_sha256'],comparisons=metrics,layout_count=1,visual_reviewed=False,terrain_attempts=0,renderer_sha256=sha(Path(RD.__file__)),inspector_sha256=sha(Path(__file__)),limitations=['Source-method only; not placed/fitted Cëaroi terrain.','Band diagnostics use the small supported core and are not fidelity gates.','Final physical sampling, source novelty, joins and complete target hydrology remain required.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(dict(status=receipt['status'],metrics=metrics)),flush=True)


if '--neighbourhood-review' in sys.argv:
    inspect_neighbourhood_review()
    raise SystemExit(0)


'''
at=s.index("if '--local-group-review' in sys.argv:")
s=s[:at]+fun+s[at:];ast.parse(s);dest=p/'_scratch/earth_source_inspection_20261031_v19.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
