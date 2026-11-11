"""Version the existing bounded evidence workers, without replacing failures."""
from pathlib import Path
S=Path(__file__).resolve().parent
raw=(S/'priority_context_acquisition_20261111_r3.py').read_text()
changes={
 'from c1_etopo_windows_v10 import':'from c1_etopo_windows_v11 import',
 "district_qualification_context_r3_20261111/out":"district_qualification_context_r4_20261111/out",
 "district_qualification_context_r2_20261111/out/manifest.json":"district_qualification_context_r3_20261111/out/manifest.json",
 "assets=cfg['assets'][:3]":"assets=cfg['assets'][1:3]",
 "deadline=time.monotonic()+180":"deadline=time.monotonic()+130",
 "side=1024 if row['id'].startswith('uruguay') else 2048":"side=1024",
 'verified_windows_response(url,25_000_000,dest)':'verified_windows_response(url,25_000_000,dest,request_seconds=60)',
 'time.monotonic()+35>deadline':'time.monotonic()+65>deadline'}
# Fine Uruguay insets are already complete, hash-checked through prior assets.
start=raw.index('with np.load(');end=raw.index('for asset in assets:',start)
raw=raw[:start]+raw[end:]
for old,new in changes.items():
 assert raw.count(old)==1,old
 raw=raw.replace(old,new)
with (S/'priority_context_acquisition_20261111_r4.py').open('x',encoding='utf-8') as f:f.write(raw)
raw=(S/'qualification_native_witness_20261111.py').read_text()
changes={
 'from c1_etopo_windows_v10 import':'from c1_etopo_windows_v11 import',
 'district_qualification_witness_20261111/out':'district_qualification_witness_r2_20261111/out',
 'np.argsort(counts)[-2:]':'np.argsort(counts)[-1:]',
 'deadline=time.monotonic()+170':'deadline=time.monotonic()+195',
 'time.monotonic()+40<deadline':'time.monotonic()+95<deadline',
 'verified_windows_response(url,30_000_000,native_path)':'verified_windows_response(url,30_000_000,native_path,request_seconds=90)'}
for old,new in changes.items():
 assert raw.count(old)==1,old
 raw=raw.replace(old,new)
with (S/'qualification_native_witness_20261111_r2.py').open('x',encoding='utf-8') as f:f.write(raw)
