"""Independent wet area and volume readback on common along-river bins."""
import numpy as np


def channel(data):
    y,x = np.divmod(data['ids'],int(data['shape'][1]))
    y,x = y+data['lo'][0],x+data['lo'][1]
    use = (np.maximum(abs(y),abs(x))<=320)&np.isfinite(data['water'])
    k = data['station'][use]
    along = data['along'][k]
    depth = data['water'][use]-data['ground'][use]
    bins = np.floor(along/500).astype(int)
    groups = np.unique(bins)[1:-1]
    width = np.array([(bins==i).sum()*2500./500 for i in groups])
    mean = np.array([depth[bins==i].mean() for i in groups])
    def quant(a):
        return np.percentile(a,[10,50,90]).tolist()
    return dict(wet_cells=int(use.sum()),volume_m3=float(depth.sum()*2500),
                width_m=quant(width),mean_depth_m=quant(mean),max_depth_m=float(depth.max()),
                reaches=groups.tolist(),widths=width.tolist(),depths=mean.tolist(),
                width_sd_m=float(width.std()),depth_sd_m=float(mean.std()))
