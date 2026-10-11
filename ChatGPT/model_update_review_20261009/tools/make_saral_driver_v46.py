from pathlib import Path
import ast,hashlib,json
R=Path(__file__).resolve().parents[3];C=R/'ChatGPT/model_update_review_20261009/terrain_candidates_v2'
src=C/'l3_mountain_lem_v45_saral.py';dst=C/'l3_mountain_lem_v46_saral.py';s=src.read_bytes().decode('utf-8')
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
change('import saral_driver_controls_v1 as SARAL','import saral_driver_controls_v1 as SARAL\nimport saral_driver_growth_state_v1 as SARAL_STATE\n_SARAL_GROWTH46 = None')
needle='    hist_ = []; done = 0; zc = z_in; stopped = None; rep_ = None'
change(needle,"    if _SARAL_GROWTH46 is not None:\n        return SARAL_STATE.grow(E5, z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop, routing=_ROUTING38, **_SARAL_GROWTH46)\n"+needle)
change('    job = SARAL.prepare_job(job)','    job = SARAL.prepare_job(job)\n    global _SARAL_GROWTH46\n    _SARAL_GROWTH46 = job.get("growth_state", {}) if job.get("saral_controls") is not None else None')
ast.parse(s)
with dst.open('x',encoding='utf-8',newline='') as f:f.write(s)
print(json.dumps(dict(candidate=dst.relative_to(R).as_posix(),sha256=hashlib.sha256(dst.read_bytes()).hexdigest())))
