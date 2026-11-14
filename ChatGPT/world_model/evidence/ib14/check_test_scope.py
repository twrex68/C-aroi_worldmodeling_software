"""Fail if any broad-scope input or the complete file set changed after capture."""
from pathlib import Path
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
j=json.loads((D/'TEST_INPUTS.json').read_text())
files=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*j['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert files==[v['path'] for v in j['files']], 'Test input file set changed'
for v in j['files']:
    p=R/v['path'];assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256'],v['path']
print(json.dumps(dict(input_files=len(files),all_hashes_match=True,file_set_unchanged=True)))
