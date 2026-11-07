"""Keep optional support extensions connected to the retained edit domain.
REUSE CHECK: S22/S21 all-terminal guards and existing component labels.
No new receiver/terrain definition; exclude unsupported new isolated slivers.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_source_support_v22.py').read_text(encoding='utf-8')
t=s.replace('def prepare_all_transfer_guards(height, valid, editable, metric):','def prepare_all_transfer_guards(height, valid, editable, metric, *, retained_support=None):')
mark='    allowed=editable&~guard;groups=[]';assert t.count(mark)==1
t=t.replace(mark,'''    allowed=editable&~guard;groups=[]
    if retained_support is not None:
        # ALL terrain subclasses retain 6-12 qualified GIS/image comparisons.
        # An approved edge extension must connect to existing support rather
        # than release isolated slivers along unrelated held boundaries.
        anchors=np.asarray(retained_support)
        if anchors.shape!=valid.shape or anchors.dtype.kind!='b' or not anchors.any() or np.any(anchors&~allowed):
            raise ValueError('Retained support must survive the terminal guards')
        lab,_=label(allowed,np.ones((3,3),bool));keep=np.unique(lab[anchors]);allowed&=np.isin(lab,keep)
''')
f=lambda a:{n.name:ast.dump(n) for n in ast.parse(a).body if isinstance(n,ast.FunctionDef)}
a,b=f(s),f(t);assert {k for k in a if a[k]!=b[k]}=={'prepare_all_transfer_guards'}
dest=p/'l3_source_support_v23.py';assert not dest.exists();dest.write_text(t,encoding='utf-8',newline='\n')
print('S23: optional connected extension; terminal identities unchanged')
