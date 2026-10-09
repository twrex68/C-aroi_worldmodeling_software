"""Read-only environment inventory. Does not install, import GIS packages, or launch apps."""
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import sys


def probe():
    packages = {}
    for module, distribution in [("numpy", "numpy"), ("scipy", "scipy"),
                                 ("rasterio", "rasterio"), ("pyproj", "pyproj"),
                                 ("osgeo", "GDAL"), ("qgis", "QGIS"), ("arcpy", "arcpy")]:
        available = importlib.util.find_spec(module) is not None
        try:
            version = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            version = None
        packages[module] = {"available": available, "version": version}
    apps = []
    for root in [Path(os.environ.get("ProgramFiles", "C:/Program Files")),
                 Path(os.environ.get("LOCALAPPDATA", "C:/Users/Zakalwe/AppData/Local")) / "Programs"]:
        try:
            for entry in root.iterdir():
                if any(name in entry.name.lower() for name in ("qgis", "arcgis", "osgeo", "python")):
                    apps.append(str(entry))
        except (PermissionError, FileNotFoundError):
            pass
    return {"executable": sys.executable, "python": sys.version, "platform": platform.platform(),
            "packages": packages, "application_candidates": apps,
            "executables": {n: shutil.which(n) for n in ("qgis", "qgis_process", "ArcGISPro", "gdalinfo")},
            "desktop_tests": "not run; no installation assumed from lack of discovery"}


if __name__ == "__main__":
    result = probe()
    if len(sys.argv) > 1:
        with Path(sys.argv[1]).open("x", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=2))
