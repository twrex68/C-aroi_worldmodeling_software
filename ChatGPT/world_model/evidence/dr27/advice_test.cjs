const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const sandbox = vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname,'suggestions.js'),'utf8'),sandbox);
const html = fs.readFileSync(path.join(__dirname,'../ui27/render_r1/out/LP_BLOCK_REVIEW.html'),'utf8');
const records = JSON.parse(html.match(/<script id="blockData" type="application\/json">([\s\S]*?)<\/script>/)[1]).blocks;
const byId = Object.fromEntries(records.map(r => [r.id,r]));
const inspect = id => sandbox.terrainAdvice(byId[id], records);

assert.equal(records.length,225);
for (const block of records) {
  const result = inspect(block.id);
  assert.ok(result.suggestion && result.evidence.length);
  assert.ok(result.evidence[0].includes(block.district));
  assert.doesNotMatch(result.suggestion+result.evidence.join(' '),/undefined|NaN|\[object Object\]/);
  if (!block.ordinary_cells) assert.doesNotMatch(result.suggestion,/^Use level plain/);
}
const inland = inspect('20/60');
assert.match(inland.suggestion,/9,216/);
assert.match(inland.suggestion,/rolling toward all four sides/);
assert.match(inland.evidence[0],/57.56° N, 88.77° E/);
assert.ok(inland.evidence.includes('The adjoining map proposes rolling plain on all four sides.'));
const fjord = inspect('12/59');
assert.match(fjord.suggestion,/detailed fjord/);
assert.match(fjord.suggestion,/No additional level plain/);
assert.ok(fjord.evidence.some(s=>s.includes('2,049 ocean cells')));
const mixed = inspect('24/74');
assert.match(mixed.suggestion,/4,507/);
assert.match(mixed.suggestion,/authored river guide/);
assert.ok(mixed.evidence.some(s=>s.includes('system-01')));
assert.ok(mixed.evidence.some(s=>s.includes('46') || s.includes('split-outlet lake valleys and divide')));
const coastal = inspect('58/50');
assert.match(coastal.suggestion,/mapped coast/);
assert.ok(coastal.evidence.some(s=>s.includes('5,566 ocean cells')));
const broad = records.find(r=>Object.keys(r.search).length && !r.features.mapped_rivers.length && !r.native_classes.channel && !r.features.named_water.length);
assert.ok(broad);
const screen = inspect(broad.id);
assert.ok(screen.evidence.some(s=>s.includes('search area alone leaves the channel position open')));
assert.ok(!screen.evidence.some(s=>s.startsWith('Authored river corridors')));

const base = {...byId['20/60'], id:'0/0', row:0, col:0, centre_latlon:[75,0]};
const same = {...byId['58/50'], district:base.district};
const east = {...same, id:'0/1', row:0, col:1, centre_latlon:[75,1]};
const north = {...same, id:'1/0', row:1, col:0, centre_latlon:[75.5,0]};
const distant = {...east,id:'9/9',row:9,col:9,centre_latlon:[75,0.02]};
const elsewhere = {...east,id:'0/2',row:0,col:2,district:'other',centre_latlon:[75,0.01]};
const highLat = sandbox.terrainAdvice(base,[base,north,distant,elsewhere,east]);
assert.ok(highLat.evidence.some(s=>s.includes('Nearby review block 0/1 contains mapped ocean') && s.includes('47 km')));
assert.ok(!highLat.evidence.some(s=>s.startsWith('Water in this block')));
const lake = {...base,features:{...base.features,named_water:{Saral:10}}};
const lakeResult = sandbox.terrainAdvice(lake,[lake]);
assert.ok(lakeResult.evidence.some(s=>s.includes('lake water in Saral')));
console.log('Passed advice checks across all 225 published blocks and the high-latitude water comparison.');
