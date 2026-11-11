"""Continue native French reads with explicit completed-archive bindings."""
from pathlib import Path
import hashlib,json
p=Path(__file__).parent;s=(p/'district_france_mainland_samples_p0_20261110.py').read_text(encoding='utf-8')
s=s.replace('shutil,io,math,traceback','shutil,io,math,traceback,sys')
s=s.replace("OUT=B/'district_france_mainland_samples_p0_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()","cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'));OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()")
s=s.replace("binding={'D005':['ecrins'],'D009':['cerdanya'],'D017':['ile_d_oleron']}","binding=cfg['bindings']")
s=s.replace("prior=B/'district_france_mainland_range_20261110/out'","prior=ROOT/cfg['archive_folders'][dept]")
s=s.replace("    for ident,t in targets.items():\n        a=t['height']","    (OUT/(dept+'.NATIVE_TILES.json')).write_text(json.dumps(archive_reports[-1],indent=2),encoding='utf-8')\n    for ident,t in targets.items():\n        a=t['height']")
d=p/'district_france_mainland_samples_20261110_r2.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
root=p.parents[3];b=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=b/'district_france_mainland_samples_p1_20261110';out.mkdir()
bind={'D028':['beauce'],'D02A':['corsica_interior'],'D02B':['corsica_interior'],'D038':['ecrins','bauges'],'D040':['landes_gascony'],'D045':['beauce'],'D066':['cerdanya'],'D073':['upper_tarentaise','bauges']};folders={}
for dept in bind:
    name='district_france_mainland_range_20261110' if dept in ['D028','D02A'] else 'district_france_mainland_range_p1_20261110' if dept in ['D02B','D038','D040'] else 'district_france_mainland_range_p2_20261110'
    folder=b/name/'out';r=json.loads((folder/(dept+'.READBACK.json')).read_text(encoding='utf-8'));assert r['status']=='NATIVE_ARCHIVE_RETAINED';folders[dept]=str(folder.relative_to(root))
(out/'PLAN.json').write_text(json.dumps(dict(campaign=str(out.relative_to(root)),bindings=bind,archive_folders=folders),indent=2),encoding='utf-8');print(hashlib.sha256(d.read_bytes()).hexdigest())
