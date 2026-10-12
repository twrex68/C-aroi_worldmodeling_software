"""Original regional parameters and certified full-context sparse geometry."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_fjord_sparse_v1 as fjord


def parameters(support,index):
    h,w=support['native_shape'];y,x=np.divmod(index,w)
    out=dict(m=np.zeros(len(index),np.float32),id=np.zeros(len(index),np.int16),fm=np.zeros(len(index),np.float32),fp=np.zeros(len(index),np.float32),tf=np.ones(len(index),np.float32))
    for record in support['regions']:
        b=record['bbox'];sel=np.flatnonzero((y>=b[0])&(y<b[1])&(x>=b[2])&(x<b[3]))
        if not len(sel):continue
        doc=read(record['source']);a=arrays(doc['payload']);ly,lx=y[sel]-b[0],x[sel]-b[2];values=a['m'][ly,lx];better=values>out['m'][sel];own=sel[better]
        out['id'][own]=record['source_index'];out['m'][own]=values[better]
        for key in ('fm','fp','tf'):out[key][own]=a[key][ly[better],lx[better]]
        del a
    return out


def stamp_top(raw):
    ids=[];values=[]
    for kind in ('lone','hill'):
        a=arrays(raw['stamps'][kind]['payload']);peaks=np.zeros(raw['stamps'][kind]['components']['n_components']+1,np.float32)
        for r in raw['stamps'][kind]['components']['records']:peaks[r['label']]=r['reference_max']
        ids.append(a['native_index']);values.append(peaks[a['stamp_label']])
    ids=np.concatenate(ids);values=np.concatenate(values);order=np.argsort(ids);return ids[order],values[order]


def top_rectangle(index,values,b,w):
    i,j=np.searchsorted(index,[b[0]*w,b[1]*w]);y,x=np.divmod(index[i:j],w);inside=(x>=b[2])&(x<b[3]);out=np.zeros((b[1]-b[0],b[3]-b[2]),np.float32);out[y[inside]-b[0],x[inside]-b[2]]=values[i:j][inside];return out


def envelope(support,index,raw,reference,px,tile_size=192,extra_halo=0):
    h,w=support['native_shape'];yy,xx=np.divmod(index,w);top_index,top_value=stamp_top(raw);packed=arrays(support['payloads']['envelope_support'])['packed_region_support']
    rpx=max(3,int(round(60./px))|1);halo=rpx//2+int(4*(20/px)+.5)+int(4*(60/px)+.5)+extra_halo
    out=np.empty(len(index),np.float32);cols=(w+tile_size-1)//tile_size;tile=(yy//tile_size)*cols+xx//tile_size;tiles=0
    for ident in np.unique(tile):
        take=np.flatnonzero(tile==ident);ty,tx=divmod(int(ident),cols);b=[max(0,ty*tile_size-halo),min(h,(ty+1)*tile_size+halo),max(0,tx*tile_size-halo),min(w,(tx+1)*tile_size+halo)]
        top=top_rectangle(top_index,top_value,b,w);env=ndi.gaussian_filter(ndi.maximum_filter(top,size=rpx),20./px).astype(np.float32);base=reference[b[0]:b[1],b[2]:b[3]];env=np.maximum(env,base);supp=fjord.crop(packed,b,w)
        num=ndi.gaussian_filter(np.where(supp,env,0.).astype(np.float32),60./px);den=ndi.gaussian_filter(supp.astype(np.float32),60./px)
        corrected=np.where(supp&(den>1e-3),np.maximum(env,num/np.maximum(den,1e-3)),env).astype(np.float32);out[take]=corrected[yy[take]-b[0],xx[take]-b[2]];tiles+=1
    return out,dict(tiles=tiles,halo_native_cells=halo,maximum_filter_size=rpx)


def nearest_lone(support,index,raw,family_record):
    h,w=support['native_shape'];lone=arrays(raw['stamps']['lone']['payload'])['native_index'];ly,lx=np.divmod(lone,w);yy,xx=np.divmod(index,w)
    tree=cKDTree(np.column_stack((ly,lx)));dist,which=tree.query(np.column_stack((yy,xx)),k=2);donor=lone[which[:,0]].copy();ambiguous=np.flatnonzero(np.abs(dist[:,0]-dist[:,1])<=1e-9);proofs=[];ones=np.ones(len(lone),np.float32)
    # Query all equidistant sites globally. A compact rectangle contains every
    # such site and the query, preserving original EDT ordering and excluding
    # any omitted nearest donor by the global search, not a local radius guess.
    for pos in ambiguous:
        candidates=tree.query_ball_point([yy[pos],xx[pos]],r=dist[pos,0]+1e-8);cy,cx=ly[candidates],lx[candidates]
        b=[max(0,int(min(cy.min(),yy[pos]))-1),min(h,int(max(cy.max(),yy[pos]))+2),max(0,int(min(cx.min(),xx[pos]))-1),min(w,int(max(cx.max(),xx[pos]))+2)]
        assert (b[1]-b[0])*(b[3]-b[2])<=2500000,'Nearest-lone tie context needs a separate bounded proof'
        mask=top_rectangle(lone,ones,b,w)>0;d,(ny,nx)=ndi.distance_transform_edt(~mask,return_indices=True);y,x=yy[pos]-b[0],xx[pos]-b[2]
        assert abs(float(d[y,x])-float(dist[pos,0]))<=1e-9
        donor[pos]=(ny[y,x]+b[0])*w+nx[y,x]+b[2]
        assert donor[pos] in lone[candidates]
        proofs.append(dict(native_index=int(index[pos]),bbox=b,tied_sites=len(candidates)))
    del tree,dist,which,ly,lx
    p=ROOT/family_record['payload']['path']
    with np.load(p,allow_pickle=False) as f:
        fi=f['native_index'];positions=np.searchsorted(fi,donor);assert np.array_equal(fi[positions],donor);family=f['family'][positions]
    return donor,family,dict(ambiguous_cells=len(ambiguous),tie_proofs=proofs)
