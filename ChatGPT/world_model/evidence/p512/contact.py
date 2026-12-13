"""Localize any fine crossing of a dry donor, including its wet neighborhood."""
def diagnose(data,save):
    import numpy as np
    ids=data['ids']
    shape=tuple(data['shape'])
    z=np.full(shape,np.nan)
    state=np.where(np.isfinite(data['water']),data['water'],data['ground'])
    z.flat[ids]=state
    wet=np.zeros(shape,bool)
    wet.flat[ids]=np.isfinite(data['water'])
    own=np.full(shape,-1,int)
    own.flat[ids]=data['owner']
    cross=[]
    for i in np.flatnonzero(np.diff(data['native_rows'])==1):
        if data['native_rows'][i]!=3359:continue
        for x in np.flatnonzero((own[i]==23)&(own[i+1]==2)&~wet[i]):
            if np.isnan(z[i,x]):continue
            score=np.full((3,3),np.nan)
            for j in (-1,0,1):
                for k in (-1,0,1):
                    if j or k:score[j+1,k+1]=(z[i,x]-z[i+j,x+k])/np.hypot(j,k)
            if np.nanargmax(score)//3==2:
                cross.append(dict(y=int(i),x=int(x),window=z[i-1:i+2,x-2:x+3].astype(str).tolist(),wet=wet[i-1:i+2,x-2:x+3].tolist()))
    save('CONTACT.json',dict(cross=cross))
