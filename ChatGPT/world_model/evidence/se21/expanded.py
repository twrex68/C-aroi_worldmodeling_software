"""Screen the larger, unregistered LP sheet against the mapped island silhouette."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from survey import ART,output,save


def wet(im):
    rgb=np.asarray(im.convert('RGB'),dtype=np.int16)
    return rgb[:,:,2]-rgb[:,:,0]>15


def silhouette(mask):
    return np.array(Image.fromarray(mask).resize((96,96),Image.Resampling.NEAREST))


def main(out):
    Image.MAX_IMAGE_PIXELS=200_000_000
    with Image.open(ART) as im:
        land=~wet(im.crop((5810,6420,6085,6650)))
    labels,_=ndimage.label(land, np.ones((3,3)))
    hit=labels[6614-6420,5912-5810]
    assert hit
    cut=ndimage.find_objects(labels)[hit-1]
    source=labels[cut]==hit
    template=silhouette(source)
    folder=Path.home()/'Pictures/Cëaroi/Claude output'
    p=folder/'Lishan and Palantine expanded - no desert or ice no grid.png'
    with Image.open(p) as im:
        # Fourfold decimation still resolves any island as detailed as the registered art.
        small=im.resize((im.width//4,im.height//4),Image.Resampling.NEAREST)
    mask=~wet(small)
    labels,count=ndimage.label(mask,np.ones((3,3)))
    scores=[]
    for j,b in enumerate(ndimage.find_objects(labels),1):
        h,w=(s.stop-s.start for s in b)
        if min(w,h)<12 or max(w,h)>1200:
            continue
        probe=silhouette(labels[b]==j)
        iou=float((template&probe).sum()/(template|probe).sum())
        scores.append(dict(iou=iou,bbox_xyxy=[4*b[1].start,4*b[0].start,4*b[1].stop,4*b[0].stop],
                           apparent_scale_xy=[4*w/source.shape[1],4*h/source.shape[0]]))
    save(out/'EXPANDED.json',dict(source=str(p),drawing_component_count=count,candidates=len(scores),
         native_shape=list(source.shape),top=sorted(scores,key=lambda q:-q['iou'])[:5],
         method='Scale-normalized north-up overlap of non-water components; screening only.'))

if __name__=='__main__':
    main(output())
