from pathlib import Path
NL = chr(10); BS = chr(92)
s = Path("c1_s12_chain_q2_v1.sh").read_text(encoding="utf-8")
marker = 'cd "$(dirname "$0")"'
assert s.count(marker) == 1
head_new = NL.join([
    "#!/usr/bin/env bash",
    "# S12 chain Q3 (2026-09-26): LP v5 -- chain Q2's field (uplift_field_20260926_v4_lp, Stage C v14) and its Stage D tiles",
    "# (resumed from _work_chain_q2/lp: the same signature), with driver v14 (the one-summit rule for plateau lones: LP v4's",
    "# Stage D gate went red on two twin-topped plateau lones), then Stage E v2 -> Stage F v6 -> integrity v3 -> QA v2 ->",
    "# plates v3 -> review sites / crops -> the R94 fjord review. Generations *_20260926_v5_lp (the field stays v4).", ""])
s = head_new + marker + s.split(marker, 1)[1]
R = [('LEM="$RF/mountain_lem_${G}_v4_$slug"; GLA="$RF/glacial_${G}_v4_$slug"', 'LEM="$RF/mountain_lem_${G}_v5_$slug"; GLA="$RF/glacial_${G}_v5_$slug"'),
     ('V17="$RF/heights_v17_${G}_v4_$slug"; INT="$RF/drainage_integrity_${G}_v4_$slug"; QA="$RF/routing_qa_${G}_v4_$slug"',
      'V17="$RF/heights_v17_${G}_v5_$slug"; INT="$RF/drainage_integrity_${G}_v5_$slug"; QA="$RF/routing_qa_${G}_v5_$slug"'),
     ('PL="$RF/plates_v17_${G}_v4_$slug"; SITES="$RF/review_sites_${G}_v4_$slug"; PLR="$RF/plates_review_${G}_v4_$slug"; FRV="$RF/plates_fjord_review_${G}_v4_lp"',
      'PL="$RF/plates_v17_${G}_v5_$slug"; SITES="$RF/review_sites_${G}_v5_$slug"; PLR="$RF/plates_review_${G}_v5_$slug"; FRV="$RF/plates_fjord_review_${G}_v5_lp"'),
     ('step "stageD_v13_$slug"', 'step "stageD_v14_$slug"'),
     ('--why "Stage D v13: soft ceiling, family roughness v2, uplands carved longer, $slug"', '--why "Stage D v14 (the one-summit rule for plateau lones), resuming chain Q2 tiles, $slug"'),
     ('-- l3_mountain_lem_v13.py', '-- l3_mountain_lem_v14.py'),
     ('--tag "sheet_${slug}_v4"', '--tag "sheet_${slug}_v5"'),
     ('candidate ${G}_v4', 'candidate ${G}_v5'),
     ('echo "== CHAIN Q2 DONE', 'echo "== CHAIN Q3 DONE')]
for o, n in R:
    assert s.count(o) >= 1, o[:60]
    s = s.replace(o, n)
for a, b in (("candidate v4", "candidate v5"), ("(v4 candidate)", "(v5 candidate)"), ("the v4 final surface", "the v5 final surface"), ("the v4 Stage D", "the v5 Stage D"), ("the v4 build", "the v5 build")):
    s = s.replace(a, b)
Path("c1_s12_chain_q3_v1.sh").write_text(s, encoding="utf-8")
print("ok")
