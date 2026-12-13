"""Locate the seven lost wet stations and isolate the physical 795 wall and signed boundary."""
from fjord_site import *
from PIL import Image


def main(args):
    recs,raw,canon,ident,tf,region,current=sources();rows={}
    for tag,rec in recs.items():
        d,aff,crs,base,ref,land,detail,m=slice_chart(rec,region)
        wet=d[1]==0.;dry=(d[0]!=NO)&~wet;oldwet=base[1]==0.;olddry=(base[0]!=NO)&~oldwet
        components,count=nd.label(wet);dist,nearest=nd.distance_transform_edt(~wet,return_indices=True)
        profiles={}
        for name in (rec['parent'],rec['branch']):
            r,c,z,s=station_cells(name,raw,tf,aff)
            miss=oldwet[r,c]&(nd.maximum_filter(wet,3)[r,c]==0)
            centers=np.unique(np.column_stack([r[miss],c[miss]]),axis=0)
            missing=[]
            for ry,cx in centers:
                at=(r==ry)&(c==cx)
                missing.append(dict(rc=[int(ry),int(cx)],prior_bed=float(base[0,ry,cx]),signed_bed=float(z[at][0]),previous_ground=float(d[0,ry,cx]),nearest_wet_cells=float(dist[ry,cx]),nearest_yx=nearest[:,ry,cx].tolist(),native_land=bool(land[ry,cx]),d110=bool(detail[ry,cx]),fixed=bool(m['fixed'][ry,cx]),pins=bool(m['drawn_pins'][ry,cx]),chainage_m=float(s[at][0])))
            profiles[name]=dict(former_wet=int(oldwet[r,c].sum()),missing_stations=int(miss.sum()),missing=missing)
        wall=m.get('special_wall',np.zeros_like(dry))
        fixed=olddry|m['fixed']|m['drawn_pins']|(ref[0]!=NO)|(land&~detail)
        fixed_steps=[]
        for axis in (0,1):
            a=[slice(None),slice(None)];b=a.copy();a[axis]=slice(1,None);b[axis]=slice(None,-1);a,b=tuple(a),tuple(b)
            sel=olddry[a]&olddry[b];fixed_steps+=list(abs(d[0][a][sel]-d[0][b][sel]))
        rgba=np.zeros((SIZE,SIZE,3),dtype=np.uint8);rgba[:]=[51,74,93];rgba[dry]=[179,188,153];rgba[wall]=[244,215,152];rgba[olddry]=[142,87,128];rgba[wet]=[44,100,161]
        Image.fromarray(rgba).save(args.out/(tag+'-control.png'))
        for v in profiles.values():
            for q in v['missing']:
                rr,cc=q['rc'];rgba[max(0,rr-2):rr+3,max(0,cc-2):cc+3]=[255,0,0]
        Image.fromarray(rgba).save(args.out/(tag+'-sites.png'))
        r,c=rec['tile'];neighbors={side:current[(r+dy,c+dx)]['terrain'] for side,dy,dx in DIRECTIONS if (r+dy,c+dx) in current}
        rows[tag]=dict(tile=rec['tile'],native_yx=rec['native_yx'],neighbors=neighbors,staged_terrain=rec['terrain'],profiles=profiles,marine_component_count=count,new_land=int((dry&~fixed).sum()),signed_old_dry=int(olddry.sum()),signed_floor_min_max=[float(base[0][olddry].min()),float(base[0][olddry].max())] if olddry.any() else [],free_wall=int((wall&~fixed).sum()),fixed_dry_interior_step_p50_p90_p99=np.percentile(fixed_steps,[50,90,99]).tolist() if fixed_steps else [])
    save(args.out/'SITES.json',dict(registry=declared.record()['registry_sha256'],sites=rows))
if __name__=='__main__':dispatch(main)
