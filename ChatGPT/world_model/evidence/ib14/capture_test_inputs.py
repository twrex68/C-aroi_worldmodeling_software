"""Capture the actual broad source set before the fresh full local suite."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=['ChatGPT/world_model','v3_new_world/modeling/scripts',':(exclude)ChatGPT/world_model/evidence/**',':(exclude)ChatGPT/world_model/attestations/**',':(exclude,glob)ChatGPT/world_model/**/*.md']
git=lambda *args:subprocess.check_output(['git',*args],cwd=R).decode('utf-8')
changed=git('diff','--name-only','HEAD','--',*scope).splitlines()
assert set(changed)=={'ChatGPT/world_model/drainage_contracts.py','ChatGPT/world_model/district_carver.py'}
files=sorted(set(git('ls-files','-z','--cached','--others','--exclude-standard','--',*scope).strip('\0').split('\0')))
assert files and all((R/p).is_file() for p in files)
dest=D/'TEST_INPUTS.json';assert not dest.exists()
doc=dict(schema='local-test-inputs-v1',written_utc=datetime.now(timezone.utc).isoformat(),tested_revision=None,
    source_base_revision=git('rev-parse','HEAD').strip(),tested_worktree_changes=changed,
    added_repair_inputs=['ChatGPT/world_model/tests/test_bounded_l2_selection.py','v3_new_world/modeling/scripts/l3_plains_stage_v145.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v145.py'],
    source_committed_before_run=False,pathspecs=scope,
    files=[dict(path=p,bytes=(R/p).stat().st_size,sha256=sha(R/p)) for p in files])
assert all(p in files for p in doc['added_repair_inputs'])
dest.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(input_files=len(files),input_bytes=sum(v['bytes'] for v in doc['files']),snapshot_sha256=sha(dest))))
