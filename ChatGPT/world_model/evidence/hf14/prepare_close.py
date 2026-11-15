"""Specialize the established documentation/evidence closure, preserving history."""
from pathlib import Path
D=Path(__file__).resolve().parent;s=(D.parent/'er14/close_round.py').read_text(encoding='utf-8')
changes={'.erclose.tmp':'.hfclose.tmp',"len(ledger['owners'])==1194":"len(ledger['owners'])==1198",'358720128':'350414367',
    "checks_r1/out/IDENTITY.json":"checks_r2/out/IDENTITY.json",'codex_original_error_path_tests':'codex_handoff_document_checks','len(owners)==4':'len(owners)==2',
    'ORIGINAL_ERROR_PATH_PROPOSALS_REFUSED_BEFORE_HEIGHT_FITTING':'CURRENT_HANDOFF_README_AND_PROMPTS_REFRESHED',
    '20261114_er14_local.json':'20261114_hf14_local.json','ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md':'HANDOFF_AND_PROMPT_REFRESH_2026-11-14.md',
    'owners_reconciled=4,retained_failed_owners=0':'owners_reconciled=2,retained_failed_owners=1',
    'Four successful owned jobs charged':'Two documentation-check jobs, including one retained checker failure, charged',
    "ledger['original_error_path_selection_20261114']":"ledger['handoff_prompt_refresh_20261114']",
    'retained_failed_owners=0':'retained_failed_owners=1','experimental evidence changes only':'documentation and evidence changes only'}
for x,y in changes.items():assert x in s,x;s=s.replace(x,y)
start=s.index("assert sha(D/'verify_r1/out/VERIFY.json')");end=s.index('assert set(expected)',start)
s=s[:start]+"""assert identity['checked_local_links']==156 and identity['physical_prompt_historical_bytes_preserved']
for row in identity['documents']:assert sha(R/row['path'])==row['sha256'],row['path']
expected={'checks_r1':1,'checks_r2':0}
"""+s[end:]
start=s.index('next_work=');end=s.index('attestation_path=',start)
s=s[:start]+"""next_work=('Follow CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md and the current coding prompt. Resume er14 bound-source diagnosis, preserving both original stage errors, controls, physical limits and morphology ranges. '
    'Trace lower and upper propagation before bounded path alternatives. No weights on excluded trees or new terrain/layout. Standing 600-second intended-short-test authority remains.')
"""+s[end:]
start=s.index('receipts=');end=s.index('receipts +=',start)
s=s[:start]+"""receipts=[old_attestation_path,inputs_path,D/'checks_r2/out/IDENTITY.json',D/'checks_r1/out/FAILURE.txt',D/'EDIT_RECEIPT.json']
"""+s[end:]
start=s.index('    limits_of_claim=');end=s.index('\nrecord=',start)
s=s[:start]+"""    limits_of_claim='Documentation-only refresh. 156 local and publication-availability links, historical byte preservation and er14 facts verify. First checker failure retained: an uncommitted historical working prompt had no HEAD blob; corrected link uses tracked author source. All 10956 software identities/file set preserve the 443-test zero-skip pass. No fresh suite, numerical experiment, formal audit, production change or terrain acceptance.')"""+s[end:]
start=s.index('pointer=');end=s.index('docs=',start)
s=s[:start]+"""pointer=('**14 November - current production handoff, README and prompts consolidated.** '
    'Start with [CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md](CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md), the 14 November coding master prompt and recurring audit v4. README now separates verified engineering, failed terrain and the shortest viable sequence: fixture repair, integrated proof, one authorized real inland comparison, required banks/classes and tile mechanics, final coast/marine, plate acceptance and later hydrology/climate refinement. '
    'Original errors, controls, physical limits, morphology, eleven-bank hold and P1f timing remain. The 600-second intended-short-test policy and local attestations supersede old small-time/hosted-CI instructions. '
    '156 local/publication links, preserved history and all 10956 software identities/file set verify; 443 tests/zero skips carry, not rerun. A retained checker failure identified an uncommitted old working prompt; the new reference uses its tracked author-source copy. '
    f'Two document-check owners charge {owned:.6f} test seconds; ordinary non-test balance stays 0.83 seconds. No new numerical experiment, terrain, layout, source, audit schedule or authority. '
    'Next numerical task remains er14 bound-source diagnosis. Record: ChatGPT/world_model/HANDOFF_AND_PROMPT_REFRESH_2026-11-14.md.')
"""+s[end:]
start=s.index('edits[index]=');end=s.index('tail=original[',start)
s=s[:start]+"""edits[index]=raw.replace(line,b'Current evidence: [14 November hf14 carried local pass](20261114_hf14_local.json), 443 tests with zero skips under all 10956 unchanged software identities and complete file set. Documentation links, historical preservation and er14 facts verify after one retained checker correction. No fresh full suite, numerical experiment or production change.',1)
"""+s[end:]
s=s.replace("'The reasoning reviewer used no tools; zero tool usage is recorded in ADVISORY_RECEIPT.json'","'No advisory agent or numerical execution was used; ADVISORY_RECEIPT.json records zero advisory tool usage'")
s=s.replace("design_reviewer_tool_calls=0","design_reviewer_tool_calls=0")
needle="tail_code=compile(tail,str(prior)+':reused_accounting_tail','exec')"
insert="""tail=tail.replace("paths={p for p in D.rglob('*') if p.is_file()}|{record,attestation_path}|{R/rel for rel in docs+extra}",
    "paths={p for p in D.rglob('*') if p.is_file()}|{record,attestation_path}|{R/rel for rel in docs+extra}|{R/row['path'] for row in identity['documents']}")
"""
assert needle in s;s=s.replace(needle,insert+needle)
s=s.replace('This script specializes those established records for four successful jobs.','This script specializes those established records for two document checks, one retained failure.')
with (D/'close_round.py').open('x',encoding='utf-8',newline='\n') as f:f.write(s)
