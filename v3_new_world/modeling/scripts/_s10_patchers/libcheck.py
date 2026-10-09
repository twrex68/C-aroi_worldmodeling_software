import importlib
for m in ["pysheds", "richdem", "rasterio", "numba", "skimage", "networkx", "scipy", "geopandas", "pyproj", "xarray"]:
    try:
        x = importlib.import_module(m)
        print(f"{m:10s} {getattr(x, '__version__', '?')}")
    except Exception as e:
        print(f"{m:10s} -- not installed ({type(e).__name__})")
