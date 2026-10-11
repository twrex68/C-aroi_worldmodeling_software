from pathlib import Path
from carrand_bounded_job_v1 import PKG,run
from saral_immutable_growth_proof_v1 import worker
PROFILE=PKG/'profiles/saral_immutable_reference_v1.json'
def wrapped(report):return worker(report,PROFILE)
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,wrapped,extra_sources=tuple(Path(__file__).with_name(n) for n in ['saral_immutable_growth_proof_v1.py','saral_driver_growth_state_v2.py','saral_driver_controls_v1.py','verify_saral_driver_controls_v1.py'])))
