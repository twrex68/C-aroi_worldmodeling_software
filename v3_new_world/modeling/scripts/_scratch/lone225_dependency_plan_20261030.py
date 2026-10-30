"""Read-only dependency qualification for the approved single carving variant.
REUSE CHECK: lone225_postfit_trace uses actual producer/write denial; v62's
plan loop owns dependency hashes. Execute that same loop, not a new planner.
No growth, checkpoint write, source change or production option is implemented.
"""
import contextlib,hashlib,io,json,os,sys,textwrap,time,traceback
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_mountain_lem_v62 as D
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1'
ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
saved=rf/'mountain_lem_20261029_bed_review_v62_lp'
refpath=rf/'_work_mountain_lem_20261029_lp_bed_plan_v62/lp_tile_plan.json'
ref=json.loads(refpath.read_text(encoding='utf-8'))['tiles']
receipt=(ev/'lone225_dependency_plan_20261030_r3.json').open('x',encoding='utf-8')
sys.argv=json.loads((saved/'PROVENANCE.json').read_text(encoding='utf-8'))['run']['command'].copy()
sys.argv[sys.argv.index('--out')+1]=str(rf/'_NEVER_WRITTEN_lone225_dependency')
assert not Path(sys.argv[sys.argv.index('--out')+1]).exists()
sys.argv+=['--plan-only','--tile-plan',str(rf/'_NEVER_WRITTEN_lone225_dependency_plan.json')]
raw=Path(D.__file__).read_bytes();driver_hash=hashlib.sha256(raw).hexdigest()
assert driver_hash=='05aee67b69f48b16c8669918b7bf3d24c2ca6c87be1b549aa8d40f1fe6b485a2'
source=raw.decode('utf-8');lines=source.splitlines()
stopline=next(i+1 for i,l in enumerate(lines) if l.strip()=='rer35 = []; same35 = []; bbox35 = []; miss35 = []')
clockline=next(i+1 for i,l in enumerate(lines) if l.strip()=='km = np.where(UL, km * ft, km).astype(np.float32)')
block=textwrap.dedent(source[source.index("        arrs35 = (("):source.index('        rer35 = [];')])
began=time.perf_counter();result=None;clock={}
class Done(Exception):pass
def forbid(event,args):
    if event=='open' and args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND): raise RuntimeError('Write refused: '+str(args[0]))
    if event=='os.mkdir' and not Path(args[0]).exists(): raise RuntimeError('Directory creation refused')
def trace(frame,event,arg):
    global result
    if frame.f_code.co_filename!=D.__file__ or frame.f_code.co_name!='main':return None
    if time.perf_counter()-began>600:raise RuntimeError('10-minute stop')
    if event=='line' and frame.f_lineno==clockline:
        loc=frame.f_locals;labels,_=nd.label(loc['cls']==5,np.ones((3,3),bool));m=(labels==225)&~loc['prot']&loc['dom']
        assert m.sum()==4905, 'Clock subject coverage'
        assert np.all(loc['accf'][m]==14) and np.allclose(loc['dmf'][m],2.7) and np.all(loc['km'][m]==1), 'Pre-clock operands'
        clock['scale']=np.where(loc['UL'][m],loc['ft'][m],np.float32(1))
    if event=='line' and frame.f_lineno==stopline:
        sys.settrace(None);loc=frame.f_locals
        baseline=loc['rows35'];assert len(baseline)==len(ref)==153
        for a,b in zip(baseline,ref):
            assert all(a[k]==b[k] for k in ('tile','bbox','own_px','dep_px','h_dep','h_bbox','sig')), ('Baseline mismatch',a['tile'])
        labels,_=nd.label(loc['cls']==5,np.ones((3,3),bool));mask=(labels==225)&~loc['prot']&loc['dom']
        assert mask.sum()==4905, 'Planner subject coverage'
        effective={k:[float(loc[k][mask].min()),float(loc[k][mask].max())] for k in ('accf','dmf','km')}
        scale=clock['scale']
        assert np.all(loc['accf'][mask]==14) and np.array_equal(loc['dmf'][mask],np.float32(2.7)*scale) and np.array_equal(loc['km'][mask],scale), effective
        # Match the existing source-operand override followed by inherited time scaling.
        loc['accf'][mask]=7;loc['dmf'][mask]=np.float32(1.35)*scale;loc['km'][mask]=np.float32(1.25)*scale
        ns=dict(frame.f_globals,**loc);exec(block,ns)
        changed=[b['tile'] for a,b in zip(baseline,ns['rows35']) if a['h_dep']!=b['h_dep']]
        report=json.loads((saved/'report.json').read_text(encoding='utf-8'))
        details=[]
        for i in changed:
            a,b=baseline[i],ns['rows35'][i];y0,y1,x0,x1=b['bbox'];sl=(slice(y0,y1),slice(x0,x1))
            own=(loc['tog'][loc['lab'][sl]]==i)&(loc['lab'][sl]>0)
            details.append(dict(tile=i,bbox=b['bbox'],selected_cells_in_bbox=int(mask[sl].sum()),selected_cells_owned=int((mask[sl]&own).sum()),
                old_h_dep=a['h_dep'],new_h_dep=b['h_dep'],old_d_max=a['d_max'],new_d_max=b['d_max'],
                prior_seconds=next(r['seconds'] for r in report['tile_ledger'] if r['tile']==i)))
        result=dict(status='STOP_ADDITIONAL_TILE' if changed!=[24] else 'DEPENDENCY_SCOPE_MATCH',baseline_plan_exact=True,
            driver_sha256=driver_hash,reference_plan_sha256=hashlib.sha256(refpath.read_bytes()).hexdigest(),lone=225,
            effective_baseline=effective,time_scale_minmax=[float(scale.min()),float(scale.max())],selected_cells=int(mask.sum()),changed_tiles=changed,unchanged_tiles=153-len(changed),details=details,
            seconds=time.perf_counter()-began,limitations='Actual plan hash arithmetic with in-memory trial operands; not production option/null qualification, no changed checkpoint reuse or growth authorized by this receipt.')
        raise Done()
    return trace
sys.addaudithook(forbid)
try:
    with contextlib.redirect_stdout(io.StringIO()):sys.settrace(trace);D.main()
except Done:
    sys.settrace(None);json.dump(result,receipt,indent=2);receipt.flush();os.fsync(receipt.fileno())
except BaseException as exc:
    sys.settrace(None);json.dump(dict(status='FAILED',error=repr(exc),traceback=traceback.format_exc(),seconds=time.perf_counter()-began),receipt,indent=2);receipt.flush();os.fsync(receipt.fileno());raise
finally:
    sys.settrace(None);receipt.close()
