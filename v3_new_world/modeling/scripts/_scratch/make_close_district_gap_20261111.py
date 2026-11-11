"""Advance the existing atomic close recipe for the bounded follow-up round.
REUSE: close_district_alternatives_20261111.py, unchanged accounting operations.
Guards, evidence generations, work record and result wording advance together.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
s=(P/'close_district_alternatives_20261111.py').read_text(encoding='utf-8')
replacements={
 'All collection jobs are closed;':'All Codex-owned collection jobs are closed; the author-controlled DEMNAS ArcGIS job is not reconciled here;',
 'guard checkpoint 529':'guard checkpoint 554',
 "len(j['owners'])==529":"len(j['owners'])==554",
 "cl['owned_seconds_remaining']==3343.65":"cl['owned_seconds_remaining']==1277.86",
 'district_snapshot_r5_20261111':'district_snapshot_r6_20261111',
 'district_final_readback_r3_20261111':'district_final_readback_r4_20261111',
 'district_contract_tests_r2_20261111':'district_gap_contracts_20261111',
 'district_alternatives_checkpoint_20261111':'district_gap_checkpoint_20261111',
 'DISTRICT_ALTERNATIVE_SOURCES_2026-11-11.md':'DISTRICT_GAP_FOLLOWUP_2026-11-11.md',
 'alternate-source collection checkpoint':'district gap follow-up checkpoint',
 "b'section 21 is current',b'section 22 is current'":"b'section 22 is current',b'section 23 is current'",
 '## 22. Alternate-source acquisition, 11 November':'## 23. District gap follow-up, 11 November',
 'ALTERNATE_SOURCES_RETAINED_ACCESS_AND_QUALIFICATION_GAPS_REMAIN':'TAHITI_RETAINED_TROPICAL_AND_QUALIFICATION_GAPS_REMAIN',
 'district-alternative-source-checkpoint':'district-gap-followup-checkpoint',
 'seven additional approved source windows, including Haiti, Grande Terre and England':'one additional approved Tahiti window and documented remaining source-access gaps',
 'close_district_alternatives_20261111.py\']:files.update':'close_district_gap_20261111.py\',\'make_district_gap_checkpoint_20261111.py\',\'make_close_district_gap_20261111.py\']:files.update'
}
for old,new in replacements.items():
    assert old in s,old
    s=s.replace(old,new)
needle='files.add(record);prior=set()'
assert needle in s
s=s.replace(needle,"files.update((R/'ChatGPT/world_model/.local/demnas_arcgis_tool_review_20261111').glob('*.zip'))\n"+needle)
with (P/'close_district_gap_20261111.py').open('x',encoding='utf-8',newline='\n') as f:f.write(s)
