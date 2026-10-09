#!/usr/bin/env python3
"""
c1_s13_cold_move_run_v1.py (the integrator, 2026-10-03; the author: "move files to f and delete per proposed plan",
re-confirmed "move now"; CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md §5/§5a).

One sequential, crash-safe disk operation. Phases:
  A  agent_I duplicate: COMPLETE paired sha256 inventory of archive_s12_20260925/agent_I (top) vs
     session_4a6a0a52_20261001_03/agent_I (all 2,478 files each side; review P10's requirement). Identical ->
     delete the TOP copy (the session copy moves to F: in phase D). Any mismatch -> nothing deleted, reported.
  B  rf1 MOVE class (from registry/RETENTION_TRIAGE_20261003_v1.csv) + rf1/b1, EXCLUDING every generation named in
     scripts/s13_windows_v1.json and the RECORD class (m1/m2: deferred until W1's stage ladder is measured).
  C  archive top-level entries, EXCLUDING: the session dir (phase D), agent_I (phase A), CATALOGUE/MANIFEST/
     PROVENANCE/SESSION catalogues, DEF_compare.png, *.log, _work_rollout_*, _work_refit_* (the resumable F80 tiles).
  D  session children, EXCLUDING: SESSION_CATALOGUE.json, SPEC_sonnet_builds_v1.md, _inventory_rows.json,
     _work_medium_m3, _work_rollout_*, _work_refit_*.
  E  ARCHIVE_LOCATION.md written at the archive root; a summary json in registry/.

Per entry (crash-safe): sha256 every source file -> robocopy/copy to F: -> sha256 every destination file -> compare
file sets AND hashes -> ledger state VERIFIED_DELETING (saved) -> delete the source -> state moved (saved). A rerun
skips 'moved', finishes a 'VERIFIED_DELETING' (the destination is canonical), re-copies after a mismatched partial
copy, and NEVER deletes a source that did not verify. Ledger: registry/COLD_MOVE_LEDGER_20261003.json.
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
ARCH = MOD / "intermediates" / "archive_s12_20260925"
SESS = ARCH / "session_4a6a0a52_20261001_03"
REG = MOD / "registry"
FDST = Path(r"F:\Cearoi_archive")
LEDGER_P = REG / "COLD_MOVE_LEDGER_20261003.json"
VERIFY_P = REG / "AGENT_I_DUP_VERIFY_20261003_v1.json"

KEEP_TOP = {"session_4a6a0a52_20261001_03", "agent_I", "CATALOGUE.json", "MANIFEST.json", "PROVENANCE.json",
            "DEF_compare.png", "ARCHIVE_LOCATION.md"}
KEEP_TOP_PAT = ["*.log", "_work_rollout_*", "_work_refit_*"]
KEEP_SESS = {"SESSION_CATALOGUE.json", "SPEC_sonnet_builds_v1.md", "_inventory_rows.json", "_work_medium_m3"}
KEEP_SESS_PAT = ["_work_rollout_*", "_work_refit_*"]
RF_EXTRA_MOVE = ["b1"]
RF_EXCLUDE = {"mountain_lem_20260929_r1_ela_tarem"}   # manifest-bound baseline D (belt-and-braces; it is KEEP anyway)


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
                authority="the author, 2026-10-03: 'move files to f and delete per proposed plan' / 'move now'; triage doc §5/§5a",
                entries={})


def save_ledger(led):
    tmp = LEDGER_P.with_suffix(".tmp")
    tmp.write_text(json.dumps(led, indent=1), encoding="utf-8")
    os.replace(tmp, LEDGER_P)


def move_entry(src: Path, dst: Path, led, phase):
    key = str(src)
    e = led["entries"].get(key, {})
    if e.get("status") == "moved":
        return "skip"
    if e.get("status") == "VERIFIED_DELETING":        # crash during the source delete: the destination is canonical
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
    if dst.exists():                                   # a previous partial copy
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
    led["entries"][key] = dict(status="VERIFIED_DELETING", dst=str(dst), files=n, bytes=b,
                               sha256=h_src, phase=phase, time=time.strftime("%Y-%m-%d %H:%M"))
    save_ledger(led)
    rm(src)
    led["entries"][key]["status"] = "moved"
    led["entries"][key]["seconds"] = round(time.time() - t1, 1)
    save_ledger(led)
    log(f"  moved {src.name}: {n} files, {b / 1e9:.2f} GB in {time.time() - t1:.0f} s")
    return "moved"


def run_list(name, items, dst_root, led):
    log(f"== phase {name}: {len(items)} entries -> {dst_root}")
    done = skip = fail = 0
    gb = 0.0
    for src in items:
        r = move_entry(src, dst_root / src.name, led, name)
        if r == "moved":
            done += 1
            gb += led["entries"][str(src)]["bytes"] / 1e9
        elif r == "skip":
            skip += 1
        elif r in ("fail",):
            fail += 1
    log(f"== phase {name} done: moved {done} ({gb:.1f} GB), skipped {skip}, failed {fail}")
    return fail


def main():
    dry = "--dry" in sys.argv
    t0 = time.time()
    led = load_ledger()

    # ---- the move lists
    tri = {r["entry"]: r["klass"] for r in csv.DictReader(open(REG / "RETENTION_TRIAGE_20261003_v1.csv", encoding="utf-8"))}
    man = json.load(open(MOD / "scripts" / "s13_windows_v1.json", encoding="utf-8"))
    man_gens = {p["path"].split("/")[1] for p in man["generations"].values()}
    rf_items = sorted(e for e, k in tri.items() if k == "MOVE" and e not in RF_EXCLUDE and e not in man_gens)
    rf_items += [e for e in RF_EXTRA_MOVE if (RF / e).exists()]
    clash = sorted(set(rf_items) & man_gens)
    if clash:
        raise SystemExit(f"ABORT: move list touches manifest-bound generations: {clash}")
    top_items = [p for p in sorted(ARCH.iterdir())
                 if p.name not in KEEP_TOP and not any(fnmatch.fnmatch(p.name, g) for g in KEEP_TOP_PAT)]
    sess_items = [p for p in sorted(SESS.iterdir())
                  if p.name not in KEEP_SESS and not any(fnmatch.fnmatch(p.name, g) for g in KEEP_SESS_PAT)]

    if dry:
        for nm, items in (("B rf1", [RF / e for e in rf_items]), ("C top", top_items), ("D sess", sess_items)):
            tb = sum(tree_bytes(p)[0] for p in items)
            print(f"{nm}: {len(items)} entries, {tb / 1e9:.1f} GB apparent")
        print("A agent_I pair verify: ", tree_bytes(ARCH / 'agent_I')[0] / 1e9, "GB top /",
              tree_bytes(SESS / 'agent_I')[0] / 1e9, "GB session")
        return

    # ---- phase A: agent_I duplicate
    top_ai, sess_ai = ARCH / "agent_I", SESS / "agent_I"
    if VERIFY_P.exists():
        V = json.loads(VERIFY_P.read_text(encoding="utf-8"))
    else:
        V = {}
    if V.get("deleted_top"):
        log("A: already done")
    elif not top_ai.exists():
        log("A: top agent_I already absent")
    else:
        if not V.get("identical"):
            log("A: hashing both agent_I trees in full (~240 GB read)")
            h_top = hash_tree(top_ai)
            h_sess = hash_tree(sess_ai)
            mism = sorted(k for k in set(h_top) | set(h_sess)
                          if h_top.get(k) != h_sess.get(k))
            V = dict(schema="agent_i_dup_verify_v1", time=time.strftime("%Y-%m-%d %H:%M"),
                     top=str(top_ai), session=str(sess_ai), n_top=len(h_top), n_session=len(h_sess),
                     identical=(not mism), mismatches=mism[:50], sha256_top=h_top)
            VERIFY_P.write_text(json.dumps(V, indent=1), encoding="utf-8")
        if V["identical"]:
            V["deleting_top"] = True
            VERIFY_P.write_text(json.dumps(V, indent=1), encoding="utf-8")
            rm(top_ai)
            V["deleted_top"] = True
            VERIFY_P.write_text(json.dumps(V, indent=1), encoding="utf-8")
            log(f"A: top agent_I deleted ({V['n_top']} files verified identical to the session copy)")
        else:
            log(f"A: NOT identical ({len(V['mismatches'])}+ mismatches) -- NOTHING deleted; agent_I excluded from the move")

    # ---- phases B, C, D
    fails = 0
    fails += run_list("B rf1_MOVE+b1", [RF / e for e in rf_items], FDST / "rf1_cold", led)
    fails += run_list("C archive_top", top_items, FDST / "archive_s12_20260925", led)
    fails += run_list("D archive_session", sess_items,
                      FDST / "archive_s12_20260925" / "session_4a6a0a52_20261001_03", led)

    # ---- phase E: pointers and summary
    (ARCH / "ARCHIVE_LOCATION.md").write_text(
        "# Archive moved to cold storage (2026-10-03)\n\n"
        f"Everything except the catalogues, logs, and the resumable F80 Stage D tile folders (`_work_rollout_*`, "
        f"`_work_refit_*`, `_work_medium_m3`) was MOVED, hash-verified, to `{FDST}\\archive_s12_20260925\\` "
        f"(rf1's superseded generations to `{FDST}\\rf1_cold\\`).\n\n"
        "- Ledger with per-file sha256: `v3_new_world/modeling/registry/COLD_MOVE_LEDGER_20261003.json`\n"
        "- The duplicate top-level `agent_I` was deleted after a complete paired hash inventory "
        "(`registry/AGENT_I_DUP_VERIFY_20261003_v1.json`); the session copy is the canonical one, on F:.\n"
        "- The medium pilot RECORD generations (m1/m2) stay in rf1 until W1's stage-ladder measurements finish.\n"
        "- Authority: the author, 2026-10-03 ('move files to f and delete per proposed plan'; 'move now'); "
        "CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md §5/§5a.\n", encoding="utf-8")
    du_c = shutil.disk_usage("C:\\")
    du_f = shutil.disk_usage("F:\\")
    summ = dict(finished=time.strftime("%Y-%m-%d %H:%M"), hours=round((time.time() - t0) / 3600, 2), failures=fails,
                moved=sum(1 for e in led["entries"].values() if e.get("status") == "moved"),
                moved_gb=round(sum(e.get("bytes", 0) for e in led["entries"].values() if e.get("status") == "moved") / 1e9, 1),
                c_free_gb=round(du_c.free / 1e9), f_free_gb=round(du_f.free / 1e9))
    (REG / "COLD_MOVE_SUMMARY_20261003.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    log(f"ALL DONE: {json.dumps(summ)}")


if __name__ == "__main__":
    main()
