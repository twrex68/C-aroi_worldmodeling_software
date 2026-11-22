"""Compare the saved far face with sonar and with the five controls that generated it."""
import sys
from pathlib import Path

import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

D=Path(__file__).resolve().parent
E=D.parent
sys.path.insert(0,str(E/'nj21'))
from join import inventoried, output, read, save


def sources():
    old=inventoried(E/'cj22','build_r1/out/JOINS.json')['records']
    chart=inventoried(E/'sc21','support_r1/out/SUPPORT.json')
    window=inventoried(E/'hs22','acquire_r5/out/WINDOW.json')
    sonar_file=E/'hs22/acquire_r5/out/nodes.npz'
    assert tiles.sha256(sonar_file)==inventoried(E/'hs22','verify_r2/out/READBACK.json')['nodes_sha256']
    with np.load(sonar_file) as pack:
        z=pack['elevation'].astype(float)
        uncertainty=pack['uncertainty'].astype(float)
    west,_,_,north=window['box']
    dy,dx=chart['axis_rc_per_m']
    x0,y0=chart['survey_origin_xy']
    shift=inventoried(E/'sl22','verify_r1/out/TIE.json')['offset_used_for_whole_overlap_m']-inventoried(E/'bh21','measure_r2/out/SUMMARY.json')['transition']['z_m']
    def indices(s,t):
        return (np.floor(north-y0+s*dy-t*dx).astype(int),np.floor(x0+s*dx+t*dy-west).astype(int))
    return old,chart,z+shift,uncertainty,indices


def stats(t,error):
    worst=int(np.argmax(abs(error)))
    return dict(n=len(error),rmse_m=float(np.sqrt(np.mean(error**2))),max_abs_m=float(abs(error[worst])),
                worst_t_m=float(t[worst]),worst_signed_m=float(error[worst]))


def run(out):
    old,chart,sonar,u,rc=sources()
    rec=old[0]
    folder=E/'cj22/build_r1/out'
    f,m=tiles.read_tile(folder/rec['file'])
    assert tiles.verify_committed(folder,rec,sorted(f))==(True,'ok')
    pitch=m['pitch_m']
    end=5*pitch
    t=f['shelf_face_across_m']
    actual=sonar[rc(end,t)]
    keep=f['shelf_face_valid']
    assert np.array_equal(keep,np.isfinite(actual))
    z=f['shelf_face_bed_m']
    knots=np.arange(5)*pitch
    anchors=sonar[rc(end,knots)]
    np.testing.assert_allclose(z[keep],np.interp(t[keep],knots,anchors),rtol=0,atol=1e-12)
    e=z[keep]-actual[keep]
    worst=stats(t[keep],e)
    j=int(np.where(t==worst['worst_t_m'])[0][0])
    band={}
    for label,mask in [('left_clamp',t<0),('interior',(t>0)&(t<4*pitch)),('right_clamp',t>4*pitch)]:
        take=keep&mask
        band[label]=stats(t[take],z[take]-actual[take])
    neighbors=[]
    for i in range(max(0,j-5),min(len(t),j+6)):
        row,col=rc(end,t[i])
        neighbors.append(dict(t_m=float(t[i]),model_m=float(z[i]) if keep[i] else None,
            sonar_m=float(sonar[row,col]) if keep[i] else None,sonar_uncertainty_m=float(u[row,col]) if keep[i] else None,
            inland_sonar_m=[float(v) if np.isfinite(v) else None for v in sonar[rc(end-np.array([2.,5.,10.]),t[i])]]))
    save(out/'DIAGNOSIS.json',dict(all=worst,bands=band,model_m=float(z[j]),survey_m=float(actual[j]),
        five_knots_m=knots.tolist(),five_heights_m=anchors.tolist(),neighbors=neighbors))

if __name__=='__main__':
    run(output())
