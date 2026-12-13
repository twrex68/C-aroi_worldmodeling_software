"""Scientific prototype: mobile banks, separate rock/regolith, conservative flux.

Units are metres, years, and solid cubic metres. No authored LP coordinates,
fixed drainage tree, elevation noise, dry-ground fill, or Earth elevation seed.
SPACE rates are the installed 2.11.0 rates. The external update integrates
outlet flux, uses the actual porosity-scaled surface rate for its step limit,
and never forces a minimum step past a stock or receiver constraint.
"""
from dataclasses import dataclass
import numpy as np
from landlab import HexModelGrid,NodeStatus
from landlab.components import FlowAccumulator,Space

@dataclass
class Ledger:
    uplift:float=0.
    export:float=0.
    bank_solid:float=0.
    weather_solid:float=0.
    collapse_solid:float=0.
    substeps:int=0
    receiver_changes:int=0
    max_step_residual:float=0.

class EvolvingTerrain:
    def __init__(self,shape,spacing,bed,soil,ports,phi=.3,kbr=5e-5,ksed=5e-4,settling=1.,runoff=1.,routing='single'):
        self.g=g=HexModelGrid(shape,spacing=spacing,node_layout='rect')
        g.status_at_node[g.boundary_nodes]=NodeStatus.CLOSED
        g.status_at_node[np.asarray(ports,dtype=int)]=NodeStatus.FIXED_VALUE
        self.b=g.add_field('bedrock__elevation',np.asarray(bed,float).copy(),at='node')
        self.h=g.add_field('soil__depth',np.broadcast_to(soil,self.b.shape).copy(),at='node')
        self.z=g.add_field('topographic__elevation',self.b+self.h,at='node')
        self.phi=phi;self.solid=1-phi;self.core=g.core_nodes.copy()
        self.area=g.cell_area_at_node.copy();self.spacing=spacing
        self.port=np.flatnonzero(g.status_at_node==NodeStatus.FIXED_VALUE)
        self.routing=routing;self.settling=settling
        self.fa=FlowAccumulator(g,flow_director='Steepest' if routing=='single' else 'MFD',runoff_rate=runoff)
        self.fa.run_one_step()
        self.routing_dirty=False
        self.time_years=0.
        self.kbr=np.broadcast_to(kbr,self.z.shape).astype(float).copy()
        self.ksed=np.broadcast_to(ksed,self.z.shape).astype(float).copy()
        self.space=Space(g,K_br=self.kbr,K_sed=self.ksed,phi=phi,F_f=0,
                         H_star=.5,v_s=settling,m_sp=.5,n_sp=1.,
                         sp_crit_sed=0,sp_crit_br=0,solver='adaptive') if routing=='single' else None
        self.pending=np.zeros_like(self.z) # legacy scalar credit for old witnesses
        self.face_credit={}
        self.feed=np.zeros_like(self.z)
        self.displacement=np.zeros_like(self.z)
        self.ledger=Ledger();self.initial_solid=self.mass()
        self.last_receiver=g.at_node['flow__receiver_node'].copy()
        self.adj=g.adjacent_nodes_at_node.copy()
        self.tails=g.node_at_link_tail;self.heads=g.node_at_link_head
        self.active=(g.status_at_node[self.tails]!=NodeStatus.CLOSED)&(g.status_at_node[self.heads]!=NodeStatus.CLOSED)
        self.length=g.length_of_link
        self.face=spacing/np.sqrt(3.)

    def mass(self):return float(np.sum(self.area*(self.b+self.solid*self.h))+self.feed.sum())

    def check(self):
        if not np.isfinite(self.z).all() or self.h.min()<-1e-10:raise FloatingPointError('Invalid material stock')
        if np.max(np.abs(self.z-self.b-self.h))>1e-9:raise AssertionError('Surface material identity')
        residual=self.mass()-self.initial_solid-self.ledger.uplift+self.ledger.export
        scale=max(1.,abs(self.initial_solid),abs(self.ledger.export))
        if abs(residual)>scale*1e-10:raise AssertionError(('Unaccounted solid volume',residual,scale))
        return residual

    def route(self):
        if not self.routing_dirty:return
        if self.routing=='single':self.fa.run_one_step()
        else:
            from world_model.evidence.ph115.routing import route_mfd
            route_mfd(self)
        r=self.g.at_node['flow__receiver_node']
        changed=r[self.core]!=self.last_receiver[self.core]
        if changed.ndim>1:changed=np.any(changed,axis=1)
        self.ledger.receiver_changes+=int(np.count_nonzero(changed))
        self.last_receiver[:]=r
        self.routing_dirty=False

    def rivers(self,duration):
        remaining=duration;loops=0
        # Recompute the actual network on every accepted substep.
        while remaining>max(1e-12,duration*1e-13):
            self.route();sp=self.space
            if 'flood_status_code' in self.g.at_node:raise AssertionError('Keep spill geometry off sediment grid')
            sp._calc_qs_in_and_depo_rate()
            dH=(sp._depo_rate-sp.Es)/self.solid
            dB=-sp.Er
            dz=dB+dH;r=self.g.at_node['flow__receiver_node']
            dt=remaining
            decreasing=self.core[dH[self.core]<0]
            if decreasing.size:dt=min(dt,float(np.min(.35*self.h[decreasing]/-dH[decreasing])))
            drop=self.z-self.z[r];rate=dz-dz[r]
            converging=self.core[(drop[self.core]>1e-10)&(rate[self.core]<0)]
            if converging.size:dt=min(dt,float(np.min(.35*drop[converging]/-rate[converging])))
            if dt<1e-11:raise FloatingPointError(('Unresolved river step',dt,remaining))
            before=self.mass()
            self.b[self.core]+=dB[self.core]*dt
            self.h[self.core]+=dH[self.core]*dt
            self.z[self.core]=self.b[self.core]+self.h[self.core]
            self.routing_dirty=True
            exported=float(self.g.at_node['sediment__influx'][self.port].sum()*dt)
            self.ledger.export+=exported;self.ledger.substeps+=1
            self.ledger.max_step_residual=max(self.ledger.max_step_residual,abs(self.mass()-before+exported))
            remaining-=dt;loops+=1
            if loops>20000:raise RuntimeError('River integration needs a process diagnosis')

    def rivers_integrated(self,duration,threshold=0.):
        """Integrate the same cover equations with short live-routing steps."""
        from world_model.evidence.ph115.integrated_column import evolve_split
        remaining=duration
        while remaining>max(1e-10,duration*1e-13):
            self.route();g=self.g;q=g.at_node['surface_water__discharge']
            slope=g.at_node['topographic__steepest_slope']
            receivers=g.at_node['flow__receiver_node']
            if receivers.ndim==1:
                receivers=receivers[:,None];proportions=np.ones(receivers.shape)
            else:
                proportions=g.at_node['flow__receiver_proportions']
                slope=np.sum(slope*proportions,axis=1)
            active=self.core[q[self.core]>0]
            # Bedrock incision wave CFL, not a soil-thickness threshold.
            celerity=np.maximum(self.kbr[active],self.ksed[active]/self.solid)*np.sqrt(q[active])
            dt=min(remaining,float(np.min(.2*self.spacing/np.maximum(celerity,1e-30))))
            before=self.mass()
            feed=self.feed*(dt/remaining)
            b,h,influx,outflux,export,eroded=evolve_split(g.at_node['flow__upstream_node_order'],
                receivers,proportions,self.area,q,slope,self.b,self.h,
                self.kbr,self.ksed,self.phi,self.settling,.5,dt,threshold,feed)
            self.b[:]=b;self.h[:]=h;self.z[:]=b+h
            self.routing_dirty=True
            self.feed-=feed
            self.ledger.export+=float(export);self.ledger.substeps+=1
            self.ledger.max_step_residual=max(self.ledger.max_step_residual,abs(self.mass()-before+export))
            remaining-=dt

    def weather(self,dt,production=.00003,depth=.5):
        c=self.core
        removed=production*np.exp(-self.h[c]/depth)*dt
        self.b[c]-=removed;self.h[c]+=removed/self.solid
        self.z[c]=self.b[c]+self.h[c]
        self.routing_dirty=True
        self.ledger.weather_solid+=float(np.sum(removed*self.area[c]))

    def uplift(self,dt,rate):
        change=np.broadcast_to(rate,self.z.shape)[self.core]*dt
        self.b[self.core]+=change;self.z[self.core]+=change
        self.displacement[self.core]+=change
        self.routing_dirty=True
        self.ledger.uplift+=float(np.sum(change*self.area[self.core]))

    def soil_flux(self,dt,diffusivity=.02,critical=.8):
        """Finite-volume soil flux; donor availability limits, no clipped stock."""
        remaining=dt
        while remaining>max(1e-10,dt*1e-13):
            t,h=self.tails,self.heads
            s=(self.z[t]-self.z[h])/self.length
            ratio=np.minimum(np.abs(s)/critical,.95)
            derivative=diffusivity*(1+ratio**2)/(1-ratio**2)**2
            link_rate=derivative*self.face/self.length
            link_rate[~self.active]=0
            sums=np.bincount(t,weights=link_rate,minlength=len(self.z))+np.bincount(h,weights=link_rate,minlength=len(self.z))
            use=self.core[sums[self.core]>0]
            subdt=min(remaining,float(np.min(.2*self.area[use]/sums[use]))) if len(use) else remaining
            self._soil_flux_step(subdt,diffusivity,critical)
            remaining-=subdt

    def _soil_flux_step(self,dt,diffusivity,critical):
        t,h=self.tails,self.heads;s=(self.z[t]-self.z[h])/self.length
        donor=np.where(s>=0,t,h);receiver=np.where(s>=0,h,t)
        # Roering below critical; steep exposed rock is handled by failure.
        magnitude=np.abs(s);ratio=np.minimum(magnitude/critical,.95)
        q=diffusivity*magnitude/(1-ratio**2)*(1-np.exp(-self.h[donor]/.5))
        v=q*self.face*dt
        v[~self.active | (self.area[donor]==0)]=0
        demand=np.bincount(donor,weights=v,minlength=len(self.z))
        available=self.area*self.h
        factor=np.ones_like(self.z)
        use=demand>0;factor[use]=np.minimum(1,available[use]/demand[use])
        v*=factor[donor]
        loss=np.bincount(donor,weights=v,minlength=len(self.z))
        gain=np.bincount(receiver,weights=v,minlength=len(self.z))
        self.h[self.core]+=(gain[self.core]-loss[self.core])/self.area[self.core]
        self.ledger.export+=float(gain[self.port].sum()*self.solid)
        self.z[self.core]=self.b[self.core]+self.h[self.core]
        self.routing_dirty=True

    def banks(self,dt,lateral_k=5e-5,min_area=1e5,mechanism='total_block'):
        """Current-bend outside-bank undercut, followed by whole-cell collapse.

        Langston/Tucker and Kwang et al. motivate El=Kl*A*S/rc. Source and
        receiving stocks account for actual collapsed material. No extra
        vertical river erosion is applied here. Pending undercut is geometry,
        not sediment that has already been released.
        """
        self.route()
        g=self.g;r=g.at_node['flow__receiver_node'];a=g.at_node['drainage_area']
        q=g.at_node['surface_water__discharge'];s=g.at_node['topographic__steepest_slope']
        if r.ndim>1:
            p=g.at_node['flow__receiver_proportions'];branch=np.argmax(p,axis=1)
            r=r[np.arange(len(r)),branch];s=s[np.arange(len(s)),branch]
        # Dominant upstream donor is selected deterministically from current Q.
        donor=np.full(len(r),-1,dtype=int)
        candidates=np.flatnonzero((r!=np.arange(len(r)))&(a>min_area))
        maximum=np.full(len(r),-np.inf)
        np.maximum.at(maximum,r[candidates],q[candidates])
        primary=candidates[q[candidates]==maximum[r[candidates]]]
        np.maximum.at(donor,r[primary],primary)
        nodes=self.core[(donor[self.core]>=0)&(r[self.core]!=self.core)&(a[self.core]>=min_area)]
        if not len(nodes):
            self.face_credit.clear();return 0
        xy=np.column_stack((g.x_of_node,g.y_of_node))
        incoming=xy[nodes]-xy[donor[nodes]];outgoing=xy[r[nodes]]-xy[nodes]
        incoming/=np.linalg.norm(incoming,axis=1)[:,None];outgoing/=np.linalg.norm(outgoing,axis=1)[:,None]
        cross=incoming[:,0]*outgoing[:,1]-incoming[:,1]*outgoing[:,0]
        tangent=incoming+outgoing;tangent/=np.maximum(1e-20,np.linalg.norm(tangent,axis=1))[:,None]
        outward=np.column_stack((tangent[:,1],-tangent[:,0]))*np.sign(cross)[:,None]
        near=self.adj[nodes];valid=near>=0;safe=np.maximum(near,0)
        delta=xy[safe]-xy[nodes,None,:]
        score=np.einsum('ijk,ik->ij',delta,outward)/self.spacing
        valid&=(g.status_at_node[safe]==NodeStatus.CORE)&(self.z[safe]>self.z[nodes,None]+.5)
        score[~valid]=-np.inf
        chosen=np.argmax(score,axis=1);bank=near[np.arange(len(nodes)),chosen]
        keep=(np.max(score,axis=1)>.35)&(np.abs(cross)>.05)
        nodes=nodes[keep];bank=bank[keep];cross=cross[keep]
        if not len(nodes):
            self.face_credit.clear();return 0
        curvature=np.abs(cross)/self.spacing
        depth=.4*(q[nodes]/31557600.)**.35 # empirical hydraulic geometry, Q in m3/s
        el=np.broadcast_to(lateral_k,self.z.shape)[bank]*a[nodes]*s[nodes]*curvature
        new_credit={}
        increments=el*depth*self.face*dt
        events=0
        for n,j,waterdepth,increment in zip(nodes,bank,depth,increments):
            if self.z[j]<=self.z[n]+.5:continue
            target=self.z[r[n]]
            soil=min(self.h[j],self.z[j]-target);rock=max(0.,self.z[j]-target-soil)
            volume=self.area[j]*(soil*self.solid+rock)
            key=(int(n),int(j));credit=self.face_credit.get(key,0.)+increment
            mode=('undercut_slump' if mechanism[j] else 'total_block') if isinstance(mechanism,np.ndarray) else mechanism
            if mode=='undercut_slump':
                # Langston and Tucker's UC trigger is the wetted footing,
                # including the step to the downstream cell, not the entire
                # bank column. All collapsed solids still enter storage here.
                threshold=self.area[j]*(waterdepth+max(0.,self.z[n]-self.z[r[n]]))
            elif mode=='total_block':threshold=self.area[j]*(soil+rock)
            else:raise ValueError('Unknown bank material mechanism')
            if credit<threshold:
                new_credit[key]=credit;continue
            self.h[j]-=soil;self.b[j]-=rock
            # Released weak-bank debris enters transport over the step. It is
            # not instantaneously stacked in one channel cell. Deposition is
            # subsequently determined by the sediment solver. Rock failure
            # separately supplies coarse talus. Resistant banks use TB mode.
            self.feed[n]+=volume
            self.z[j]=self.b[j]+self.h[j];self.z[n]=self.b[n]+self.h[n]
            self.routing_dirty=True
            self.ledger.bank_solid+=float(volume);events+=1
        self.face_credit=new_credit
        return events

    def rock_failure(self,dt,critical=1.2,timescale=1000.):
        """Gravity failure converts rock to mobile debris, never smooths z."""
        t,h=self.tails,self.heads;drop=self.z[t]-self.z[h]
        high=np.where(drop>=0,t,h);low=np.where(drop>=0,h,t)
        excess=np.maximum(0,np.abs(drop)-critical*self.length)
        candidates=np.flatnonzero(self.active&(self.area[high]>0)&(excess>0))
        for link in candidates[np.argsort(excess[candidates])[::-1]]:
            j,n=high[link],low[link]
            limit=max(0.,self.z[j]-self.z[n]-critical*self.length[link])
            cut=.2*limit*(1-np.exp(-dt/timescale))
            if cut<=0:continue
            soil=min(cut,self.h[j]);rock=cut-soil
            volume=(soil*self.solid+rock)*self.area[j]
            self.h[j]-=soil;self.b[j]-=rock
            if self.area[n]>0:self.h[n]+=volume/(self.solid*self.area[n])
            else:self.ledger.export+=volume
            self.z[j]=self.b[j]+self.h[j];self.z[n]=self.b[n]+self.h[n]
            self.routing_dirty=True
            self.ledger.collapse_solid+=volume
