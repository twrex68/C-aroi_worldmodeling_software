"""Separate observed core admission from surrounding source observations.
REUSE CHECK: F116/F106 existing tributary substitution and context ownership;
_earth_terrain_source_banks keeps water out of dry-land samples. This repairs
that line, not Earth gaps, rejected warping or an alternative terrain engine.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v116.py').read_text(encoding='utf-8');text=old
for name,end_marker in (('compose_earth_branch_units','\ndef prepare_earth_target_neighbourhoods'),('prepare_earth_branch_field','\n@_earth_njit')):
 start=text.index('def '+name+'(');end=text.index(end_marker,start);part=text[start:end]
 def change(a,b):
  global part
  assert part.count(a)==1,(name,a);part=part.replace(a,b,1)
 if name=='compose_earth_branch_units':
  change('context_collar_cells=48):','context_collar_cells=48, observed_contexts=False):')
 else:change('replacement_context=False):','replacement_context=False, observed_contexts=False):')
 change('    banks=_earth_terrain_source_banks(banks)', '''    if type(observed_contexts) is not bool:raise ValueError('Explicit observed-context policy required')
    author_footprints=[np.asarray(b.get('eligible')) for b in banks] if observed_contexts else None
    banks=_earth_terrain_source_banks(banks)
    if observed_contexts:
        # ALL terrain subclasses require6-12 qualified GIS/image references,
        # connected detail and actual adaptation/repetition checks. A water
        # gap censors those observations, not the surrounding whole landscape.
        # Selected graph nodes still need complete known derivative support.
        if not 6<=len(banks)<=12:raise ValueError('Varied reference bank required')
        for b,a in zip(banks,author_footprints):
            if a.dtype.kind!='b' or a.shape!=np.asarray(b['height_m']).shape:raise ValueError('Author source footprint')
            if 'nonterrain_surface_mask' not in b:raise ValueError('Explicit known non-terrain mask required')
        banks=[dict(b,author_eligible=a) for b,a in zip(banks,author_footprints)]''')
 if name=='compose_earth_branch_units':
  change("not bank['eligible'][low[0]:high[0],low[1]:high[1]].all()", "not bank['author_eligible' if observed_contexts else 'eligible'][low[0]:high[0],low[1]:high[1]].all()")
 else:
  change("context_collar_cells is None or any('eligible' not in b", "(context_collar_cells is None and not observed_contexts) or any('eligible' not in b")
  change("not banks[unit['bank_index']]['eligible'][a:b,c:d].all()", "not banks[unit['bank_index']]['author_eligible' if observed_contexts else 'eligible'][a:b,c:d].all()")
  change("if context_collar_cells is not None and int(np.prod(shape))>64_000_000:","if (context_collar_cells is not None or observed_contexts) and int(np.prod(shape))>64_000_000:")
  change("if replacement_context and not np.array_equal(valid,domain):", "if replacement_context and not observed_contexts and not np.array_equal(valid,domain):")
  needle="    gx=.5*(differences[0,:,:-1]+differences[1,:,1:]);gy=.5*(differences[2,:-1]+differences[3,1:])"
  change(needle,needle+"\n    if observed_contexts:\n        gx[~(valid[:,:-1]&valid[:,1:])]=np.nan;gy[~(valid[:-1]&valid[1:])]=np.nan")
  change("status='BRANCH_SOURCE_GRADIENTS_NOT_TARGET_TERRAIN',shape=list(shape),valid_cells=int(valid.sum()),", "status='BRANCH_SOURCE_GRADIENTS_NOT_TARGET_TERRAIN',shape=list(shape),valid_cells=int(valid.sum()),\n        **(dict(observed_contexts=True,unsupported_context_cells=int((domain&~valid).sum()),context_complete=bool(np.array_equal(valid,domain)),unknown_source_cells_infilled=0) if observed_contexts else {}),")
 text=text[:start]+part+text[end:]
functions=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
a,b=functions(old),functions(text);assert all(v==b[k] for k,v in a.items() if k not in ('compose_earth_branch_units','prepare_earth_branch_field'))
dest=p/'l3_plains_stage_v117.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
