"""Resolve a fine-raster shore gap only inside its original native wet cell.

The producer samples the native coast at fine-cell centres. Rounding an
arbitrary point to the fine grid can select a dry fine centre just across that
native coast. Recover the nearest wet fine centre of the SAME native cell;
never extrapolate from another native cell or beyond the fine-grid coverage.
"""
import numpy as np


def sample(falls,y,x,eligible):
    y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));shape=y.shape;y=y.ravel();x=x.ravel();eligible=np.asarray(eligible,bool).ravel()
    origin=falls.levels['native_origin_yx'];ni=np.rint(y).astype(int);nj=np.rint(x).astype(int)
    iy=ni-origin[0];ix=nj-origin[1];nw=falls.original_wet
    valid=eligible&(iy>=0)&(iy<nw.shape[0])&(ix>=0)&(ix<nw.shape[1])
    q=np.flatnonzero(valid);valid[q]&=nw[iy[q],ix[q]]
    fo=falls.base['fine_origin_native_yx'];fs=falls.base['fine_step_native_yx'];wet=falls.base['wet']
    gy=(y-fo[0])/fs[0];gx=(x-fo[1])/fs[1]
    # Restrict to the actual cell footprints of the saved fine grid.
    valid&=(gy>=-.5)&(gy<wet.shape[0]-.5)&(gx>=-.5)&(gx<wet.shape[1]-.5)
    cy=np.rint(gy).astype(int);cx=np.rint(gx).astype(int);q=np.flatnonzero(valid)
    distance=np.full(len(y),np.inf);by=np.full(len(y),-1,int);bx=by.copy()
    # The native affine frame's east-west scale varies with latitude.
    lat=np.radians(falls.t[3]+falls.t[4]*x+falls.t[5]*y)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            fy=cy[q]+dy;fx=cx[q]+dx
            inside=(fy>=0)&(fy<wet.shape[0])&(fx>=0)&(fx<wet.shape[1]);v=q[inside];fy=fy[inside];fx=fx[inside]
            py=fo[0]+fy*fs[0];px=fo[1]+fx*fs[1]
            same=(np.floor(py+.5).astype(int)==ni[v])&(np.floor(px+.5).astype(int)==nj[v])&wet[fy,fx]
            v=v[same];fy=fy[same];fx=fx[same];py=py[same];px=px[same]
            dl=np.radians(falls.t[1]*(px-x[v])+falls.t[2]*(py-y[v]));dp=np.radians(falls.t[4]*(px-x[v])+falls.t[5]*(py-y[v]))
            squared=dp*dp+(np.cos(lat[v])*dl)**2
            take=squared<distance[v];v=v[take];fy=fy[take];fx=fx[take]
            distance[v]=squared[take];by[v]=fy;bx[v]=fx
    use=by>=0;water=np.full(len(y),np.nan);bed=water.copy()
    water[use]=falls.base['water_surface_m'][by[use],bx[use]];bed[use]=falls.base['bed_elevation_m'][by[use],bx[use]]
    if not np.isfinite(water[use]).all() or not np.all(bed[use]<water[use]):raise ValueError('Invalid same-native-cell Falls edge donor')
    return {k:v.reshape(shape) for k,v in dict(applied=use,water_m=water,bed_m=bed,donor_fine_y=by,donor_fine_x=bx,donor_distance_km=np.sqrt(distance)*falls.radius).items()}
