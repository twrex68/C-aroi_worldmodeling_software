"""Extend the existing matched source inspection for the repaired coupled fit.
REUSE CHECK: inspector v9 full-atlas/six-footprint layout, renderer v2 fixed
physical illumination, source-support v19 independent saved transfer. No
shaping, second renderer or new source selection. Fields are engineering tests.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'_scratch/earth_source_inspection_20261031_v9.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='999529d55549729b12db48272e7225b0bc633e2eeda04a69143695ba1d795d2c'
addition=r'''

def inspect_coupled_review():
    import os
    import l3_source_support_v19 as support
    ap=argparse.ArgumentParser()
    for key in ('coupled-review','prior-fit','source-atlas','adaptation-info','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();new=Path(a.coupled_review);old=Path(a.prior_fit);src=Path(a.source_atlas);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipts={};fields={}
    for key,path,payload in [('repair',new,'source_guided_fit.npz'),('prior',old,'source_guided_fit.npz'),('source',src,'joined_sources.npz')]:
        r=json.loads((path/'READBACK.json').read_text());assert sha(path/payload)==r['payload_sha256'];receipts[key]=r
        with np.load(path/payload) as d:fields[key]=d['source_atlas' if key=='source' else 'fitted']
    with np.load(new/'source_guided_fit.npz') as d:base=d['base'];edges=d['edges'];drops=d['drops']
    free=np.zeros(base.shape,bool);free[3:-3,3:-3]=True;valid=np.ones(base.shape,bool)
    metric={k:np.full(base.shape,v,np.float32) for k,v in dict(gyy=.075,gxy=0,gyx=0,gxx=.075).items()}
    transfer=support.verify_drainage_transfer(base,fields['repair'],valid,free,metric)
    actual=fields['repair'].ravel()[edges[:,0]]-fields['repair'].ravel()[edges[:,1]]
    assert (actual>0).all() and np.all(actual>=drops-1e-7)
    info=json.loads(Path(a.adaptation_info).read_text())['references'];assert len(info)==6
    page=Image.new('RGB',(1870,4710),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'Drainage-fit repair | all six approved source adaptations | engineering fixture, NOT Cëaroi terrain',font=font,fill='black')
    draw.text((20,45),'75 m; north up; light 315/45; vertical x2; shade [0,1]. Each whole atlas mean shifted to 300 m for display only.',font=small,fill='black')
    titles=('Approved adapted GIS inputs','Prior excavation-cost routing fit','Repaired source-branch-preserving fit')
    keys=('source','prior','repair');images={}
    for col,key in enumerate(keys):
        z=fields[key];images[key]=RD.render(z-z.mean()+300.,.075,exag=2.,shade_transfer=(0.,1.))
        left=20+620*col;draw.text((left,82),titles[col],font=small,fill='black')
        page.paste(Image.fromarray(images[key]).resize((576,384),Image.Resampling.NEAREST),(left,112))
        for k in range(6):
            yy,xx=divmod(k,3);draw.rectangle((left+xx*192,112+yy*192,left+(xx+1)*192-1,112+(yy+1)*192-1),outline='#28673c',width=2)
            draw.text((left+xx*192+5,117+yy*192),str(k+1),font=small,fill='black')
        draw.text((left,503),'Locator atlas: 16.2 x 10.8 km; inset numbers below',font=small,fill='black')
    draw.text((20,539),'Question: does the right-hand column preserve the source branching and terrain variety?',font=small,fill='black')
    draw.text((20,569),'The two fitted fields preserve every fixed-boundary receiver and terminal. Source inputs contain deliberate seams.',font=small,fill='black')
    records=[]
    for i,ref in enumerate(info):
        row,col=divmod(i,3);yy=row*72;xx=col*72;top=615+i*675;lat,lon=ref['centre_latlon'];ident=ref['id']
        assert receipts['repair']['comparisons'][i]['id']==ident
        draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | source context centre {lat:.4f}, {lon:.4f} | each inset 5.4 x 5.4 km',font=font,fill='black')
        values=[]
        for j,key in enumerate(keys):
            left=20+j*620;rgb=images[key][yy:yy+72,xx:xx+72];assert rgb.shape==(72,72,3)
            page.paste(Image.fromarray(rgb).resize((576,576),Image.Resampling.NEAREST),(left,top+32))
            data=receipts['prior' if key=='prior' else 'repair']['comparisons'][i]['supported_0p3_to_1p2_km_band_rms_m']
            value=data['source' if key=='source' else 'fitted']['0.3-1.2km'];values.append(value)
            draw.text((left,top+615),f'Supported 0.3-1.2 km band RMS: {value:.3f} m',font=small,fill='black')
        records.append(dict(id=ident,rms_source_prior_repair_m=values))
        draw.line((20,top+653,127,top+653),fill='black',width=4);draw.text((140,top+642),'1 km | same physical and display scale; no local contrast normalization',font=small,fill='black')
    plate=out/'coupled_repair_review.png';page.save(plate)
    record=dict(status='COUPLED_REPAIR_VISUAL_REVIEW_NOT_TERRAIN',plate_sha256=sha(plate),references=records,
        compared_sources=6,rendered_insets=18,independent_transfer=transfer,minimum_actual_drop_m=float(actual.min()),
        input_receipt_hashes={k:sha(p/'READBACK.json') for k,p in [('repair',new),('prior',old),('source',src)]},
        inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),layout_count=1,author_review='pending',terrain_attempts=0,
        limitations=['Artificial engineering arrangement and fixed bed, not Cëaroi placement.','Branch preservation is not no-copy, naturalness or final terrain acceptance.','Metrics are descriptive, not a percentage acceptance threshold.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(record),flush=True)

if '--coupled-review' in sys.argv:
    inspect_coupled_review()
    raise SystemExit(0)

'''
body=raw.decode();mark="if '--join-review' in sys.argv:";assert body.count(mark)==1;body=body.replace(mark,addition+mark)
old={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)};assert all(new[k]==v for k,v in old.items())
data=('# REUSE CHECK v10: coupled fit review using unchanged existing renderer; see patcher.\n'+body).encode();p=here/'_scratch/earth_source_inspection_20261031_v10.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
