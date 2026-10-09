"""Exact inverse of run_plates.py's (predecessor) figure/axes transform, so we can map a pixel location in the
rendered PNG plate back to a NATIVE (row, col) cell on the candidate surface, and vice versa.

The forward transform (copied verbatim from run_plates.py's build_plate(), geometry-only part -- no plotting):
  f = max(1, round(max(H, W) / 1800.0))                      # block-mean downsample factor
  Hd, Wd = (H - H % f) // f, (W - W % f) // f                 # downsampled array shape
  image_aspect = Hd / Wd
  axes_w_in = 10.2
  axes_h_in = max(4.0, axes_w_in * image_aspect)
  top_in, bottom_in, side_in = 1.3, 3.1, 0.6
  fig_w = axes_w_in + 2 * side_in
  fig_h = axes_h_in + top_in + bottom_in
  ax_left, ax_bottom = side_in / fig_w, bottom_in / fig_h
  ax_w, ax_h = axes_w_in / fig_w, axes_h_in / fig_h
  fig.savefig(out_path, dpi=150)
  ax.set_xlim(0, Wd); ax.set_ylim(Hd, 0)       # data coords: x in [0,Wd], y in [0,Hd] (y=0 at top, consistent
                                                 # with array row index / image-row convention)
  rows_ds = rows_native / f ; col_ds = col_native / f    # data coords <-> native pixel coords

We rebuild the actual matplotlib Axes (same figure/axes construction, dpi=150) and read its REAL transData
transform (via Axes.transData after a draw), rather than hand-deriving the pixel bbox, so the rounding
matplotlib itself applies to the canvas size is reproduced exactly -- not approximated.
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DPI = 150.0
AXES_W_IN = 10.2
TOP_IN, BOTTOM_IN, SIDE_IN = 1.3, 3.1, 0.6


def downsample_factor(H: int, W: int) -> int:
    return max(1, round(max(H, W) / 1800.0))


def downsampled_shape(H: int, W: int, f: int):
    H2, W2 = H - H % f, W - W % f
    return H2 // f, W2 // f


class PlateGeom:
    """Holds the exact pixel<->data<->native transform for one sheet's confirmation plate, replicating
    run_plates.py's build_plate() figure/axes layout (dpi=150) bit-for-bit (same constants, same formulas)."""

    def __init__(self, H: int, W: int):
        self.H, self.W = H, W
        self.f = downsample_factor(H, W)
        self.Hd, self.Wd = downsampled_shape(H, W, self.f)
        image_aspect = self.Hd / self.Wd
        axes_h_in = max(4.0, AXES_W_IN * image_aspect)
        self.fig_w = AXES_W_IN + 2 * SIDE_IN
        self.fig_h = axes_h_in + TOP_IN + BOTTOM_IN
        ax_left = SIDE_IN / self.fig_w
        ax_bottom = BOTTOM_IN / self.fig_h
        ax_w = AXES_W_IN / self.fig_w
        ax_h = axes_h_in / self.fig_h

        self.fig = plt.figure(figsize=(self.fig_w, self.fig_h), dpi=DPI)
        self.ax = self.fig.add_axes([ax_left, ax_bottom, ax_w, ax_h])
        self.ax.set_xlim(0, self.Wd)
        self.ax.set_ylim(self.Hd, 0)
        self.fig.canvas.draw()
        self.canvas_w_px, self.canvas_h_px = self.fig.canvas.get_width_height()
        self._trans = self.ax.transData

    def close(self):
        plt.close(self.fig)

    # -- image-pixel (row=y, 0 at top; col=x, 0 at left) <-> matplotlib display pixel (origin bottom-left) --
    def _img_to_disp(self, img_row, img_col):
        disp_y = self.canvas_h_px - np.asarray(img_row, dtype=np.float64)
        disp_x = np.asarray(img_col, dtype=np.float64)
        return disp_x, disp_y

    def _disp_to_img(self, disp_x, disp_y):
        img_col = np.asarray(disp_x, dtype=np.float64)
        img_row = self.canvas_h_px - np.asarray(disp_y, dtype=np.float64)
        return img_row, img_col

    def pixel_to_native(self, img_row, img_col):
        """PNG pixel (row, col), array/image convention (row 0 = top) -> native (row, col) on the candidate
        surface (float; caller rounds as needed)."""
        disp_x, disp_y = self._img_to_disp(img_row, img_col)
        pts = np.column_stack([disp_x.ravel(), disp_y.ravel()]) if np.ndim(disp_x) else np.array([[disp_x, disp_y]])
        data = self._trans.inverted().transform(pts)
        data_x, data_y = data[:, 0], data[:, 1]
        row_native = data_y * self.f
        col_native = data_x * self.f
        if np.ndim(img_row) == 0:
            return float(row_native[0]), float(col_native[0])
        return row_native.reshape(np.shape(img_row)), col_native.reshape(np.shape(img_col))

    def native_to_pixel(self, row_native, col_native):
        """Native (row, col) -> PNG pixel (row, col) (array/image convention, row 0 = top)."""
        data_y = np.asarray(row_native, dtype=np.float64) / self.f
        data_x = np.asarray(col_native, dtype=np.float64) / self.f
        pts = np.column_stack([data_x.ravel(), data_y.ravel()]) if np.ndim(data_x) else np.array([[data_x, data_y]])
        disp = self._trans.transform(pts)
        disp_x, disp_y = disp[:, 0], disp[:, 1]
        img_row, img_col = self._disp_to_img(disp_x, disp_y)
        if np.ndim(row_native) == 0:
            return float(img_row[0]), float(img_col[0])
        return img_row.reshape(np.shape(row_native)), img_col.reshape(np.shape(col_native))
