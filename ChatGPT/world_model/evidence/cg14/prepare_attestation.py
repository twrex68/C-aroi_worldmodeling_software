"""Prepare exact-source local-test attestation using the existing protocol."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D.parent/'pg14/test_identity.py').read_text()
s=s.replace("D/'verify_r1/out/VERIFY.json'","D/'verify_r2/out/VERIFY.json'")
s=s.replace("D/'focused_r1/out/TESTS.json'","D/'focused_r2/out/TESTS.json'")
s=s.replace("D/'verify_r2/out/VERIFY.json',D/'verify_r2/out/VERIFY.json'","D/'verify_r2/out/VERIFY.json',D/'probe_r3/out/REPORT.json'")
s=s.replace('20261114_pg14_local.json','20261114_cg14_local.json')
s=s.replace('Opt-in component path repair with unchanged controls, bounds and morphology ranges. Temporary fields match the prototype, not the old recipe. No real-frame morphology repair, terrain attempt, source admission, full-size release or novelty certification.',
    'Generic ceiling-guided component routing under the original error box, controls, physical limits and morphology ranges. Exact represented-drop correction fixes the reproduced float64-geometry failure. All 22 integrated fields match the prototype; three of four morphology ranges still fail. No real attempt, layout, acquisition, full-size release or novelty certification.')
(D/'test_identity.py').write_text(s,encoding='utf-8',newline='\n')
