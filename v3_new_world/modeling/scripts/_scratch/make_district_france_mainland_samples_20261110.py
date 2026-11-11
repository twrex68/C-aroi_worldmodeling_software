"""Create a bounded native-reader part without overwriting other departments."""
from pathlib import Path
import hashlib
p=Path(__file__).parent;s=(p/'district_france_samples_20261110_r2.py').read_text(encoding='utf-8')
s=s.replace('district_france_samples_r2_20261110/out','district_france_mainland_samples_p0_20261110/out')
s=s.replace("binding={'D971':['basse_terre','marie_galante'],'D972':['martinique']}","binding={'D005':['ecrins'],'D009':['cerdanya'],'D017':['ile_d_oleron']}")
s=s.replace("native_crs={'D971':'EPSG:32620','D972':'EPSG:32620','D976':'IGNF:RGM04UTM38S','D974':'IGNF:RGR92UTM40S'}","native_crs={d:'EPSG:2154' for d in binding}")
s=s.replace("prior=B/('district_france_download_20261110' if dept in ('D971','D972') else 'district_france_range_20261110')/'out'","prior=B/'district_france_mainland_range_20261110/out'")
s=s.replace("ident+'.tif'","ident+'__'+dept+'.tif'").replace("ident+'_support.npz'","ident+'__'+dept+'_support.npz'").replace("ident+'.READBACK.json'","ident+'__'+dept+'.READBACK.json'")
d=p/'district_france_mainland_samples_p0_20261110.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
print(hashlib.sha256(d.read_bytes()).hexdigest())
