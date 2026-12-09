Candidate rules
1. Close with a plate or the actual failure output. Include preparation, fixtures and repairs in the candidate.
2. Name one visible defect and make one change.
3. Allow one run and two fixes, then close a remaining failure.
4. Show a plate only when fixed checks pass on the saved output.
5. Stop after two consecutive closes without a plate.
6. Stop after three consecutive plates in one family without improvement. The author chooses the direction.
7. The author releases batches. Work within each approved batch needs no further release.
8. Keep one record per candidate, its plate and run folder. Commit at close. Omit separate attestations, checkpoint copies, dashboard copies and audits.

Commands (FILE is CANDIDATES.json, created on first release)
    python loop.py FILE release --candidates 5 --seconds 4500 --words "..."
    python loop.py FILE open --lane canyon --defect "..." --change "..." [--parent C-003]
    python loop.py FILE close C-004 --plate path.png --seconds 412 --checks pass [--tokens 90000]
    python loop.py FILE close C-004 --failed "what actually happened" --seconds 30
    python loop.py FILE critic C-004 better "valley floor now continuous"
    python loop.py FILE verdict C-004 accept "author's words"
    python loop.py FILE card C-005          (the one page a fresh chat reads)
    python loop.py FILE status
    python loop.py FILE board --out BOARD.html [--root REPO_ROOT]
