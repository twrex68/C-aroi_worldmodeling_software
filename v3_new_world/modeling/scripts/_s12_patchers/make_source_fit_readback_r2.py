"""Parameterize existing independent readback for a declared routing ablation."""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/source_recomposition_fit_readback_20261106.py').read_text(encoding='utf-8')
old=old.replace('import json,os,hashlib,contextlib','import json,os,hashlib,contextlib,argparse')
old=old.replace("root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_recomposition_fit_readback_20261106';work=ev/'_w_srfr_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')", "ap=argparse.ArgumentParser();ap.add_argument('--fit',required=True);ap.add_argument('--out',required=True);ap.add_argument('--work',required=True);ap.add_argument('--context-ablation',action='store_true');args=ap.parse_args()\nroot=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=Path(args.out);work=Path(args.work);out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')")
old=old.replace("fit=ev/'source_recomposition_fit_20261106'","fit=Path(args.fit)")
old=old.replace("assert np.all(raw['terminals'][valid]==terminal)","all_at_terminal=bool(np.all(raw['terminals'][valid]==terminal))\n if not args.context_ablation:assert all_at_terminal")
old=old.replace('all_raw_d8_cells_at_terminal=True,','all_raw_d8_cells_at_terminal=all_at_terminal,cells_at_terminal=int(np.sum(raw[\'terminals\'][valid]==terminal)),context_ablation_not_adopted=args.context_ablation,')
old=old.replace('near_numeric_edges=int(flat.sum()),longest_connected',"raw_unintended_pits=int(np.sum(valid&(raw['receivers']<0)))-1,near_numeric_edges=int(flat.sum()),longest_connected",1)
ast.parse(old);dest=p/'_scratch/source_recomposition_fit_readback_20261106_r2.py';assert not dest.exists();dest.write_text(old,encoding='utf-8');print(dest)
