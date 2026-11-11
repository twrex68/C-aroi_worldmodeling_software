"""Allow a hash-verified already-retained catalogue for an unchanged window."""
from pathlib import Path
import hashlib
p=Path(__file__).with_name('district_arcgis_samples_20261110_r2.py');raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='1017bdfc0a8eb0035bc902d23271418ac42574f29b22ea89af1358f68d1c627d'
s=raw.decode();a=s.index('            query=dict(geometry=');b=s.index('\n        assert not catalog.get',a);old=s[a:b]
replacement="            if ident in cfg.get('catalogue_bindings',{}):\n                binding=cfg['catalogue_bindings'][ident];raw=(ROOT/binding['path']).read_bytes()\n                assert hashlib.sha256(raw).hexdigest()==binding['sha256']\n                catalog=json.loads(raw);result['retained_catalogue']=binding\n            else:\n"+'\n'.join('    '+line for line in old.splitlines())
s=s[:a]+replacement+s[b:];dest=p.with_name('district_arcgis_samples_20261110_r3.py');assert not dest.exists();dest.write_bytes(s.encode());print(hashlib.sha256(dest.read_bytes()).hexdigest())
