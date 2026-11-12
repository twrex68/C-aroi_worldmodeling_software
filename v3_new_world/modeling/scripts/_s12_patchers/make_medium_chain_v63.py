"""Extend the existing held runner with one diagnostic feedback entry.

Every existing function, selection and production declaration remains unchanged.
The new route checks exact dependency identities in refinement_feedback.execute.
"""
from pathlib import Path
import ast

root = Path(__file__).resolve().parents[1]
old = (root / 'c1_s12_medium_chain_v62.py').read_text(encoding='utf-8')
text = old
def replace(a, b):
    global text
    assert text.count(a) == 1, a
    text = text.replace(a, b)

replace('and "--receiving-join-slice" not in sys.argv:',
        'and "--receiving-join-slice" not in sys.argv and "--refinement-feedback" not in sys.argv:')
replace('if __name__ == "__main__":\n    if "--compare-saved" in sys.argv:', '''def _refinement_feedback():
    """One identity-bound feedback step; all production holds remain active."""
    from world_model.refinement_feedback import execute
    ap = argparse.ArgumentParser()
    ap.add_argument('--refinement-feedback', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--resume', action='store_true')
    a = ap.parse_args()
    result = execute(Path(a.refinement_feedback).resolve(), PV.PROJECT, Path(a.out).resolve(), resume=a.resume)
    print(json.dumps(dict(generation_id=result['state']['generation_id'],
        terrain_changed=result['state']['terrain_changed'],
        required_recomputation=result['state']['required_recomputation'],
        cycle_complete=False, production_authorized=False)))


if __name__ == "__main__":
    if "--compare-saved" in sys.argv:''')
replace('    elif "--receiving-join-slice" in sys.argv: _receiving_join_slice()',
        '    elif "--receiving-join-slice" in sys.argv: _receiving_join_slice()\n    elif "--refinement-feedback" in sys.argv: _refinement_feedback()')
text = text.replace('"""c1_s12_medium_chain_v62.py', '"""c1_s12_medium_chain_v63.py: diagnostic terrain feedback route.\n\nInherited c1_s12_medium_chain_v62.py', 1)
# Normalize inherited module-documentation punctuation to the author style law.
text = text.replace(chr(8212), '-')
text = '\n'.join(line.rstrip() for line in text.splitlines()) + '\n'
functions = lambda s: {n.name: ast.dump(n) for n in ast.parse(s).body if isinstance(n, ast.FunctionDef)}
before, after = functions(old), functions(text)
assert all(after[k] == v for k, v in before.items())
assert set(after)-set(before) == {'_refinement_feedback'}
dest = root / 'c1_s12_medium_chain_v63.py'
assert not dest.exists()
dest.write_text(text, encoding='utf-8')
