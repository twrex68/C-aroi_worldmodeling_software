"""Decode GSI's documented RGB elevation PNGs without filling missing values.

Format: https://maps.gsi.go.jp/development/demtile.html
This preserves delivered heights in metres, not original DEM samples or datum
qualification. Acquisition remains with the existing bounded raw-GIS loader.
"""
import io

import numpy as np
from PIL import Image


def decode_elevation_png(payload: bytes) -> np.ndarray:
    """Return a 256 x 256 float64 height array; RGB (128, 0, 0) is NaN.

    Only the documented 8-bit RGB PNG representation is accepted. Palette,
    grayscale, transparency and alternate dimensions need their own contract.
    """
    if not isinstance(payload, bytes) or not payload.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('Expected a GSI elevation PNG byte payload')
    if payload[8:16] != b'\x00\x00\x00\x0dIHDR' or payload[24:26] != b'\x08\x02':
        raise ValueError('Expected PNG IHDR declaring 8-bit RGB')
    with Image.open(io.BytesIO(payload)) as image:
        if image.format != 'PNG' or image.mode != 'RGB' or image.size != (256, 256):
            raise ValueError('Expected a 256 x 256 8-bit RGB PNG')
        pixels = np.asarray(image, dtype=np.int32)
    encoded = pixels[:, :, 0] * 65536 + pixels[:, :, 1] * 256 + pixels[:, :, 2]
    signed = np.where(encoded > 8388608, encoded - 16777216, encoded)
    heights = signed.astype(np.float64) * 0.01
    heights[encoded == 8388608] = np.nan
    return heights
