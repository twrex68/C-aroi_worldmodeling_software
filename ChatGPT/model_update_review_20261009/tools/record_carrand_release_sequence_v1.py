"""Record a correctly rejected early release while the local commit was finishing."""
import datetime
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,E,T,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

state=held('texture_preparation_v1')
head=subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,check=True,capture_output=True,text=True).stdout.strip()
assert head=='6d2fd5aa88a2009509ec1d27acb80d82439f2d4a'
assert not (ROOT/CHAIN/'RELEASE_texture_preparation_v1.json').exists()
p=E+'carrand_preparation_release_sequence_v1.json'
save(p,dict(schema='carrand-release-sequence-audit-v1',observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    related_audit='SI-295',milestone_commit=head,controller=state,
    finding='The commit command returned a running session after10seconds. Release was checked before that session had finished. The held-boundary guard detected the still-running commit Python process and refused release before any mutation.',
    fix='Waited on the existing commit session90109 to successful completion; did not relaunch the commit. Rechecked the exact controller identity, idle boundary and absence of a release record.',
    early_release_changed_files=False,numerical_worker_started=False,numerical_job_retried=False,
    source=ref(T+'commit_carrand_texture_preparation_v1.py'),boundary_ack=ref(CHAIN+'ACK_texture_preparation_v1.json'),
    next_action='Release the already committed milestone from the same exact acknowledged boundary.'))
files=[p,T+'record_carrand_release_sequence_v1.py']
subprocess.run(['git','add','--',*files],cwd=ROOT,check=True)
staged=subprocess.run(['git','diff','--cached','--name-only','-z'],cwd=ROOT,check=True,capture_output=True).stdout
assert {x.decode('utf-8') for x in staged.split(b'\0') if x}==set(files)
subprocess.run(['git','-c','core.whitespace=cr-at-eol','diff','--cached','--check'],cwd=ROOT,check=True)
subprocess.run(['git','commit','-q','-m','Record guarded release sequencing and completed commit'],cwd=ROOT,check=True)
print('Sequencing observation retained; controller remains at the exact idle boundary pending release.')
