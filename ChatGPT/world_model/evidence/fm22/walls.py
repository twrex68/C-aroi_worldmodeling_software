"""Sample R117's 100 m wall on the actual affine native shoreline at 50 and 250 m."""
import numpy as np
from mouth import D,geom,metric,output,read,save


def run(out,folder=None,shelf_folder=None):
    if folder is None:
        folder=D/'build_r1/out'
    if shelf_folder is None:
        shelf_folder=D/'build_r2/out'
    grade=read(folder/'GRADE.json')
    shelf=read(shelf_folder/'SHELF.json')
    depth=-grade['sill_m']
    geo=geom.sheet_geom('lp')
    with np.load(folder/'mouth_96_on.npz') as a:
        origin,cls,new,stage,z=(a[k] for k in ('origin_yx','native_class','new_channel','marine_stage_m','terrain_m'))
    wet=np.isfinite(stage)
    f,o=(np.array(grade['crossing'][k]) for k in ('fjord_cell','ocean_cell'))
    with np.load(folder/'mouth_96_off.npz') as a:
        parent=a['terrain_m']
    line=f+np.linspace(0,1,129)[:,None]*(o-f)
    iy,ix=(np.rint(line).astype(int)-origin).T
    center=line[int(np.argmax(np.where(new[iy,ix],parent[iy,ix],-np.inf)))]
    lat,lon=geo.latlon(*center)
    def metres(y,x):
        la,lo=geo.latlon(y,x)
        return np.stack([(la-lat)*metric.KM_PER_DEG*1000,
            metric.wrap_dlon(lo-lon)*np.cos(np.radians(lat))*metric.KM_PER_DEG*1000],axis=-1)
    jac=np.stack([metres(*(center+[1,0])),metres(*(center+[0,1]))])
    along=(o-f)@jac
    along/=np.linalg.norm(along)
    axes=np.array([along,[-along[1],along[0]]])
    native_to_chart=jac@axes.T
    # Native pixel boundaries are line segments. Count only wet/dry faces.
    segments=[]
    for axis in (0,1):
        near,far=(wet[:-1],wet[1:]) if axis==0 else (wet[:,:-1],wet[:,1:])
        for r,c in zip(*np.nonzero(near!=far)):
            mid=np.array([r,c],float)+origin
            mid[axis]+=.5
            delta=np.array([0.,.5]) if axis==0 else np.array([.5,0.])
            segments.append((np.vstack([mid-delta,mid+delta])-center)@native_to_chart)
    segments=np.array(segments)
    def nearwall(points):
        distance=np.full(len(points),100.)
        for a,b in segments:
            hit=np.all((points>=np.minimum(a,b)-100)&(points<=np.maximum(a,b)+100),axis=1)
            if hit.any():
                diff=points[hit]-a
                vec=b-a
                fraction=np.clip((diff@vec)/(vec@vec),0,1)
                distance[hit]=np.minimum(distance[hit],np.linalg.norm(diff-fraction[:,None]*vec,axis=1))
        return -depth*distance/100
    face=(np.array(shelf['face_yx'])-center)@native_to_chart
    seam=float(nearwall(face[None,:])[0])
    assert seam==shelf['sill_m']
    sizes={}
    for km in (16,24):
        fields={}
        for pitch in (50,250):
            axis=np.arange(-km*500,km*500+1,pitch)
            across,down=np.meshgrid(axis,axis,indexing='ij')
            xy=np.stack([down,across],axis=-1)
            raw=(xy@np.linalg.inv(native_to_chart))+center-origin
            iy,ix=np.floor(raw+.5).astype(int).transpose(2,0,1)
            assert iy.min()>=0 and ix.min()>=0 and iy.max()<96 and ix.max()<96
            mask=new[iy,ix]
            bed=np.full(mask.shape,np.nan)
            bed[mask]=nearwall(xy[mask])
            fields.update({f'bed_{pitch}':bed,f'stage_{pitch}':stage[iy,ix],
                f'land_{pitch}':np.where(wet[iy,ix],np.nan,z[iy,ix]),f'channel_{pitch}':mask})
        file=f'sill_{km}.npz'
        np.savez_compressed(out/file,**fields)
        sizes[km]=file
    save(out/'WALLS.json',dict(fixtures=sizes,chart_center_yx=center.tolist(),
        chart_center_latlon=[float(lat),float(lon)],native_to_along_across_m=native_to_chart.tolist(),
        outlet_face_bed_m=seam,source_extent='New mouth cells only. Existing fjord and ocean beds remain masked.'))


if __name__=='__main__':
    run(output())
