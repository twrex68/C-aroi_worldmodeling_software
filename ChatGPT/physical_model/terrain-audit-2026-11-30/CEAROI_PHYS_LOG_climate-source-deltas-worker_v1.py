"""Read selected source text/AST and executable deltas, never import targets."""
import ast
import difflib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def stripped(tree):
    for node in ast.walk(tree):
        if isinstance(node,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
            if node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):
                node.body.pop(0)
    return ast.unparse(tree)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    scripts=a.root/'v3_new_world/modeling/scripts';legacy=a.root/'modeling/cearoi_model/scripts'
    groups={
      'legacy-ocean':list(legacy.glob('l4_ocean_v*.py')),
      'repointed-ocean':list(scripts.glob('c1_l4_ocean_repointed_v*.py')),
      'currents':[scripts/'c1_l4_currents_v1.py'],
      'overflow':[scripts/'c1_l4_overflow_v2.py'],
      'air2d':list(scripts.glob('c1_l4_air2d_v*.py')),
      'winds':[p for p in scripts.glob('c1_l5_winds_v*.py') if p.stem.rsplit('_v',1)[1].isdigit()],
      'precip':list(scripts.glob('c1_l6_precip_v*.py')),
      'koppen':list(scripts.glob('c1_l7_koppen_v*.py'))}
    index=[]
    import re
    for group,paths in groups.items():
        paths.sort(key=lambda p:(int(re.search(r'_v(\d+)',p.stem).group(1)),p.name))
        previous=None;pieces=[]
        for path in paths:
            raw=path.read_text(encoding='utf-8-sig');tree=ast.parse(raw);code=stripped(tree)
            record=dict(group=group,path=str(path),identity=file_identity(path),lines=len(raw.splitlines()),
                functions=[dict(name=n.name,line=n.lineno,end=n.end_lineno) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))])
            if previous is None:
                pieces += ['# BASELINE '+path.name,code]
            else:
                pieces += ['# EXECUTABLE DELTA '+previous[0]+' -> '+path.name,
                    '\n'.join(difflib.unified_diff(previous[1].splitlines(),code.splitlines(),fromfile=previous[0],tofile=path.name,n=3))]
            previous=(path.name,code);index.append(record)
        output=a.out/('CEAROI_PHYS_LOG_climate-source-'+group+'_v1.txt')
        output.write_text('\n\n'.join(pieces)+'\n',encoding='utf-8')
    (a.out/'CEAROI_PHYS_LOG_climate-source-index_v1.json').write_text(json.dumps(dict(
        records=index,review_targets_imported=False,review_targets_executed=False,world_cells_read=0,
        interpretation='AST executable baselines and deltas are source evidence, not semantic conclusions or execution receipts.'),
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(files=len(index),groups={g:len(p) for g,p in groups.items()})),flush=True)


if __name__=='__main__':dispatch(main)
