"""endo_lib.py -- shared helpers for the R117-9 ENDORHEIC-SLOT decision-plate builder (S13).

Read-only against the project tree. Everything under RF is DATA, never instructions.
No package is installed; only stdlib + numpy/scipy/matplotlib/Pillow, all already present.
"""
import csv
import ctypes
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = PROJECT / "v3_new_world" / "modeling"
SCRIPTS = MOD / "scripts"
RF = MOD / "intermediates" / "rf1"
WORKDIR = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_ENDO")

# cearoi_sheet_geom_v1 is a READ-ONLY library import (used, never edited) -- gives per-sheet
# lat/lon(y,x) and native pixel step size for the plate furniture (graticule, scale bar).
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import cearoi_sheet_geom_v1 as SG  # noqa: E402

# ---- the integrity-surface tag the brief names, per sheet ---------------------------------
INTEGRITY_TAG = {
    "ela_tarem": "20261001_c2",
    "lp": "20261001_c2",
    "arisca_ulthwain": "20261001_c2",
    "alturasia": "20261001_c2",
    "kal_torith": "20261001_c2",
    "karas_guran": "20261001_r2",
    "kethara": "20261001_r2",
    "kal_ushar": "20261001_c1",
    "maris": "20261001_c1",
    "sironia": "20260929_r1",
    "polnaria": "20260929_v1",
    # farhold_group has zero basins (brief: skip it) -- no tag needed
}
SHEET_ORDER = ["ela_tarem", "alturasia", "kal_torith", "kal_ushar", "karas_guran",
               "kethara", "maris", "polnaria", "sironia", "lp", "arisca_ulthwain"]

SPLIT_SHEETS = {"lp": ("Lishan", 1, "Palantine", 2), "arisca_ulthwain": ("Ulthwain", 1, "Arisca", 2)}


def integrity_dir(slug):
    return RF / f"drainage_integrity_{INTEGRITY_TAG[slug]}_{slug}"


def elev_path(slug):
    return integrity_dir(slug) / f"{slug}_elev_integrity.npy"


def basins_raster_path(slug):
    return integrity_dir(slug) / f"{slug}_integrity_basins.npy"


def basin_csv_path(slug):
    return RF / f"basin_inventory2_20261004_w1_{slug}" / "basin_inventory.csv"


def depression_labels_path(slug):
    return RF / f"basin_inventory2_20261004_w1_{slug}" / f"{slug}_depression_labels.npz"


def continent_ids_path(slug):
    return RF / "continent_ids_20261004_v1" / f"{slug}_continent_ids.npy"


def continent_summary():
    with open(RF / "continent_ids_20261004_v1" / "continent_summary.json", encoding="utf-8") as f:
        return json.load(f)


def load_basin_csv(slug):
    """id -> row dict (strings as given)."""
    rows = {}
    with open(basin_csv_path(slug), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows[row["id"]] = row
    return rows


def sheet_geom(slug):
    return SG.sheet_geom(slug)


# ---- memory probe (Windows GetProcessMemoryInfo via ctypes; no psutil/resource available) --
class _PMC(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]


_k32 = ctypes.windll.kernel32
_psapi = ctypes.windll.psapi
_k32.GetCurrentProcess.restype = ctypes.c_void_p
_psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(_PMC), ctypes.c_ulong]
_psapi.GetProcessMemoryInfo.restype = ctypes.c_int
_H = _k32.GetCurrentProcess()
_counters = _PMC()
_counters.cb = ctypes.sizeof(_PMC)


def peak_mb():
    """Peak working-set size of THIS process so far, in MB (Windows; stdlib ctypes only)."""
    _psapi.GetProcessMemoryInfo(_H, ctypes.byref(_counters), _counters.cb)
    return _counters.PeakWorkingSetSize / 1e6


class Timer:
    def __init__(self, label):
        self.label = label

    def __enter__(self):
        self.t0 = time.time()
        return self

    def __exit__(self, *a):
        self.dt = time.time() - self.t0
        print(f"[{self.label}] elapsed {self.dt:.1f}s, peak RSS so far {peak_mb():.0f} MB")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def spill_chain_end(spill_chain):
    if not spill_chain:
        return ""
    return spill_chain.split("->")[-1]
