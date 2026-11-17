"""ri16: the whole local suite, with the complete input file set hashed before and after.

REUSE CHECK: scope pathspecs of nf15/attest.py (local-test-inputs-v1); suite discovery of nf15/run_tests.py.
The snapshot is the gate the candidate rechecks: any change to a tested file after this pass refuses the launch.
"""
import argparse,hashlib,io,json,subprocess,sys,time,traceback,unittest
from pathlib import Path
SCOPE=['ChatGPT/world_model','v3_new_world/modeling/scripts',':(exclude)ChatGPT/world_model/evidence/**',':(exclude)ChatGPT/world_model/attestations/**',':(exclude,glob)ChatGPT/world_model/**/*.md']
def snapshot(root):
    listed=subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*SCOPE],cwd=root).decode('utf-8')
    paths=sorted(set(listed.strip('\0').split('\0'))-{''});h=hashlib.sha256()
    for rel in paths:
        h.update(rel.encode('utf-8'));h.update(b'\0');h.update(hashlib.sha256((Path(root)/rel).read_bytes()).digest())
    return dict(files=len(paths),sha256=h.hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.work.mkdir();a.out.mkdir()
    try:
        before=snapshot(a.root)
        import clarabel
        suite=unittest.TestLoader().discover(str(a.root/'ChatGPT/world_model/tests'),top_level_dir=str(a.root/'ChatGPT'))
        stream=io.StringIO();start=time.perf_counter();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
        (a.out/'LOG.txt').write_text(stream.getvalue(),encoding='utf-8');after=snapshot(a.root)
        report=dict(passed=result.wasSuccessful() and before==after,whole_suite=True,tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
            skipped=len(result.skipped),seconds=time.perf_counter()-start,failed=[str(t) for t,_ in result.failures+result.errors],
            snapshot_before=before,snapshot_after=after,clarabel_imported=True,revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=a.root).decode().strip())
        (a.out/'TESTS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        if not report['passed'] or report['skipped']:sys.exit(1)
    except SystemExit:raise
    except BaseException:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
