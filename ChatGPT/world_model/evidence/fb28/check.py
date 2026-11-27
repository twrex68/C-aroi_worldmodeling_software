"""Independently follow each 50 m fjord cut, verify marks, gauge its port and recover geography."""
import argparse,colorsys,json,os,traceback
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_metric_v1 import RADIUS_KM
from world_model.lp_authored_fjord_junction import features,construct
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]
ART='Review/overlays and ai output/S13_fjord_marking'

def inverse_chart(n,t,rec):
    axes=np.array(rec['axes_across_inward_east_north'])
    e=(n*axes[0,0]+t*axes[1,0])/RADIUS_KM;s=(n*axes[0,1]+t*axes[1,1])/RADIUS_KM
    lat0,lon0=np.deg2rad(rec['origin_latlon'])
    radial=np.sqrt(1-e**2-s**2)
    xyz=np.stack([radial*np.cos(lat0)-s*np.sin(lat0),e,radial*np.sin(lat0)+s*np.cos(lat0)],axis=-1)
    return np.degrees(np.arctan2(xyz[...,2],np.hypot(xyz[...,0],xyz[...,1]))),np.degrees(lon0+np.arctan2(xyz[...,1],xyz[...,0]))

def confidence(source,reg,raw,art):
    plate=reg['id'];s=reg['upsample'];nb=reg['native_bbox']
    painted=art/(Path(reg['file']).stem+' marked.png')
    assert file_identity(painted)==raw['marked'] and file_identity(art/reg['file'])==raw['pristine']
    with Image.open(art/reg['file']) as bare,Image.open(painted) as overlay:
        a=bare.convert('RGB');b=overlay.convert('RGB')
        witness=[]
        for y,x in source['native_poly']:
            px=int(np.rint((x-nb['x0'])*s))+170;py=int(np.rint((y-nb['y0'])*s))+480
            c=b.getpixel((px,py))
            if c==a.getpixel((px,py)):continue
            hue,sat,v=colorsys.rgb_to_hsv(*[u/255 for u in c])
            if sat>=.3 and ((source['colour']=='red' and (hue*360>=340 or hue*360<=8)) or
                            (source['colour']=='orange' and 8<hue*360<=44)):
                witness.append([py,px])
        assert witness and abs(len(witness)-source['raw_ink_hits'])<=2
        return dict(plate=plate,component=source['component_id'],colour=source['colour'],primary_marked_file=str(painted.name),
                    raw_source_id=raw['marked']['sha256'],directly_matched_pixel_centres=len(witness),
                    example_plate_yx=witness[len(witness)//2])

def main(out):
    root=Path(os.environ['CEAROI_ROOT']);rows,tf,cls,sea=features(root)
    selection={r['branch']['id']:r for r in rows}
    art=root/ART;reg={r['id']:r for r in load_json(art/'REGISTRY.json')}
    audit=load_json(HERE/'plan_r5/out/SOURCE.json')
    src=load_json(HERE/'build_r1/out/BUILD.json');verified=[]
    for r in src['built']:
        box=r['native_bbox'];declared.require_inside('lp',box,root=root)
        assert not any(box[0]<u['native_bbox'][2] and u['native_bbox'][0]<box[2] and box[1]<u['native_bbox'][3] and u['native_bbox'][1]<box[3] for u in verified)
        journal=REPO/r['journal'];doc=load_json(journal/'commit-000001.json')
        assert file_identity(journal/'commit-000001.json')['sha256']==r['commit_sha256']
        blob=journal/doc['blob']['path'];ident=file_identity(blob)
        assert ident['sha256']==r['blob_sha256']==doc['blob']['sha256'] and ident['bytes']==doc['blob']['bytes']
        with np.load(blob,allow_pickle=False) as saved:fields=dict(saved)
        cand=selection[r['branch']];fresh,_=construct(root,cand,tf,cls,sea)
        for k in fields:assert np.array_equal(fields[k],fresh[k],equal_nan=True),k
        red=fields['red_trunk_wet'];orange=fields['orange_branch_wet'];carved=red|orange
        y,x=fields['native_y'],fields['native_x'];prior=sea[y,x];orig=cls[y,x]
        assert np.array_equal(prior,fields['prior_connected_marine'])
        wet=fields['water_surface_m'];bed=fields['seabed_m'];land=fields['land_height_m']
        assert np.array_equal(np.isfinite(bed),carved) and np.array_equal(np.isfinite(wet),carved|prior)
        assert np.all(wet[np.isfinite(wet)]==0) and np.all(bed[carved]<=0) and np.all(land[np.isfinite(land)]>=0)
        assert np.all(orig[np.isfinite(land)]>=4) and not np.any(np.isfinite(wet)&np.isfinite(land))
        assert np.array_equal(carved&~prior,carved&(orig>=4)), 'Unexpected original nonmarine water'
        lab,num=ndimage.label(carved)
        row,col=r['mouth_cell'];jr,jc=r['junction_cell']
        assert num==1 and lab[row,col]==lab[jr,jc]==1 and (prior&carved).any()
        assert (orange&red).any() and (orange&~red&~prior).sum()==r['orange_cells_former_dry_outside_red']
        indices=np.flatnonzero(np.isfinite(bed[row]))
        assert np.all(np.diff(indices)==1) and indices[0]>0 and indices[-1]<bed.shape[1]-1
        width=len(indices)*50.;depth=float(bed[row,col]);junction=float(bed[jr,jc]);p=cand['trunk']['r136_2c'];b=cand['branch']['r136_2c']
        assert abs(width-p['mouth_width_km']*1000)<=50.00001 and abs(depth-p['mouth_abs_elevation_m'])<1e-4
        assert abs(junction-b['mouth_abs_elevation_m'])<.4
        n,t=np.meshgrid(fields['cross_km'],fields['along_km'])
        la,lo=inverse_chart(n,t,r)
        anchor=np.array(r['origin_latlon']);yx=np.array([cand['trunk']['centreline_native'][0][key] for key in ('y','x')])
        matrix=np.column_stack([np.array(tf.latlon(yx[0]+1,yx[1]))-anchor,np.array(tf.latlon(yx[0],yx[1]+1))-anchor])
        sample=np.linalg.solve(matrix,np.stack([(la-anchor[0]).ravel(),(lo-anchor[1]).ravel()]))+yx[:,None]
        iy,ix=np.floor(sample+.5).astype(int).reshape(2,*y.shape);assert np.array_equal(iy,y) and np.array_equal(ix,x)
        corners_n=np.array([n[0,0]-.025,n[0,-1]+.025,n[-1,-1]+.025,n[-1,0]-.025])
        corners_t=np.array([t[0,0]-.025,t[0,-1]-.025,t[-1,-1]+.025,t[-1,0]+.025])
        latitude,longitude=inverse_chart(corners_n,corners_t,r)
        area=.0025/np.sqrt(1-(n**2+t**2)/RADIUS_KM**2)
        h,w=y.shape
        refs=[confidence(s,reg[r['plate']],audit['per_plate'][r['plate']],art) for s in cand['original_sources']]
        signed=dict(trunk=cand['trunk']['id'],branch=cand['branch']['id'],mouth_width_m=p['mouth_width_km']*1000.,
                    mouth_floor_m=p['mouth_abs_elevation_m'],junction_floor_m=b['mouth_abs_elevation_m'])
        verified.append(dict(plate=r['plate'],native_bbox=box,shape=[h,w],origin_latlon=r['origin_latlon'],axes_across_inward_east_north=r['axes_across_inward_east_north'],
                 cross_bounds_km=[float(corners_n.min()),float(corners_n.max())],along_bounds_km=[float(corners_t.min()),float(corners_t.max())],
                 corner_latlon=np.column_stack([latitude,longitude]).tolist(),signed=signed,measured_width_m=width,measured_depth_m=depth,measured_junction_floor_m=junction,
                 four_face_connected=True,original_plate_witnesses=refs,initial_connector_inside_parent_km=r['synthetic_connection_inside_parent_km'],
                 original_dry_now_water=int((carved&~prior).sum()),original_dry_now_water_km2=float(area[carved&~prior].sum()),
                 distinct_orange_new_wet=int((orange&~red&~prior).sum()),all_carved_beds=int(carved.sum()),
                 existing_water_with_rebuilt_bed=int((prior&carved).sum()),dry_flank_cells=int(np.isfinite(land).sum()),
                 water_stage_cells=int(np.isfinite(wet).sum()),original_seawater_bank_unchanged=True,repeat_construction_exact=True,
                 journal=r['journal'],commit_sha256=r['commit_sha256'],blob=blob.relative_to(REPO).as_posix(),blob_sha256=ident['sha256']))
    result=dict(status='PASS',schema='lp-source-drawn-fjord-components-v1',tiles=verified,
            source_census_sha256=file_identity(HERE/'plan_r5/out/SOURCE.json')['sha256'],
            distinct_bed_cells=sum(r['all_carved_beds'] for r in verified),
            original_dry_now_water=sum(r['original_dry_now_water'] for r in verified),
            original_dry_now_water_km2=sum(r['original_dry_now_water_km2'] for r in verified),
            distinct_orange_new_wet=sum(r['distinct_orange_new_wet'] for r in verified),remaining_uncomposed=True)
    assert len(verified)==4
    (out/'CHECK.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8');raise
