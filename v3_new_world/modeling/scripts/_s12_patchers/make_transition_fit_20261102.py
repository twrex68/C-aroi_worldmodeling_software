"""REUSE CHECK: F76/F75 fine-review entry, chain54, inspector26.
Bind the approved retained-base transition explicitly, without changing solver
equations, old scope behavior or the existing tracked owner/comparison line.
All terrain families retain 6-12 qualified fine GIS/image pre/post comparisons.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
funcs=lambda s:{n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
scope="'approved-25m-rolling-plains-transition'"
for parent,child,function in [('l3_plains_stage_v76.py','l3_plains_stage_v77.py','fine_review_main'),('c1_s12_medium_chain_v54.py','c1_s12_medium_chain_v55.py','_fine_plains_review')]:
 s=(p/parent).read_text(encoding='utf-8');t=s.replace("fine25=cfg.get('scope')=='approved-25m-rolling-plains-review'", "transition=cfg.get('scope')=="+scope+"\n    fine25=transition or cfg.get('scope')=='approved-25m-rolling-plains-review'")
 t=t.replace("('approved-75m-rolling-plains-review','approved-25m-rolling-plains-review')","('approved-75m-rolling-plains-review','approved-25m-rolling-plains-review',"+scope+")")
 if function=='fine_review_main':
  anchor="    with np.load(cfg['guard']) as d:free=d['allowed']"
  assert t.count(anchor)==1
  t=t.replace(anchor,anchor+"""
    if transition:
        if cfg['accepted_base'] not in cfg['inputs']:raise ValueError('Frozen accepted baseline required')
        with np.load(cfg['accepted_base']) as d:accepted=d['height_m']
        with np.load(cfg['source']) as d:core=d['core_owner'];scope_mask=d['neighbor']|d['interface']
        if not np.array_equal(base,accepted) or np.any(free&(core>0)) or np.any(free&~scope_mask):raise ValueError('Transition accepted-base/core/scope invariant')
        del accepted,core,scope_mask""")
 else:
  t=t.replace("'l3_plains_stage_v75.py' if fine25 else", "'l3_plains_stage_v77.py' if transition else 'l3_plains_stage_v75.py' if fine25 else")
 a,b=funcs(s),funcs(t);assert {k for k in a if a[k]!=b[k]}=={function}
 (p/child).write_text(t,encoding='utf-8',newline='\n')
s=(p/'_scratch/earth_source_inspection_20261031_v26.py').read_text(encoding='utf-8')
begin=s.index('def inspect_fine25_pilot_review():');end=s.index("\nif '--fine-pilot-review' in sys.argv:",begin);b=s[begin:end]
b=b.replace("assert cfg['scope']=='approved-25m-rolling-plains-review'", "assert cfg['scope'] in ('approved-25m-rolling-plains-review','approved-25m-rolling-plains-transition')")
b=b.replace("    for path,digest in cfg['inputs'].items():assert sha(path)==digest", """    transition=cfg.get('scope')=='approved-25m-rolling-plains-transition'
    for path,digest in cfg['inputs'].items():assert sha(path)==digest""")
b=b.replace("    records=[];arrays={}\n    for p in plan['placements'][:6]:", """    records=[];arrays={};selected=plan['placements'][:6]
    if transition:
      placed=json.loads(Path(cfg['placement_readback']).read_text());selected=placed['review_placements']
      with np.load(cfg['source']) as d:neighbor=d['neighbor'];locked_core=d['core_owner']>0
      checks['accepted_cores_exact']=bool(np.array_equal(z[locked_core],base[locked_core]))
      engineering_pass=engineering_pass and checks['accepted_cores_exact']
    for p in selected:""")
b=b.replace("increment=terrain-base[sl];bands=[]", "increment=terrain-base[sl];bands=[]\n      if transition:cm=same")
b=b.replace("      for key,value in dict(source=seed", "      if transition:records[-1]['new_cells']=int(np.sum(same&neighbor[sl]))\n      for key,value in dict(source=seed")
b=b.replace("    with (out/'READBACK.json').open('x') as f:", """    if transition:
      result.update(review_placements=selected,support_sha256=cfg['inputs'][cfg['source']],review_title='25-m drainage-fitted transition | '+('engineering checks pass; visual review pending' if engineering_pass else 'RED engineering checks; diagnostic only'),transition_after_label='Drainage-fitted transition',transition_notice='Remaining outer boundary is temporary; full-frame drainage is checked independently.')
    with (out/'READBACK.json').open('x') as f:""")
b=b.replace("      inspect_distinct_context()", """      if transition:
        sys.argv[sys.argv.index('--source')+1]=cfg['regional_source_dir']
        sys.argv+=['--transition-support',str(Path(cfg['source']).parent)]
      inspect_distinct_context()""")
t=s[:begin]+b+s[end:]
t=t.replace("if json.loads(candidate_profile.read_text()).get('scope')=='approved-25m-rolling-plains-review':", "if json.loads(candidate_profile.read_text()).get('scope') in ('approved-25m-rolling-plains-review','approved-25m-rolling-plains-transition'):")
t=t.replace("('Placed transition BEFORE drainage fit',z)","(r.get('transition_after_label','Placed transition BEFORE drainage fit'),z)")
t=t.replace("'Remaining outer fine/coarse boundary is temporary. Drainage fitting has not run.'", "r.get('transition_notice','Remaining outer fine/coarse boundary is temporary. Drainage fitting has not run.')")
a,c=funcs(s),funcs(t);assert {k for k in a if a[k]!=c[k]}=={'inspect_fine25_pilot_review','inspect_distinct_context'}
(p/'_scratch/earth_source_inspection_20261031_v27.py').write_text(t,encoding='utf-8',newline='\n')
print('F77/chain55/inspector27: explicit accepted-base transition scope, solver unchanged')
