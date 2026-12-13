"""Study windows in local NAD83 east/north metres. One cell per 50 m; north at top."""
from sources import D,sites,frame
import json,math,hashlib
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.signal import find_peaks
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
N=201; C=100
Image.MAX_IMAGE_PIXELS=125000000
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False,default=lambda x:x.item()),encoding='utf8')
def stats(a):
    return dict(n=len(a),p10_p50_p90=np.percentile(a,[10,50,90]).round(2).tolist() if len(a) else [])
def paint(z):
    dy,dx=np.gradient(z,50,50)
    b=np.clip(1+.64*((.42*dx+.57*dy+.70)/np.sqrt(1+dx*dx+dy*dy)-.70),.58,1.27)
    stops=[0,80,200,330,500,675,900]
    rgb=np.array([[190,188,154],[169,170,138],[146,153,125],[143,143,124],[160,154,138],[187,179,160],[218,211,191]])
    return Image.fromarray(np.uint8(np.clip(np.stack([np.interp(z,stops,col)*b for col in rgb.T],axis=-1),0,255)))
def grid(site,lon,lat):
    yy,xx=np.indices((N,N)); sx,sy=frame(lon,lat)
    x=lon+(xx-C)*50/sx;y=lat-(yy-C)*50/sy
    sums=np.zeros_like(x); counts=np.zeros_like(xx)
    info=[]; native_samples=[]
    for cat in sorted(D.glob(('canyonlands' if site=='salt' else site)+'*-catalog.json')):
        for item in read(cat)['items']:
            path=D/item['downloadURL'].split('/')[-1]
            if not path.exists():continue
            with Image.open(path) as im:
                dx,dy,_=im.tag_v2[33550]; *_,west,north,_=im.tag_v2[33922]
                col=(x-west)/dx-.5;row=(north-y)/dy-.5
                xmin=max(0,int(col.min())-6);xmax=min(im.width,int(col.max())+7)
                ymin=max(0,int(row.min())-6);ymax=min(im.height,int(row.max())+7)
                a=np.asarray(im.crop((xmin,ymin,xmax,ymax))).copy();a[a==float(im.tag_v2[42113])]=np.nan
                # Prefer the interior of each degree tile over its six-cell overlap.
                for ox in [-20,-10,0,10,20]:
                    for oy in [-20,-10,0,10,20]:
                        c=col+ox/sx/dx;r=row+oy/sy/dy
                        g=map_coordinates(a,[r-ymin,c-xmin],order=1,cval=np.nan)
                        ok=np.isfinite(g)&(c>=5.5)&(c<im.width-6.5)&(r>=5.5)&(r<im.height-6.5)
                        sums[ok]+=g[ok];counts[ok]+=1
                native=np.abs(np.diff(a,axis=1))/(dx*sx)
                native_samples.extend(np.degrees(np.arctan(native[::8,::8])).ravel().tolist())
                info.append(dict(tile=path.name,bytes=path.stat().st_size,source=item['downloadURL'],date=item['publicationDate'],datum=im.tag_v2[34737],vertical='NAVD88 metres (catalog body)',native_m=[dx*sx,dy*sy],native_crop_voids=int(np.isnan(a).sum())))
    z=np.divide(sums,counts,out=np.full_like(x,np.nan),where=counts==25)
    if not np.all(np.isfinite(z)):raise ValueError((site,'incomplete or duplicate sample coverage',np.unique(counts,return_counts=True)))
    for entry in info:entry['native_vs_50m_east_slope_p90_deg']=[round(float(np.nanpercentile(native_samples,90)),2),round(float(np.percentile(np.degrees(np.arctan(abs(np.diff(z,axis=1))/50)),90)),2)]
    return z,info
def study(site,lon,lat):
    sx,sy=frame(lon,lat);z,source=grid(site,lon,lat)
    def pix(points):
        a=np.asarray(points)[:,:2];return np.column_stack(((a[:,0]-lon)*sx/50+C,(lat-a[:,1])*sy/50+C))
    def inside(p):return np.all((p>=1)&(p<N-1),axis=-1)
    def features(layer):return read(D/f'{site}-{layer}.json')['features']
    layers={}
    engineering=Image.new('1',(N,N));eng=ImageDraw.Draw(engineering)
    for key in ['water','areas','hydrolines','hydropoints']+['roads'+str(i) for i in [29,30,31,32,33,35,36]]:
        img=Image.new('1',(N,N));d=ImageDraw.Draw(img)
        for feat in features(key):
            attr={k.lower():v for k,v in feat['attributes'].items()}
            if key.startswith('hydro') and attr['ftype'] not in (343,369,398):continue
            g=feat['geometry']
            if 'x' in g:
                x,y=pix([[g['x'],g['y']]])[0];d.ellipse((x-2,y-2,x+2,y+2),fill=1)
            for kind in ['rings','paths']:
                for a in g.get(kind,[]):
                    xy=list(map(tuple,pix(a)))
                    if attr.get('ftype') in (436,390) and (attr.get('ftype')==436 or 'reservoir' in str(attr.get('gnis_name','')).lower()) and kind=='rings':eng.polygon(xy,fill=1)
                    if kind=='rings':d.polygon(xy,fill=1)
                    else:d.line(xy,fill=1,width=3)
        layers[key]=np.asarray(img)
    water=layers['areas']|layers['water']
    works=np.asarray(engineering)|np.logical_or.reduce([v for k,v in layers.items() if k not in ('water','areas')])
    np.savez_compressed(D/f'{site}-50m.npz',z=z,water=water,works=works,center_lon_lat=[lon,lat],spacing_m=50)
    pic=paint(z);pic.save(D/f'{site}-relief.png')
    names=dict(bryce=['Bryce Creek','Campbell Creek'],canyonlands=['Green River'],salt=['Salt Creek','Lost Canyon'],grand=['Colorado River','Bright Angel Creek','Phantom Creek'],dinosaur=['Green River','Yampa River'])[site]
    lines=[]
    for f in features('streams'):
        a={k.lower():v for k,v in f['attributes'].items()}
        if a['ftype'] not in (460,558):continue
        for path in f['geometry']['paths']:
            p=pix(path); lines.append((str(a['permanent_identifier']),a['gnis_name'],p))
    out=reach_metrics(z,water,works,lines,names)
    save(D/f'{site}-measurements.json',dict(sources=source,grid_voids=0,works_cells=int(works.sum()),water_cells=int(water.sum()),heldout=site=='dinosaur',reaches=out))
    print(site,[(n,r['summary']['width_depth']) for n,r in out.items()],flush=True)

def reach_metrics(z,water,works,lines,names):
    def inside(p):return np.all((p>=1)&(p<z.shape[0]-1),axis=-1)
    out={}
    for name in names:
        trunks=[(i,p) for i,n,p in lines if n==name]
        sections=[]; junctions=[]; benches=[]; spacing=[];persist=[]
        for i,p in trunks:
            dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
            def point(t):return np.array([np.interp(t,dist,col) for col in p.T])
            js=[]
            for j,n,q in lines:
                if n==name or not inside(q[-1]):continue
                k=np.linalg.norm(p-q[-1],axis=1).argmin();t=dist[k]
                if np.linalg.norm(p[k]-q[-1])>.15:continue
                v=point(min(dist[-1],t+2))-point(max(0,t-2));u=q[-1]-q[max(0,len(q)-4)]
                if np.linalg.norm(v)*np.linalg.norm(u)==0:continue
                angle=np.degrees(np.arccos(np.clip(np.dot(u,v)/np.linalg.norm(u)/np.linalg.norm(v),-1,1)))
                js.append(t);junctions.append(dict(tributary=j,trunk=i,angle_deg=float(angle),xy=p[k].tolist(),head=q[0].tolist(),terminal_head=not any(np.linalg.norm(other[-1]-q[0])<.15 for oid,_,other in lines if oid!=j)))
            spacing.extend((np.diff(sorted(set(js)))*50).tolist())
            prev={}
            for t in np.arange(2,dist[-1]-2,5):
                center=point(t);v=point(t+2)-point(t-2)
                if not inside(center) or np.linalg.norm(v)==0:continue
                normal=np.array([-v[1],v[0]])/np.linalg.norm(v); banks=[]; candidates={}
                for sign in [-1,1]:
                    coords=center+sign*np.arange(81)[:,None]*normal
                    coords=coords[inside(coords)]
                    if len(coords)<6:break
                    ii=np.rint(coords).astype(int); ix,iy=ii.T
                    h=map_coordinates(z,[coords[:,1],coords[:,0]],order=1)
                    dry=np.flatnonzero(~water[iy,ix])
                    if not dry.size:break
                    base=dry[0]; peaks=find_peaks(h,prominence=15)[0]
                    peaks=peaks[(peaks>=base+2)&(h[peaks]-h[base]>=30)]
                    if not len(peaks):break
                    k=peaks[0]
                    if np.any(works[iy[:k+1],ix[:k+1]]) or np.any(water[iy[base:k+1],ix[base:k+1]]):break
                    slope=np.diff(h[base:k+1])/50
                    gentle=(abs(slope)<=.2)&(h[base:k]>h[base]+10)&(h[base:k]<h[k]-10)
                    starts=np.flatnonzero(np.diff(np.r_[False,gentle,False].astype(int))==1)
                    ends=np.flatnonzero(np.diff(np.r_[False,gentle,False].astype(int))==-1)
                    spans=[(int((b-a)*50),float(h[base+(a+b)//2])) for a,b in zip(starts,ends)]
                    banks.append(dict(rim=coords[k].tolist(),relief=float(h[k]-h[base]),halfwidth=k*50,wall_deg=float(np.degrees(np.arctan(np.percentile(abs(slope),90)))),bench=spans))
                    candidates[sign]=spans
                if len(banks)!=2:
                    persist.extend(length for group in prev.values() for _,length in group);prev={};continue
                sections.append(dict(trunk=i,station_m=t*50,center=center.tolist(),banks=banks,width=sum(b['halfwidth'] for b in banks),relief=np.mean([b['relief'] for b in banks])))
                for sign,spans in candidates.items():
                    unused=list(prev.get(sign,[]));tracks=[]
                    for width,h in spans:
                        benches.append(width)
                        best=min(unused,key=lambda ep:abs(ep[0]-h),default=None)
                        if best and abs(best[0]-h)<=10:
                            unused.remove(best);tracks.append((h,best[1]+250))
                        else:tracks.append((h,0))
                    persist.extend(length for _,length in unused);prev[sign]=tracks
            persist.extend(length for group in prev.values() for _,length in group)
        if not sections:continue
        rims=np.array([b['rim'] for s in sections for b in s['banks']]);tree=cKDTree(rims)
        heads=[tree.query(j['head'])[0]*50 for j in junctions if j['terminal_head'] and inside(np.array(j['head'])) and tree.query(j['head'])[0]<40]
        out[name]=dict(sections=sections,junctions=junctions,network_samples=dict(spacing_m=spacing,head_to_rim_m=heads,persistence_m=persist),summary={k:stats(a) for k,a in dict(width_m=[s['width'] for s in sections],relief_m=[s['relief'] for s in sections],width_depth=[s['width']/s['relief'] for s in sections],wall_deg=[b['wall_deg'] for s in sections for b in s['banks']],bench_width_m=benches,sampled_bench_persistence_m=persist,within_segment_junction_spacing_m=spacing,junction_angle_deg=[j['angle_deg'] for j in junctions],mapped_head_to_sampled_rim_m=heads).items()})
    return out
if __name__=='__main__':
    for site,xy in sites.items():study(site,*xy)

