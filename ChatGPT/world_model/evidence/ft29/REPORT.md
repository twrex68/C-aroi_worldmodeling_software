# Five-plate fjord terrain in GIS

The regional GeoTIFFs put bed elevation in band 1 and water-surface elevation in band 2. They use a common 50 m tangent Lambert conformal conic grid on Cëaroi’s 10,512.07 km sphere. Every occupied cell was compared to the corresponding saved sparse tile. The GeoTIFFs preserve the float32 bed and the float32 representation of the water stage. Full-precision receiving stages remain in the sparse tile tables. Empty cells use −9999.

The virtual raster references its regional GeoTIFFs by relative path. The combined northern LP GIS entry point also includes the revised R13 mouths and offshore valleys, the short LP‑F4 inlet, and the verified dry glacial valley floors. The whole-LP catalogue points to that combined terrain. [Terrain construction and physical readback](../nc29/REPORT.md) · [Combined mapped terrain](../fc29/REPORT.md)
