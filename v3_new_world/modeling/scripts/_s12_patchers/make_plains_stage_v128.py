"""Carry the current 7-15 district-example law into the next producer.

Retain v127 and its pinned proofs. Only bank-count guards, corresponding
documentation/diagnostics and the module version label change. No terrain
algorithm, default, qualification gate or existing chain binding is changed.
"""
from pathlib import Path
import ast

root = Path(__file__).resolve().parents[1]
old = (root/'l3_plains_stage_v127.py').read_text(encoding='utf-8')
assert old.count('6<=len(banks)<=12') == 9
text = old.replace('6<=len(banks)<=12', '7<=len(banks)<=15')
text = text.replace('6-12', '7-15')
text = text.replace('l3_plains_stage_v127.py', 'l3_plains_stage_v128.py')
text = text.replace(chr(8212), '-')
text = '\n'.join(line.rstrip() for line in text.splitlines())+'\n'
# Apart from the approved contract and inherited prose normalization, every
# function is unchanged. The old file remains the immutable comparison oracle.
normalized = old.replace('6<=len(banks)<=12', '7<=len(banks)<=15').replace('6-12', '7-15')
normalized = normalized.replace('l3_plains_stage_v127.py', 'l3_plains_stage_v128.py').replace(chr(8212), '-')
assert ast.dump(ast.parse(text)) == ast.dump(ast.parse(normalized))
assert text.count('7<=len(banks)<=15') == 9 and '6<=len(banks)<=12' not in text
dest = root/'l3_plains_stage_v128.py'
assert not dest.exists()
dest.write_bytes(text.encode('utf-8'))
