"""Prepare the established evidence-only closure with current verified facts."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D.parent/'sf14/close_round.py').read_text(encoding='utf-8')
replacements={
    '.sfclose.tmp':'.jtclose.tmp',
    "len(ledger['owners'])==1183":"len(ledger['owners'])==1189",
    "balance['new_output_bytes_remaining']==440605403":"balance['new_output_bytes_remaining']==375009132",
    "assert sha(D/'verify_r2/out/VERIFY.json')==identity['verification_sha256']\nassert sha(D/'verify_r2/out/SEGMENT_COMPACT.json')==identity['segment_compact_sha256']\nassert sha(D/'checks_r1/out/TRANSFER.npz')==identity['transfer_sha256']\nassert identity['corners_checked']==240 and len(identity['generic_cases'])==30":
    "assert sha(D/'verify_r1/out/VERIFY.json')==identity['verification_sha256']\nassert sha(D/'focused_r1/out/TESTS.json')==identity['focused_sha256']\nassert sha(D/'checks_r1/out/LOWER_BOUND.npz')==identity['lower_bound_sha256']\nassert identity['exact_tree_closure'] and identity['final_sse_lower_bound']>identity['old_final_sse']",
    "expected={'focused_r1':0,'probe_r1':124,'probe_r2':0,'verify_r1':1,'verify_r2':0,'checks_r1':0}":
    "expected={'focused_r1':0,'probe_r1':0,'focused_r2':0,'verify_r1':0,'checks_r1':0}",
    "source='codex_shared_stage_feasibility_tests'":"source='codex_joint_drainage_topology_tests'",
    "len(owners)==6":"len(owners)==5",
    "SHARED_FEASIBILITY_PRESERVED_RETAINED_TOPOLOGIES_DO_NOT_REPAIR_MORPHOLOGY":"JOINT_DRAINAGE_MECHANICS_VERIFIED_SELECTED_TREE_FAILS_FINAL_FIDELITY",
    "20261114_sf14_local.json":"20261114_jt14_local.json",
    "SHARED_DRAINAGE_FEASIBILITY_2026-11-14.md":"JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md",
    "owners_reconciled=6,retained_failed_owners=2":"owners_reconciled=5,retained_failed_owners=0",
    "Six owned jobs, including two retained failed owners, charged":"Five successful owned jobs charged",
    "ledger['shared_stage_feasibility_20261114']":"ledger['joint_drainage_topology_20261114']",
    "retained_failed_owners=2":"retained_failed_owners=0",
}
for before,after in replacements.items():
    assert before in s,before;s=s.replace(before,after)
start=s.index('next_work=');end=s.index('attestation_path=',start)
s=s[:start]+"""next_work=('Investigate original per-stage fidelity during joint path selection or coupled separate stage forests, under unchanged references, controls, physical limits and morphology ranges. '
    'No more weight changes on the excluded fixed-incision shared tree. These are proposed investigations, not proved necessary or sufficient repairs. '
    'Require complete drainage, original maximum-error and squared-error gates, and all morphology ranges before any real-attempt proposal. Standing 600-second short-test authority applies.')
"""+s[end:]
start=s.index('receipts=');end=s.index('receipts +=',start)
s=s[:start]+"""receipts=[old_attestation_path,inputs_path,D/'checks_r1/out/IDENTITY.json',D/'focused_r1/out/TESTS.json',
    D/'probe_r1/out/REPORT.json',D/'focused_r2/out/REPORT.json',D/'verify_r1/out/VERIFY.json']
"""+s[end:]
start=s.index("    limits_of_claim=");end=s.index("\nrecord=",start)
s=s[:start]+"""    limits_of_claim='443-test cg14 pass carried, not rerun. 2646 rational checks and all 3000 represented fields in 24 tiny cases pass. Complete paired fixture obeys original controls, limits and maximum errors, but final squared error and morphology fail. Independent closed-tree lower bound certifies the scoped final-SSE exclusion. No production adoption, real terrain or layout.')"""+s[end:]
start=s.index('pointer=');end=s.index('docs=',start)
s=s[:start]+"""pointer=('**14 November - joint drainage construction works mechanically; the selected tree fails final fidelity.** '
    'The fixed-incision experiment chooses a new shared forest, changes 61205 initialization and 66586 final receivers, drains all 177317 cells and preserves 34273 controls, exact incision, physical limits and both original maximum-error caps. '
    'Initial SSE improves to 21.032M from 21.972M, but final SSE rises to 4.203M from 3.590M. Only slope p90 passes original morphology ranges. '
    'Independent closure gives a final-SSE lower bound of 3602119.7769122357, above retained 3589530.4949564757 by 12589.281955759972. Objective weights cannot rescue this fixed-incision shared tree; other paths and incision families are not ruled out. '
    '2646 rational checks, 24 exhaustive tiny cases/3000 fields, complete original-law/raw-route checks and independent lower-bound verification pass. '
    'The 443-test zero-skip result carries under all 10956 identities/file set; no production edit, full-suite rerun or adoption. '
    f'Five successful owners charge {owned:.6f} actual test seconds under standing 600-second authority; ordinary non-test balance remains 0.83 seconds. '
    'No new terrain/layout/source; attempts 20/20, layouts 197/allowance 157 preserve historical 40 overrun. Next proposed test: fidelity-aware joint paths or coupled separate stage forests, with the same references and limits. Full LP held. '
    'Record: ChatGPT/world_model/JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md.')
"""+s[end:]
start=s.index('edits[index]=');end=s.index('testing=',start)
s=s[:start]+"""edits[index]=raw.replace(line,b'Current evidence: [14 November jt14 carried local pass](20261114_jt14_local.json), 443 tests with zero skips under all 10956 unchanged identities and complete file set. Fresh exhaustive and complete-field checks verify joint drainage mechanics; final fidelity and morphology remain held, with an independently certified scoped error lower bound. No production adoption or fresh full suite.',1)
"""+s[end:]
start=s.index('edits[testing]=');end=s.index('readme=',start)
s=s[:start]+"""edits[testing]=testing.read_bytes()+b'\\n\\nThe jt14 fixed-incision joint-path prototype is checked against both original stage edge laws, not just its reduced formula. Exact rational tests and exhaustive represented-height cases verify the reduction. Complete original-reference errors and morphology remain separate acceptance gates; improved combined SSE cannot replace per-stage fidelity. Independent tree closure and a relaxed pointwise error bound exclude the selected tree only, not all joint methods. The unchanged 443-test pass carries under all 10956 identities/file set. No production adoption or fresh suite. See JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md.\\n'
"""+s[end:]
start=s.index('update=');end=s.index('edits[readme]',start)
s=s[:start]+"""update=('The [joint drainage topology experiment](ChatGPT/world_model/JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md) now changes initialization and final paths together while preserving the original controls, physical limits, incision and maximum-error references. It drains the complete analytical fixture, but final squared error worsens and three terrain measures still fail. An independent lower bound excludes this particular shared tree from the old final-error gate, so further weight tuning on it is deferred. Other joint paths or coupled separate forests remain possible investigations. Production code is unchanged; the 443-test result carries and full LP remains held.').encode()
"""+s[end:]
assert 'sf14' not in s and 'Six owners' not in s
(D/'close_round.py').write_text(s,encoding='utf-8',newline='\n')
