"""Adapt the established evidence-only closure; do not rewrite prior records."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D.parent/'hg14/close_round.py').read_text(encoding='utf-8')
replacements={
    '.hgclose.tmp':'.sfclose.tmp',
    "len(ledger['owners'])==1176":"len(ledger['owners'])==1183",
    "balance['new_output_bytes_remaining']==485189878":"balance['new_output_bytes_remaining']==440605403",
    "D/'checks_r2/out/IDENTITY.json'":"D/'checks_r1/out/IDENTITY.json'",
    "assert sha(D/'verify_r1/out/VERIFY.json')==identity['fields_verification_sha256']\nassert sha(D/'verify_r2/out/VERIFY.json')==identity['constraints_verification_sha256']\nassert sha(D/'checks_r2/out/FEASIBILITY.npz')==identity['feasibility_sha256']\nassert identity['diagnostic_feasibility_cases']['required_physical_and_historical_error']['unreachable_cells']==3034":
    "assert sha(D/'verify_r2/out/VERIFY.json')==identity['verification_sha256']\nassert sha(D/'verify_r2/out/SEGMENT_COMPACT.json')==identity['segment_compact_sha256']\nassert sha(D/'checks_r1/out/TRANSFER.npz')==identity['transfer_sha256']\nassert identity['corners_checked']==240 and len(identity['generic_cases'])==30",
    "expected={'probe_r1':0,'probe_r2':1,'focused_r1':124,'verify_r1':0,'verify_r2':0,'checks_r1':1,'checks_r2':0}":
    "expected={'focused_r1':0,'probe_r1':124,'probe_r2':0,'verify_r1':1,'verify_r2':0,'checks_r1':0}",
    "source='codex_drainage_headroom_guidance_tests'":"source='codex_shared_stage_feasibility_tests'",
    "len(owners)==7":"len(owners)==6",
    "HEADROOM_GUIDANCE_HELD_ORIGINAL_REFERENCE_AND_DOWNSTREAM_FEASIBILITY":"SHARED_FEASIBILITY_PRESERVED_RETAINED_TOPOLOGIES_DO_NOT_REPAIR_MORPHOLOGY",
    "20261114_hg14_local.json":"20261114_sf14_local.json",
    "DRAINAGE_HEADROOM_GUIDANCE_2026-11-14.md":"SHARED_DRAINAGE_FEASIBILITY_2026-11-14.md",
    "owners_reconciled=7,retained_failed_owners=3":"owners_reconciled=6,retained_failed_owners=2",
    "Seven owned jobs, including three retained failed owners, charged":"Six owned jobs, including two retained failed owners, charged",
    "ledger['drainage_headroom_guidance_20261114']":"ledger['shared_stage_feasibility_20261114']",
    "retained_failed_owners=3":"retained_failed_owners=2",
}
for before,after in replacements.items():
    assert before in s,before;s=s.replace(before,after)
start=s.index('next_work=');end=s.index('attestation_path=',start)
s=s[:start]+"""next_work=('Test joint initialization/final drainage topology under the original reference, controls, physical limits and unchanged fidelity/morphology gates. '
    'The retained-tree segment and corridor cannot improve this fixture; no further blend tuning or stricter retained-tree boxes. '
    'Require changed permissible topology, complete drainage, original maximum-error caps, no worse original squared errors and original morphology ranges before any real attempt. Standing 600-second short-test authority applies.')
"""+s[end:]
start=s.index('receipts=');end=s.index('receipts +=',start)
s=s[:start]+"""receipts=[old_attestation_path,inputs_path,D/'checks_r1/out/IDENTITY.json',D/'focused_r1/out/REPORT.json',
    D/'verify_r2/out/SEGMENT_COMPACT.json',D/'probe_r2/out/REPORT.json',D/'verify_r2/out/VERIFY.json',D/'verify_r1/out/FAILURE.txt']
"""+s[end:]
start=s.index("    limits_of_claim=");end=s.index("\nrecord=",start)
s=s[:start]+"""    limits_of_claim='443-test cg14 pass carried, not rerun. Complete 3034-cell obstruction, four Bellman certificates and all 7004 boundary crossings checked. Shared corridor preserves original caps and controls but reproduces old terrain. Six segment cases and 30 corridor cases/240 corners pass. No production adoption, real terrain or layout.')"""+s[end:]
start=s.index('pointer=');end=s.index('docs=',start)
s=s[:start]+"""pointer=('**14 November - shared drainage feasibility preserves the old terrain; joint topology remains open.** '
    'All 3034 blocked cells are editable and form 139 groups. Independent checks cover all 7004 boundary crossings: 6400 historical-reference ceilings and 604 cut-only physical ceilings. '
    'Two-by-two all-path checks separate changed cut intervals from changed origin-dependent drops. A shared-witness segment permits zero movement; 49588 constraints bind. '
    'The generic local corridor has 46885 nonzero-width cells but selects the original initializer and final heights exactly. Twenty fields match history; two updated initial bounds match the certified corridor. '
    'Both original error caps, squared errors, controls and physical limits stay exact. Median slope, relief and Hurst still fail; no production adoption. '
    'Six segment cases and 30 corridor cases with all 240 corners verify. The 443-test zero-skip pass carries under all 10956 identities/file set. '
    f'Six owners include two retained failures and charge {owned:.6f} actual test seconds under standing 600-second authority. Ordinary non-test balance stays 0.83 seconds. '
    'No new terrain/layout/source; attempts 20/20 and layouts 197/allowance 157 preserve historical 40 overrun. Next: choose initialization and final drainage topology jointly without reference/limit changes or more blend tuning. Full LP held. '
    'Record: ChatGPT/world_model/SHARED_DRAINAGE_FEASIBILITY_2026-11-14.md.')
"""+s[end:]
start=s.index('edits[index]=');end=s.index("testing=",start)
s=s[:start]+"""edits[index]=raw.replace(line,b'Current evidence: [14 November sf14 carried local pass](20261114_sf14_local.json), 443 tests with zero skips under all 10956 unchanged identities and complete file set. Fresh independent checks diagnose all 3034 blocked cells and verify shared-stage feasibility, but the retained-tree construction reproduces old terrain. No production adoption or fresh full suite.',1)
"""+s[end:]
start=s.index('edits[testing]=');end=s.index('readme=',start)
s=s[:start]+"""edits[testing]=testing.read_bytes()+b'\\n\\nThe sf14 evidence pass verifies four all-path cases and every boundary crossing for the 3034-cell obstruction. Shared-stage interval certificates preserve both original error references and all witness constraints. A zero-direction segment and a local corridor distinguish mechanical feasibility from morphology improvement; the complete fixture remains unchanged. Thirty generic cases check all 240 corridor corners. The 443-test cg14 pass carries under all 10956 source identities/file set. No fresh suite or production adoption. See SHARED_DRAINAGE_FEASIBILITY_2026-11-14.md.\\n'
"""+s[end:]
start=s.index('update=');end=s.index('edits[readme]',start)
s=s[:start]+"""update=('The [shared drainage feasibility tests](ChatGPT/world_model/SHARED_DRAINAGE_FEASIBILITY_2026-11-14.md) explain all 3,034 blocked cells and show that initialization affects both later cut intervals and required edge drops. A generic shared-witness corridor preserves original references, controls and limits, but returns the old terrain exactly. The next repair must choose initialization and carving paths together; keeping the old trees or tuning another blend has not repaired morphology. Production code is unchanged; the 443-test result carries and full LP remains held.').encode()
"""+s[end:]
assert 'hg14' not in s and 'Seven owners' not in s
(D/'close_round.py').write_text(s,encoding='utf-8',newline='\n')
