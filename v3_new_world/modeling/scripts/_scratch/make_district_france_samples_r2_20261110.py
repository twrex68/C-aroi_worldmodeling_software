"""Use the standard EPSG identity for WGS84 UTM20N; preserve the first run."""
from pathlib import Path
import hashlib
p=Path(__file__).with_name('district_france_samples_20261110.py');raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='a57afa8e078bab88caf07a2d8ad888f8161a0dce765d416bf589c7937fc26523'
s=raw.decode().replace("OUT=B/'district_france_samples_20261110/out'","OUT=B/'district_france_samples_r2_20261110/out'")
s=s.replace("binding={'D971':['basse_terre','marie_galante'],'D972':['martinique'],'D976':['mayotte'],'D974':['reunion']}","binding={'D971':['basse_terre','marie_galante'],'D972':['martinique']}")
s=s.replace("'IGNF:WGS84UTM20'","'EPSG:32620'")
dest=p.with_name('district_france_samples_20261110_r2.py');assert not dest.exists();dest.write_bytes(s.encode());print(hashlib.sha256(dest.read_bytes()).hexdigest())
