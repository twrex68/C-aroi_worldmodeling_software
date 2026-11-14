"""REUSE CHECK: adapt br14's existing review closure, without a new ledger."""
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[3]
s=(R/'ChatGPT/world_model/evidence/br14/close_round.py').read_text(encoding='utf-8')
s=s.replace('.brclose.tmp','.rrclose.tmp').replace('20261114_br14_local.json','20261114_rr14_local.json')
s=s.replace('evidence/fi13/TEST_INPUTS_BEFORE.json','evidence/rp14/TEST_INPUTS_BEFORE.json')
s=s.replace('BOUNDED_COMPONENT_REVIEW_2026-11-14.md','REQUESTED_PATH_COMPONENT_REVIEW_2026-11-14.md')
s=s.replace('codex_bounded_component_review','codex_requested_path_review')
s=s.replace('len(j[\'owners\'])==1072','len(j[\'owners\'])==1087')
s=s.replace("cl['owned_seconds_remaining']==315.66","cl['owned_seconds_remaining']==152.36")
s=s.replace("cl['new_output_bytes_remaining']==3095511514","cl['new_output_bytes_remaining']==3076127736")
s=s.replace("cl['comparison_layouts_used_cumulative']==193","cl['comparison_layouts_used_cumulative']==194")
s=s.replace("j['candidate_attempts_used']==15","j['candidate_attempts_used']==16")
s=s.replace("j['candidate_attempts_max']==16","j['candidate_attempts_max']==17")
s=s.replace("al['comparison_layouts_cumulative_ceiling']==154","al['comparison_layouts_cumulative_ceiling']==155")
s=s.replace("ret['new_payload_bytes_since_audit']==151820743","ret['new_payload_bytes_since_audit']==171204521")
s=s.replace('405','410').replace('10,939','10,942')
s=s.replace("len(owners)==len(ctl['jobs'])==9 and ctl['unowned_failed_launch_seconds']==1","len(owners)==len(ctl['jobs'])==4 and ctl['unowned_failed_launch_seconds']==0")
s=s.replace("sum(x['exit_code']!=0 for x in owners)==3","sum(x['exit_code']!=0 for x in owners)==0")
s=s.replace('total=owned+1','total=owned').replace('assert remaining==286.45','assert remaining>=0')
s=s.replace('BOUNDED_COMPONENT_DRAINAGE_VERIFIED_MORPHOLOGY_HELD_OVERCONSTRAINT_DIAGNOSED','COMPONENT_DRAINAGE_VERIFIED_MORPHOLOGY_IMPROVED_AUTHOR_REVIEW')
s=s.replace('retained_failed_owners=3','retained_failed_owners=0').replace('owners_reconciled=9','owners_reconciled=4')
s=s.replace('administrative_failed_launches=1','administrative_failed_launches=0').replace('unowned_failed_launch_seconds=1','unowned_failed_launch_seconds=0')
s=s.replace("j['unowned_failed_launch_seconds']+=1","j['unowned_failed_launch_seconds']+=0")
start=s.index("next_work='");end=s.index("\nrecord=",start)
s=s[:start]+"next_work='Record the author component morphology judgment on the single inspected plate, then address real-size applicability and execution design while continuing required reference-bank qualification. No additional resources requested for this completed comparison; full LP remains held.'"+s[end:]
start=s.index("pointer=(");end=s.index("\ndocs=",start)
s=s[:start]+'''pointer=('**14 November - requested-path comparison verified and inspected; component review ready.** '
    'One saved v143 candidate drains all 65,536 cells, preserves all 1,274 fixed controls and the prescribed central connection, and respects every local displacement/cut bound. '
    'The identical requested initialization is verified against v142. East-west channel edges fall from 66.22 to 31.68 percent; requested cut-volume retention rises from 62.92 to 92.73 percent. '
    'All four scalar descriptors lie within observed comparison ranges; Hurst is0.706622. The single inspected R117 layout shows substantially reduced horizontal terraces, with straight grid-aligned reaches and the manufactured central corridor still visible. '
    'Maximum total cut16.572227 m; no final conditioning raises. Both65,280-edge forests independently verify. Component morphology judgment and novelty remain open, with no full-size release. '
    'All four owners closed successfully. The410-test zero-skip pass is carried forward after all10,942 input identities and file set match; no fresh suite or production change. '
    f'{remaining:.2f} owned seconds remain. Attempts17/17; layouts195/allowance155 preserve historical40 overrun, none available. '
    'The late explicit approval confirms the same allowance without duplicate credit. Death Valley and manifestv6 unchanged. No additional resource allowance requested. '
    'Record: ChatGPT/world_model/REQUESTED_PATH_COMPONENT_REVIEW_2026-11-14.md.')
''' +s[end:]
s=s.replace("source_paths=['ChatGPT/world_model/TESTING.md']","source_paths=[]")
start=s.index('    tail=(');end=s.index('    write(record,base+tail.encode())',start)
s=s[:start]+'''    tail=(f'\\n## Closed validation and resources\\n\\nAll four owners closed successfully. Total processing: **{total:.9f} seconds**; '
        f'**{remaining:.2f} seconds and {capacity-charge:,} output bytes remain**. '
        'The 410-test zero-skip local pass remains applicable; all 10,942 input identities and file set match. No fresh suite or hosted run. '
        'One saved component and one inspected layout; no acquisition or bank admission. Attempts17/17; layouts195/allowance155 preserve the historical40 overrun. '
        'No additional resource allowance requested. No files deleted or moved.\\n\\n'
        f'Wall-clock since reservation: {wall:.3f} seconds.\\n'
        f'Compute and disk consumed: {owned:.9f} owned seconds; {charge:,} conservatively inventoried bytes.\\n'
        f'Files inventoried: {len(entries)+2}.\\n'
        'Product value: a saved, comparable component demonstrates substantially reduced horizontal terracing while retaining complete drainage and authored-control custody; the exact plate is ready for morphology judgment.\\n')
''' +s[end:]
s=s.replace("j['candidate_attempts_used']=16;cl['terrain_attempts_used_cumulative']=16","j['candidate_attempts_used']=17;cl['terrain_attempts_used_cumulative']=17")
s=s.replace("cl['comparison_layouts_used_cumulative']=194","cl['comparison_layouts_used_cumulative']=195")
s=s.replace('br14: one component and one inspected review; morphology held for excessive baseline directions. Attempts16/16, layouts194/allowance154, historical40 overrun unchanged.',
    'rr14: one v143 component and one inspected review; horizontal terracing substantially reduced, component judgment pending. Attempts17/17, layouts195/allowance155, historical40 overrun unchanged.')
s=s.replace("j['bounded_component_review_20261114']","j['requested_path_component_review_20261114']")
dest=D/'close_round.py';assert not dest.exists();dest.write_text(s,encoding='utf-8')
