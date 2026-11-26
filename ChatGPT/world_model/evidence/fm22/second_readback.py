"""Measure protection and raw drainage of both saved native mouths, then reopen the second stitch tiles."""
from functools import lru_cache
import numpy as np
from mouth import D,E,ROOT,checked,geom,inventoried,metric,output,read,save
from world_model.evidence.fm22 import verify, pack, check_tiles


def terminals(z,wet,origin):
    h,w=z.shape
    y,x=np.indices(z.shape)
    lat,lon=geom.sheet_geom('lp').latlon(y+origin[0],x+origin[1])
    @lru_cache(maxsize=None)
    def walk(r,c):
        if wet[r,c]:
            return ('water',r,c)
        if r==0 or c==0 or r==h-1 or c==w-1:
            return ('edge',r,c)
        yy,xx=np.mgrid[r-1:r+2,c-1:c+2]
        ds=metric.gc_km(lat[r,c],lon[r,c],lat[yy,xx],lon[yy,xx])
        ds[1,1]=1.
        grade=(float(z[r,c])-z[yy,xx].astype(float))/ds
        i=np.unravel_index(grade.argmax(),grade.shape)
        return walk(int(yy[i]),int(xx[i])) if grade[i]>0 else ('sink',r,c)
    return walk


def run(out):
    b=D/'build_r5/out'
    data,tiled,check=(out/name for name in ('saved','export','tile_check'))
    for folder in (data,tiled,check):
        folder.mkdir()
    verify.run(data,b/'grade',b/'bed',b/'receiver')
    pack.run(tiled,b/'bed',b/'receiver',body=2)
    check_tiles.run(check,tiled)
    refs=inventoried(E/'fq21','native_r2/out/BINDING.json')['sources']
    aux=[]
    for key in ('v13_aux','uplift'):
        with np.load(checked(ROOT/refs[key]['path'],refs[key]['sha256'])) as z:
            aux.append(z['protect'])
    result={}
    for key,folder in [('first',D/'build_r1/out'),('second',b/'grade')]:
        with np.load(folder/'mouth_96_off.npz') as off,np.load(folder/'mouth_96_on.npz') as on:
            y,x=on['origin_yx']
            cls=on['native_class']
            wet=cls<=2
            ring=((aux[0][y:y+96,x:x+96]&1)!=0)&~wet&(cls!=3)
            fixed=wet|(cls==3)|(aux[1][y:y+96,x:x+96]&~ring&~wet)
            old,new=off['terrain_m'],on['terrain_m']
            donor=(old!=new)&~on['new_channel']
            oldwalk=terminals(old,wet,on['origin_yx'])
            newwalk=terminals(new,wet|on['new_channel'],on['origin_yx'])
            new_sink=set()
            for r,c in zip(*np.where(donor)):
                dest=newwalk(r,c)
                if dest[0]=='sink' and oldwalk(*dest[1:])!=dest:
                    new_sink.add((dest[1]+int(y),dest[2]+int(x)))
            result[key]=dict(changed_land=int(donor.sum()),locked_on_dry_grade=int((donor&fixed).sum()),
                locked_in_opening=int((on['new_channel']&fixed).sum()),new_sink_destinations=[list(map(int,p)) for p in sorted(new_sink)])
    save(out/'DRAINAGE.json',result)


if __name__=='__main__':
    run(output())
