"""Resume exact durable metadata from a transient HTTP502, preserving failure."""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/source_gap_imagery_20261106.py').read_text(encoding='utf-8')
new=old.replace("out=ev/'source_gap_imagery_20261106';work=ev/'_w_sgi_20261106'","out=ev/'source_gap_imagery_20261106_r2';work=ev/'_w_sgi_20261106_r2'")
needle="with (work/(name+'.log')).open('x') as log:subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/(name+'.catalog.json')),'--out',str(out/name),'--budget-seconds',str(budget)],check=True,stdout=log,stderr=log)"
replacement="""prior=ev/'source_gap_imagery_20261106'/name
 extra=[]
 if name=='metadata':
  report=read(prior/'manifest.json');assert not report['download_complete'] and sha(prior/'raw_gis_assets.zip')==report['archive_sha256'];assert sha(out/(name+'.catalog.json'))==report['catalog_sha256']
  extra=['--recover-raw-archive',str(prior/'raw_gis_assets.zip'),'--recover-sha256',report['archive_sha256']]
 with (work/(name+'.log')).open('x') as log:subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/(name+'.catalog.json')),'--out',str(out/name),'--budget-seconds',str(budget)]+extra,check=True,stdout=log,stderr=log)"""
assert new.count(needle)==1;new=new.replace(needle,replacement);ast.parse(new);dest=p/'_scratch/source_gap_imagery_20261106_r2.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
