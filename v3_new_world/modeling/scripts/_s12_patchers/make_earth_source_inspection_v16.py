"""Same inspector: matched real fine-pilot/reference comparisons and readback.
REUSE CHECK: inspector14 layout/render discipline; F34 area sampler; F5 band
metrics; S19 independent saved-array terminal/held-stencil verification.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v14.py').read_text(encoding='utf-8')
addition=r'''


def inspect_fine_pilot_review():
    import os
    from scipy import ndimage
    import l3_plains_stage_v54 as F
    import l3_source_support_v19 as S
    import cearoi_s12_sheet_geom_v3 as G
    import cearoi_metric_v1 as M
    import cearoi_f5_metrics_v1 as FM
    ap=argparse.ArgumentParser();ap.add_argument('--fine-pilot-review',required=True);ap.add_argument('--phase',choices=['before','after'],required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    cfg=json.loads(Path(a.fine_pilot_review).read_text(encoding='utf-8'));out=Path(a.out);out.mkdir();ev=Path(cfg['evidence_root'])
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid'];protected=d['source_protected']
    with np.load(cfg['guard']) as d:free=d['allowed']
    terrain=Path(cfg['output'])/'terrain_75m.npz' if a.phase=='after' else Path(cfg['source'])
    with np.load(terrain) as d:z=d['height_m'].astype(float) if a.phase=='after' else d['baseline_m'].astype(float)
    q=json.loads(Path(cfg['qualification']).read_text());geom=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape
    checks={}
    if a.phase=='after':
        report=json.loads((Path(cfg['output'])/'report.json').read_text());assert sha(terrain)==report['payload_sha256']
        metric=geom.geom_grid(np.arange(h,dtype=float),np.arange(w,dtype=float))
        checks['transfer']=S.verify_drainage_transfer(base,z,valid,free,metric)
        assert np.isfinite(z[valid]).all() and np.array_equal(z[protected],base[protected],equal_nan=True) and np.all(z[free]>=1.)
        with np.load(cfg['witness']) as d:
            e=d['edges'];drop=z.ravel()[e[:,0]]-z.ravel()[e[:,1]];assert np.all(drop>0) and np.all(drop>=d['drops']-1e-7)
        checks.update(held_and_accepted_geography_exact=True,all_prescribed_edges_descend=True,standing_land_floor=True,retained_grid_shape=list(z.shape),minimum_prescribed_drop_m=float(drop.min()))
    eligibility=json.loads((ev/'source_eligibility_20261031/INSPECTION.json').read_text());refs=json.loads((ev/'source_adaptation_20261031/READBACK.json').read_text())['references']
    assert sha(ev/'source_eligibility_20261031/source_masks.npz')==eligibility['payload_sha256']
    source_path=ev/'earth_sampling_20261101/sampled_sources.npz';assert sha(source_path)==cfg['inputs'][str(source_path)]
    anchors=json.loads((ev/'feature_placement_support_20261031_r2/READBACK.json').read_text())['separated_raw_junction_anchors']
    page=Image.new('RGB',(1840,3980),'white');draw=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'LP 75 m rolling-plains pilot | '+a.phase.upper()+' | six approved GIS references',font=font,fill='black')
    draw.text((20,48),'Matched inset support 5.10 x 5.10 km, 75 m area means; light 315/45, vertical x2, shared shade [0,1].',font=small,fill='black')
    draw.text((20,78),'Earth datums shifted to 300 m for colour only. Target retains actual heights. No relief or contrast amplification.',font=small,fill='black')
    overview=np.where(valid,z,300.)[::5,::5];rgb=RD.render(overview,.375,exag=2.,shade_transfer=(0.,1.));rgb[~valid[::5,::5]]=(240,240,240)
    page.paste(Image.fromarray(rgb),(20,115));scale=1/5
    for i,anchor in enumerate(anchors[:6]):
        yy,xx=anchor['yx'];px=20+xx*scale;py=115+yy*scale;draw.rectangle((px-7,py-7,px+7,py+7),outline='#e000aa',width=2);draw.text((px+9,py-12),str(i+1),font=small,fill='#b00080')
    for i,line in enumerate(('Whole retained frame; north up.','Numbered inset locations are fixed before fitting.','No best-looking crop selection after the solve.','Immutable terrain/outlet remain outside edits.','Overview is decimated for display only.','Inset comparisons use the actual physical metric.','Final morphology and novelty need visual review.')):draw.text((560,135+i*35),line,font=small,fill='black')
    comparisons=[];arrays={};bands=[(.3,.6),(.6,1.2)];mask=np.zeros((68,68),bool);mask[16:-16,16:-16]=True
    metric_small={k:np.full((68,68),value,np.float32) for k,value in dict(gyy=.075,gxy=0,gyx=0,gxx=.075).items()}
    def measures(field):
        raw=S.raw_drainage_transfer(field,np.ones(field.shape,bool),metric_small);r=raw['receivers'].ravel();counts=np.bincount(r[r>=0],minlength=field.size).reshape(field.shape)
        return dict(band_rms_m=FM.band_rms(field,.075,bands,mask),relief_p95_minus_p05_m=float(np.percentile(field[mask],95)-np.percentile(field[mask],5)),raw_d8_junctions_in_core=int(np.sum(mask&(counts>=2))),interior_raw_terminals=int(np.sum(mask&(raw['receivers']<0))),topology_scope='Raw D8 on finite comparison crop; boundary inflows unknown; not perennial or prescribed rivers.')
    with np.load(source_path) as sources,np.load(ev/'source_eligibility_20261031/source_masks.npz') as images:
        for i,(ref,anchor) in enumerate(zip(refs,anchors)):
            ident=ref['id'];y,x=anchor['yx'];src=sources[ident+'_original_mean'];assert src.shape==(70,70)
            yy,xx=np.indices((70,70));physical=np.stack((xx*75.,-yy*75.),axis=-1)
            earth,_=F.sample_earth_cell_means(src,75.,np.ones(src.shape,bool),physical,physical)
            sy=y-42;sx=x-42;local=z[sy:y+43,sx:x+43];support=free[sy:y+43,sx:x+43];assert np.isfinite(local).all()
            lat,_=geom.latlon(y+yy-34.5,np.zeros_like(yy));dx=1000*M.ew_km_per_deg(lat)*q['frame']['dlon_deg'];dy=1000*M.KM_PER_DEG*q['frame']['dlat_deg']
            mapped=np.stack(((42+(xx-34.5)*75/dx)*75,-(42+(yy-34.5)*75/dy)*75),axis=-1)
            target,sampling=F.sample_earth_cell_means(local,75.,support,physical,mapped)
            m=dict(id=ident,anchor_yx=[y,x],earth=measures(earth),target=measures(target),sampling=sampling,support_km=[5.1,5.1],spacing_m=75.,morphology_accepted=False)
            comparisons.append(m);arrays[ident+'_earth']=earth;arrays[ident+'_target']=target
            top=810+i*520;draw.text((20,top),f'{i+1}. '+ident.replace('_',' ')+' | Earth GIS / '+a.phase+' Cëaroi / scientific imagery',font=font,fill='black')
            for col,field in enumerate((earth,target)):
                display=field+300.-float(field.mean()) if col==0 else field
                panel=Image.fromarray(RD.render(display,.075,exag=2.,shade_transfer=(0.,1.))).resize((408,408),Image.Resampling.NEAREST);page.paste(panel,(20+450*col,top+42))
            e0,n0,e1,n1=ref['eligible_box_km'];box=((e0+.45+9)/.075,(9-(n1-.45))/.075,(e1-.45+9)/.075,(9-(n0+.45))/.075)
            image=Image.fromarray(images[ident+'_imagery_rgb']).crop(box).resize((408,408),Image.Resampling.LANCZOS);page.paste(image,(920,top+42))
            lines=['Band RMS (Earth / target):']+[f'{k}: {v:.3f} / {m["target"]["band_rms_m"][k]:.3f} m' for k,v in m['earth']['band_rms_m'].items()]+[f'Raw core junctions: {m["earth"]["raw_d8_junctions_in_core"]} / {m["target"]["raw_d8_junctions_in_core"]}','Metrics describe; they do not accept.','Source cultivation/minor works remain.','No donor geology assigned to Cëaroi.']
            for j,line in enumerate(lines):draw.text((1370,top+70+j*30),line,font=small,fill='black')
            draw.line((20,top+474,180,top+474),fill='black',width=4);draw.text((190,top+462),'2 km | same physical scale and fixed lighting in all terrain insets',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    with (out/'comparison_samples.npz').open('xb') as stream:np.savez_compressed(stream,**arrays);stream.flush();os.fsync(stream.fileno())
    receipt=dict(status='MATCHED_FINE_COMPARISON_PENDING_VISUAL_REVIEW',phase=a.phase,terrain_path=str(terrain),terrain_sha256=sha(terrain),plate_sha256=sha(plate),samples_sha256=sha(out/'comparison_samples.npz'),comparisons=comparisons,checks=checks,layout_count=1,visual_reviewed=False,inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__))
    with (out/'READBACK.json').open('x',encoding='utf-8') as stream:json.dump(receipt,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(dict(status=receipt['status'],phase=a.phase,checks=checks)),flush=True)

if '--fine-pilot-review' in sys.argv:
    inspect_fine_pilot_review()
    raise SystemExit(0)

'''
needle="if '--branch-review' in sys.argv:";assert old.count(needle)==1;s=old.replace(needle,addition+needle);ast.parse(s)
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items())
dest=p/'_scratch/earth_source_inspection_20261031_v16.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest())
