"""Independent saved-control and interface oracle, without adapter calls.

REUSE CHECK: direct bilinear readback from the established unit-support
verifier, spherical metric constants, and vectorized eight-neighbor checks.
Boundary verification queries a sphere tree only where a rigorous distance
lower bound can intersect the collar, not over the expensive deep interior.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from scipy.spatial import cKDTree
import cearoi_metric_v1 as M
import cearoi_s12_sheet_geom_v3 as G

R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
    source=B/'mri12/prepare_r2/out';p=read(source/'PROFILE.json');f=p['metric_frame'];h,w=f['H'],f['W']
    assert sha(source/'CONTROLS.npz')==p['controls_sha256']
    for item in p['inputs'].values():assert sha(R/item['path'])==item['sha256']
    for rel,expected in p['code'].items():assert sha(R/rel)==expected
    with np.load(source/'CONTROLS.npz',allow_pickle=False) as d:controls={k:d[k] for k in d.files}
    with np.load(R/p['inputs']['support']['path'],allow_pickle=False) as d:
        z=d['baseline_m'];authored=d['authored_protected']|d['water']
    ay,ax=p['anchor_yx'];authored[ay,ax]=True
    assert np.array_equal(authored,controls['authored_fixed']) and float(z[ay,ax])==p['anchor_height_m']
    halo=np.empty((h+2,w+2),np.float32);halo[1:-1,1:-1]=z
    fy,fx=controls['halo_yx'].T;halo[fy+1,fx+1]=controls['halo_height_m']
    assert len(set(map(tuple,controls['halo_yx'])))==2*(h+w)+4
    lat=f['lat_n']-(fy+.5)*f['dlat_deg'];lon=f['lon_w']+(fx+.5)*f['dlon_deg']
    ny,nx=G.sheet_geom('lp').inverse(lat,lon)
    with np.load(R/p['inputs']['native']['path'],allow_pickle=False) as d:
        base=d['height'].astype(float);oy,ox=d['origin_yx']
    ny-=oy;nx-=ox;iy,ix=np.floor(ny).astype(int),np.floor(nx).astype(int);dy,dx=ny-iy,nx-ix
    expected=((1-dy)*((1-dx)*base[iy,ix]+dx*base[iy,ix+1])+dy*((1-dx)*base[iy+1,ix]+dx*base[iy+1,ix+1])).astype(np.float32)
    assert np.all(np.abs(expected.astype(float)-controls['halo_height_m'])<=np.abs(np.spacing(expected)))
    # Exact spherical boundary oracle: the infinite meridians and constant-
    # latitude edges supply lower bounds. Only near-edge cells need tree queries.
    border=np.zeros((h,w),bool);border[[0,-1],:]=True;border[:,[0,-1]]=True
    by,bx=np.nonzero(border);blat=f['lat_n']-(by+.5)*f['dlat_deg'];blon=f['lon_w']+(bx+.5)*f['dlon_deg']
    tree=cKDTree(M.unit_xyz(blat,blon));radius=M.RADIUS_KM*1000;verified_collar=0
    lon=f['lon_w']+(np.arange(w)[None,:]+.5)*f['dlon_deg'];west=lon[0,0];east=lon[0,-1]
    north=f['lat_n']-.5*f['dlat_deg'];south=f['lat_n']-(h-.5)*f['dlat_deg']
    for start in range(0,h,64):
        rows=np.arange(start,min(start+64,h))[:,None];la=f['lat_n']-(rows+.5)*f['dlat_deg']
        bound=np.broadcast_to(np.radians(np.minimum(north-la,la-south))*radius,(len(rows),w)).copy()
        for edge in (west,east):
            bound=np.minimum(bound,radius*np.arcsin(np.abs(np.cos(np.radians(la))*np.sin(np.radians(lon-edge)))))
        cy,cx=np.nonzero(bound<p['context_width_m']+1e-5);actual=np.zeros(bound.shape,bool)
        chord,_=tree.query(M.unit_xyz(la[cy,0],lon[0,cx]),workers=1)
        actual[cy,cx]=2*radius*np.arcsin(np.clip(chord/2,0,1))<p['context_width_m']
        assert np.array_equal(actual,controls['context_fixed'][start:start+len(rows)])
        verified_collar+=actual.size
    assert np.array_equal(controls['editable_proposal'],~(controls['context_fixed']|authored))
    # Independent raw receiver calculation, in row chunks, including exterior
    # neighbors. No producer router, root finder, or status flag is trusted.
    dirs=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    north_km=float(np.float32(f['dlat_deg']*M.KM_PER_DEG))
    def choose(yy,xx):
        yy,xx=np.broadcast_arrays(yy,xx)
        here=halo[yy+1,xx+1].astype(float);best=np.full(yy.shape,-1.);ry=np.full(yy.shape,-999,np.int32);rx=ry.copy()
        latitude=f['lat_n']-(yy+.5)*f['dlat_deg']
        east_km=(f['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(latitude))).astype(np.float32).astype(float)
        for dy,dx in dirs:
            yt,xt=yy+dy,xx+dx;valid=(yt>=-1)&(yt<=h)&(xt>=-1)&(xt<=w)
            neighbor=halo[np.clip(yt+1,0,h+1),np.clip(xt+1,0,w+1)]
            length=np.hypot(dy*north_km,dx*east_km)*1000
            slope=(here-neighbor)/length
            take=valid&(neighbor<here)&(slope>best)
            best[take]=slope[take];ry[take]=yt[take];rx[take]=xt[take]
        return ry,rx
    receiver=np.empty((h,w),np.int32);exits=[]
    for start in range(0,h,64):
        yy=np.arange(start,min(start+64,h))[:,None];xx=np.arange(w)[None,:]
        ry,rx=choose(yy,xx);outside=(ry>=-1)&((ry==-1)|(ry==h)|(rx==-1)|(rx==w))
        row,col=np.nonzero(outside)
        exits.extend(zip((row+start).tolist(),col.tolist(),ry[outside].tolist(),rx[outside].tolist()))
        receiver[start:start+len(yy)]=np.where((ry>=0)&(ry<h)&(rx>=0)&(rx<w),ry*w+rx,-1)
    assert sorted(exits)==sorted(map(tuple,controls['outgoing_yxyx']))
    ry,rx=choose(fy,fx);incoming=(ry>=0)&(ry<h)&(rx>=0)&(rx<w)
    entries=list(zip(fy[incoming],fx[incoming],ry[incoming],rx[incoming]))
    assert sorted(entries)==sorted(map(tuple,controls['incoming_yxyx']))
    ports=np.zeros((h,w),bool)
    for yy,xx,_,_ in exits:ports[yy,xx]=True
    assert np.array_equal(ports,controls['outlets'])
    roots=np.arange(z.size,dtype=np.int32);linked=receiver.ravel()>=0;roots[linked]=receiver.ravel()[linked]
    for _ in range(z.size.bit_length()+1):
        nxt=roots[roots]
        if np.array_equal(nxt,roots):break
        roots=nxt
    else:raise AssertionError('Raw receiver cycle')
    reached=int(ports.ravel()[roots].sum())
    assert reached==p['raw_cells_reaching_witnessed_ports']
    assert int(((receiver<0)&~ports).sum())==p['raw_unaccounted_terminals']
    assert not p['execution_ready'] and not p['real_unit_generated']
    report=dict(passed=True,profile_sha256=sha(source/'PROFILE.json'),controls_sha256=sha(source/'CONTROLS.npz'),
        checked_cells=z.size,collar_cells_checked=verified_collar,halo_samples_checked=len(expected),
        incoming_edges=len(entries),outgoing_edges=len(exits),raw_cells_reaching_ports=reached,
        exact_authored_anchor=True,all_receivers_recomputed=True,production_authorized=False)
    (a.out/'VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report))


if __name__=='__main__':main()
