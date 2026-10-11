"""Explicit new attempt after the serial lock refused v1 before launch."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[3];T=R/'ChatGPT/model_update_review_20261009/tools';P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
with (E/'saral_margin_noise_prelaunch_refusal_v1.json').open('x',encoding='utf-8') as f:
    json.dump(dict(status='refused_before_numerical_launch',error='WinError 32 while acquiring the existing host_serial.lock',cause='The caller attempted to start margin noise while the explicit integration verifier still owned the serial job lock.',running_job='saral_grade_integration_verified_v1',numerical_worker_started=False,fix='Wait for the active verifier to report zero active processes, then explicitly create a new version and fresh work directory. No concurrent numerical jobs were admitted.',start_snapshot='ChatGPT/world_model/evidence/saral_margin_noise_v1.work/start.json'),f,indent=2);f.write('\n')
with (P/'saral_margin_noise_v2.json').open('xb') as f:f.write((P/'saral_margin_noise_v1.json').read_bytes())
src=(T/'build_saral_margin_noise_v1.py').read_text(encoding='utf-8').replace('saral_margin_noise_v1.json','saral_margin_noise_v2.json').replace('SARAL_MARGIN_NOISE_v1','SARAL_MARGIN_NOISE_v2')
with (T/'build_saral_margin_noise_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(src)
