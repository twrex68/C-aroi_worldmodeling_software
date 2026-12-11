"""Cut convergent sidewall gullies on an inherited native drainage graph."""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter


def contributing_cells(receiver, receivers_first):
    counts = np.ones(receiver.size, dtype=np.int64)
    # Accumulate at each donor before forwarding its full contributing area.
    for i in receivers_first[::-1]:
        r = receiver[i]
        if r != i:
            counts[r] += counts[i]
    return counts


def gully_redistribution(area, connected, wall, weight):
    """Return a zero-volume rock displacement on editable 50 m wall cells.

    Increasing contributing area widens and deepens gullies downstream. The
    inherited receiver paths locate the centerlines. Deposition occupies the
    nearby shoulders outside the excavated cross-sections.
    """
    centerline = connected & wall & (area >= 16) & (weight > 0)
    if not centerline.any():
        raise ValueError("No connected editable wall channels")
    distance, nearest = distance_transform_edt(~centerline, return_indices=True)
    size = np.clip(np.log2(area[tuple(nearest)] / 16.0), 0, 8)
    width = 1.3 + 0.43 * size
    depth = 48.0 + 15.0 * size
    excavation = weight * depth * np.exp(-0.5 * (distance / width) ** 2)
    shoulders = weight * gaussian_filter(excavation, 7) * (1 - np.exp(-0.5 * (distance / width) ** 2))
    if shoulders.sum() <= 0:
        raise ValueError("No editable receiving shoulders")
    return shoulders * (excavation.sum() / shoulders.sum()) - excavation

