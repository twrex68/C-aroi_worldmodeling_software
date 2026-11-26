"""Construct the first masked Corprey shelf cell on each previously bound chart."""
from pathlib import Path
import sys

import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

D=Path(__file__).resolve().parent
E=D.parent
sys.path.insert(0,str(E/'nj21'))
from join import inventoried, output, read, save

def source(round_name,rel):
    return inventoried(E/round_name,rel)


def build(out):
    chart=source('sc21','support_r1/out/SUPPORT.json')
    gaps=source('sl22','missing_r2/out/MISSING.json')['bins']
    checked=source('sl22','readback_r1/out/CHECK.json')
    support=source('sl22','gaps_r1/out/GAPS.json')
    tide=source('sl22','verify_r1/out/TIE.json')['offset_used_for_whole_overlap_m']
    original=source('ac21','bind_r1/out/BOUND.json')
    shore=source('bh21','measure_r2/out/SUMMARY.json')['transition']['z_m']
    sonar_meta=source('hs22','acquire_r5/out/WINDOW.json')
    sonar_proof=source('hs22','verify_r2/out/READBACK.json')
    sonar_path=E/'hs22/acquire_r5/out/nodes.npz'
    assert tiles.sha256(sonar_path)==sonar_proof['nodes_sha256']
    with np.load(sonar_path) as pack:
        sonar=pack['elevation'].astype(float)
    west,_,_,north=sonar_meta['box']
    oy,ox=chart['axis_rc_per_m']
    x0,y0=chart['survey_origin_xy']
    rr,cc=np.indices(sonar.shape)
    x,y=west+cc+.5,north-rr-.5
    along=(x-x0)*ox-(y-y0)*oy
    across=(x-x0)*oy+(y-y0)*ox
    def sonar_control(s,t):
        px=x0+s*ox+t*oy
        py=y0-s*oy+t*ox
        val=sonar[np.floor(north-py).astype(int),np.floor(px-west).astype(int)]
        assert np.isfinite(val).all()
        return val+tide-shore
    holes=np.zeros(sonar.shape,bool)
    for v in gaps:
        xx,yy=v['xy_center']
        holes[int(north-yy),int(xx-west)]=True
    assert holes.sum()==len(gaps)==199
    manifest=[]
    for rec in original['records']:
        p=E/'ac21/bind_r1/out'/rec['file']
        assert tiles.sha256(p)==rec['file_sha256']
        f,m=tiles.read_tile(p)
        r,c=m['port_rc']
        pitch=m['pitch_m']
        assert r%5==c%5==0 and pitch==chart['pitch_m']
        end=5*pitch
        mid=2.5*pitch
        # Primary controls on the axis are the saved reach, one SHOALS bridge
        # control and the converted sonar at its first station and outer face.
        old=np.isfinite(f['support_m'])
        old_s=np.r_[0.,np.cumsum(f['support_m'][old])]
        old_z=np.r_[f['bed_in_m'][r,c],f['bed_out_m'][old]]
        assert old_s[-1]==116 and checked['at_116']['riegl_navd88']-shore==old_z[-1]
        bridge=next(v['shoals_z'] for v in support['stations'] if v['s']==125)
        axis_s=np.r_[old_s,125.,137.,end]
        axis_z=np.r_[old_z,bridge-shore,checked['at_137']['converted_sonar_navd88']-shore,sonar_control(end,0.)]
        # Lateral departures use the supported shelf center and five outer
        # strip centers. The original strip has zero departure through 116 m.
        t_knots=np.arange(5)*pitch
        face_z=sonar_control(end,t_knots)
        center_z=sonar_control(mid,2*pitch)
        mid_delta=center_z-np.interp(mid,axis_s,axis_z)
        def bed(s,t):
            base=np.interp(s,axis_s,axis_z)
            mid_shape=np.clip((t-.5*pitch)/(1.5*pitch),0,1)*mid_delta
            face_shape=np.interp(t,t_knots,face_z-face_z[0])
            w=np.clip((s-mid)/(end-mid),0,1)
            return base+(1-w)*np.clip(s/mid,0,1)*mid_shape+w*face_shape

        native=(f['native_class'][r:r+5,c:c+5]==0)&(f['lake_id'][r:r+5,c:c+5]==0)
        i=np.floor(along/pitch).astype(int)
        j=np.floor(across/pitch+.5).astype(int)
        footprint=(i>=0)&(i<5)&(j>=0)&(j<5)&native[i.clip(0,4),j.clip(0,4)]
        assert not np.any(holes&~footprint)
        valid=footprint&~holes
        image=np.full(footprint.shape,np.nan)
        image[valid]=bed(along[valid],across[valid])
        # A valid-area mean and count for each native subcell, and a separately sampled center.
        labels=np.where(footprint,5*i+j,-1).astype(np.int8)
        counts=np.bincount(labels[valid],minlength=25)
        sums=np.bincount(labels[valid],weights=image[valid],minlength=25)
        means=np.divide(sums,counts,out=np.full(25,np.nan),where=counts>0)
        face_t=np.array([v['t'] for v in support['face']])
        face_ok=np.array([v['riegl'] or v['shoals'] or v['sonar'] for v in support['face']])
        new_s=np.r_[116.,3*pitch,4*pitch,end]
        face_bed=np.where(face_ok,bed(end,face_t),np.nan)
        f.update(shelf_bed_m=image,shelf_native_index=labels,shelf_bed_valid=valid,
            shelf_native_bed_m=means.reshape(5,5),shelf_native_count=counts.reshape(5,5),
            shelf_axis_station_m=axis_s,shelf_axis_bed_m=axis_z,shelf_extension_faces_m=new_s,
            shelf_extension_bed_m=bed(new_s,0.),shelf_center_bed_m=np.array([center_z]),
            shelf_face_across_m=face_t,shelf_face_bed_m=face_bed,shelf_face_valid=face_ok,
            shelf_supported_mean_m=np.array([image[valid].mean()]))
        m['shelf_join']=dict(shelf_rc=[r//5,c//5],source_tile=rec['file_sha256'],bin_west_north=[west,north],
            relative_to_shore_navd88_m=shore,outer_sonar_offset_m=tide,area_statistic='mean over supported wet 1 m bin centers',
            axis_rule='piecewise linear from preserved faces through SHOALS at 125 m and sonar at 137 m and the outer face',
            lateral_rule='interpolate shelf-center and five face-strip departures, constant beyond end knots')
        manifest.append(tiles.write_tile(out,rec['tile_id'],f,m,sorted(f)))
    save(out/'JOINS.json',dict(records=manifest))

if __name__=='__main__':
    build(output())
