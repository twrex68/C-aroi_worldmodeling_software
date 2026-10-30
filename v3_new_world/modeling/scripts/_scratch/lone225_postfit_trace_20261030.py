"""Read-only current-generation attribution; no growth, preview or terrain write.
REUSE CHECK: postfit_trace_20261028 already proves actual producer replay and
write denial. Retain that method, now binding C35/v62 and observing lone 225.
"""
import contextlib, hashlib, io, json, os, sys, time, importlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
qualify63 = '--qualify-v63' in sys.argv
D = importlib.import_module('l3_mountain_lem_v63' if qualify63 else 'l3_mountain_lem_v62')
sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[4]
rf = root/'v3_new_world/modeling/intermediates/rf1'
saved = rf/'mountain_lem_20261029_bed_review_v62_lp'
receipt = (root/'ChatGPT/world_model/evidence/LP_R04_20261025'/('lone225_v63_null_20261030.json' if qualify63 else 'lone225_postfit_trace_20261030.json')).open('x', encoding='utf-8')
provenance = json.loads((saved/'PROVENANCE.json').read_text(encoding='utf-8'))
sys.argv = provenance['run']['command'].copy()
sys.argv[sys.argv.index('--out')+1] = str(rf/'_NEVER_WRITTEN_lone225_trace')
assert not Path(sys.argv[sys.argv.index('--out')+1]).exists()
driver_hash = hashlib.sha256(Path(D.__file__).read_bytes()).hexdigest()
assert driver_hash == ('e17a634aa0637b32a5f4dac5b3ba698c19dcf210904e2ac9039c25b6a667f22c' if qualify63 else '05aee67b69f48b16c8669918b7bf3d24c2ca6c87be1b549aa8d40f1fe6b485a2')
lines = Path(D.__file__).read_text(encoding='utf-8').splitlines()
lineof = lambda s: next(i+1 for i, line in enumerate(lines) if line.strip()==s)
growline = lineof("print(f'tiles to run {len(todo)} of {len(tiles)} (the rest resume from checkpoints); workers {a.workers}', flush=True)")
stopline = lineof('g = {}')
final = np.load(saved/'lp_lem.npy', mmap_mode='r')
raw = np.load(saved/'lp_lem_raw.npy', mmap_mode='r')
start = np.load(saved/'lp_lem_start.npy', mmap_mode='r')
rows, state = [], {}
began = time.perf_counter()
class Done(Exception): pass
def metrics(z, mask):
    z = np.asarray(z, dtype=float); v=z[mask]; top=float(v.max())
    interior = nd.binary_erosion(mask, iterations=3)
    residual = z-nd.gaussian_filter(z, 2)
    return dict(top_m=top, height_p10_p50_p90_m=np.percentile(v,[10,50,90]).tolist(),
                within_100m_of_top_cells=int(np.count_nonzero(v>=top-100)),
                interior_cells=int(interior.sum()), residual_sigma2_std_m=float(residual[interior].std()))
def forbid(event,args):
    if event=='open' and args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
        raise RuntimeError('Read-only trace refused write: '+str(args[0]))
    if event=='os.mkdir' and not Path(args[0]).exists(): raise RuntimeError('Directory creation refused')
def trace(frame,event,arg):
    if frame.f_code.co_filename!=D.__file__ or frame.f_code.co_name not in ('main','lone_fit','lone_centred_cone'): return None
    loc=frame.f_locals
    if frame.f_code.co_name=='main' and event=='line':
        if time.perf_counter()-began>600: raise RuntimeError('10 minute trace stop')
        if frame.f_lineno==growline: assert not loc['todo'], 'Any growth refused'
        if frame.f_lineno==stopline:
            assert np.array_equal(loc['z'],final), 'Baseline final array mismatch'
            assert 'mask' in state, 'No lone fit observed'
            sl,m=state['sl'],state['mask']
            for name,z in [('prepared_start',start),('saved_raw',raw),('saved_final',final)]:
                rows.append(dict(stage=name,**metrics(z[sl],m)))
            raise Done()
    if frame.f_code.co_name=='lone_fit' and loc.get('i')==225:
        parent=frame.f_back.f_locals; sl,m=loc['sll'],loc['m']; z=parent['zz'][sl]
        if event=='call':
            state.update(sl=sl,mask=m.copy())
            rows.append(dict(stage='before_lone_fit',target_m=float(loc['top']),**metrics(z,m)))
        if event=='return':
            edge=m & ~nd.binary_erosion(m)
            rows.append(dict(stage='after_lone_fit',plateau=bool(loc['plat_']),**metrics(z,m)))
    if frame.f_code.co_name=='lone_centred_cone' and loc.get('i_')==225 and event=='return':
        rows.append(dict(stage='centred_cone_call',applied=bool(arg)))
    return trace
sys.addaudithook(forbid)
try:
    with contextlib.redirect_stdout(io.StringIO()):
        sys.settrace(trace); D.main()
except Done:
    sys.settrace(None)
    json.dump(dict(status='READ_ONLY_BASELINE_BIT_EXACT',seconds=time.perf_counter()-began,
        driver_sha256=driver_hash,generation=saved.name,lone=225,rows=rows,
        limitations='Residual sigma2 is a descriptive grid-scale texture statistic, not an acceptance threshold or causal proof of every suboperator.'),receipt,indent=2)
    receipt.flush();os.fsync(receipt.fileno())
finally:
    sys.settrace(None);receipt.close()
