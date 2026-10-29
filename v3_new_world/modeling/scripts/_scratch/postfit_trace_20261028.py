"""Read-only attribution through the installed producer; no generation or growth.
REUSE CHECK: v61 owns preparation, checkpoint assembly, lone_fit and pass_ramp.
The earlier saved-array audit omitted plateau inheritance. Trace the actual code,
preview its own fit in memory, restore it, and compare the untouched final array.
"""
import base64, contextlib, hashlib, io, json, os, sys, textwrap, time
from pathlib import Path
import numpy as np
import l3_mountain_lem_v62 as D
sys.dont_write_bytecode = True
bed_mode = '--bed-rise-only' in sys.argv
receipt_arg = next((v.split('=',1)[1] for v in sys.argv if v.startswith('--receipt=')), None)
root = Path(__file__).resolve().parents[2]
receipt = None
if receipt_arg is not None:
    receipt_path = Path(receipt_arg).resolve()
    assert receipt_path.is_relative_to(root.parents[1])
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt = receipt_path.open('x', encoding='utf-8')
saved = root / 'intermediates/rf1/mountain_lem_20261027_candidatefirst_full_v61_lp'
report = json.loads((saved / 'report.json').read_text(encoding='utf-8'))
ids = {r['lone'] for r in report['lone_summit_list']}
provenance = json.loads((saved / 'PROVENANCE.json').read_text(encoding='utf-8'))
sys.argv = provenance['run']['command'].copy()
sys.argv[sys.argv.index('--out') + 1] = str(saved.parent / '_NEVER_WRITTEN_postfit_trace')
assert not Path(sys.argv[sys.argv.index('--out') + 1]).exists()
source = Path(D.__file__).read_text(encoding='utf-8')
assert hashlib.sha256(Path(D.__file__).read_bytes()).hexdigest() == '05aee67b69f48b16c8669918b7bf3d24c2ca6c87be1b549aa8d40f1fe6b485a2'
lines = source.splitlines()
lineof = lambda s: next(i + 1 for i, line in enumerate(lines) if line.strip() == s)
growline = lineof("print(f'tiles to run {len(todo)} of {len(tiles)} (the rest resume from checkpoints); workers {a.workers}', flush=True)")
passline = lineof('if p0_.get("route") is not None and p0_.get("ok_usable") and not counter62:')
stopline = lineof('g = {}')
rampbody = textwrap.dedent(source[source.index('            Fl_, reg_ = pass_ramp_floor(r_, route_seeds=seeds62)'):source.index('            p1_, _ = pass_route_proof(z, r_)')])
final = np.load(saved / 'lp_lem.npy', mmap_mode='r')
rows, pending, pass_preview, crops = [], {}, [], {}
bedline = lineof('zsub_ = zs[sll_]')
bedstop = lineof('plateau_lones = touch.copy()')
started = time.perf_counter()
class Done(Exception): pass
def forbid_write(event, args):
    if event == 'open' and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
        raise RuntimeError('Read-only trace refused write: ' + str(args[0]))
    if event == 'os.mkdir' and not Path(args[0]).exists():
        raise RuntimeError('Read-only trace refused directory creation')
def trace(frame, event, arg):
    if frame.f_code.co_filename != D.__file__ or frame.f_code.co_name not in ('main', 'lone_fit'):
        return None
    loc = frame.f_locals
    if frame.f_code.co_name == 'lone_fit': loc = dict(frame.f_back.f_locals, **loc)
    if frame.f_code.co_name == 'main' and event == 'line':
        if time.perf_counter() - started > 1200: raise RuntimeError('20 minute trace limit')
        if bed_mode and frame.f_lineno == bedline:
            sl, m = loc['sll_'], loc['mm_']; zr = loc['zr_']; bg = loc['bg_']
            sy, sx = np.unravel_index(np.argmax(np.where(m,zr,-np.inf)),m.shape)
            shift = loc['source_feature_shift']; shift = np.zeros(m.shape) if shift is None else shift[sl]
            target = loc['ltgt'][sl]; initial = loc['zs0'][sl]; ceiling = loc['ceil'][sl]
            # Diagnostic only: original record relief placed on the driver's actual local bed.
            carried = bg + np.maximum(zr-loc['rb_'],0.)
            bounded = np.minimum(loc['cone_'],ceiling-1.-loc['rough_budget60'][sl])
            row = dict(lone=int(loc['li_']),finding=int(loc['li_']) in ids,px=int(m.sum()),
                source_yx=[int(sl[0].start+sy),int(sl[1].start+sx)],
                reference_core=float(zr[sy,sx]),reference_edge_median=float(loc['rb_']),
                core_initial=float(initial[sy,sx]),core_bed=float(bg[sy,sx]),
                core_target=float(target[sy,sx]),target_minmax=[float(target[m].min()),float(target[m].max())],
                core_source_carry=float(shift[sy,sx]),carry_minmax=[float(shift[m].min()),float(shift[m].max())],
                core_old_cone=float(loc['cone_'][sy,sx]),core_bounded_cone=float(bounded[sy,sx]),
                core_relief_carried=float(carried[sy,sx]),
                exceeds_current_ceiling_px=int(np.count_nonzero(m & (carried>ceiling))),
                above_planetary_cap_px=int(np.count_nonzero(m & (carried>8424.))),
                bbox=[sl[0].start,sl[1].start,sl[0].stop,sl[1].stop])
            rows.append(row)
        if bed_mode and frame.f_lineno == bedstop:
            assert len(rows)>0
            raise Done()
        if frame.f_lineno == growline:
            assert not loc['todo'], 'Trace refuses any erosion recompute'
        if frame.f_lineno == passline and loc['r_']['id'] == 16:
            ns = dict(frame.f_globals, **loc); bs = loc['r_']['bs']
            keep = [loc[k][bs].copy() for k in ('z', 'ceil', 'ps_ramp')]
            rr = loc['r_']; _, path = D.pass_route_proof(loc['z'], rr)
            py = np.array(path['y']) - bs[0].start; px = np.array(path['x']) - bs[1].start
            pz = keep[0][py, px].astype(float); k = int(np.argmax(pz))
            monotone = np.r_[np.maximum.accumulate(pz[:k+1]), np.maximum.accumulate(pz[k:][::-1])[::-1][1:]]
            seeds = rr['crest'].copy(); heights = rr['Hc'].copy(); seeds[py,px] = True; heights[py,px] = monotone
            floor, region = D.pass_ramp_floor(dict(rr, crest=seeds, Hc=heights))
            ns['seeds62'] = None; ns['pass_ramp_floor'] = lambda r, **kw: (floor, region)
            exec(rampbody, ns)
            proof, _ = D.pass_route_proof(loc['z'], loc['r_'])
            pass_preview.append(dict(before=loc['p0_'], after=proof, changed_px=int(ns['md_'].sum())))
            crops.update(p16_before=keep[0], p16_after=loc['z'][bs].copy(), p16_source=loc['z_rec'][bs].copy(), p16_box=np.array([bs[0].start,bs[1].start,bs[0].stop,bs[1].stop]))
            for k, value in zip(('z', 'ceil', 'ps_ramp'), keep): loc[k][bs] = value
        if frame.f_lineno == stopline:
            assert np.array_equal(loc['z'], final), 'Baseline final array differs'
            raise Done()
    if frame.f_code.co_name == 'lone_fit' and loc['i'] in ids:
        i, sl, m = loc['i'], loc['sll'], loc['m']
        if event == 'call': pending[i] = loc['zz'][sl].copy()
        if event == 'return':
            pre = pending.pop(i); old = loc['zz'][sl].copy()
            sy, sx = np.unravel_index(np.argmax(np.where(m, loc['z_rec'][sl], -np.inf)), m.shape)
            ry, rx = np.unravel_index(np.argmax(np.where(m, pre, -np.inf)), m.shape)
            target = float(loc['ltgt'][sl][ry, rx]); fit = frame.f_back.f_locals['lone_fit']
            loc['zz'][sl] = pre
            fit(i, sl, m, target)
            candidate = np.minimum(loc['zz'][sl], loc['ceil'][sl])
            cy, cx = np.unravel_index(np.argmax(np.where(m, candidate, -np.inf)), m.shape)
            if i in (18,70):
                box=(max(0,sl[0].start-40),max(0,sl[1].start-40),min(final.shape[0],sl[0].stop+40),min(final.shape[1],sl[1].stop+40)); ss=(slice(box[0],box[2]),slice(box[1],box[3]))
                cb=final[ss].copy(); inner=(slice(sl[0].start-box[0],sl[0].stop-box[0]),slice(sl[1].start-box[1],sl[1].stop-box[1])); cb[inner][m & loc['dom'][sl]]=candidate[m & loc['dom'][sl]]
                crops.update({f'l{i}_before':final[ss].copy(),f'l{i}_after':cb,f'l{i}_source':loc['z_rec'][ss].copy(),f'l{i}_box':np.array(box)})
            rows.append(dict(lone=i, plateau=loc['plat_'], original_target=loc['top'], fit_target=target,
                source_yx=[int(sl[0].start+sy),int(sl[1].start+sx)], candidate_yx=[int(sl[0].start+cy),int(sl[1].start+cx)],
                candidate_height=float(candidate[cy,cx]), candidate_local_target=float(loc['ltgt'][sl][cy,cx]),
                original_source_height=float(loc['z_rec'][sl][sy,sx]), model_core_source_height=float(loc['z_rec'][sl][ry,rx]),
                model_core_yx=[int(sl[0].start+ry),int(sl[1].start+rx)], target_mode='prefit_model_core_local',
                prefit_source_height=float(pre[sy,sx]), prefit_max=float(pre[m].max()),
                baseline_clipped_mae=float(np.abs(np.minimum(old,loc['ceil'][sl])[m]-final[sl][m]).mean())))
            loc['zz'][sl] = old
    return trace
sys.addaudithook(forbid_write)
log = io.StringIO()
try:
    with contextlib.redirect_stdout(log):
        sys.settrace(trace)
        D.main()
except Done:
    sys.settrace(None)
    if bed_mode:
        result = dict(status='READ_ONLY_PREPARATION_TRACE_NO_GROWTH_NO_ADOPTION',driver_sha256=hashlib.sha256(Path(D.__file__).read_bytes()).hexdigest(),seconds=time.perf_counter()-started,rows=rows)
        if receipt is not None:
            json.dump(result, receipt, indent=2); receipt.flush(); os.fsync(receipt.fileno())
        else:
            print(json.dumps(result))
    else:
        packed=io.BytesIO(); np.savez_compressed(packed,**crops)
        print(json.dumps(dict(baseline_bit_exact=True, driver=Path(D.__file__).name, seconds=time.perf_counter()-started, rows=rows, pass_preview=pass_preview, preview_npz_base64=base64.b64encode(packed.getvalue()).decode('ascii'))))
finally:
    sys.settrace(None)
    if receipt is not None: receipt.close()
