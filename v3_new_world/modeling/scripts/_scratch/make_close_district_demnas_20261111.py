"""Advance the guarded close recipe and conservatively inventory external data.
REUSE: close_district_gap_20261111.py; same owner charging and atomic writes.
The external GDB existed before inspection, so its new fraction is unknown.
"""
from pathlib import Path
P=Path(__file__).resolve().parent;s=(P/'close_district_gap_20261111.py').read_text(encoding='utf-8')
changes={
 'guard checkpoint 554':'guard checkpoint 568',
 "len(j['owners'])==554":"len(j['owners'])==568",
 "cl['owned_seconds_remaining']==1277.86":"cl['owned_seconds_remaining']==884.26",
 'district_snapshot_r6_20261111':'district_snapshot_r7_20261111',
 'district_final_readback_r4_20261111':'district_final_readback_r5_20261111',
 'district_gap_contracts_20261111':'district_demnas_contracts_20261111',
 'district_gap_checkpoint_20261111':'district_demnas_checkpoint_20261111',
 'DISTRICT_GAP_FOLLOWUP_2026-11-11.md':'DISTRICT_ALPINE_CONTINUATION_2026-11-11.md',
 'district gap follow-up checkpoint':'DEMNAS recovery checkpoint',
 'All Codex-owned collection jobs are closed; the author-controlled DEMNAS ArcGIS job is not reconciled here;':'All Codex-owned jobs are closed; recovered DEMNAS storage is conservatively charged, while author-run execution time remains unknown;',
 "b'section 22 is current',b'section 23 is current'":"b'section 23 is current',b'section 24 is current'",
 '## 23. District gap follow-up, 11 November':'## 24. DEMNAS recovery, 11 November',
 'TAHITI_RETAINED_TROPICAL_AND_QUALIFICATION_GAPS_REMAIN':'DEMNAS_PARTIAL_RECOVERED_ALL_BANKS_HAVE_RAW_MATERIAL',
 'district-gap-followup-checkpoint':'district-demnas-recovery-checkpoint',
 'one additional approved Tahiti window and documented remaining source-access gaps':'recovered partial Mamberamo data, independently verified empty tiles and raw material in all approved banks',
 "'close_district_gap_20261111.py','make_district_demnas_checkpoint_20261111.py','make_close_district_gap_20261111.py'":"'close_district_demnas_20261111.py','make_district_demnas_checkpoint_20261111.py','make_close_district_demnas_20261111.py'",
 'newly retained bytes including this checkpoint':'newly inventoried bytes including the conservative external geodatabase charge and this checkpoint'
}
for old,new in changes.items():
 assert old in s,old
 s=s.replace(old,new)
needle='files.add(record);prior=set()'
insert="""q=read(B/'district_demnas_recovery_20261111/out/papua_mamberamo_hills.READBACK.json')
external=q['source_inventory'];external_bytes=sum(m['bytes'] for m in external)
for m in external:
 p=Path(m['path']);assert p.stat().st_size==m['bytes'] and sha(p)==m['sha256'];files.add(p)
"""
assert needle in s;s=s.replace(needle,insert+needle)
needle="active_owners_uncharged=[])\nfor _ in range(12):"
assert needle in s;s=s.replace(needle,"active_owners_uncharged=[],external_first_inventory_bytes=external_bytes,external_new_fraction_known=False,external_execution_seconds_known=False,external_charge_basis='Conservative full non-lock GDB inventory; pre-existing portion unknown, not a measured creation total.')\nfor _ in range(12):")
needle="active_owners_uncharged=[],layouts_remaining=3,all_banks_complete=False)"
assert needle in s;s=s.replace(needle,"active_owners_uncharged=[],layouts_remaining=3,all_banks_complete=False,external_first_inventory_bytes=external_bytes,external_new_fraction_known=False,external_execution_seconds_known=False)")
needle="j['new_cycle_payload_bytes']+=charge"
assert needle in s;s=s.replace(needle,"assert used<=650 and charge-external_bytes<=300_000_000, 'Round reservation exceeded'\n"+needle)
needle="ret['new_payload_bytes_since_audit']+=charge"
assert needle in s;s=s.replace(needle,"ret.setdefault('conservative_external_inventory_notes',[]).append(dict(inventory=str(ip),bytes=external_bytes,new_fraction_known=False,reason='First inspection after author-controlled DEMNAS download and crash; unknown pre-existing GDB fraction conservatively charged.'))\n"+needle)
with (P/'close_district_demnas_20261111.py').open('x',encoding='utf-8',newline='\n') as f:f.write(s)
