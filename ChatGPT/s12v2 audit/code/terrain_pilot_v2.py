"""Audit v2: vectorized identical face diffusion, otherwise v1 exact kernels.
No production code modified. Diffusion equivalence fixture runs before terrain.
Only kt_fjord native (golden comparison) and refined2x are run here.
"""
import json, time
from pathlib import Path
import terrain_pilot_v1 as p
import numpy as np

OLD_DIFFUSION=p.engine.diffuse_volume

def diffuse_vector(z,protect,gyy,gxy,gyx,gxx,area_km2,d_field,sc,dt,n_sub,wrap_x):
    if wrap_x: raise ValueError('Audit vectorized diffusion only supports nonwrapped windows')
    shape=z.shape
    prot=protect.reshape(shape);area=area_km2.reshape(shape);D=d_field.reshape(shape)
    ly=np.sqrt(gyy**2+gxy**2).reshape(shape)*1000
    lx=np.sqrt(gyx**2+gxx**2).reshape(shape)*1000
    # Match the interpreted source's float32 metric arithmetic exactly.
    faces=[]
    for a,b,along,across in [(np.s_[:-1,:],np.s_[1:,:],ly,lx),(np.s_[:,:-1],np.s_[:,1:],lx,ly)]:
        L=.5*(along[a]+along[b]);fw=(.5*(across[a]+across[b])/1000)*1000;dc=D[a];dn=D[b]
        k=np.zeros(L.shape);good=(~prot[a])&(~prot[b])&(dc>0)&(dn>0)
        k[good]=2*dc[good]*dn[good]/(dc[good]+dn[good])
        faces.append((a,b,L,fw,k))
    for _ in range(n_sub):
        dz=np.zeros(shape,np.float64)
        for a,b,L,fw,k in faces:
            slope=np.clip((z[a]-z[b])/L,-.9*sc,.9*sc)
            q=k*slope/(1-(slope/sc)**2)
            vol=q*fw*(dt/n_sub)/1e6
            dz[a]-=vol/area[a];dz[b]+=vol/area[b]
        z+=dz
    return z

def fixture():
    rng=np.random.default_rng(107)
    results=[]
    for case in ['orthogonal','skew_and_protected']:
        shape=(9,11);N=np.prod(shape)
        z=rng.uniform(10,1600,shape);g={k:np.full(N,v,np.float32) for k,v in dict(gyy=.8,gxy=.2 if case.startswith('skew') else 0,gyx=.3 if case.startswith('skew') else 0,gxx=.6).items()}
        area=np.abs(g['gyy'].astype(float)*g['gxx']-g['gxy'].astype(float)*g['gyx'])
        D=rng.uniform(.01,.6,N);prot=np.zeros(N,bool)
        if case.startswith('skew'):prot[rng.choice(N,25,replace=False)]=True;D[3:9]=0
        a=z.copy();b=z.copy();args=(prot,g['gyy'],g['gxy'],g['gyx'],g['gxx'],area,D,1.,1000.,3,False)
        OLD_DIFFUSION(a,*args);diffuse_vector(b,*args)
        err=float(np.max(np.abs(a-b)));vol=float(np.sum((b-z).ravel()*area))
        held=float(np.max(np.abs((b-z).ravel()[prot]))) if prot.any() else 0
        results.append(dict(case=case,max_abs_error_m=err,volume_change_m_km2=vol,held_change_m=held))
        if err>1e-10 or abs(vol)>1e-8 or held!=0:raise AssertionError(results)
    return results

def main():
    fixtures=fixture()
    oldout=p.OUT
    newout=p.BASE/'experiments/terrain_pilot_v2'
    newout.mkdir(exist_ok=False)
    p.write_json(newout/'diffusion_equivalence_fixtures.json',dict(source='cearoi_erosion_v4.diffuse_volume',fixtures=fixtures,
      scope='two deterministic small fixtures, float tolerance; not proof for every geometry'))
    p.OUT=newout
    p.META['producer']='terrain_pilot_v2.py with terrain_pilot_v1.py'
    p.META['implementation']='uncompiled unchanged engine Python kernels except vectorized conservative face diffusion; two source-equivalence fixtures <=1e-10 m; full native KT compared to v1 golden'
    pack=dict(np.load(oldout/'kt_fjord_baseline.npz'))
    p.save_npz(newout/'kt_fjord_baseline.npz',**{k:v for k,v in pack.items() if k!='_meta'})
    p.engine.diffuse_volume=diffuse_vector
    p.run('kt_fjord')
    a=np.load(oldout/'kt_fjord_native.npz')['z'];b=np.load(newout/'kt_fjord_native.npz')['z']
    comparison=dict(max_abs_error_m=float(np.max(np.abs(a-b))),exact_float32_cells=int(np.sum(a==b)),cells=a.size)
    p.write_json(newout/'native_kt_golden_comparison.json',comparison)
    p.write_json(newout/'implementation_provenance.json',dict(v1_script_sha256=p.sha(Path(p.__file__)),v2_script_sha256=p.sha(__file__),meta=p.META))
    print('GOLDEN',comparison,flush=True)

if __name__=='__main__':main()
