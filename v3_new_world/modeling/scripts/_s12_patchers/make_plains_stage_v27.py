"""Keep unchanged invalid context NaNs valid in the v26 preservation test.
REUSE CHECK: source-support v19 stores missing coverage as NaN and its transfer
checker uses equal_nan=True. Match that existing rule; no changed valid heights.
"""
from pathlib import Path
import hashlib,ast
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v26.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='2c9b68fb5ad0632533a70da1058049ff83639a991911cc2e98e6c63469d13521'
body=raw.decode();old='np.array_equal(witness[~free],base[~free])'
assert body.count(old)==1;body=body.replace(old,'np.array_equal(witness[~free],base[~free],equal_nan=True)')
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='source_guided_drainage_witness')
data=('# REUSE CHECK v27: preserved invalid NaNs follow source-support v19; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v27.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
check=(here/'_scratch/source_guided_witness_check_20261031.py').read_text()
check=check.replace('import l3_plains_stage_v25 as OLD','import l3_plains_stage_v26 as OLD').replace('import l3_plains_stage_v26 as F','import l3_plains_stage_v27 as F')
check=check.replace('assert all(new[k]==v for k,v in old.items())',"assert all(new[k]==v for k,v in old.items() if k!='source_guided_drainage_witness')")
mark="checks+=['degenerate_metric_refused','disconnected_domain_refused']"
extra='''
nanbase=base.copy();nanvalid=valid.copy();nanvalid[0,0]=False;nanbase[0,0]=np.nan
nangraph=S.raw_drainage_transfer(nanbase,nanvalid,metric)
nanw,_,_,_=F.source_guided_drainage_witness(nanbase,nanbase,nanvalid,free,nangraph,terminal,metric)
assert np.array_equal(nanw[~free],nanbase[~free],equal_nan=True)
S.verify_drainage_transfer(nanbase,nanw,nanvalid,free,metric)
checks.append('unchanged_invalid_nan_context')
'''
assert check.count(mark)==1;check=check.replace(mark,mark+'\n'+extra)
path=here/'_scratch/source_guided_witness_check_20261031_v2.py'
if path.exists():assert path.read_text()==check
else:path.write_text(check,encoding='utf-8')
print(p.name,hashlib.sha256(data).hexdigest())
