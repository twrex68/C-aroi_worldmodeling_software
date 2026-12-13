Candidate review  |  Controller commands

One visible defect, one change, one run and at most two fixes. Preserve actual failed output. The author releases each batch and alone accepts terrain. Keep the original gate, launcher, owner limits, and commit-at-close rule. The four-park sheet needs author approval, the shadow replay needs review, and go-live requires a separate author decision. No terrain release accompanies installation.

Use python loop.py CANDIDATES.json followed by a command below. Paths for a plate close are relative to --root (normally the worktree root). Run browser.py through the existing launcher. The browser and status share the waiting list. A finished plate can be opened at any time.

On the first live release, record the approved sheet with --approved-reference and the separate author decision with --go-live-words. A VERIFY report includes claims_sha256 for the exact submitted claim sheet.

release --candidates N --seconds S --review-tokens N --review-tokens-each N --words "author release"
open --lane canyon --defect "visible defect" --change "one change"
open --lane canyon --revise C-00N --change "one revision"
progress C-00N 40 [--eta LOCAL_ISO_TIME]
fix C-00N "repair"
close C-00N --surface output.npz --plate plate.png --claims CLAIMS.json --verify VERIFY.json --seconds S
close C-00N --failed "actual failure" --seconds S
control C-00N visual|goal PRIVATE.json ANSWERS.json
visual C-00N better|same|worse|cannot_tell "where and what" --tokens N
tiebreak C-00N "one extra test and result"
goal C-00N pass|revise|reject|unsure "reason" --tokens N [--suggest "one change"] [--best C-00N]
protect "feature and author's words" --source C-00N
verdict C-00N accept|better|same|worse "author's words"
card C-00N
status
board --out BOARD.html --root REPO_ROOT

ROLES.txt defines who reads what. Fresh reviewers speak once. A failed saved-surface check or unsupported claim vetoes the plate. Controls apply to each reviewer on every candidate. PASS alone advances the working baseline. PASS, UNSURE and the best of three unsuccessful rounds surface. Stop on a failed control, two consecutive false reports, six silent closes, exhausted release or an existing terrain stop. Keep explicit author stops until answered. Do not substitute the author for an unavailable reviewer.

For a release with --automatic-progress, a reviewer pass advances the working baseline without an author verdict. The existing control, cost, unsuccessful-build and uncertainty stops still apply. Keep each plate and its decision visible. Claim consistency only after the frozen carver has reproduced reference-level features on independent canyon builds. Show the remaining defect, evidence, attempts and a concrete decision on a stop.

12 December. Run loop/session-start.ps1 from the obligations-registry root.
Use milestone NUMBER "checks passed"|"failed" EVIDENCE for the fixed board.
Only the author may supply milestones[NUMBER].author_words to close 7 or 8
or author_area with km2 and words for a cumulative, nonoverlapping LP total.
The board reads rr46 for construction. Zero means no recorded accepted LP area.

For each fresh reviewer run review_batch.py ID visual|goal PARENT.png
CANDIDATE.png NEW_FOLDER PRIVATE.json with equal crops. Keep the key outside
the review folder. Deliver the shuffled sheets only. Ask which side is better
on each without revealing roles or control types. Have the controller bind
each answer to the shown PNG in ANSWERS.json, keyed by filename, with sha256
and choice (left, right, same, cannot_tell). Record control before visual or
goal. Keep both files. A failed control discards that batch. A flip is no
verdict. Do not select a favorable answer or reuse the six shadow cases.
The normal ranked sheet, grounded evidence, holds and go-live rule still apply.
