# Joined terrain export for 24/74

The GeoTIFF retains all 33,940 constructed dry heights and the 273 marine receivers. It places both 50 m tiles at their original geographic sample centres on the Cëaroi sphere. Ground elevation and water stage occupy separate bands in metres above mean sea level. Missing samples use NaN. The export reopened both bands, compared every value and checked both corner coordinates for each input tile. [Delivery and source checksums](export_r1/out/DELIVERY.json)

The companion CSV gives the 55 original native cells, their receivers, distance to sea and each cell’s fraction of the lake head. Its two example stage columns explicitly label the assumed head. The river grade uses the lake’s rebuilt shore datum. [Original channel network](../cg27/REPORT.md) · [Production volume](../st28/REPORT.md)
