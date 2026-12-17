import numpy as np

def report(data,route,count,save):
    wet=data['wet']
    seeds=wet|data['edge']
    results={}
    for key in ('proposal','before','ground'):
        h=data[key]
        rec=route(h).ravel()
        rec[seeds.ravel()]=np.flatnonzero(seeds)
        area,n=count(rec,np.ones(h.size,bool),seeds.ravel())
        assert n==h.size
        end=rec.copy()
        for _ in range(h.size.bit_length()):end=end[end]
        feeds=wet.ravel()[end]
        if key=='proposal':prior=feeds
        src=np.flatnonzero((area>=400)&~seeds.ravel())
        links=dict(zip(src.tolist(),rec[src].tolist()))
        grouped={'river':[],'edge':[]}
        for i,j in links.items():
            delta=j-i
            if links.get(i-delta)==i:continue
            u=i
            while links.get(u)==u+delta:u+=delta
            length=float(np.hypot(u//801-i//801,u%801-i%801)*50)
            grouped['river' if feeds[i] else 'edge'].append((length,divmod(i,801),divmod(u,801)))
        results[key]=dict(changed_river_membership=int(np.sum(feeds!=prior)),
            **{k:dict(over_limit=sum(a>=1000 for a,_,_ in v),longest=max(v)) for k,v in grouped.items()})
    save('ATTRIBUTION.json',results)
