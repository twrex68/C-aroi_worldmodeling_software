"""Independent literal byte vectors and real PNG serialization for GSI heights."""
import io
import struct
import unittest
import zlib

import numpy as np
from PIL import Image

from world_model.gsi_dem_v1 import decode_elevation_png as previous_decode
from world_model.gsi_dem_v2 import decode_elevation_png


def png(array, mode=None):
    image = Image.fromarray(array) if mode is None else Image.new(mode, (256, 256))
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()


class GsiElevationTests(unittest.TestCase):
    def test_documented_8_bit_null_path_is_exact(self):
        pixels = np.random.default_rng(430142).integers(0, 256, (256, 256, 3), dtype=np.uint8)
        pixels[0, 0] = (128, 0, 0)
        payload = png(pixels)
        self.assertTrue(np.array_equal(previous_decode(payload), decode_elevation_png(payload), equal_nan=True))

    def test_signed_boundaries_and_nodata_have_independent_values(self):
        pixels = np.zeros((256, 256, 3), dtype=np.uint8)
        pixels[0, :7] = [(0, 0, 0), (0, 0, 1), (127, 255, 255),
                         (128, 0, 0), (128, 0, 1), (255, 255, 255), (255, 255, 156)]
        heights = decode_elevation_png(png(pixels))
        np.testing.assert_allclose(heights[0, :7], [0, .01, 83886.07, np.nan, -83886.07, -.01, -1],
                                   rtol=0, atol=1e-10, equal_nan=True)
        self.assertEqual(heights.dtype, np.dtype('float64'))

    def test_missing_pixels_are_not_filled_from_neighbors(self):
        pixels = np.zeros((256, 256, 3), dtype=np.uint8)
        pixels[:, :] = (0, 3, 232)  # 1000 centimetres, 10 metres.
        pixels[20, 30] = (128, 0, 0)
        heights = decode_elevation_png(png(pixels))
        self.assertTrue(np.isnan(heights[20, 30]))
        self.assertEqual(np.count_nonzero(np.isnan(heights)), 1)
        self.assertEqual(heights[20, 29], 10)
        self.assertEqual(heights[19, 30], 10)

    def test_row_column_order_survives_png(self):
        pixels = np.zeros((256, 256, 3), dtype=np.uint8)
        pixels[3, 7] = (0, 39, 16)  # 10000 centimetres.
        heights = decode_elevation_png(png(pixels))
        self.assertEqual(heights[3, 7], 100)
        self.assertEqual(heights[7, 3], 0)

    def test_wrong_shape_and_modes_refuse(self):
        for shape in ((1, 256, 3), (256, 255, 3), (257, 256, 3)):
            with self.subTest(shape=shape), self.assertRaises(ValueError):
                decode_elevation_png(png(np.zeros(shape, dtype=np.uint8)))
        for mode in ('L', 'P', 'RGBA'):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                decode_elevation_png(png(None, mode))

    def test_non_png_and_truncated_payloads_refuse(self):
        for payload in (b'', b'<html>service error</html>', 'not bytes', b'\x89PNG\r\n\x1a\n'):
            with self.subTest(payload=payload), self.assertRaises((ValueError, OSError)):
                decode_elevation_png(payload)

    def test_16_bit_rgb_refuses_instead_of_silent_precision_loss(self):
        def chunk(kind, data):
            return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
        header = struct.pack('>IIBBBBB', 256, 256, 16, 2, 0, 0, 0)
        scanlines = (b'\x00' + b'\x00\x01' * (256 * 3)) * 256
        payload = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'IDAT', zlib.compress(scanlines)) + chunk(b'IEND', b'')
        with self.assertRaises(ValueError):
            decode_elevation_png(payload)
