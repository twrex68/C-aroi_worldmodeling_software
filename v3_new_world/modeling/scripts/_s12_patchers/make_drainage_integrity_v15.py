"""Extend the existing hybrid breacher with opt-in endpoint grades and barriers.
REUSE CHECK: v14.hybrid_flood remains the solver; no alternate path algorithm.
Defaults retain the old arithmetic. A barrier excludes a numerical flood front,
not the published physical terrain or its final raw routing obligations.
"""
from pathlib import Path
import ast

def main():
    root=Path(__file__).resolve().parents[1];old=(root/'l3_drainage_integrity_v14.py').read_text(encoding='utf-8')
    new=old.replace('repair_trigger=None, isolate_abandoned=False):',
        'repair_trigger=None, isolate_abandoned=False, barriers=None, adapt_grade=False, grade_floor=0.0):',1)
    new=new.replace('visited = np.zeros(N, np.uint8)','visited = np.zeros(N, np.uint8)\n    if barriers is not None:\n        for i in range(N):\n            if barriers[i]: visited[i] = 1',1)
    needle='                n_trace += 1\n'
    addition='''                n_trace += 1
                grade = eps_per_m
                if adapt_grade:
                    # The first lower endpoint on this existing flood route
                    # bounds the feasible physical grade. Retain half its drop
                    # as headroom, never fabricate a raise at the pit.
                    probe = c
                    last = nb
                    length = 0.0
                    found = False
                    while probe >= 0:
                        length += _step_m(last // W, last % W,
                            probe // W - last // W, probe % W - last % W, geo)
                        if z[probe] < z[nb]:
                            grade = min(grade, 0.5 * (z[nb] - z[probe]) / length)
                            found = True
                            break
                        if locked[probe] or outlet[probe]: break
                        last = probe
                        probe = back[probe]
                    if not found or grade < grade_floor:
                        n_abandon += 1
                        if isolate_abandoned: continue
                        n = _heap_push(hz, hi, n, z[nb], nb)
                        continue
'''
    assert new.count(needle)==1;new=new.replace(needle,addition)
    # Only the selected kernel's trace equations change, not other functions.
    start=new.index('def hybrid_flood(');end=new.index('\ndef fill_eps(',start)
    body=new[start:end].replace('eps_per_m * s','grade * s').replace('eps_per_m * spath','grade * spath')
    new=new[:start]+body+new[end:]
    a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
    b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
    assert all(b[k]==v for k,v in a.items() if k!='hybrid_flood')
    target=root/'l3_drainage_integrity_v15.py';assert not target.exists();target.write_bytes(new.encode('utf-8'))
if __name__=='__main__':main()
