"""Reuse the prior checked closure with this round's immutable evidence."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D.parent/'jt14/close_round.py').read_text(encoding='utf-8')
s=s.replace('"""Close the experimental test without adopting its failed terrain recipe."""','"""Close the original-error test through the existing accounting protocol.\n\nREUSE CHECK: jt14/close_round.py supplies evidence binding and doc pointers;\nbf14/close_round.py supplies unchanged atomic writes and accounting tail.\nThis script specializes those established records for four successful jobs.\n"""')
changes={'.jtclose.tmp':'.erclose.tmp','len(ledger[\'owners\'])==1189':"len(ledger['owners'])==1194",'375009132':'358720128',
    'codex_joint_drainage_topology_tests':'codex_original_error_path_tests','len(owners)==5':'len(owners)==4',
    'JOINT_DRAINAGE_MECHANICS_VERIFIED_SELECTED_TREE_FAILS_FINAL_FIDELITY':'ORIGINAL_ERROR_PATH_PROPOSALS_REFUSED_BEFORE_HEIGHT_FITTING',
    '20261114_jt14_local.json':'20261114_er14_local.json','JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md':'ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md',
    'owners_reconciled=5,retained_failed_owners=0':'owners_reconciled=4,retained_failed_owners=0',
    'Five successful owned jobs charged':'Four successful owned jobs charged',"ledger['joint_drainage_topology_20261114']":"ledger['original_error_path_selection_20261114']"}
for x,y in changes.items():assert x in s,x;s=s.replace(x,y)
start=s.index("assert sha(D/'checks_r1/out/LOWER_BOUND.npz')");end=s.index('assert set(expected)',start)
s=s[:start]+"assert identity['no_selected_pair']\nexpected={'focused_r1':0,'probe_r1':0,'verify_r1':0,'checks_r1':0}\n"+s[end:]
start=s.index('next_work=');end=s.index('attestation_path=',start)
s=s[:start]+"""next_work=('Trace selected-tree interval propagation responsible for final-error excess above the all-path bound, then test bounded path exchanges under both original stage errors, controls, physical limits and unchanged morphology ranges. '
    'No weight tuning on the excluded tree. All-path bounds do not exclude every shared forest; separate coupled forests remain an alternative. '
    'Stop variants after the two completed refusals; next intended-short diagnostic remains within standing 600-second authority. No terrain/layout release.')
"""+s[end:]
s=s.replace("D/'probe_r1/out/REPORT.json',D/'focused_r2/out/REPORT.json',D/'verify_r1/out/VERIFY.json'","D/'probe_r1/out/REPORT.json',D/'verify_r1/out/VERIFY.json'")
start=s.index('    limits_of_claim=');end=s.index('\nrecord=',start)
s=s[:start]+"""    limits_of_claim='443-test cg14 pass carried, not rerun. 3000 exhaustive fields, 48 tiny proposals and 24 exact nulls pass. Both large original-error proposals are refused before fitting: conservative route incomplete, guided tree final-SSE lower bound too high. Broader all-path bounds do not exclude other shared forests. No new fixture heights, morphology repair or production adoption.')"""+s[end:]
start=s.index('pointer=');end=s.index('docs=',start)
s=s[:start]+"""pointer=('**14 November - original-error path proposals rejected before new height fitting.** '
    'The pointwise nonregression corridor contains the retained pair but blocks 106731 of 177317 cells under common routing. Prior-pair guidance changes 41339 paths and reaches every cell; independent closure gives final-SSE lower bound 3593524.126826877, exceeding original 3589530.4949564757 by 3993.631870401092. '
    'Both proposals are refused before fitting. The broader all-path final bound 3571137.969143552 stays below budget, so other shared trees are not excluded. References, 34273 controls, physical limits, incision and morphology ranges are unchanged. '
    '3000 exhaustive fields, 48 tiny proposals, 24 exact nulls and complete independent Bellman/path/closure checks pass. No new morphology claim or production change. The 443-test zero-skip pass carries under all 10956 identities/file set. '
    f'Four successful owners charge {owned:.6f} test seconds under standing 600-second authority; ordinary non-test balance remains 0.83 seconds. '
    'No terrain/layout/source; attempts 20/20, layouts 197/allowance 157 preserve historical 40 overrun. Next diagnose the selected-tree error cost before bounded path exchanges; no more variants or weight tuning this round. Full LP held. '
    'Record: ChatGPT/world_model/ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md.')
"""+s[end:]
start=s.index('edits[index]=');end=s.index('testing=',start)
s=s[:start]+"""edits[index]=raw.replace(line,b'Current evidence: [14 November er14 carried local pass](20261114_er14_local.json), 443 tests with zero skips under all 10956 unchanged identities and complete file set. Fresh exhaustive and full-field checks verify both original-error path refusals before fitting. No new morphology, production adoption or full-suite rerun.',1)
"""+s[end:]
start=s.index('edits[testing]=');end=s.index('readme=',start)
s=s[:start]+"""edits[testing]=testing.read_bytes()+b'\\n\\nThe er14 evidence-only path selector tests both original stage errors independently before fitting. 3000 exhaustive fields, 48 tiny proposals and 24 exact nulls pass; the larger fixture verifies conservative routing refusal and a certified selected-tree error exclusion. The all-path lower bound does not exclude every shared tree. All 10956 identities/file set preserve the 443-test pass; no fresh suite, fitted large pair or production adoption. See ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md.\\n'
"""+s[end:]
start=s.index('update=');end=s.index('edits[readme]',start)
s=s[:start]+"""update=('The [original-error path tests](ChatGPT/world_model/ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md) reject unsuitable routes before fitting new heights. The conservative pointwise proposal blocks part of the fixture; prior-pair guidance drains the complete fixture but has a provably excessive final-error lower bound. Other shared trees are not ruled out by the broader all-path bound. Controls, references and physical/morphology limits stay fixed. This adds experimental refusal evidence, not a terrain repair; production code is unchanged and the 443-test pass carries.').encode()
"""+s[end:]
assert 'focused_r2' not in s and 'jt14' not in s
with (D/'close_round.py').open('x',encoding='utf-8',newline='\n') as f:f.write(s)
