"""F124 correction: prevent curvature coupling across distinct river reaches.
REUSE CHECK: F124's confluence-centred row removal still leaves triplets that
touch a junction and bias its shared height from short steep side branches.
Observed whole-network Kansas ripples exposed this; no new fitter/framework.
Opt-in separate_reaches removes rows touching junctions; default is exact.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v124.py').read_text(encoding='utf-8');start=old.index('def qualify_earth_longitudinal_profile(');end=old.index('\ndef fit_earth_receiving_profile(',start);part=old[start:end]
a='                                      seconds_limit=30.):';b='                                      seconds_limit=30., junction_policy="center_release"): ';assert part.count(a)==1;part=part.replace(a,b)
a='    n=len(z);edges=np.flatnonzero(r>=0);roots=np.flatnonzero(r<0)';b='''    if junction_policy not in ('center_release','separate_reaches'):raise ValueError('Explicit qualified junction policy required')
    n=len(z);edges=np.flatnonzero(r>=0);roots=np.flatnonzero(r<0)''';assert part.count(a)==1;part=part.replace(a,b)
a='    rows=[];cols=[];data=[]';b='''    if junction_policy=='separate_reaches':
        # ALL subclasses require varied fine GIS/image comparisons. Separate
        # reaches may have different slopes. A derivative stencil touching a
        # shared junction must not force side-branch curvature onto the trunk.
        # These are soft-guide equations, not fixed terrain junction heights.
        breaks=release|(degree>1)
        triplets=[(i,j,k) for i,j,k in triplets if not(breaks[i] or breaks[j] or breaks[k])]
    rows=[];cols=[];data=[]''';assert part.count(a)==1;part=part.replace(a,b)
a="        curvature_rows=len(triplets),curvature_scale=scale,confluences=int((degree>1).sum()),released_nodes=int(release.sum()),";b="        curvature_rows=len(triplets),curvature_scale=scale,confluences=int((degree>1).sum()),released_nodes=int(release.sum()),junction_policy=junction_policy,";assert part.count(a)==1;part=part.replace(a,b)
text=old[:start]+part+old[end:];ast.parse(text);fn=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)};aa,bb=fn(old),fn(text);assert all(bb[k]==v for k,v in aa.items() if k!='qualify_earth_longitudinal_profile');dest=p/'l3_plains_stage_v125.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
