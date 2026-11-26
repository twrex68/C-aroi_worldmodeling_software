"""Inventory native water classifications and lake-ID conventions around LP-E041."""
import numpy as np
from scipy import ndimage
from handoff import E,ROOT,inventoried,output,save,tiles


def run(out):
    source=inventoried(E/'mp22','map_r6/out/CONTACT.json')['sources']
    for key in ('partition','blocks'):
        assert tiles.sha256(ROOT/source[key]['path'])==source[key]['sha256']
    with np.load(ROOT/source['blocks']['path']) as f:
        owner=f['instance']
    with np.load(ROOT/source['partition']['path']) as f:
        cls,lake=f['cls'],f['lake_id']
    sy,sx=np.where(owner==41)
    y0,x0=max(0,sy.min()*96-1),max(0,sx.min()*96-1)
    y1,x1=min(cls.shape[0],(sy.max()+1)*96+1),min(cls.shape[1],(sx.max()+1)*96+1)
    cls,lake=cls[y0:y1,x0:x1],lake[y0:y1,x0:x1]
    ours=owner[np.arange(y0,y1)[:,None]//96,np.arange(x0,x1)//96]==41
    fjord=ours & (cls==1)
    coast=fjord & ndimage.binary_dilation(cls==0)
    wet=ndimage.binary_propagation(coast,mask=fjord)
    counts,tot=np.unique(lake[fjord],return_counts=True)
    save(out/'PARTITION.json',dict(fjord=int(fjord.sum()),touching_ocean=int(coast.sum()),
        connected=int(wet.sum()),bank_adjacent=int((ndimage.binary_dilation(wet)&ours&(cls>2)).sum()),
        lake_ids_on_fjord=dict(zip(map(str,counts),map(int,tot)))))


if __name__=='__main__':
    run(output())
