"""Replay the unchanged independent checker against the single corrected candidate."""
from pathlib import Path
import ast,runpy
p=Path(__file__).parent;source=p/'source_gap_validation_20261106.py';dest=p/'source_gap_validation_20261106_r2.py'
text=source.read_text(encoding='utf-8').replace("source_gap_validation_20261106'","source_gap_validation_20261106_r2'").replace("_w_sgval_20261106'","_w_sgval_20261106_r2'").replace('source_gap_reconstruction_20261106/READBACK.json','source_gap_reconstruction_20261106_r2/READBACK.json')
ast.parse(text);assert not dest.exists();dest.write_text(text,encoding='utf-8');runpy.run_module('_scratch.source_gap_validation_20261106_r2',run_name='__main__')
