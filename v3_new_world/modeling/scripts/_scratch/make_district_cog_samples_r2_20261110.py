"""Allow explicit retained catalogue bindings without modifying prior receipts.
This also labels the actual publisher when an approved footprint is served by
a national aggregate or polar DSM instead of the roster's proposed portal.
"""
from pathlib import Path
import hashlib
p=Path(__file__).parent;source=p/'district_cog_samples_20261110.py';raw=source.read_text(encoding='utf-8')
old="        if provider.startswith('US3DEP'):"
new="""        result['actual_provider']=cfg.get('actual_providers',{}).get(ident,row['provider'])
        if ident in cfg.get('assets',{}):
            assets=cfg['assets'][ident]
        elif provider.startswith('US3DEP'):"""
assert raw.count(old)==1;raw=raw.replace(old,new)
dest=p/'district_cog_samples_20261110_r2.py';compile(raw,str(dest),'exec')
with dest.open('x',encoding='utf-8') as f:f.write(raw)
print(dict(parent_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
