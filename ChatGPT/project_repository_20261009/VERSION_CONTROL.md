# Local Git workflow

The repository root is [Cëaroi Worldbuilding](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/README.md>). It uses `main`, the author-supplied local commit identity, Git LFS for selected controls, and repository-local hooks. No remote was added. GitHub is optional and can be configured later.

Ordinary file blobs retain their existing bytes through `* -text` in `.gitattributes` and local `core.autocrlf=false`. This protects historical provenance hashes from automatic line-ending changes. Preserve this policy when cloning onto another machine.

From Git Bash in the project folder:

```sh
git status --short
git log --oneline --decorate -8
git switch -c work/describe-the-change
# Make and verify one focused change.
git diff
git add path/to/the/changed-file
git diff --cached
git commit -m "Explain the resulting behavior"
```

Use descriptive task branches and small coherent commits. Record relevant rulings, generation IDs and validation in the commit body or accompanying run record. Inspect the staged diff before committing. A commit preserves a state; it does not make that state approved or correct. Merge a completed branch after its checks pass and the required author visual review is recorded.

```sh
git switch main
git merge --ff-only work/describe-the-change
git lfs ls-files
git lfs fsck
```

If a fast-forward is unavailable, inspect the branches and resolve the actual overlap. Do not reset, force-merge or clean away work to obtain a tidy history. Use a new correction commit for published history. Existing versioned producer files remain historical artifacts; Git history reduces the need for future ad hoc backup copies.

The pre-commit guard checks staged blobs for ordinary-file sizes above 10 MiB, expected LFS pointers, unexpected binary files and several recognizable secret formats. It checks staged content rather than current working files. It is a bounded safeguard, not a comprehensive security audit or terrain acceptance test. Preserve installation and other approval rules.

Hook configuration is local and is not copied automatically by Git. After restoring or cloning, run these commands in this repository using the approved interpreter for that machine:

```sh
git lfs install --local
git config --local core.autocrlf false
git config --local core.longpaths true
git config --local cearoi.python 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe'
git config --local core.hooksPath .githooks
```

Set `user.name` and `user.email` locally if they are absent; do not infer someone else's identity. The tracked hooks are LF shell scripts. Their execute bits are recorded in Git.

To refresh catalogues from PowerShell, using the approved Python:

```powershell
& 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe' 'ChatGPT\project_repository_20261009\tools\inventory_project.py'
& 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe' 'ChatGPT\project_repository_20261009\tools\check_repository.py' --controls
```

Review and commit the changed catalogue with the corresponding source/control update. The source inventory is an observation at its scan date, not a live loader. The current controls are addressed by full SHA256. If a deliberate control change is made, refresh its manifest and confirm the staged LFS pointer describes the new bytes.

The initial baseline tag is named `repository-baseline-2026-10-09`. It denotes preserved source state, not an accepted scientific release. Use separate future release tags only after their model acceptance dossier is complete.

Git LFS objects initially exist only on this machine. A future remote must support LFS or be paired with a separately verified LFS store; a source-only push or Git bundle does not transfer the full assets. Connecting or publishing a remote is a later explicit action.
