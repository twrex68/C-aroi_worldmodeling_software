#!/usr/bin/env python3
"""
c1_s13_cold_move_run_v2.py (the integrator, 2026-10-03 evening) -- v1 adapted to the state found on disk: the author
had ALREADY MOVED the whole archive_s12_20260925 to F:\\Cearoi_archive\\ by hand (Explorer move, ~16:34; C: free rose
177 -> 614 GB; hard links expanded). v1's phases C/D are therefore moot. v2:

  B   rf1 MOVE class + rf1/b1 -> F:\\Cearoi_archive\\rf1_cold  (hash -> copy -> hash -> compare -> delete source),
      EXCLUDING every generation named in scripts/s13_windows_v1.json and the RECORD class (m1/m2, deferred to W1).
  C'  RESTORE the triage's keep-on-C: set from the F: archive copy back to C: (copy, hash-verified, no delete):
      the catalogues (CATALOGUE/MANIFEST/PROVENANCE/SESSION_CATALOGUE), the top-level logs and DEF_compare.png, and
      the resumable F80 Stage D tile folders (_work_rollout_*, _work_refit_* at both levels, _work_medium_m3).
  A   the duplicate top-level agent_I, now ON F:: complete paired sha256 inventory (review P10) against the session
      copy; identical -> delete the F: top-level copy (frees ~112 GB on F:). Mismatch -> nothing deleted.
  E   ARCHIVE_LOCATION.md on C: (a stub directory holding the restored keep-set) + a summary json in registry/.

Crash-safe per entry exactly as v1 (ledger states HASHING/COPIED implicit, VERIFIED_DELETING, moved, MISMATCH kept).
Ledger: registry/COLD_MOVE_LEDGER_20261003.json (shared with v1). The author's authority: "move files to f and delete
per proposed plan" + "move now" (2026-10-03); CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md §5/§5a.
"""
import csv
import fnmatch
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

MOD = Path(__file__).resolve().parents[1]
RF = MOD / "intermediates" / "rf1"
ARCH_C = MOD / "intermediates" / "archive_s12_20260925"          # now a stub location on C:
REG = MOD / "registry"
FDST = Path(r"F:\Cearoi_archive")
ARCH_F = FDST / "archive_s12_20260925"
SESS_F = ARCH_F / "session_4a6a0a52_20261001_03"
LEDGER_P = REG / "COLD_MOVE_LEDGER_20261003.json"
VERIFY_P = REG / "AGENT_I_DUP_VERIFY_20261003_v1.json"

KEEP_TOP = ["CATALOGUE.json", "MANIFEST.json", "PROVENANCE.json", "DEF_compare.png"]
KEEP_TOP_PAT = ["*.log", "_work_rollout_*", "_work_refit_*"]
KEEP_SESS = ["SESSION_CATALOGUE.json", "SPEC_sonnet_builds_v1.md", "_inventory_rows.json", "_work_medium_m3"]
KEEP_SESS_PAT = ["_work_rollout_*", "_work_refit_*"]
RF_EXTRA_MOVE = ["b1"]
RF_EXCLUDE = {"mountain_lem_20260929_r1_ela_tarem"}


def log(msg):
    print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)


def sha_file(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def hash_tree(root: Path):
    out = {}
    if root.is_file():
        return {root.name: sha_file(root)}
    for dp, dn, fn in os.walk(root):
        for f in fn:
            p = Path(dp) / f
            out[str(p.relative_to(root)).replace("\\", "/")] = sha_file(p)
    return out


def tree_bytes(root: Path):
    if root.is_file():
        return root.stat().st_size, 1
    tot = n = 0
    for dp, dn, fn in os.walk(root):
        for f in fn:
            try:
                tot += os.stat(os.path.join(dp, f)).st_size
                n += 1
            except OSError:
                pass
    return tot, n


def copy_entry(src: Path, dst: Path):
    if src.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return 0
    dst.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["robocopy", str(src), str(dst), "/E", "/COPY:DAT", "/DCOPY:DAT", "/R:2", "/W:5", "/MT:8",
                        "/NFL", "/NDL", "/NP", "/NJH", "/NJS"], capture_output=True, text=True)
    return r.returncode


def rm(p: Path):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()


def load_ledger():
    if LEDGER_P.exists():
        return json.loads(LEDGER_P.read_text(encoding="utf-8"))
    return dict(schema="cearoi_cold_move_ledger_v2", created=time.strftime("%Y-%m-%d %H:%M"),
                authority="the author, 2026-10-03: 'move files to f and delete per proposed plan' / 'move now'; triage §5/§5a",
                note="the whole archive_s12_20260925 was moved to F: BY THE AUTHOR by hand (~16:34), outside this ledger",
                entries={})


def save_ledger(led):
    tmp = LEDGER_P.with_suffix(".tmp")
    tmp.write_text(json.dumps(led, indent=1), encoding="utf-8")
    os.replace(tmp, LEDGER_P)


def move_entry(src: Path, dst: Path, led, phase, delete_source=True):
    key = str(src) + ("" if delete_source else " ->copy")
    e = led["entries"].get(key, {})
    if e.get("status") in ("moved", "copied"):
        return "skip"
    if e.get("status") == "VERIFIED_DELETING":
        log(f"  resume VERIFIED_DELETING {src.name}: removing the source remnant")
        rm(src)
        e["status"] = "moved"
        e["resumed"] = True
        led["entries"][key] = e
        save_ledger(led)
        return "moved"
    if not src.exists():
        led["entries"][key] = dict(status="MISSING_SOURCE", phase=phase, time=time.strftime("%H:%M"))
        save_ledger(led)
        return "missing"
    t1 = time.time()
    b, n = tree_bytes(src)
    h_src = hash_tree(src)
    if dst.exists():
        if hash_tree(dst) == h_src:
            h_dst = h_src
        else:
            log(f"  partial destination for {src.name}: re-copying")
            rm(dst)
            rc = copy_entry(src, dst)
            if src.is_dir() and rc >= 8:
                led["entries"][key] = dict(status="COPY_FAILED", rc=rc, phase=phase)
                save_ledger(led)
                return "fail"
            h_dst = hash_tree(dst)
    else:
        rc = copy_entry(src, dst)
        if src.is_dir() and rc >= 8:
            led["entries"][key] = dict(status="COPY_FAILED", rc=rc, phase=phase)
            save_ledger(led)
            return "fail"
        h_dst = hash_tree(dst)
    if h_dst != h_src:
        missing = sorted(set(h_src) - set(h_dst))[:5]
        diff = sorted(k for k in h_src if k in h_dst and h_src[k] != h_dst[k])[:5]
        led["entries"][key] = dict(status="MISMATCH", dst=str(dst), files=n, bytes=b, missing=missing,
                                   differing=diff, phase=phase)
        save_ledger(led)
        log(f"  MISMATCH {src.name}: source KEPT (missing {missing} differing {diff})")
        return "fail"
    if not delete_source:
        led["entries"][key] = dict(status="copied", dst=str(dst), files=n, bytes=b, phase=phase,
                                   time=time.strftime("%Y-%m-%d %H:%M"), seconds=round(time.time() - t1, 1))
        save_ledger(led)
        log(f"  copied {src.name}: {n} files, {b / 1e9:.2f} GB in {time.time() - t1:.0f} s")
        return "moved"
    led["entries"][key] = dict(status="VERIFIED_DELETING", dst=str(dst), files=n, bytes=b,
                               sha256=h_src, phase=phase, time=time.strftime("%Y-%m-%d %H:%M"))
    save_ledger(led)
    rm(src)
    led["entries"][key]["status"] = "moved"
    led["entries"][key]["seconds"] = round(time.time() - t1, 1)
    save_ledger(led)
    log(f"  moved {src.name}: {n} files, {b / 1e9:.2f} GB in {time.time() - t1:.0f} s")
    return "moved"


def run_list(name, pairs, led, delete_source=True):
    log(f"== phase {name}: {len(pairs)} entries")
    done = skip = fail = 0
    gb = 0.0
    for src, dst in pairs:
        r = move_entry(src, dst, led, name, delete_source=delete_source)
        if r == "moved":
            done += 1
            k = str(src) + ("" if delete_source else " ->copy")
            gb += led["entries"][k]["bytes"] / 1e9
        elif r == "skip":
            skip += 1
        elif r == "fail":
            fail += 1
    log(f"== phase {name} done: {done} ({gb:.1f} GB), skipped {skip}, failed {fail}")
    return fail


def keepset_pairs():
    pairs = []
    if ARCH_F.exists():
        for p in sorted(ARCH_F.iterdir()):
            if p.name in KEEP_TOP or any(fnmatch.fnmatch(p.name, g) for g in KEEP_TOP_PAT):
                pairs.append((p, ARCH_C / p.name))
    if SESS_F.exists():
        for p in sorted(SESS_F.iterdir()):
            if p.name in KEEP_SESS or any(fnmatch.fnmatch(p.name, g) for g in KEEP_SESS_PAT):
                pairs.append((p, ARCH_C / "session_4a6a0a52_20261001_03" / p.name))
    return pairs


def main():
    dry = "--dry" in sys.argv
    t0 = time.time()
    led = load_ledger()
    if ARCH_C.exists() and any((ARCH_C / n).exists() for n in ("agent_I", "agent_N")):
        raise SystemExit("ABORT: the C: archive still holds data folders; v2 assumes the author's manual move happened")
    if not ARCH_F.exists() or not SESS_F.exists():
        raise SystemExit(f"ABORT: the F: archive copy is missing ({ARCH_F})")

    tri = {r["entry"]: r["klass"] for r in csv.DictReader(open(REG / "RETENTION_TRIAGE_20261003_v1.csv", encoding="utf-8"))}
    man = json.load(open(MOD / "scripts" / "s13_windows_v1.json", encoding="utf-8"))
    man_gens = {p["path"].split("/")[1] for p in man["generations"].values()}
    rf_items = sorted(e for e, k in tri.items() if k == "MOVE" and e not in RF_EXCLUDE and e not in man_gens)
    rf_items += [e for e in RF_EXTRA_MOVE if (RF / e).exists()]
    clash = sorted(set(rf_items) & man_gens)
    if clash:
        raise SystemExit(f"ABORT: move list touches manifest-bound generations: {clash}")
    rf_pairs = [(RF / e, FDST / "rf1_cold" / e) for e in rf_items if (RF / e).exists()]
    keep_pairs = keepset_pairs()

    if dry:
        tb = sum(tree_bytes(s)[0] for s, _ in rf_pairs)
        print(f"B rf1_MOVE+b1: {len(rf_pairs)} entries, {tb / 1e9:.1f} GB")
        kb = sum(tree_bytes(s)[0] for s, _ in keep_pairs)
        print(f"C' keep-set restore: {len(keep_pairs)} entries, {kb / 1e9:.2f} GB")
        ta, na = tree_bytes(ARCH_F / "agent_I")
        ts, ns = tree_bytes(SESS_F / "agent_I")
        print(f"A agent_I pair on F:: top {ta / 1e9:.1f} GB / {na} files, session {ts / 1e9:.1f} GB / {ns} files")
        return

    fails = 0
    fails += run_list("B rf1_MOVE+b1", rf_pairs, led, delete_source=True)
    fails += run_list("C' keepset_restore", keep_pairs, led, delete_source=False)

    # ---- phase A: the duplicate top-level agent_I, now on F:
    top_ai, sess_ai = ARCH_F / "agent_I", SESS_F / "agent_I"
    V = json.loads(VERIFY_P.read_text(encoding="utf-8")) if VERIFY_P.exists() else {}
    if V.get("deleted_top"):
        log("A: already done")
    elif not top_ai.exists():
        log("A: F: top-level agent_I already absent")
    else:
        if not V.get("identical"):
            log("A: hashing both F: agent_I trees in full (~240 GB read from F:)")
            h_top = hash_tree(top_ai)
            h_sess = hash_tree(sess_ai)
            mism = sorted(k for k in set(h_top) | set(h_sess) if h_top.get(k) != h_sess.get(k))
            V = dict(schema="agent_i_dup_verify_v1", time=time.strftime("%Y-%m-%d %H:%M"), location="F:",
                     top=str(top_ai), session=str(sess_ai), n_top=len(h_top), n_session=len(h_sess),
                     identical=(not mism), mismatches=mism[:50], sha256_top=h_top)
            VERIFY_P.write_text(json.dumps(V, indent=1), encoding="utf-8")
        if V["identical"]:
            V["deleting_top"] = True
            VERIFY_P.write_text(json.dumps(V, indent=1), encoding="utf-8")
            rm(top_ai)
            V["deleted_top"] = True
            VERIFY_P.write_text(json.dumps(V, indent=1), encoding="utf-8")
            log(f"A: F: top-level agent_I deleted ({V['n_top']} files verified identical to the session copy)")
        else:
            log(f"A: NOT identical ({len(V['mismatches'])}+ mismatches) -- NOTHING deleted")

    # ---- phase E
    ARCH_C.mkdir(parents=True, exist_ok=True)
    (ARCH_C / "ARCHIVE_LOCATION.md").write_text(
        "# Archive moved to cold storage (2026-10-03)\n\n"
        f"The S12 archive now lives at `{ARCH_F}` (THE AUTHOR moved it there by hand, ~16:34, Explorer move --\n"
        "hash-unverified as a move, but the archive's own `MANIFEST.json`/`SESSION_CATALOGUE.json` carry per-file\n"
        "sha256 for later spot checks). This C: folder keeps only:\n\n"
        "- the catalogues and day logs (restored, hash-verified copies);\n"
        "- the resumable F80 Stage D tile folders `_work_rollout_*`, `_work_refit_*` (both levels) and\n"
        "  `_work_medium_m3` -- the medium update resumes tiles from COPIES of these (never --work here);\n"
        "- this pointer.\n\n"
        "rf1's superseded generations were moved, hash-verified per file, to `F:\\Cearoi_archive\\rf1_cold\\`\n"
        "(ledger `v3_new_world/modeling/registry/COLD_MOVE_LEDGER_20261003.json`). The duplicate top-level\n"
        "`agent_I` was deleted ON F: after a complete paired hash inventory\n"
        "(`registry/AGENT_I_DUP_VERIFY_20261003_v1.json`). The m1/m2 RECORD generations stay in rf1 until W1's\n"
        "stage-ladder measurements finish. Authority: the author 2026-10-03; the triage doc §5/§5a.\n", encoding="utf-8")
    du_c = shutil.disk_usage("C:\\")
    du_f = shutil.disk_usage("F:\\")
    summ = dict(finished=time.strftime("%Y-%m-%d %H:%M"), hours=round((time.time() - t0) / 3600, 2), failures=fails,
                rf1_moved=sum(1 for k, e in led["entries"].items() if e.get("status") == "moved" and e.get("phase", "").startswith("B")),
                rf1_moved_gb=round(sum(e.get("bytes", 0) for e in led["entries"].values()
                                       if e.get("status") == "moved" and e.get("phase", "").startswith("B")) / 1e9, 1),
                agent_i_deleted=bool(V.get("deleted_top")), c_free_gb=round(du_c.free / 1e9), f_free_gb=round(du_f.free / 1e9))
    (REG / "COLD_MOVE_SUMMARY_20261003.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    log(f"ALL DONE: {json.dumps(summ)}")


if __name__ == "__main__":
    main()
