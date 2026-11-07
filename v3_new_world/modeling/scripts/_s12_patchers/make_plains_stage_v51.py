"""Preserve actual fixed receiving cuts while placing complete source units.
REUSE CHECK: F50 source placement, exact loop proof and forest feasibility.
Only the optional boundary-port admissibility rule changes; default exact.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v50.py').read_text(encoding='utf-8');s=old
s=s.replace('destination_offsets,free_direction):','destination_offsets,free_direction,ports,guard_ports):')
s=s.replace('if not free[p] or owner[p]>0 or reserved[p]:ok=False;break','if not free[p] or owner[p]>0 or reserved[p]:ok=False;break\n                if guard_ports and ports[p]!=ports[q]:ok=False;break')
s=s.replace('cut_correspondence="baseline_direction"):', 'cut_correspondence="baseline_direction",preserve_fixed_ports=False):')
s=s.replace('kernel=njit(cache=False)(_earth_target_branch_batch);started=', '''ports=np.arange(base.size,dtype=np.int64)
    if preserve_fixed_ports:
        ports[ids]=recv.ravel()[ids]
        if np.any(ports[ids]<0):raise ValueError('Editable terminal has no fixed receiving port')
        for _ in range(base.size.bit_length()+1):
            following=ports[ports]
            if np.array_equal(following,ports):break
            ports=following
        if np.any(free.ravel()[ports[ids]]):raise ValueError('Unresolved fixed receiving port')
    kernel=njit(cache=False)(_earth_target_branch_batch);started=''')
s=s.replace('cut_correspondence=="receiving_neighbour");cursor=stop','cut_correspondence=="receiving_neighbour",ports,preserve_fixed_ports);cursor=stop')
needle='    return result,report\n\n\n\ndef assemble_earth_target_branches'
# The source uses two blank lines. Locate the exact function boundary instead
# of replacing other helpers' return statements, as required by F46's lesson.
start=s.index('def plan_earth_target_branches(');end=s.index('def assemble_earth_target_branches',start)
part=s[start:end];assert part.count('    return result,report')==1
part=part.replace('    return result,report', '''    if preserve_fixed_ports:
        report['fixed_port_rule']='Every complete unit node and receiving node retain their original first immutable receiving sample; entire graph preserves fixed-to-fixed paths.'
    return result,report''')
s=s[:start]+part+s[end:]
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
assert {k for k in a if a[k]!=b[k]}=={'_earth_target_branch_batch','plan_earth_target_branches'}
dest=p/'l3_plains_stage_v51.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest())
