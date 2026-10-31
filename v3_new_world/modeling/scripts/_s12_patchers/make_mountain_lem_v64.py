"""REUSE CHECK: v63 already owns texture fitting and its pre-fit domain floor.
That fit reapplies its ceiling but omits the lower bound. Extend the same driver:
default scientific path unchanged; an explicit saved-fit repair reapplies only
the existing bound, retaining raw growth/checkpoints and the accepted outlet.
Inputs and expected scope are parameters, not feature-specific logic.
"""
import ast,hashlib,os
from pathlib import Path

ADDITION=r'''
def repair_saved_fit_floor():
    """Reapply the existing pre-fit bound after fitting, without erosion growth.
    The bound is min(prepared start, 1 m, finite ceiling), in the original FTP
    mask with its original guard. This is the bound already defined in main;
    no datum, new terrain formula or new water identity is introduced.
    """
    import argparse,hashlib,json,os
    import l3_source_support_v15 as NATIVE
    ap=argparse.ArgumentParser()
    ap.add_argument('--repair-fit-floor',action='store_true')
    for key in ('slug','field','lem','input-heights','out'):ap.add_argument('--'+key,required=True)
    ap.add_argument('--fit-texture-preserve',default='env=10;types=1,2')
    ap.add_argument('--ftp-guard',action='store_true')
    ap.add_argument('--expected-repair-cells',required=True,type=int)
    a=ap.parse_args();out=Path(a.out);assert not out.exists()
    def digest(p):
        h=hashlib.sha256()
        with Path(p).open('rb') as f:
            for chunk in iter(lambda:f.read(8*1024*1024),b''):h.update(chunk)
        return h.hexdigest()
    lem=Path(a.lem);field=Path(a.field)/f'{a.slug}_uplift_field.npz'
    paths=[Path(a.input_heights),field,lem/f'{a.slug}_lem_start.npy',lem/f'{a.slug}_lem_raw.npy',lem/f'{a.slug}_lem_domain.npy',lem/'report.json',lem/'pass_routes_v19.json',lem/'pass_frame_v19.npz']
    identities={str(p):digest(p) for p in paths}
    incoming=np.load(a.input_heights,mmap_mode='r');prepared=np.load(paths[2],mmap_mode='r');domain=np.load(paths[4],mmap_mode='r')
    with np.load(field) as f:
        native=NATIVE.native_downstream_field(f,np.s_[:,:],incoming)
        cls=native['cls'];ceiling=f['ceiling'];upl=f['upl_type'] if 'upl_type' in f else None;protect=f['protect']
    cfg=_parse_ftp(a.fit_texture_preserve)
    mask=(domain&np.isin(upl,np.array(cfg['types']))) if upl is not None else domain.copy()
    if a.ftp_guard:mask &= ~(protect|ndimage.binary_dilation(cls==5,iterations=3)|np.isin(cls,(7,9)))
    lower=np.minimum(prepared,1.)
    lower=np.where(np.isfinite(ceiling),np.minimum(lower,ceiling),lower).astype(np.float32)
    changed=mask&(incoming<lower)
    assert int(changed.sum())==a.expected_repair_cells,'Repair scope differs from approved measured scope'
    hard=native['held'].copy()
    for route in json.loads((lem/'pass_routes_v19.json').read_text()):hard[route['y'],route['x']]=True
    with np.load(lem/'pass_frame_v19.npz') as f:hard|=f['crest']|f['released']
    assert not (changed&hard).any(),'Existing lower bound would change a held control'
    z=np.array(incoming,copy=True);z[changed]=lower[changed]
    gates=NATIVE.check_native_downstream(native,incoming,z)
    gates.update(only_raising=bool(np.all(z>=incoming)),only_existing_fit_bound=bool(np.array_equal(z[changed],lower[changed])),
        outside_scope_exact=bool(np.array_equal(z[~changed],incoming[~changed])),hard_controls_exact=bool(np.array_equal(z[hard],incoming[hard])))
    assert all(gates.values())
    yy,xx=np.where(changed);report=dict(producer=Path(__file__).name,scope='post-fit-existing-bound-only',slug=a.slug,
        input_hashes=identities,erosion_recomputed=False,expected_cells=a.expected_repair_cells,changed_cells=int(changed.sum()),
        bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)],max_raise_m=float((z[changed]-incoming[changed]).max()),
        changed_flat_sha256=hashlib.sha256(np.flatnonzero(changed).astype('<i8').tobytes()).hexdigest(),
        rule='Original pre-fit min(prepared_start,1m,finite_ceiling) bound in original FTP mask after fit',gates=gates)
    assert all(digest(p)==h for p,h in identities.items()),'Input changed during repair'
    out.mkdir(parents=True)
    with (out/f'{a.slug}_elev_fit_floor.npy').open('xb') as f:np.save(f,z);f.flush();os.fsync(f.fileno())
    with (out/'fit_floor_report.json').open('x',encoding='utf8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(report),flush=True)

'''
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_mountain_lem_v63.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='e17a634aa0637b32a5f4dac5b3ba698c19dcf210904e2ac9039c25b6a667f22c'
    source=p.read_text(encoding='utf8');anchor='if __name__ == "__main__":\n    main()'
    assert source.count(anchor)==1
    replacement=ADDITION+'if __name__ == "__main__":\n    import sys\n    if "--repair-fit-floor" in sys.argv: repair_saved_fit_floor()\n    else: main()'
    body=source.replace(anchor,replacement);ast.parse(body);assert body.replace(replacement,anchor)==source
    with (here/'l3_mountain_lem_v64.py').open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
