// Read the exact function shipped with the signed reviewer. Capture every proposal.
const fs = require('node:fs');
const vm = require('node:vm');
const [pagePath, advicePath] = process.argv.slice(2);
const html = fs.readFileSync(pagePath, 'utf8');
const script = fs.readFileSync(advicePath, 'utf8').replace(/\r\n/g, '\n').trim();
if (!html.includes(script)) throw Error('Suggestion implementation differs from served version.');
const blocks = JSON.parse(html.match(/<script id="blockData" type="application\/json">([\s\S]*?)<\/script>/)[1]).blocks;
const context = vm.createContext({});
vm.runInContext(script,context);
process.stdout.write(JSON.stringify(blocks.map(r => ({id:r.id, ...context.terrainAdvice(r,blocks)}))));
