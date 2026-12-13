"""Read the actual geographic adjacent faces from installed terrain and record their hashes."""
import json,os,sys
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.evidence.cj30.reconcile import bounds,PREC
from world_model.evidence.la33.location import HERE,EV,POLICY,WHOLE,write
from world_model.safe_io import load_json,file_identity
from world_model.obligations import declared

def geometry(site):
    if site.get('shore')=='E':
        f=site['source']['frame']
        return dict(f,W=site['width'],lon_w=f['lon_w']-site['width']*f['dlon_deg'])
    f=site['source']['frame'];a,b,c,d=site['owner'];sy,sx=site['sub'];h=(c-a)*sy;w=(d-b)*sx
    side=site.get('shore','W')
    return dict(f,H=h,W=w,lat_n=f['lat_n']+({'N':-f['H'],'S':h,'W':0}[side])*f['dlat_deg'],
                lon_w=f['lon_w']+(f['W'] if side=='W' else 0)*f['dlon_deg'])

def coordinates(f,side):
    if side in 'WE':return -f['lat_n']+(np.arange(f['H'])+.5)*f['dlat_deg']
    return f['lon_w']+(np.arange(f['W'])+.5)*f['dlon_deg']

def main(tmp):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=data)
    store=Path(load_json(POLICY)['destination']);site=load_json(tmp/'site.json')
    declared.require_inside('lp',site['owner'],root=data)
    f=geometry(site);box=bounds(f);fixed=site.get('shore','W')
    archive={};records=[]
    for path in sorted((store/'releases').glob('*.json')):
        if not path.name.startswith(('plain-interior-v2-la33-','plain-interior-v2-ln33-','plain-interior-east-','coastal-plain-','coastal-catchments-','inland-plain-42-19-')):continue
        m=load_json(path);c=m['summary'].get('catalog')
        if not c:continue
        for r in load_json(store/c):
            if r['tile']==site['source']['tile'] or not r.get('frame'):continue
            g=r['frame'];other=bounds(g)
            for face,opposite in [('N','S'),('S','N'),('W','E'),('E','W')]:
                if face==fixed or abs(box[face]-other[opposite])>PREC:continue
                xx=coordinates(f,face);xb=coordinates(g,opposite)
                if len(xb)<2:continue
                pitch=xb[1]-xb[0];valid=(xx>xb[0]-.5*pitch+PREC)&(xx<xb[-1]+.5*pitch-PREC)
                take=np.flatnonzero(valid)
                if not len(take):continue
                source=store/r['terrain'];identity=file_identity(source)
                assert identity==m['files'][r['terrain']]
                with rasterio.open(source) as ds:
                    h,w=ds.shape
                    x,y,nx,ny={'W':(0,0,2,h),'E':(w-2,0,2,h),'N':(0,0,w,2),'S':(0,h-2,w,2)}[opposite]
                    Z=ds.read(1,window=Window(x,y,nx,ny))
                    if opposite in 'WE':Z=Z.T
                    if opposite in 'ES':Z=Z[::-1]
                    boundary=Z[0].astype(float);inward=Z[1].astype(float)
                    if ds.nodata is not None:
                        boundary[boundary==ds.nodata]=np.nan;inward[inward==ds.nodata]=np.nan
                outer=np.interp(xx[take],xb,boundary);inside=np.interp(xx[take],xb,inward)
                keep=np.isfinite(outer);take=take[keep]
                if not len(take):continue
                outer,inside=outer[keep],inside[keep]
                # At a plain contact the continuation of the immediately measured slope
                # carries the fine surface across the edge at its actual elevation.
                desired=outer+np.clip(np.nan_to_num(outer-inside),-.28,.28)
                n=len(records);archive['index'+str(n)]=take;archive['target'+str(n)]=desired
                records.append(dict(face=face,neighbour=r['tile'],source=r['terrain'],identity=identity,samples=len(take)))
    np.savez_compressed(tmp/'controls.npz',**archive);write(tmp/'faces.json',records)
if __name__=='__main__':main(Path(sys.argv[1]))
