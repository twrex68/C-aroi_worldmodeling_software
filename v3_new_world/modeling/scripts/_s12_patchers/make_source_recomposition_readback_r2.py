"""Parameterize existing saved-array diagnostic; equations/checks unchanged."""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/source_recomposition_readback_20261106.py').read_text(encoding='utf-8')
old=old.replace('import os,json,hashlib,contextlib,sys,traceback,time','import os,json,hashlib,contextlib,sys,traceback,time,argparse')
old=old.replace("root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_recomposition_readback_20261106';work=ev/'_w_srr_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')", "ap=argparse.ArgumentParser();ap.add_argument('--composition',required=True);ap.add_argument('--out',required=True);ap.add_argument('--work',required=True);args=ap.parse_args()\nroot=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=Path(args.out);work=Path(args.work);out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')")
old=old.replace('import l3_plains_stage_v105 as F','import l3_plains_stage_v106 as F').replace("src=ev/'source_branch_replacement_20261106_r2'","src=Path(args.composition)").replace('context_collar_cells=48);assert','context_collar_cells=48,replacement_context=True);assert')
old=old.replace('SAVED_FIELD_REPLAY_EXACT; ORIGINAL_SERIALIZATION_FAILURE_PRESERVED','CORRECTED_CONTEXT_REPLAY_EXACT; PRIOR_FIELDS_PRESERVED').replace("original_owner_state='WORKER_FAILURE'","original_owner_state='WORKER_EXITED'")
ast.parse(old);dest=p/'_scratch/source_recomposition_readback_20261106_r2.py';assert not dest.exists();dest.write_text(old,encoding='utf-8');print(dest)
