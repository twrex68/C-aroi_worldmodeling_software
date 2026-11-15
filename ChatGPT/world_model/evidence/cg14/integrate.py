"""Byte-preserving integration of the tested generic ceiling proposal."""
from pathlib import Path
import difflib
R=Path(__file__).resolve().parents[4]
def preserve_endings(raw,text):
    old=raw.decode().splitlines(keepends=True);new=text.splitlines(keepends=True)
    out=[]
    for op,a,b,c,d in difflib.SequenceMatcher(None,[v.rstrip('\r\n') for v in old],[v.rstrip('\r\n') for v in new],autojunk=False).get_opcodes():
        out.extend(old[a:b] if op=='equal' else new[c:d])
    return ''.join(out).encode()
p=R/'ChatGPT/world_model/drainage_contracts.py'
raw=p.read_bytes();crlf=raw.count(b'\r\n');text=raw.decode().replace('\r\n','\n')
def replace(old,new,count=1):
    global text
    assert text.count(old)==count,(old,text.count(old))
    text=text.replace(old,new)
replace('    return rounded\n\n\n@njit(cache=True)\ndef _inward_down', '''    # The float64 sum can itself round away a sub-ULP part of drop.
    # Judge the represented difference, not only the rounded sum.
    if np.float64(rounded) - np.float64(value) < drop:
        rounded = np.nextafter(rounded, np.float32(np.inf))
    return rounded


@njit(cache=True)
def _inward_down''')
replace('    return rounded\n\n\n@njit(cache=True)\ndef _close_witness_intervals', '''    if np.float64(value) - np.float64(rounded) < drop:
        rounded = np.nextafter(rounded, np.float32(-np.inf))
    return rounded


@njit(cache=True)
def _close_witness_intervals''')
replace('in ("none", "request_floor")','in ("none", "request_floor", "ceiling_guided")')
replace('if path_guidance == "request_floor":','if path_guidance != "none":',2)
replace('    flood levels are not terrain. This option remains component-size only.', '''    flood levels are not terrain. Explicit ceiling_guided additionally caps
    its preference floor by the existing feasible upper witness. This proves
    a new topology can fit inside the original error box, without privileging
    any coordinate, world or baseline direction. Both options are component-only.''')
needle="        _require(float(np.max(abs(result.astype(float)-wish))) <= baseline_error,"
insert='''        if path_guidance == "ceiling_guided":
            # The selected closed upper field H satisfies the retained forest.
            # L <= G=clip(request,L,H) <= H <= U. Therefore [G,U] contains
            # a feasible witness, and a complete flood must exist. Close its
            # new forest against the ORIGINAL [L,U], not the preference G.
            # Peak named arrays include retained proposal and L2 workspace:
            # conservative extra allowance 512N+2048, native workspace excluded.
            guidance['guidance_additional_named_bytes_bound'] = 512*z.size+2048
            guidance['ceiling_guidance_attempted'] = False
            if not guidance['guidance_pointwise_squared_error_bound_attained']:
                edge = receiver >= 0
                _require(np.all(hi >= open_lo) and np.all(hi <= open_hi)
                         and np.array_equal(hi[locked.ravel()], z.ravel()[locked.ravel()])
                         and np.all(hi[edge].astype(float)-hi[receiver[edge]] >= drops[edge]),
                         'Ceiling guidance requires a feasible retained upper witness')
                preference = np.minimum(np.maximum(wish, open_lo), hi)
                proposal = flood(preference, open_hi)
                _require(len(proposal[2]) == z.size and np.isfinite(proposal[0]).all(),
                         'Ceiling-guided feasible topology lost')
                _, pr, po, pd = proposal
                pl, ph = _close_witness_intervals(open_lo, open_hi, pr, po, pd)
                _require(np.all(pl <= ph), 'Ceiling-guided original intervals conflict')
                fitted, pooled = _least_squares_forest(wish, pl, ph, pr, po, pd)
                projected = _select_witness(np.clip(fitted, pl, ph).astype(np.float32), pl, ph, pr, po, pd)
                prior_sse = float(np.sum((result.astype(float)-wish)**2))
                prior_error = float(np.max(abs(result.astype(float)-wish)))
                proposed_sse = float(np.sum((projected.astype(float)-wish)**2))
                proposed_error = float(np.max(abs(projected.astype(float)-wish)))
                accepted = proposed_sse < prior_sse and proposed_error <= prior_error
                guidance.update(ceiling_guidance_attempted=True, ceiling_guidance_accepted=accepted,
                    ceiling_prior_sse=prior_sse, ceiling_proposed_sse=proposed_sse,
                    ceiling_prior_maximum_error_m=prior_error,
                    ceiling_proposed_maximum_error_m=proposed_error,
                    ceiling_complete_cells=int(len(po)), ceiling_conflicts=0)
                if accepted:
                    # Retain the first proposal's rejection under an unambiguous
                    # historical name; it is not a rejection of this selection.
                    for key in ('guidance_rejection', 'guidance_conflicting_cells'):
                        if key in guidance:
                            guidance['request_floor_'+key] = guidance.pop(key)
                    result, lo, hi, receiver, order, drops = projected, pl, ph, pr, po, pd
                    guidance['guidance_selected'] = 'ceiling_guided_topology'
                    selection_report.update(selection_continuous_blocks_pooled=int(pooled),
                        selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-fitted))))
'''
replace(needle,insert+needle)
p.write_bytes(preserve_endings(raw,text))
p=R/'ChatGPT/world_model/district_carver.py';raw=p.read_bytes();text=raw.decode().replace('\r\n','\n')
replace("GUIDED_CODE_PATHS = L2_BOUNDED_CODE_PATHS + (\n    'v3_new_world/modeling/scripts/l3_plains_stage_v146.py',)","GUIDED_CODE_PATHS = L2_BOUNDED_CODE_PATHS + (\n    'v3_new_world/modeling/scripts/l3_plains_stage_v146.py',)\nCEILING_GUIDED_CODE_PATHS = GUIDED_CODE_PATHS + (\n    'v3_new_world/modeling/scripts/l3_plains_stage_v147.py',)")
replace("    guided=p.get('connectivity',{}).get('method')=='request_guided_witness'", "    ceiling_guided=p.get('connectivity',{}).get('method')=='ceiling_guided_witness'\n    guided=ceiling_guided or p.get('connectivity',{}).get('method')=='request_guided_witness'")
replace("'request_guided_witness')","'request_guided_witness','ceiling_guided_witness')",4)
replace('set(GUIDED_CODE_PATHS if guided else','set(CEILING_GUIDED_CODE_PATHS if ceiling_guided else GUIDED_CODE_PATHS if guided else')
replace('        if guided:import l3_plains_stage_v146 as metric_plains','        if ceiling_guided:import l3_plains_stage_v147 as metric_plains\n        elif guided:import l3_plains_stage_v146 as metric_plains')
p.write_bytes(preserve_endings(raw,text))
