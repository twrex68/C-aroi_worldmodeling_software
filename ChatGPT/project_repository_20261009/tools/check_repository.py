"""Check staged content, or preflight the initial local Git baseline.

This protects source control; it does not certify terrain or replace R73
generation provenance. It reads staged blobs, not the potentially newer files.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
HOME = PROJECT / "ChatGPT/project_repository_20261009"
LIMIT = 10 * 1024 * 1024
LFS_HEADER = b"version https://git-lfs.github.com/spec/v1\n"
SENSITIVE = {".env", ".netrc", ".npmrc", ".pypirc", "credentials", "settings.local.json"}
PATTERNS = {
    "private_key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "github_token": re.compile(rb"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})\b"),
    "aws_access_key": re.compile(rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "openai_key": re.compile(rb"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{40,}\b"),
}


def git(*args, input=None):
    r = subprocess.run(["git", *args], cwd=PROJECT, input=input, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", errors="replace"))
    return r.stdout


def lfs_paths():
    return {row["path"] for row in json.loads((HOME / "catalog/authored_controls.json").read_text(encoding="utf-8"))["controls"]} | {
        "range rough side descriptions.ods",
        # Reviewed human-facing checkpoint, stored with the existing LFS policy.
        "ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_audit-checkpoint_v1.odt",
        "ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_final-assessment_v1.odt",
        "ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_LP_TERRAIN_PLAN_ARCHITECTURE_2026-12-01.odt",
        "ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_LP_TERRAIN_ARCHITECTURE_AND_DELIVERY_PLAN_2026-12-01.odt",
        "ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_LP_TERRAIN_ARCHITECTURE_AND_DELIVERY_PLAN_REVISED_2026-12-02.odt",
        "ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_final-inventory_v1.ods",
        "ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_review-index_v1.ods",
    }


def names(raw):
    return [p.decode("utf-8") for p in raw.split(b"\0") if p]


def staged_blobs(paths):
    # One batch process avoids repeating Windows process startup per file.
    proc = subprocess.Popen(["git", "cat-file", "--batch", "-Z"], cwd=PROJECT,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for rel in paths:
            proc.stdin.write((":" + rel).encode("utf-8") + b"\0")
            proc.stdin.flush()
            header = bytearray()
            while True:
                char = proc.stdout.read(1)
                if char == b"\0":
                    break
                if not char:
                    raise RuntimeError("Git batch reader ended unexpectedly")
                header.extend(char)
            if header.endswith(b" missing"):
                raise RuntimeError("Staged blob missing: " + rel)
            size = int(header.split()[-1])
            blob = proc.stdout.read(size)
            if len(blob) != size or proc.stdout.read(1) != b"\0":
                raise RuntimeError("Invalid Git batch framing: " + rel)
            yield rel, size, blob
    finally:
        proc.stdin.close()
        code = proc.wait(timeout=30)
        if code:
            raise RuntimeError(proc.stderr.read().decode("utf-8", errors="replace"))


def preflight():
    paths = names(git("ls-files", "--others", "--exclude-standard", "-z"))
    lfs = lfs_paths()
    oversize = [rel for rel in paths if rel not in lfs and (PROJECT / rel).stat().st_size > LIMIT]
    if oversize:
        # Exact path rules only. Source remains on disk and is catalogued.
        with (PROJECT / ".gitignore").open("a", encoding="utf-8", newline="\n") as f:
            f.write("\n# Existing oversized external metadata (catalogued, not deleted).\n")
            for rel in sorted(oversize):
                escaped = re.sub(r"([\\*?\[\]])", r"\\\1", rel)
                f.write("/" + escaped + "\n")
        paths = names(git("ls-files", "--others", "--exclude-standard", "-z"))
    selected = [{"path": rel, "bytes": (PROJECT / rel).stat().st_size, "storage": "git_lfs" if rel in lfs else "git"} for rel in paths]
    missing = sorted(lfs - set(paths))
    if missing:
        raise SystemExit("Expected LFS inputs are ignored or missing: " + ", ".join(missing))
    local = HOME / ".local"
    local.mkdir(parents=True, exist_ok=True)
    (local / "baseline_paths.nul").write_bytes(b"\0".join(rel.encode("utf-8") for rel in paths) + b"\0")
    summary = {"selected_files": len(selected), "ordinary_git_bytes": sum(r["bytes"] for r in selected if r["storage"] == "git"),
               "lfs_working_bytes": sum(r["bytes"] for r in selected if r["storage"] == "git_lfs"), "oversized_paths_excluded": oversize,
               "largest_ordinary_git_files": sorted((r for r in selected if r["storage"] == "git"), key=lambda r: r["bytes"], reverse=True)[:12]}
    (local / "baseline_selection.json").write_text(json.dumps({"summary": summary, "files": selected}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def check_staged():
    paths = names(git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"))
    lfs = lfs_paths()
    errors = []
    for rel, size, blob in staged_blobs(paths):
        path = Path(rel)
        if path.name in SENSITIVE or (path.name.startswith(".env.") and path.name != ".env.example"):
            errors.append(f"Sensitive path staged: {rel}")
            continue
        if size > LIMIT:
            errors.append(f"Ordinary Git blob exceeds 10 MiB: {rel}")
            continue
        if rel in lfs:
            if not blob.startswith(LFS_HEADER):
                errors.append(f"Expected LFS pointer missing: {rel}")
            continue
        if b"\0" in blob:
            errors.append(f"Binary content must have an explicit storage policy: {rel}")
        for label, pattern in PATTERNS.items():
            if pattern.search(blob):
                errors.append(f"Possible {label} in staged file: {rel}")
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    print(f"Repository guard passed for {len(paths):,} staged files (sizes, LFS pointers, binary policy, obvious secrets).")


def verify_controls():
    manifest = json.loads((HOME / "catalog/authored_controls.json").read_text(encoding="utf-8"))
    checked = 0
    for row in manifest["controls"]:
        h = hashlib.sha256()
        with (PROJECT / row["path"]).open("rb") as f:
            for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
                h.update(block)
        if h.hexdigest() != row["sha256"]:
            raise SystemExit("Authored control hash mismatch: " + row["path"])
        checked += 1
    print(f"Verified working-file SHA256 for {checked} authored controls.")


def verify_catalog():
    with (HOME / "catalog/code_inventory.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    tracked = set(names(git("ls-files", "-z")))
    missing = [row["path"] for row in rows if row["path"] not in tracked]
    mismatches = []
    for row in rows:
        h = hashlib.sha256()
        with (PROJECT / row["path"]).open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                h.update(block)
        if h.hexdigest() != row["sha256"]:
            mismatches.append(row["path"])
    if missing or mismatches:
        print(json.dumps({"catalogued_source_not_tracked": missing, "source_hash_mismatches": mismatches}, indent=2))
        raise SystemExit(1)
    # Verify staged source bytes too: no conversion may alter old provenance.
    expected = {row["path"]: row["sha256"] for row in rows}
    for rel, _, blob in staged_blobs(list(expected)):
        if hashlib.sha256(blob).hexdigest() != expected[rel]:
            raise SystemExit("Git staged-source byte mismatch: " + rel)
    print(f"Verified all {len(rows):,} catalogued source paths are tracked and their working/staged SHA256 match.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--preflight", action="store_true")
    group.add_argument("--staged", action="store_true")
    group.add_argument("--controls", action="store_true")
    group.add_argument("--catalog", action="store_true")
    args = parser.parse_args()
    if args.preflight:
        preflight()
    elif args.staged:
        check_staged()
    elif args.controls:
        verify_controls()
    else:
        verify_catalog()


if __name__ == "__main__":
    main()
