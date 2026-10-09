import sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0,'.')
L=np.load('l4_ocean_v13.npz'); W=np.load('l5_winds_v13.npz')
psi=L['psi']/1e6; land=L['land']; MR,MC=psi.shape
LAT=np.linspace(90-90/MR,-90+90/MR,MR)
fig,axes=plt.subplots(3,1,figsize=(20,20))
def deco(ax,t):
    for x in range(0,361,30): ax.axvline(x,color='k',lw=.25,alpha=.2)
    for y in range(-90,91,15): ax.axhline(y,color='k',lw=.25,alpha=.2)
    ax.set_xlim(0,360); ax.set_ylim(-90,90); ax.set_aspect('equal')
    ax.set_title(t,loc='left',fontsize=13,fontweight='bold')
    ax.set_xlabel("longitude °E"); ax.set_ylabel("latitude °N")
ax=axes[0]
v=np.nanpercentile(np.abs(psi[~land]),99.5)
im=ax.imshow(np.where(land,np.nan,psi),extent=[0,360,-90,90],origin='upper',cmap='RdBu_r',vmin=-v,vmax=v)
ax.contour(np.linspace(0,360,MC),LAT,np.where(land,np.nan,psi),levels=np.arange(-220,221,25),colors='k',linewidths=.35,alpha=.5)
ax.imshow(np.where(land,1.0,np.nan),extent=[0,360,-90,90],origin='upper',cmap='Greys',vmin=0,vmax=2)
deco(ax,"L4 v13 barotropic streamfunction ψ (Sv) — Austral circumpolar 224 Sv vs canon 232, R_CHAN = 0")
fig.colorbar(im,ax=ax,fraction=.021,pad=.01,label="ψ, Sv")
ax=axes[1]
u=W['u'][::4,::4]; vv=W['v'][::4,::4]
sp=np.hypot(u,vv)
im=ax.imshow(sp,extent=[0,360,-90,90],origin='upper',cmap='viridis',vmin=0,vmax=16)
ax.quiver(np.linspace(0,360,u.shape[1])[::14],np.linspace(90,-90,u.shape[0])[::14],
          u[::14,::14],vv[::14,::14],color='w',scale=320,width=.0012)
deco(ax,"L5 v13 surface winds — calm belt 29.8°N (canon ~31), westerlies peak 42–55°, polar easterlies beyond 62.7°")
fig.colorbar(im,ax=ax,fraction=.021,pad=.01,label="|U|, m/s")
ax=axes[2]
uz=W['u'].mean(1); latf=np.linspace(90,-90,W['u'].shape[0])
ax2=axes[2]
ax2.plot(uz,latf,lw=2,color='#1b5e9c'); ax2.axvline(0,color='k',lw=.8)
for y,lab in ((31,'canon calm belt ~31°'),(-31,None),(50,'westerly band 35–50°'),(35,None)):
    ax2.axhline(y,color='#b35',ls='--',lw=.8)
    if lab: ax2.text(ax2.get_xlim()[1],y,' '+lab,va='center',fontsize=8,color='#b35')
ax2.set_ylim(-90,90); ax2.set_xlabel("zonal-mean u, m/s"); ax2.set_ylabel("latitude °N")
ax2.set_title("zonal-mean surface wind against the canon belts",loc='left',fontsize=13,fontweight='bold')
ax2.set_aspect('auto'); ax2.grid(alpha=.25)
fig.suptitle("Cëaroi L4 ocean + L5 winds v13 · new F5.6V star · 2026-09-14",fontsize=15,fontweight='bold',y=.995)
fig.tight_layout(rect=[0,0,1,.985])
fig.savefig('CEAROI_v13_ocean_winds.png',dpi=100,facecolor='#f2efe9')
print("wrote CEAROI_v13_ocean_winds.png")
