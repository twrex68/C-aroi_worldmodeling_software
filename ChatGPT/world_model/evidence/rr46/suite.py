"""Run all contracts once and retain the full source-identity report on F:."""
from pathlib import Path
import tempfile
from world_model.tools.run_contract_tests_v5 import main as contracts
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
def main(args):
    policy=load_json(POLICY);store=Path(policy['destination'])
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        temp=Path(folder);path=temp/'TESTS.json'
        code=contracts(['--report',str(path)])
        report=load_json(path);identity=file_identity(path)
        name='restart/registry/r151-contracts-'+identity['sha256'][:12]+'/TESTS.json'
        receipt=publish(store,'r151-contracts-'+identity['sha256'][:12],{name:(path,identity)},
            dict(scope='Full software contracts; no terrain acceptance',passed=report['passed']),policy,temp)
        assert file_identity(store/name)==identity
    write(args.out/'SUMMARY.json',dict(passed=report['passed'],tests_run=report['tests_run'],
        failures=report['failures'],errors=report['errors'],skipped=report['skipped'],
        required_dependencies=report['required_dependencies'],dependency_preflight_passed=report['dependency_preflight_passed'],
        full_report=name,identity=identity,release=receipt))
    assert code==0 and report['passed'] and not report['skipped']
if __name__=='__main__':dispatch(main)
