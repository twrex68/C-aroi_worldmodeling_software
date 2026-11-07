"""Run the bounded diagnostic in GIS's existing environment without installs.
The GIS environment lacks numba. Keep the same algorithm in plain Python;
this small one-source diagnostic is bounded by the existing60sowner.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/source_gap_natural_course_20261106.py').read_text(encoding='utf-8')
new=old.replace("out=ev/'source_gap_cases_20261106_r2';work=ev/'_w_sgcn_20261106'","out=ev/'source_gap_cases_20261106_r3';work=ev/'_w_sgcn_20261106_r3'").replace(' from numba import njit\n','').replace(' @njit(cache=False)\n','')
ast.parse(new);dest=p/'_scratch/source_gap_natural_course_20261106_r3.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
