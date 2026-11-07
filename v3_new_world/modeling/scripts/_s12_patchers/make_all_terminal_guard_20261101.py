"""REUSE CHECK: S20 raw D8/transfer guard, S18 one-terminal ownership proof.
Extend the same guard to retain every baseline terminal domain; no selected
water identity, discarded second exit or changed router. Inherited ASTs exact.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];parent=p/'l3_source_support_v20.py'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='4fd6a18d60d124ce4ae558a23ea39474bdfbc8c41a28a2fa5406f89e88bf6a8a'
s=parent.read_text(encoding='utf-8')
addition='''
def prepare_all_transfer_guards(height, valid, editable, metric):
    """Keep all existing terminal domains, with exact D8 interface stencils.

    No geography is reclassified and no receiving water invented. ALL terrain
    subclasses retain the 6-12 fine-GIS/image pre/post comparison requirement.
    The resulting masks prepare ownership, not a carving or fidelity admission.
    """
    from scipy.ndimage import binary_dilation, label
    if editable.shape!=valid.shape or editable.dtype.kind!='b' or np.any(editable&~valid):
        raise ValueError('Editable transfer registration')
    before=raw_drainage_transfer(height,valid,metric)
    t=before['terminals'];h,w=t.shape;interface=np.zeros(t.shape,bool)
    for dy,dx in ((0,1),(1,-1),(1,0),(1,1)):
        y0=max(0,-dy);y1=min(h,h-dy);x0=max(0,-dx);x1=min(w,w-dx)
        a=np.s_[y0:y1,x0:x1];b=np.s_[y0+dy:y1+dy,x0+dx:x1+dx]
        different=valid[a]&valid[b]&(t[a]!=t[b]);interface[a]|=different;interface[b]|=different
    guard=interface|binary_dilation(before['edge'],np.ones((3,3),bool))
    allowed=editable&~guard;groups=[]
    for terminal in np.unique(t[editable]):
        original=editable&(t==terminal);active=allowed&(t==terminal)
        if not before['edge'].ravel()[terminal]:raise ValueError('Internal baseline pit requires a separate disposition')
        groups.append(dict(terminal=int(terminal),original_cells=int(original.sum()),allowed_cells=int(active.sum()),
            components=int(label(active,np.ones((3,3),bool))[1])))
    if not allowed.any():raise ValueError('No guarded source ownership')
    return allowed,before,dict(status='ALL_BASELINE_TERMINALS_RETAINED_NOT_ADMISSION',groups=groups,
        original_editable_cells=int(editable.sum()),allowed_cells=int(allowed.sum()),
        held_interface_cells=int((editable&guard).sum()),stencil_radius_cells=1,
        limitations=['Fixed-neighbour dominance and per-cell terminal verification remain mandatory after fitting.',
                    'Context-edge identities do not assign receiving-water names or alter native geography.'])

'''
at=s.index('def verify_drainage_transfer(');new=s[:at]+addition+s[at:]
functions=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
old,after=functions(s),functions(new);assert all(after[k]==v for k,v in old.items())
(p/'l3_source_support_v21.py').write_text(new,encoding='utf-8',newline='\n')
