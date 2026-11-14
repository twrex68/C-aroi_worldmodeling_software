"""Reconcile a proved import-only refusal; do not credit a replacement image."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os
D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ownerp=D/'render_r1_owner.result.json';v=read(ownerp);out=D/'render_r1/out';failure=out/'FAILURE.txt'
assert v['state']=='WORKER_FAILURE' and v['exit_code']==1 and v['accounting']['active_processes']==0
assert set(p.name for p in out.iterdir())=={'FAILURE.txt'}
assert "ModuleNotFoundError: No module named 'numba'" in failure.read_text(encoding='utf-8')
assert not list(D.glob('render*/out/*.png')) and not list(D.glob('render*/out/RENDER.json'))
prior=read(D.parent/'ft14/render_r1_owner.start.json')
assert '/world_model/.venv/' in prior['command'][0].replace('\\','/')
ctlp=D/'CONTROL.json';ctl=read(ctlp);assert ctl['render_jobs_started']==1 and ctl['attempts_started']==0
assert ctl['jobs'][-1]['id']=='render_r1' and ctl['jobs'][-1]['sha256']==sha(D/'render_review.py')
receipt=D/'RENDER_STARTUP_RECONCILIATION.json';assert not receipt.exists()
receipt.write_text(json.dumps(dict(written_utc=datetime.now(timezone.utc).isoformat(),
    cause='Integrator selected GIS Python despite the previous successful renderer using project Python; locator imports numba.',
    failed_owner_sha256=sha(ownerp),traceback_sha256=sha(failure),unchanged_renderer_sha256=sha(D/'render_review.py'),
    previous_successful_start_sha256=sha(D.parent/'ft14/render_r1_owner.start.json'),
    failed_import_only=True,images_written=0,layouts_completed=0,additional_layout_credit=0,
    corrected_interpreter=prior['command'][0],failed_seconds_retained=v['elapsed_seconds'],
    action='Reconcile the unstarted layout claim and execute the same single approved layout with the previously proven interpreter; no replacement image.'),indent=2)+'\n',encoding='utf-8')
(D/'CONTROL_BEFORE_RENDER_RECONCILIATION.json').write_bytes(ctlp.read_bytes())
ctl['render_jobs_started']=0;ctl['import_only_render_refusals']=1
tmp=ctlp.with_suffix('.tmp');tmp.write_text(json.dumps(ctl,indent=2)+'\n',encoding='utf-8');os.replace(tmp,ctlp)
print('No image existed; unused layout claim reconciled, failed owner retained.')
