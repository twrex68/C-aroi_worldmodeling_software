"""Export the longest in-frame tributary approaching each distinct mouth."""
import numpy as np


def export(D,save,read,digest):
    f=D/'build_r3/out/SURFACE.npz'
    report=read(D/'verify_r3/out/VERIFY.json')
    assert report['passed'] and digest(f)==report['surface_sha256']
    traces={}
    with np.load(f) as data:
        for name in ('rolling','level'):
            def field(k):return data[name+'_'+k]
            y,x=field('origin')
            width=field('watershed').shape[1]
            s=field('donors')
            t=field('receivers')
            count=field('counts')
            z=np.where(field('wet'),field('stage')[field('station')],field('ground'))
            def ids(k):
                v,u=np.divmod(k,width)
                a,b=v-y,u-x
                return np.where((a>=0)&(a<641)&(b>=0)&(b<641),a*641+b,-1)
            src,dst=ids(s),ids(t)
            # Process upstream inputs before larger receivers.
            best={}
            seen={}
            for k in np.argsort(count):
                a,b=int(src[k]),int(dst[k])
                if min(a,b)<0:continue
                length=best.get(a,(0.,None))[0]+(50. if abs(b-a) in (1,641) else 50.*np.sqrt(2))
                if length>best.get(b,(0.,None))[0]:
                    best[b]=(length,a)
                seen[a]=int(count[k])
            paths=[]
            for m in np.flatnonzero(field('wet')):
                if m not in best:continue
                pts=[int(m)]
                while pts[-1] in best:pts.append(best[pts[-1]][1])
                pts.reverse()
                elev=z.ravel()[pts]
                assert (np.diff(elev)<0).all()
                paths.append(dict(length=best[m][0],area=seen[pts[-2]]*.0025,
                    drop=float(elev[0]-elev[-1]),ids=pts,levels=elev.tolist()))
            traces[name]=sorted(paths,key=lambda p:-p['length'])
    save('PATHS.json',traces)
