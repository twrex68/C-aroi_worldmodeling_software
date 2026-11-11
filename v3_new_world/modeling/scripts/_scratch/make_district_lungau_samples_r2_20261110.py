"""Reuse the checked range archive without repeating its download."""
from pathlib import Path
p=Path(__file__).parent;s=(p/'district_lungau_samples_20261110.py').read_text(encoding='utf-8')
s=s.replace('district_lungau_samples_20261110/out','district_lungau_samples_r2_20261110/out')
s=s.replace("ids=['50510','50503','50513','50507','50508','50504','50509','50511','50506']","ids=['50513']")
old="""        folder=O/(ident+'_https')
        with verified_windows_response(url,min(256*2**20,896*2**20-total),folder) as f:f.read(1)
        p=folder/'response.bin';total+=p.stat().st_size;a.update(archive=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size)"""
new="""        receipt=read(B/'district_lungau_range_20261110/out/REPORT.json');assert receipt['status']=='NATIVE_ARCHIVE_RETAINED' and receipt['url']==url
        p=R/receipt['archive'];assert sha(p)==receipt['sha256'];total+=p.stat().st_size;a.update(archive=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,reused_verified_range_archive=True)"""
assert old in s;s=s.replace(old,new)
with (p/'district_lungau_samples_r2_20261110.py').open('x',encoding='utf-8') as f:f.write(s)
