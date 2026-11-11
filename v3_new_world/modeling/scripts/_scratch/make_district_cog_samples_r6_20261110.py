"""Allow explicitly approved extra source rows while preserving r3 raster geometry."""
from pathlib import Path
import hashlib
p=Path(__file__).parent;s=(p/'district_cog_samples_20261110_r3.py').read_text(encoding='utf-8')
s=s.replace("rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}","rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']};rows.update(cfg.get('additional_approved_rows',{}))")
d=p/'district_cog_samples_20261110_r6.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
print(hashlib.sha256(d.read_bytes()).hexdigest())
