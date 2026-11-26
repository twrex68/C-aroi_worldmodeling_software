"""Reproduce the previous interior score and locate the residual on the sonar grid."""
from pathlib import Path
import sys
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

ROUND = Path(__file__).resolve().parent
E = ROUND.parent
sys.path.insert(0, str(E/'ff22'))
from diagnose import sources, inventoried, output, read, save


def input_tiles():
    return inventoried(E/'ff22', 'build_r1/out/JOINS.json')['records']


def grid(meta, chart, shape):
    west, north = meta['shelf_join']['bin_west_north']
    r, c = np.indices(shape)
    x, y = west+c+.5, north-r-.5
    dx0, dy0 = x-chart['survey_origin_xy'][0], y-chart['survey_origin_xy'][1]
    dy, dx = chart['axis_rc_per_m']
    return x, y, dx*dx0-dy*dy0, dy*dx0+dx*dy0


def score(image, sonar, mask, s, t):
    err = image[mask] - sonar[mask]
    j = np.argmax(abs(err))
    return dict(n=len(err), rmse_m=float(np.sqrt(np.mean(err**2))), max_abs_m=float(abs(err[j])),
                along_m=float(s[mask][j]), across_m=float(t[mask][j]), signed_m=float(err[j]),
                model_m=float(image[mask][j]), sonar_m=float(sonar[mask][j]))


def original_region(f, meta, sonar, rc, s, t):
    pitch = meta['pitch_m']
    mask = f['shelf_bed_valid'] & np.isfinite(sonar) & (s>4*pitch) & ((t<0)|(t>4*pitch))
    ends = f['shelf_face_across_m'][[0,-1]]
    mask[rc(5*pitch,np.r_[ends,np.arange(5)*pitch])] = False
    return mask


def run(out):
    _,chart,sonar,_,rc = sources()
    rec = input_tiles()[0]
    base = E/'ff22/build_r1/out'
    f,m = tiles.read_tile(base/rec['file'])
    assert tiles.verify_committed(base,rec,sorted(f)) == (True,'ok')
    _,_,s,t = grid(m,chart,sonar.shape)
    good = f['shelf_bed_valid'] & np.isfinite(sonar)
    image = f['shelf_bed_m']
    prev = original_region(f,m,sonar,rc,s,t)
    summary = score(image,sonar,prev,s,t)
    prior = inventoried(E/'ff22','check_r1/out/VERIFY.json')['fixtures']['120']['taper_area_sonar']['after']
    assert all(summary[k]==v for k,v in prior.items())
    rows = []
    for a in (125,150,175,190,200,210,225,240,248):
        row = []
        for b in (-24,-12,0,15,50,100,150,180,200,210,224):
            pos = rc(a,b)
            row.append(round(float(image[pos]-sonar[pos]),2) if good[pos] else None)
        rows.append([a,row])
    save(out/'DIAGNOSIS.json',dict(previous_region=summary,all_sonar=score(image,sonar,good,s,t),
        left=score(image,sonar,prev&(t<0),s,t),right=score(image,sonar,prev&(t>0),s,t),
        offsets_m=[-24,-12,0,15,50,100,150,180,200,210,224],transects=rows))

if __name__=='__main__':
    run(output())
