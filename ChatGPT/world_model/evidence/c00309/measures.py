"""Measure changed banks and trace initialized tributaries that cross the old rim."""
import numpy as np
from scipy.ndimage import distance_transform_edt


def measurements(data, old_initial, initial, old, new, fixed):
    core=np.zeros(old.shape,bool);core[64:-64,64:-64]=True
    oldbed,cap,scale,channel_loss=(data[k] for k in ('source_bed','cap','scale','changed_by_branch_m'))
    rim=(cap-oldbed>10)
    detached=distance_transform_edt(~rim)*50
    d=distance_transform_edt(~data['corridor'])*50
    dy,dx=np.gradient(d,50)
    def cross(z):
        y,x=np.gradient(z,50)
        return abs(y*dy+x*dx)/np.maximum(.001,np.hypot(dy,dx))
    a,b=cross(old),cross(new)
    parentwall=core & rim & ~fixed & (d>150) & (a>.1)
    groups={}
    for key,band in [('broad',scale<=.61),('steep',scale>=1.69)]:
        m=parentwall & band
        if m.any():
            groups[key]=dict(samples=int(m.sum()),parent_grade=float(np.median(a[m])),
                             candidate_grade=float(np.median(b[m])),median_paired_ratio=float(np.median(b[m]/a[m])))
    # Group connected construction paths by the first cell where they enter
    # the principal corridor. Require the same trace to clear the old rim,
    # incise upland rock and cut the bank within 300 m of that corridor.
    rec=data['receiver'].ravel(); n=rec.size
    root=np.arange(n); active=rec>=0
    root[active]=rec[active]
    for _ in range(int(np.ceil(np.log2(n)))):root=root[root]
    root=root.reshape(old.shape)
    heads=core & (detached>=250) & (channel_loss>10) & (data['area_km2']>=.30)
    mouth=core & (d>0) & (d<=300) & (channel_loss>10) & ~fixed
    ids=np.intersect1d(root[heads],root[mouth]); h=heads & np.isin(root,ids); m=mouth & np.isin(root,ids)
    return dict(grade_definition='absolute local cross-bank rise/run normal to the nearest principal corridor, same native locations in both final surfaces',
        groups=groups, contributing_corridor_entries=int(ids.size),
        maximum_upstream_distance_behind_prior_rim_m=float(detached[h].max()) if h.any() else None,
        matched_upland_cells=int(h.sum()),matched_bank_cells=int(m.sum()),
        median_final_change_at_matched_bank_m=float(np.median((new-old)[m])) if m.any() else None,
        maximum_initial_bank_incision_m=float(channel_loss[m].max()) if m.any() else None,
        paired_design_factor_range=[float(scale.min()),float(scale.max())],
        traced_network_is_initializer_only=True)
