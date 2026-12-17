import numpy as np

def endpoints(receiver):
    """Compress a receiver forest without treating cycles as outlets."""
    p=receiver.copy()
    for _ in range(p.size.bit_length()):
        p=p[p]
    if not np.array_equal(receiver[p],p):
        raise ValueError('cycle')
    return p

def audit(z,rec,site,h,q,wet,origin,step,half=32000):
    width=z.shape[1]
    assert width==192 and h.shape[0]==h.shape[1]
    mid=h.shape[0]//2
    line=np.asarray(site['line'])
    outlet=endpoints(rec)
    root=endpoints(q)
    assert np.all(h.ravel()[q]<=h.ravel())
    u=np.arange(rec.size)
    crossing=(u%width<96)!=(rec%width<96)
    stops=rec.copy()
    stops[crossing]=u[crossing]
    basin=endpoints(stops)
    native=np.array(np.divmod(u,width)).T
    pixels=np.rint((native-[site['y'],95.5])*step/50).astype(int)+mid
    available=((pixels>0)&(pixels<2*mid)).all(axis=1)
    def coord(i):
        return (native[i]+origin).tolist()
    def fine(i):
        return int(pixels[i]@[2*mid+1,1])
    def dest(t):
        if wet.flat[t]:
            return int(outlet[line[-1]])
        loc=np.rint((np.array(divmod(t,2*mid+1))-mid)*50/step+[site['y'],95.5]).astype(int)
        return int(outlet[tuple_to_id(loc)])
    def tuple_to_id(loc):
        assert np.all(loc>=0) and np.all(loc<z.shape)
        return int(loc[0]*width+loc[1])
    rows=[]
    for i in np.flatnonzero(crossing):
        j=rec[i]
        offset=((i//width+j//width)/2-site['y'])*step[0]
        if abs(offset)>half:continue
        cells=np.flatnonzero(basin==i)
        samples=cells[available[cells]]
        end=outlet[i]
        row=dict(source=coord(i),receiver=coord(j),outlet=coord(end),
                 clipped=bool(0 in native[end] or np.any(native[end]==np.array(z.shape)-1)),
                 trunk=bool(i==site['source']),count=len(cells),tested=len(samples),
                 agree=int(sum(dest(root[fine(a)])==end for a in samples)) if len(samples) else 0)
        if available[i]:
            t=fine(i)
            row['projected_outlet']=coord(dest(root[t]))
            row['matches']=bool(dest(root[t])==end)
            while q[t]!=t and (t%(2*mid+1)<mid)==(i%width<96):
                t=int(q[t])
            row['crossed']=bool((t%(2*mid+1)<mid)!=(i%width<96))
            row['wet_entry']=bool(wet.flat[t])
            row['offset_m']=float((t//(2*mid+1)-mid)*50-offset) if row['crossed'] else None
        rows.append(row)
    return rows
