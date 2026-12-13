# Eastern plain joins in geographic context

[Open the corrected ArcGIS map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/LP-review-data/ArcGIS/LP-eastern-drainage-20b4c7ebcfe9/LP eastern drainage joins in context.mapx>). Import this file with Insert, Import Map. The default view is 41/75 and the five bookmarks identify the other checked sites. ArcGIS reopened all 26 layers with zero broken sources. The exported view preserves the specified land and sea colors.

The earlier ArcGIS map opened on the 50 m plain strips with 15 times vertical exaggeration. It omitted their adjoining coastal frontage and the surrounding authored coastline. The author saw a long rectangle of rough texture and could not identify the intended review. The strip is a numerical drainage join. F3 remains the author's relief and realism reference under D-126.

The replacement map shows each of the five strips on the registered native land and water map. Ochre identifies the checked strip. Muted green identifies the adjoining built terrain, including the original frontage to the sea. Light sage shows the surrounding regional land. Blue identifies connected marine water. Shading uses three times vertical exaggeration inside the existing built land. The map includes five geographic bookmarks and visible land/sea labels. Original elevation and diagnostic shade layers are available in Contents.

At 41/75 the strip is about 74 km long and 6 km across. Another approximately 9 km of existing coastal terrain carries drainage to the 50 m marine face. Both are visible together in the replacement view. The local marine face is checked against the connected native ocean.

The geographic context is derived from the exact registered partition and coordinate transform. It depicts the authored geography. Fine shading is derived from the previously installed 50 m elevation tiles. The display introduces no new terrain or bathymetry. [Context construction and individual sources](display_r2/out/CONTEXT.json) · [Original drainage verification](../ec35/verify_r5/out/VERIFIED.json)

The author clarified on 28 November that the F3 fork detail has the desired appearance when the base map is refined. This remains the production benchmark. The coastal strip requires no author acceptance.

The first GIS display worker failed during an unnecessary constructor import. The next display worker passed after using the exact registered geographic inputs directly. The first map export let ArcGIS stretch each RGB band and exaggerated the cartographic colors. The selected view_r2 renderer uses a fixed 0–255 mapping with gamma disabled. Its exported pixels reproduce both sea blue and regional sage within four intensity levels. The final map image was inspected.
