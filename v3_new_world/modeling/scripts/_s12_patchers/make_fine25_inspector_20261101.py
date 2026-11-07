"""REUSE CHECK: inspector23 actual-target panels/repetition and old fine-pilot
readback; F5 metrics4, S21 raw transfer, renderer2. Extend the same inspector for
retained 25-m candidate files. No morphology threshold or acceptance invented.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'_scratch/earth_source_inspection_20261031_v23.py').read_text(encoding='utf-8')
# Optional externally saved terrain identity; old scalar path remains default.
tree=ast.parse(s);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='inspect_distinct_context');ls=s.splitlines(keepends=True);old=''.join(ls[node.lineno-1:node.end_lineno])
new=old.replace("assert sha(src/'projection.npz')==r['payload_sha256']", "payload=Path(r.get('payload_path',str(src/'projection.npz')))\n    assert sha(payload)==r['payload_sha256']")
new=new.replace("with np.load(src/'projection.npz') as d:z=d['proposal']", "with np.load(payload) as d:z=d[r.get('payload_member','proposal')]")
new=new.replace("'Broader-source placement qualification | actual 25-m scalar, BEFORE drainage fit'", "r.get('review_title','Broader-source placement qualification | actual 25-m scalar, BEFORE drainage fit')")
s=s.replace(old,new)
addition=r'''
def inspect_fine25_pilot_review():
    import os
    from scipy import ndimage
    import l3_source_support_v21 as S
    import cearoi_s12_sheet_geom_v3 as G
    import cearoi_f5_metrics_v4 as M
    ap=argparse.ArgumentParser();ap.add_argument('--fine-pilot-review',required=True);ap.add_argument('--phase',choices=['after'],required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    cfg=json.loads(Path(a.fine_pilot_review).read_text());assert cfg['scope']=='approved-25m-rolling-plains-review'
    out=Path(a.out);out.mkdir();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for path,digest in cfg['inputs'].items():assert sha(path)==digest
    with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid'];floor=d['minimum_m'];protected=d['source_protected']
    with np.load(cfg['guard']) as d:free=d['allowed'];baseline_terminal=d['terminals']
    target=Path(cfg['output'])/'terrain_25m.npz';report=json.loads((target.parent/'report.json').read_text());assert sha(target)==report['payload_sha256']
    with np.load(target) as d:z=d['height_m'];assert np.array_equal(d['valid'],valid) and np.array_equal(d['editable'],free)
    q=json.loads(Path(cfg['qualification']).read_text());h,w=z.shape;geom=G.sheet_geom('lp',frame=q['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w))
    raw=S.raw_drainage_transfer(z,valid,metric)
    with np.load(cfg['witness']) as d:edges=d['edges'];drops=d['drops'];slack=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]]-drops
    checks=dict(held_values_exact=bool(np.array_equal(z[~free],base[~free])),protected_values_exact=bool(np.array_equal(z[protected],base[protected],equal_nan=True)),finite_valid=bool(np.isfinite(z[valid]).all()),below_floor_cells=int(np.sum(free&(z<floor))),terminal_changes=int(np.sum(valid&(raw['terminals']!=baseline_terminal))),minimum_constraint_slack_m=float(slack.min()),positive_edges=bool(np.all(slack+drops>0)),retained_cells=int(z.size),physical_spacing_km=q['cardinal_step_km_min_max'])
    # A feasible prescribed forest is not a raw D8 destination proof; check
    # every valid cell independently, including fixed cells feeding the edit.
    engineering_pass=checks['held_values_exact'] and checks['protected_values_exact'] and checks['finite_valid'] and checks['below_floor_cells']==0 and checks['terminal_changes']==0 and checks['positive_edges'] and checks['minimum_constraint_slack_m']>=-1e-7
    ctx=Path(cfg['context_record']).parent;plan=json.loads(Path(cfg['context_record']).read_text())
    assert sha(cfg['assembly'])==plan['payload_sha256']
    with np.load(cfg['assembly']) as d:owner=d['context_owner'];core=d['core_owner'];texture=d['source_texture_m']
    records=[];arrays={}
    for p in plan['placements'][:6]:
      ident=p['reference_id'];uid=p['unit_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];same=owner[sl]==uid;cm=core[sl]==uid;seed=texture[sl];terrain=z[sl];increment=terrain-base[sl];bands=[]
      for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
        radius=int(hi/.025+.5);safe=cm&(ndimage.minimum_filter(same.astype('uint8'),size=2*radius+1,mode='constant',cval=0)>0);key=f'{lo}-{hi}km'
        if not safe.any():bands.append(dict(band_km=[lo,hi],supported_cells=0));continue
        ea=M.band_rms(seed,.025,[(lo,hi)],safe)[key];ta=M.band_rms(terrain,.025,[(lo,hi)],safe)[key];ia=M.band_rms(increment,.025,[(lo,hi)],safe)[key]
        bands.append(dict(band_km=[lo,hi],supported_cells=int(safe.sum()),source_std_m=ea,terrain_std_ratio=ta/ea,increment_std_ratio=ia/ea))
      records.append(dict(id=ident,unit_id=uid,bands=bands,complete_core_owned=bool(same[cm].all()),core_cells=int(cm.sum())))
      for key,value in dict(source=seed,increment=increment,terrain=terrain,baseline=base[sl],owner=same,core=cm).items():arrays[ident+'_'+key]=value
    samples=out/'comparison_samples.npz'
    with samples.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
    with np.load(samples) as d:assert all(np.array_equal(d[k],v) for k,v in arrays.items())
    result=dict(status='FITTED_CANDIDATE_INDEPENDENT_READBACK',engineering_pass=bool(engineering_pass),checks=checks,comparisons=records,payload_path=str(target),payload_member='height_m',payload_sha256=sha(target),comparison_sha256=sha(samples),context_sha256=plan['payload_sha256'],review_title='Actual 25-m drainage-fitted pilot | '+('engineering checks pass; visual gates pending' if engineering_pass else 'RED engineering checks; diagnostic only'),morphology_accepted=False,final_terrain_accepted=False,inspector_sha256=sha(__file__))
    with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    original=sys.argv
    try:
      sys.argv=[__file__,'--target-context-review',str(out),'--context',str(ctx),'--source',str(Path(cfg['qualification']).parent),'--out',str(out/'visual')]
      inspect_distinct_context()
    finally:sys.argv=original
    print(json.dumps(dict(engineering_pass=bool(engineering_pass),checks=checks,comparisons=records)),flush=True)
    if not engineering_pass:raise ValueError('Preserved 25m candidate has red independent engineering checks')

if '--fine-pilot-review' in sys.argv:
    candidate_profile=Path(sys.argv[sys.argv.index('--fine-pilot-review')+1])
    if json.loads(candidate_profile.read_text()).get('scope')=='approved-25m-rolling-plains-review':
        inspect_fine25_pilot_review()
        raise SystemExit(0)

'''
# New function must follow inspect_distinct_context definition but precede any
# legacy fine-review dispatch. Move dispatch to its earlier location safely.
at=s.index("if '--fine-pilot-review' in sys.argv:");s=s[:at]+addition+s[at:]
# inspect_distinct_context is defined later than legacy fine dispatch: move its
# function definition earlier, retaining existing standalone dispatch in place.
tree=ast.parse(s);n=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='inspect_distinct_context');ls=s.splitlines(keepends=True);f=''.join(ls[n.lineno-1:n.end_lineno]);s=s.replace(f,'',1);at=s.index('def inspect_fine25_pilot_review():');s=s[:at]+f+'\n\n'+s[at:]
parent=(p/'_scratch/earth_source_inspection_20261031_v23.py').read_text(encoding='utf-8')
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(parent),funcs(s);assert {k for k in a if a[k]!=b[k]}=={'inspect_distinct_context'}
(p/'_scratch/earth_source_inspection_20261031_v24.py').write_text(s,encoding='utf-8',newline='\n')
print('Inspector24: 25m saved candidate and full-frame raw transfer readback')
