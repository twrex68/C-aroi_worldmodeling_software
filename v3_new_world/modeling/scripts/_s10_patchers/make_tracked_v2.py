from pathlib import Path
D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_tracked_run_v1.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('"""\nc1_tracked_run_v1.py -- run ANY producer with full provenance (R73-1, 2026-09-23).',
  '"""\nc1_tracked_run_v2.py -- v1 + SKIP ENTRIES ANOTHER RUN OWNS. v1 claimed every new top-level entry that\n'
  'appeared during its run window; when two tracked runs overlapped (2026-09-23: the ADQ-48 locator during\n'
  'Arisca-Ulthwain stage-1), it tried to write PROVENANCE.json into the other run\'s folder, was refused, and\n'
  'failed a COMPLETE run. v2: a new entry that already carries a PROVENANCE.json (or .provenance.json) is\n'
  'recorded as "claimed_by_other_run" and skipped; the run\'s own outcome is unaffected. Still: do not\n'
  'overlap tracked runs (a folder created by the other run before it writes provenance cannot be told apart).\n\n'
  'c1_tracked_run_v1.py -- run ANY producer with full provenance (R73-1, 2026-09-23).')
R('''    written = []
    if last["return_code"] == 0:
        for p in (MOD.parent.parent / q for q in last["new"]):
            if p.name.endswith(".provenance.json") or p.name == "PROVENANCE.json":
                continue''', '''    written, others = [], []
    if last["return_code"] == 0:
        for p in (MOD.parent.parent / q for q in last["new"]):
            if p.name.endswith(".provenance.json") or p.name == "PROVENANCE.json":
                continue
            own = (p / "PROVENANCE.json") if p.is_dir() else p.with_name(p.name + ".provenance.json")
            if own.exists():
                others.append(PV.rel(p))            # v2: another run's generation -- not ours
                continue''')
R('''                  modified_existing=last["modified_existing"], provenance=written,''',
  '''                  modified_existing=last["modified_existing"], provenance=written, claimed_by_other_run=others,''')
(D / "c1_tracked_run_v2.py").write_text(s, encoding="utf-8")
print("wrote c1_tracked_run_v2.py")
