"""Fluvial dry banks from the accepted dry owner, local plain crest and actual constructed water."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import POLICY,dispatch,prior,write
from world_model.evidence.wa33.hydrology import fill

HERE=Path(__file__).resolve().parent
WA='northeastern-lake-to-existing-estuary-50m-v1'
PACK='restart/northeastern-drawn-river/lake-to-estuary-v1/terrain-controls.npz'
HALO=4
SY,SX=45,29


def form(stage,crest,owner,rough,dy,dx):
    """Return shaped dry banks along the eligible riverward side of the plain."""
    wet=np.isfinite(stage)
    if not wet.any():
        return np.full_like(stage,np.nan)
    distance,indices=ndimage.distance_transform_edt(~wet,sampling=(dy,dx),return_indices=True)
    toe=stage[tuple(indices)]
    # From the boundary halfway between centres to the former bank shoulder.
    dist=np.maximum(0.,distance-.5*np.minimum(dx,dy))
    # The local shoreline's curvature widens a depositional shoulder and narrows
    # the facing cut bank. Fine swales are suppressed at the lip and the toe.
    curvature=ndimage.gaussian_laplace(dist,5.)/3.
    width=1020.+180.*np.tanh(curvature)+105.*np.tanh(rough)
    fraction=np.clip(dist/width,0.,1.)
    smooth=fraction*fraction*(3.-2.*fraction)
    rise=crest-toe
    shape=smooth-.03*np.maximum(0.,rough)*16.*fraction**2*(1.-fraction)**2
    bank=toe+rise*np.maximum(shape,.06*fraction)
    use=(~wet)&owner&(dist<width)&(rise>=.5)&(toe>0)
    return np.where(use,bank,np.nan)


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    survey=HERE/'survey_r1/out'
    survey_info=load_json(survey/'SURVEY.json')
    assert file_identity(survey/'NATIVE.npz')==survey_info['native_inputs']
    with np.load(survey/'NATIVE.npz') as f:
        box=f['box'];eligible=f['eligible'];native_crest=f['datum_m']
    with np.load(prior(store,WA,PACK)) as f:
        old=f['coords'];stage=f['water_m'];marine=f['sea_block']
        dlat=float(f['dlat_deg']);dlon=float(f['dlon_deg']);lat0=float(f['latitude_at_y0']);lon0=float(f['longitude_at_x0'])
    lookup={tuple(p):k for k,p in enumerate(old)}
    native_water=np.zeros_like(eligible)
    native_water[tuple((old-box[:2]).T)]=True
    valid=ndimage.binary_dilation(native_water,structure=np.ones((3,3)))&eligible
    positions=np.argwhere(valid|native_water)+box[:2]
    ids={tuple(p):k for k,p in enumerate(positions)}
    sea=np.zeros(len(positions),bool);original=np.zeros(len(positions),bool)
    z=np.full((len(positions),SY,SX),np.nan)
    for k,p in enumerate(old):
        t=ids[tuple(p)];z[t]=stage[k];sea[t]=marine[k];original[t]=True
    wet=np.isfinite(z);work=z.copy()
    y0,x0=positions.min(axis=0)
    dy=10512070.*np.deg2rad(dlat)
    dx=10512070.*np.deg2rad(dlon)*np.cos(np.deg2rad(lat0-positions[:,0].mean()*SY*dlat))
    rng=np.random.default_rng(3302)
    noise=rng.normal(size=(eligible.shape[0]*5+9,eligible.shape[1]*5+9))
    # Four native cells of interpolation support on each side are more than four
    # times the maximum 1.305 km bank width on this reach.
    for gy,gx in np.unique(positions//16,axis=0):
        group=np.flatnonzero(((positions//16)==[gy,gx]).all(axis=1))
        a,b=positions[group].min(axis=0)-HALO
        c,d=positions[group].max(axis=0)+1+HALO
        h,w=(c-a)*SY,(d-b)*SX
        local=np.full((h,w),np.nan)
        for j in range(a,c):
            for i in range(b,d):
                prior_id=lookup.get((j,i))
                if prior_id is not None:
                    r=(j-a)*SY;s=(i-b)*SX
                    local[r:r+SY,s:s+SX]=stage[prior_id]
        yy=a-box[0]+(np.arange(h)[:,None]-SY//2)/SY
        xx=b-box[1]+(np.arange(w)[None,:]-SX//2)/SX
        y,x=np.broadcast_arrays(yy,xx)
        target=ndimage.map_coordinates(native_crest,np.array([y,x]),order=1,mode='nearest')
        tex=ndimage.map_coordinates(noise,np.array([y*5+4,x*5+4]),order=3,prefilter=False,mode='nearest')
        owner=eligible[np.clip(np.floor(y+.5).astype(int),0,eligible.shape[0]-1),
                       np.clip(np.floor(x+.5).astype(int),0,eligible.shape[1]-1)]
        bank=form(local,target,owner,tex,dy,dx)
        for k in group:
            j,i=(positions[k]-[a,b])*[SY,SX]
            proposed=bank[j:j+SY,i:i+SX]
            new=np.isfinite(proposed)
            assert not np.any(new&wet[k])
            work[k,new]=proposed[new]
    dry=(~wet)&np.isfinite(work)
    contacts=np.array([[[ids.get((p[0]+a,p[1]+b),-1) for b in (-1,0,1)] for a in (-1,0,1)] for p in positions],np.int32)
    graded=fill(work,wet,sea,contacts)
    np.testing.assert_array_equal(graded[wet],z[wet])
    keep=dry & np.isfinite(graded)
    changes=graded[keep]-work[keep]
    assert changes.min()>=0. and changes.max()<2., (changes.min(),changes.max())
    land=np.where(keep,graded,np.nan)
    used=keep.any(axis=(1,2))
    new=args.out/'BANKS.npz'
    np.savez_compressed(new,coords=positions[used],height=land[used],native_subdivisions=[SY,SX],
                        lat0=lat0,lon0=lon0,dlat=dlat,dlon=dlon)
    byblock={}
    for by,bx in np.unique(positions[used]//96,axis=0):
        choose=((positions//96)==[by,bx]).all(axis=1)
        count=int(keep[choose].sum())
        byblock[f'{by}/{bx}']=count
    write(args.out/'BANKS.json',dict(status='PASS',land_positions=int(keep.sum()),dry_native_blocks=int(used.sum()),
          samples_by_block=byblock,disconnected_dry_withheld=int(dry.sum()-keep.sum()),repair_cells=int((changes>0).sum()),
          largest_local_raise_m=float(changes.max()),stage_unchanged=int(wet.sum()),packet=file_identity(new),
          source_release=WA,native_inputs=survey_info['native_inputs'],bank_code=file_identity(Path(__file__)),
          registry=declared.record()['registry_sha256']))


if __name__=='__main__':
    dispatch(main)
