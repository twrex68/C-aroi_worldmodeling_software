"""Find the first disconnected adjacency on the two registered sea arms."""
from scipy import ndimage
import numpy as np
from unlettered import build_inputs,output,save


def run(out):
    cases,anchor,origin,_ = build_inputs()
    result = {}
    for sea,(roles,start) in cases.items():
        groups=[]
        direct=[]
        for i,pt in [(1,start),(3,anchor)]:
            labels,_ = ndimage.label(roles==i)
            component = (labels==labels[pt]) & (roles==i)
            dist,coords = ndimage.distance_transform_edt(~component,return_indices=True)
            cut = roles==2
            point = np.unravel_index(np.argmin(np.where(cut,dist,np.inf)),roles.shape)
            y,x = point
            v,u = coords[:,y,x]
            groups.append(dict(role=i,pixels=int(component.sum()),touching_cut=int((cut&(dist==1)).sum()),
                nearest_distance=float(dist[point]),cut_xy=[int(x+origin[0]),int(y+origin[1])],
                nearest_xy=[int(u+origin[0]),int(v+origin[1])]))
            direct.append(ndimage.binary_dilation(component)&cut)
        labs,_=ndimage.label(roles==2)
        ids=[set(labs[a].tolist()) for a in direct]
        result[sea]=dict(groups=groups,common_cut_labels=sorted(ids[0]&ids[1]))
    save(out/'GAPS.json',result)

if __name__=='__main__':
    run(output())
