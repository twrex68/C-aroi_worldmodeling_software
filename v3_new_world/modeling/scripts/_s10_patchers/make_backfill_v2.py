"""make_backfill_v2.py -- build c1_provenance_backfill_pass2_v2.py from v1: + the lever-D chain logs (_leverD_*)."""
from pathlib import Path

D = Path(__file__).resolve().parents[1]
dst = D / "c1_provenance_backfill_pass2_v2.py"
assert not dst.exists()
s = (D / "c1_provenance_backfill_pass2_v1.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('"""\nc1_provenance_backfill_pass2_v1.py', '"""\nc1_provenance_backfill_pass2_v2.py -- v1 + the lever-D chain logs (_leverD_*, c1_pass2_leverD_chain_v1.ps1).\n\nc1_provenance_backfill_pass2_v1.py')
R('''    (r"^_leverC_.+_attempt\\d+\\.log$", "R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
     "stdout of one step attempt of the lever-C chain (the step is in the file name)"),''',
  '''    (r"^_leverC_.+_attempt\\d+\\.log$", "R81 lever C", "c1_pass2_leverC_chain_v1.ps1",
     "stdout of one step attempt of the lever-C chain (the step is in the file name)"),
    (r"^_leverD_.+_attempt\\d+\\.log$", "R81 lever D", "c1_pass2_leverD_chain_v1.ps1",
     "stdout of one step attempt of the lever-D chain (the step is in the file name)"),''')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name)
