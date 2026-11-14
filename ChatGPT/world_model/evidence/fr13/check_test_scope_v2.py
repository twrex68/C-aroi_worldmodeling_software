from pathlib import Path
import json,hashlib,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
s=json.loads((D/'TEST_INPUTS_BEFORE_R2.json').read_text())
for f in s['files']:assert hashlib.sha256((R/f['path']).read_bytes()).hexdigest()==f['sha256'],f['path']
p=set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*s['pathspecs']],cwd=R).decode().strip('\0').split('\0'))
assert p=={f['path'] for f in s['files']}
assert not subprocess.check_output(['git','diff','--name-only',s['tested_revision'],'--',*s['pathspecs']],cwd=R).strip()
