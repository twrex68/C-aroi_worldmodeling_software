"""Opt-in early admission against repeated rigid observed source cores.
Reuse F115 observed placement and retained receipts. This guard prevents a
known production failure before further sampling; it does not claim that
distinct source identities prove novelty or supply structural adaptation.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v115.py').read_text(encoding='utf-8');text=old
needle='north_step_m, primary_centres_yx, feature_key, placement_observer=None, retained=None):'
assert text.count(needle)==1
text=text.replace(needle,needle[:-2]+', require_distinct_observed_units=False):',1)
needle='    base=np.asarray(base_m);free=np.asarray(allowed);dx=np.asarray(east_step_m,float);dy=float(north_step_m)'
insert='''    if type(require_distinct_observed_units) is not bool:
        raise ValueError('Explicit observed source reuse policy required')
    # ALL terrain subclasses require6-12 qualified GIS/image comparisons and
    # actual structural adaptation. Rotating an identical source core again
    # is not a novelty repair. Distinct IDs alone are not a novelty pass either.
    complete_sources=set()
    def admit_complete(record):
        if not record['complete_core']:return
        key=(record['reference_id'],record['source_label'])
        if key in complete_sources:
            raise ValueError('Repeated rigid observed source core before sampling: '+str(key)+'; qualify broader source use and structural adaptation')
        complete_sources.add(key)
    if require_distinct_observed_units and retained is not None:
        prior_records=retained['placements'] if isinstance(retained,dict) else retained
        for record in prior_records:admit_complete(record)
        complete_sources.clear()
'''
assert text.count(needle)==1;text=text.replace(needle,insert+needle,1)
needle="        y0,y1=sl[0].start,sl[0].stop;x0,x1=sl[1].start,sl[1].stop;yy=np.arange(y0-2,y1+2)[:,None];xx=np.arange(x0-2,x1+2)[None,:]"
assert text.count(needle)==1
text=text.replace(needle,"        if require_distinct_observed_units:admit_complete(dict(complete_core=bool(core.any()),reference_id=banks[bi]['id'],source_label=unit['label']))\n"+needle,1)
needle="source_reuse_policy='binary', observed_contexts=False):"
# Both target and holistic wrappers inherit this suffix; patch only the
# earlier observed-target entrypoint, preserving the holistic default AST.
assert text.count(needle)==2;text=text.replace(needle,needle[:-2]+', require_distinct_observed_units=False):',1)
needle="    if type(observed_contexts) is not bool:raise ValueError('Explicit observation placement policy')"
text=text.replace(needle,needle+"\n    if type(require_distinct_observed_units) is not bool or (require_distinct_observed_units and not observed_contexts):raise ValueError('Distinct observed units require observed placement')",1)
needle='return _prepare_observed_earth_neighbourhoods(base_m,allowed,banks,east_step_m,north_step_m,primary_centres_yx,feature_key,placement_observer,retained)'
assert text.count(needle)==1;text=text.replace(needle,needle[:-1]+',require_distinct_observed_units)',1)
fa=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
a,b=fa(old),fa(text);assert all(v==b[k] for k,v in a.items() if k not in ('_prepare_observed_earth_neighbourhoods','prepare_distinct_earth_target_neighbourhoods'))
dest=p/'l3_plains_stage_v116.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
