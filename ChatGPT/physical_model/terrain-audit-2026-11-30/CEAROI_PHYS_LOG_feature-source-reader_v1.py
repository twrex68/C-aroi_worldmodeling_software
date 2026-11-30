"""Read source bytes and expose polar, fjord and local feature operations."""
import ast
import difflib
import json
import re
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity

GROUPS={'l3_polnaria_elev':'v3_new_world/modeling/scripts/l3_polnaria_elev*.py',
        'l3_polnaria_extract':'v3_new_world/modeling/scripts/l3_polnaria_extract*.py',
        'l3_polnaria_orogeny':'v3_new_world/modeling/scripts/l3_polnaria_orogeny.py',
        'c1_fjord_regions':'v3_new_world/modeling/scripts/c1_fjord_regions_v*.py',
        'l3_clip_coast_splice':'v3_new_world/modeling/scripts/l3_clip_coast_splice_v*.py',
        'c1_rift_canyon':'v3_new_world/modeling/scripts/c1_rift_canyon_v*.py',
        'l3_glyphs':'modeling/cearoi_model/scripts/l3_glyphs_v*.py',
        'cearoi_s12_sheet_geom':'v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v*.py'}

class RemoveDocs(ast.NodeTransformer):
    def visit(self,node):
        node=super().visit(node)
        if isinstance(node,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            if node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):
                node.body=node.body[1:] or [ast.Pass()]
        return node

def main(a):
    assert declared.record()['declaration']['no_world_region']
    rows=[]
    for family,pattern in GROUPS.items():
        files=sorted(a.root.glob(pattern),key=lambda p:int(re.search(r'_v(\d+)',p.name).group(1)) if re.search(r'_v(\d+)',p.name) else 0)
        previous=[]
        with (a.out/('CEAROI_PHYS_LOG_source-'+family.replace('_','-')+'_v1.txt')).open('w',encoding='utf-8') as stream:
            for path in files:
                tree=ast.parse(path.read_text(encoding='utf-8-sig'))
                claim=ast.get_docstring(tree)
                normalized=ast.unparse(RemoveDocs().visit(tree)).splitlines()
                stream.write('\nSOURCE '+str(path)+'\nSHA256 '+file_identity(path)['sha256']+'\n')
                if not previous:stream.write('FIRST EXECUTABLE BASELINE\n'+'\n'.join(normalized)+'\n')
                else:
                    stream.write('ADJACENT EXECUTABLE DELTA\n')
                    stream.writelines(line+'\n' for line in difflib.unified_diff(previous,normalized,n=3,lineterm=''))
                rows.append(dict(family=family,path=str(path),identity=file_identity(path),claim_unverified=claim,
                    normalized_lines=len(normalized),semantic_review='PENDING_READING',execution='NOT_ESTABLISHED'))
                previous=normalized
    (a.out/'CEAROI_PHYS_LOG_feature-source-roster_v1.json').write_text(json.dumps(dict(records=rows,terrain_generated=False),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':dispatch(main)
