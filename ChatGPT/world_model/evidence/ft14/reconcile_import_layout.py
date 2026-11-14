"""Correct the administrative layout counter: import validation drew no image."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
p=D/'CONTROL.json';ctl=read(p);result=read(D/'render_import_r1/out/IMPORTS.json')
assert result['passed'] and result['layout_rendered'] is False and result['terrain_generated'] is False
assert ctl['render_jobs_started']==1 and not (D/'render_r1').exists()
assert not list(D.rglob('*.png')) and read(D/'render_import_r1_owner.result.json')['exit_code']==0
receipt=dict(reason='Import-only job name matched render prefix; actual layout count remains zero.',
    refused_command='render_r1 before owner startup',import_job='render_import_r1',images_drawn=0,
    charged_pre_owner_refusal_seconds=2.0917335,prior_counter=1,corrected_counter=0,
    added_allowance=0,existing_layouts_authorized=1)
q=D/'ADMINISTRATIVE_REFUSAL.json';assert not q.exists()
q.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
ctl['render_jobs_started']=0;ctl['unowned_failed_launch_seconds']+=2.0917335
ctl['administrative_refusals']=[receipt]
p.write_text(json.dumps(ctl,indent=2)+'\n',encoding='utf-8')
p=D/'run_job.ps1';s=p.read_text(encoding='utf-8-sig');assert s.count("if($Job -like 'render*')")==1
p.write_text(s.replace("if($Job -like 'render*')","if($Job -like 'render_r*')"),encoding='utf-8')
print('Import-only classification corrected; no layout allowance added. Refusal retained and charged.')
