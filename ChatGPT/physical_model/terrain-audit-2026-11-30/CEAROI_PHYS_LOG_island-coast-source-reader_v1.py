"""Expose executable source baselines/deltas for audit reading, never import targets."""
import ast
import collections
import difflib
import json
import re

from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


FAMILIES = ('l3_world_island_field', 'l3_world_island_layout',
            'l3_world_island_outline', 'c1_farhold_track',
            'l3_sea_cliff_collapse', 'lib_moat', 'l3_shoreline_feather',
            'cearoi_shore_feather', 'l3_world_island_districts',
            'l3_world_island_standins', 'c1_world_island_frames',
            'c1_world_island_transform', 'c1_world_island_l8', 'c1_l8_world_islands')


class RemoveDocs(ast.NodeTransformer):
    def visit(self, node):
        node = super().visit(node)
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
                node.body = node.body[1:] or [ast.Pass()]
        return node


def main(a):
    assert declared.record()['declaration']['no_world_region']
    scripts = a.root/'v3_new_world/modeling/scripts'
    records, totals = [], collections.Counter()
    for family in FAMILIES:
        files = sorted(scripts.glob(family+'_v*.py'), key=lambda p:int(re.search(r'_v(\d+)',p.name).group(1)))
        output = a.out/('CEAROI_PHYS_LOG_source-'+family.replace('_','-')+'_v1.txt')
        previous = []
        with output.open('w',encoding='utf-8') as stream:
            for path in files:
                text = path.read_text(encoding='utf-8-sig')
                tree = ast.parse(text)
                claim = ast.get_docstring(tree)
                functions = [dict(name=n.name,line=n.lineno,end_line=n.end_lineno)
                    for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
                normalized = ast.unparse(RemoveDocs().visit(tree)).splitlines()
                stream.write('\nSOURCE '+str(path)+'\n')
                stream.write('SHA256 '+file_identity(path)['sha256']+'\n')
                if not previous:
                    stream.write('FIRST RETAINED EXECUTABLE BASELINE\n')
                    stream.write('\n'.join(normalized)+'\n')
                else:
                    stream.write('ADJACENT EXECUTABLE DELTA\n')
                    stream.writelines(line+'\n' for line in difflib.unified_diff(previous,normalized,n=3,lineterm=''))
                records.append(dict(family=family,path=str(path),identity=file_identity(path),
                    claim_unverified=claim,functions=functions,normalized_lines=len(normalized),
                    semantic_review='PENDING_HUMAN_READING',execution='NOT_PROVEN_BY_SOURCE'))
                previous = normalized
                totals[family] += 1
    (a.out/'CEAROI_PHYS_LOG_island-coast-source-roster_v1.json').write_text(
        json.dumps(dict(counts=dict(totals),records=records,terrain_generated=False),indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
