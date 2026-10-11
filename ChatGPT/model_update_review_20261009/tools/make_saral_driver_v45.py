"""Produce opt-in driver controls without changing the inherited driver."""
from pathlib import Path
import ast,hashlib,json
R=Path(__file__).resolve().parents[3];C=R/'ChatGPT/model_update_review_20261009/terrain_candidates_v2'
src=C/'l3_mountain_lem_v44_carrand.py';dst=C/'l3_mountain_lem_v45_saral.py'
s=src.read_bytes().decode('utf-8');original=s
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
replace('import carrand_source_support_v2 as CARRAND','import carrand_source_support_v2 as CARRAND\nimport saral_driver_controls_v1 as SARAL')
replace("    ts = time.perf_counter()\n    ti = job['ti']", "    job = SARAL.prepare_job(job)\n    ts = time.perf_counter()\n    ti = job['ti']") if '\r\n' not in s else None
# Preserve source line endings, while explicit insertions follow the same style.
if '\r\n' in s:
 replace("    ts = time.perf_counter()\r\n    ti = job['ti']", "    job = SARAL.prepare_job(job)\r\n    ts = time.perf_counter()\r\n    ti = job['ti']")
replace("    L = rep.get('lem', {})", "    zt = SARAL.restore(zt, job.get('saral_controls'))\n    L = rep.get('lem', {})")
replace('    Hf, Wf = F["u_shape"].shape','    Hf, Wf = F["u_shape"].shape\n    SARAL.check_full_sheet(F, (Hf, Wf))')
replace('    accf = F["acc_crit_km2"][sw]; dmf = F["d_mult"][sw]','    saral_controls = SARAL.from_fields(F, sw)\n    if saral_controls is not None:\n        prot = prot.astype(bool) | saral_controls["fixed"]\n        outl = outl.astype(bool) | saral_controls["wet"]\n    accf = F["acc_crit_km2"][sw]; dmf = F["d_mult"][sw]')
replace('    lab, tog, tiles = make_tiles(dom, H, W)','    if saral_controls is not None:\n        dom &= ~saral_controls["fixed"]\n        zs = SARAL.restore(zs, saral_controls)\n        u = np.where(dom, u, 0)\n    lab, tog, tiles = make_tiles(dom, H, W)')
lines=s.splitlines(keepends=True);hits=[i for i,l in enumerate(lines) if l.startswith('    sig = f"{(Path(a.sig_field_as)')];assert len(hits)==1
lines.insert(hits[0]+1,'    sig += SARAL.signature(saral_controls)\n');s=''.join(lines)
replace('                    **tile_steps(ti, sl, own))','                    saral_controls=SARAL.select(saral_controls, sl),\n                    **tile_steps(ti, sl, own))')
replace('    # ---- gates and metrics','    z = SARAL.restore(z, saral_controls)\n    # ---- gates and metrics')
ast.parse(s)
with dst.open('x',encoding='utf-8',newline='') as f:f.write(s)
print(json.dumps(dict(candidate=dst.relative_to(R).as_posix(),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),scope='Optional holds only; native registered tile adapter required for cropped source; no floor or full terrain completion claim.')))
