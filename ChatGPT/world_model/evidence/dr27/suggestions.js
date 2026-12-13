// Generate review suggestions from the published block records. Nothing here assigns terrain.
function terrainAdvice(row, all) {
  const format = n => n.toLocaleString('en-US');
  const present = counts => Object.keys(counts).filter(key => counts[key] > 0);
  const join = items => new Intl.ListFormat('en', {style: 'long', type: 'conjunction'}).format(items);
  const coord = (degrees, positive, negative) =>
    Math.abs(degrees).toFixed(2) + '° ' + (degrees < 0 ? negative : positive);
  const location = ([lat, lon]) => coord(lat, 'N', 'S') + ', ' + coord(lon, 'E', 'W');
  const classes = row.native_classes;
  const features = row.features;
  const fixed = present(row.exclusions);
  const lakes = present(features.named_water);
  const rivers = features.mapped_rivers;
  const outlets = present(features.built_outlets);
  const ordinary = row.ordinary_cells;
  const evidence = [row.district + ', centred at ' + location(row.centre_latlon) + '.'];
  const advice = [];
  if (ordinary === 0) {
    advice.push('Keep the mapped ' + (join(fixed) || 'terrain') + ' throughout the plain footprint. No additional level plain is proposed.');
  } else {
    advice.push('Use level plain on ' + (row.excluded_plain_cells ? 'the ' : 'all ') + format(ordinary) + ' eligible plain cells.');
    if (fixed.length) advice.push('Keep the ' + join(fixed) + ' in their mapped footprints.');
  }
  if (row.excluded_plain_cells) {
    evidence.push(format(row.excluded_plain_cells) + ' plain cells are already assigned to specific features. ' +
      fixed.map(k => k + ' (' + format(row.exclusions[k]) + ')').join(', ') + '.');
  }
  const water = [];
  if (classes.ocean) water.push(format(classes.ocean) + ' ocean cells');
  if (classes.channel) water.push(format(classes.channel) + ' channel cells');
  if (lakes.length) water.push('lake water in ' + join(lakes));
  if (water.length) evidence.push('Water in this block includes ' + join(water) + '.');
  if (rivers.length) evidence.push('Authored river corridors in this block include ' + join(rivers) + '.');
  if (outlets.length) evidence.push('Previously built outlet terrain in this block includes ' + join(outlets) + '.');
  if (features.lake_country_cells) evidence.push('The lake-country outline occupies ' + format(features.lake_country_cells) + ' cells in this block.');
  if (Object.keys(row.search).length) evidence.push('A river or basin search area crosses this block. A search area alone leaves the channel position open.');
  if (ordinary && (rivers.length || outlets.length || classes.channel || lakes.length)) {
    advice.push('Ease the plain into the existing banks and preserve the mapped watercourse or shore grade.');
  } else if (ordinary && classes.ocean) {
    advice.push('Taper the plain toward the mapped coast while preserving its shoreline.');
  }
  if (ordinary && (classes.hill || classes.range || classes['range margin'] || classes['lone mountain'])) {
    advice.push('Ease the plain into the foot of the mapped high ground.');
  }
  const uplands = ['hill','lone mountain','range','range margin'].filter(k => classes[k]);
  if (uplands.length) evidence.push('Other land in this block includes ' + join(uplands.map(k => format(classes[k]) + ' ' + k + ' cells')) + '.');
  const labels = {'A1 rolling':'rolling plain','A2 lowland':'lowland plain','A4 wet coastal':'wet coastal plain','level interior':'level interior plain'};
  const edges = {};
  for (const n of row.neighbours) {
    const label = labels[n.proposal];
    if (label) (edges[label] ||= []).push(n.face);
  }
  const directions = faces => faces.length === 4 ? 'all four sides' : 'the ' + join(faces);
  for (const [label,faces] of Object.entries(edges)) {
    evidence.push('The adjoining map proposes ' + label + ' on ' + directions(faces) + '.');
  }
  if (ordinary) {
    if (edges['rolling plain']) advice.push('Let the level ground become gently rolling toward ' + directions(edges['rolling plain']) + '.');
    else if (edges['lowland plain']) advice.push('Join the proposed lowland plain on ' + directions(edges['lowland plain']) + ' with a gradual change of relief.');
    else if (edges['wet coastal plain'] && !classes.ocean) advice.push('Blend toward the proposed wet coastal plain on ' + directions(edges['wet coastal plain']) + '.');
    else if (edges['level interior plain'] && !fixed.length && !water.length) advice.push('Carry the low relief across the proposed level-plain boundary on ' + directions(edges['level interior plain']) + '.');
  }
  // Limit comparisons to the surrounding two blocks in the same district. Rank the
  // actual centres on the planet so an east-west offset has the right weight at high latitude.
  if (!water.length && !rivers.length && !outlets.length) {
    const rad = Math.PI / 180;
    const [lat,lon] = row.centre_latlon.map(v => v * rad);
    let nearest = null;
    let distance = Infinity;
    for (const candidate of all) {
      if (candidate.id === row.id || candidate.district !== row.district ||
          Math.abs(candidate.row-row.row) > 2 || Math.abs(candidate.col-row.col) > 2) continue;
      const source = candidate.native_classes;
      if (!(source.ocean || source.channel || present(candidate.features.named_water).length)) continue;
      const [otherLat,otherLon] = candidate.centre_latlon.map(v => v * rad);
      const h = Math.sin((otherLat-lat)/2)**2 + Math.cos(lat)*Math.cos(otherLat)*Math.sin((otherLon-lon)/2)**2;
      const km = 2 * 10512.07 * Math.asin(Math.sqrt(Math.min(1,h)));
      if (km < distance) { distance = km; nearest = candidate; }
    }
    if (nearest) {
      const mapped = present(nearest.features.named_water);
      const type = mapped.length ? 'lake water in ' + join(mapped) : nearest.native_classes.ocean ? 'ocean' : 'channel cells';
      evidence.push('Nearby review block ' + nearest.id + ' contains mapped ' + type + '. Its centre lies ' + format(Math.round(distance)) + ' km from this block’s centre.');
    }
  }
  return {suggestion: advice.join(' '), evidence};
}
