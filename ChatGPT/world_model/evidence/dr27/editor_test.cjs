// Run with Node and the path to a rendered LP draft editor. No network or browser is used.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {setImmediate: nextTurn} = require('node:timers/promises');

const read = name => fs.readFileSync(path.resolve(__dirname,name),'utf8');
function previewSources() {
    const previous = read('../ui27/render_r1/out/LP_BLOCK_REVIEW.html');
    const blockData = previous.match(/<script id="blockData" type="application\/json">([\s\S]*?)<\/script>/)[1];
    return read('review_template.html')
        .replace('__BLOCK_RECORDS__',()=>blockData)
        .replace('__TERRAIN_ADVICE__',()=>read('suggestions.js'))
        .replace('__DRAFT_LOGIC__',()=>read('editor.js'));
}
const page = process.argv[2] === '--source' ? previewSources() :
    fs.readFileSync(process.argv[2] || path.join(__dirname, 'render_r1/out/LP_BLOCK_REVIEW.html'), 'utf8');
const records = JSON.parse(page.match(/<script id="blockData" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const scripts = Array.from(page.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g))
    .filter(match => !match[1].includes('application/json')).map(match => match[2]).join('\n');
const recovered = records.blocks.find(row => row.id === '20/60');
const editRows = records.blocks.filter(row => row.id !== recovered.id).slice(0, 39);
const originalEntries = {'20/60': {choice:'proposed', note:'', text:recovered.proposal, revision:1}};

class Element {
    constructor() {
        this.children = [];
        this.attributes = new Map();
        this.listeners = new Map();
        this.style = {};
        this.value = '';
        this.content = '';
        this.open = false;
        this.hidden = false;
        this.disabled = false;
        this.files = [];
    }
    set textContent(value) { this.content = String(value); this.children = []; }
    get textContent() { return this.content + this.children.map(child => child.textContent ?? String(child)).join(''); }
    replaceChildren(...children) { this.content = ''; this.children = children; }
    append(...children) { this.children.push(...children); }
    add(element) { this.append(element); }
    get options() { return this.children; }
    setAttribute(key, value) { this.attributes.set(key, String(value)); }
    getAttribute(key) { return this.attributes.get(key) ?? null; }
    getBoundingClientRect() { return {width:650, height:450}; }
    showModal() { this.open = true; }
    close() { this.open = false; }
    addEventListener(name, listener) {
        if (!this.listeners.has(name)) this.listeners.set(name, []);
        this.listeners.get(name).push(listener);
    }
    async fire(name) {
        const event = {type:name, target:this, currentTarget:this, preventDefault() {}};
        if (this['on' + name]) await this['on' + name](event);
        for (const listener of this.listeners.get(name) || []) await listener.call(this, event);
    }
}

class TestService {
    constructor() { this.entries = structuredClone(originalEntries); this.failWrites = false; this.loseReceipt = false; }
    async fetch(endpoint, options = {}) {
        assert.equal(new URL(endpoint,'http://127.0.0.1:18765').pathname,'/api/drafts');
        await nextTurn(); // Make rapid edits and navigation precede the server acknowledgement.
        const response = (status, body) => ({status, ok:status < 300, json:async () => structuredClone(body)});
        if ((options.method || 'GET') === 'GET') return response(200, {entries:this.entries});
        assert.equal(options.method, 'POST');
        if (this.failWrites) throw Error('Synthetic service outage');
        const update = JSON.parse(options.body);
        const saved = this.entries[update.id];
        if ((saved?.revision || 0) !== update.revision) return response(409, {entry:saved});
        const {choice,note,text} = update;
        this.entries[update.id] = {choice,note,text,revision:update.revision+1};
        if (this.loseReceipt) { this.loseReceipt=false; throw Error('Synthetic lost acknowledgement after commit'); }
        return response(200, {entry:this.entries[update.id]});
    }
}

function makeEditor(service) {
    const elements = new Map(Array.from(page.matchAll(/\bid="([^"]+)"/g), match => [match[1],new Element()]));
    const el = id => { assert.ok(elements.has(id), 'Rendered page needs #' + id); return elements.get(id); };
    el('blockData').textContent = JSON.stringify(records);
    el('zoom').value = 'region';
    const document = {
        getElementById:el, createElement:() => new Element(), createTextNode:text => ({textContent:text}),
        addEventListener() {}, body:new Element()
    };
    const location = new URL('http://127.0.0.1:18765/');
    const window = new Element();
    const storage = new Map();
    const localStorage = {getItem:key=>storage.get(key) ?? null,
        setItem:(key,value)=>storage.set(key,String(value)),removeItem:key=>storage.delete(key)};
    const context = vm.createContext({document,window,history:{replaceState() {}}, location, localStorage,
        console, Option:class extends Element {constructor(label,value) {super();this.textContent=label;this.value=value;}},
        setTimeout,clearTimeout,URL,Blob,fetch:service.fetch.bind(service),structuredClone,
        navigator:{clipboard:{writeText:async()=>{}}}, confirm:()=>true});
    vm.runInContext(scripts,context,{filename:'LP_BLOCK_REVIEW.inline.js'});
    const change = async (id,value,event='change') => { el(id).value=value; await el(id).fire(event); };
    async function settle() {
        await nextTurn();
        await vm.runInContext('flushAll()',context);
        await nextTurn();
    }
    return {el,change,settle,context};
}

function listedCount(text, count) {
    const expression = new RegExp('\\b'+count+'\\b');
    assert.match(text,expression,'Visible summary must identify the actual draft count');
}

async function main() {
    const service = new TestService();
    let ui = makeEditor(service);
    await ui.settle();
    assert.equal(ui.el('title').textContent, 'Block 20/60');
    assert.equal(ui.el('choice').value,'proposed');
    listedCount(ui.el('progress').textContent,1);
    const expected = new Map([['20/60',recovered.proposal]]);
    // Type text, then select a treatment. Leave the block without pressing Save.
    for (const [index,row] of editRows.slice(0,36).entries()) {
        await ui.change('choose',row.id);
        const note='Workshop entry '+String(index+1).padStart(2,'0')+' for '+row.id+'.\nKeep my second line.';
        await ui.change('notes',note,'input');
        await ui.change('choice','custom');
        expected.set(row.id,note);
    }
    const partial=editRows[36];
    await ui.change('choose',partial.id);
    await ui.change('notes','Field note without a treatment yet.','input');
    await ui.change('choose',recovered.id);
    await ui.settle();
    for (const row of editRows.slice(0,36)) {
        assert.equal(service.entries[row.id]?.note,expected.get(row.id),'Navigation must preserve the exact multiline note for '+row.id);
        assert.equal(service.entries[row.id]?.choice,'custom');
    }
    assert.equal(service.entries[partial.id]?.choice,'');
    assert.equal(service.entries[partial.id]?.note,'Field note without a treatment yet.');
    assert.equal(Object.keys(service.entries).length,38);
    listedCount(ui.el('progress').textContent,38);
    ui.el('inventory').open=true;
    await ui.el('inventory').fire('toggle');
    assert.equal(ui.el('draftList').children.length,38);
    assert.match(ui.el('inventoryLabel').textContent,/1 unfinished/);
    assert.ok(ui.el('draftList').textContent.includes('Field note without a treatment yet.'));
    await ui.change('search',recovered.id,'input');
    assert.equal(ui.el('choose').options.length,1);
    await ui.el('export').fire('click');
    await ui.settle();
    assert.ok(ui.el('package').open);
    const exported=ui.el('reply').value;
    for (const [id,note] of expected) {
        assert.ok(exported.includes(id+' · ') || exported.includes(id+' '), 'Missing block '+id);
        assert.ok(exported.includes(note),'Missing prose for '+id);
    }
    assert.ok(exported.includes(partial.id),'Export must identify the unfinished block');
    assert.ok(exported.includes('Field note without a treatment yet.'));
    assert.match(exported,/unfinished|incomplete|needs/i);
    await ui.el('close').fire('click');
    ui=makeEditor(service);
    await ui.settle();
    listedCount(ui.el('progress').textContent,38);
    await ui.change('choose',editRows[0].id);
    assert.equal(ui.el('notes').value,expected.get(editRows[0].id));

    const offline=editRows[37];
    service.failWrites=true;
    await ui.change('choose',offline.id);
    await ui.change('choice','custom');
    await ui.change('notes','Keep this even if the first save fails.','input');
    await ui.settle();
    assert.equal(service.entries[offline.id],undefined);
    assert.match(ui.el('saveState').textContent,/retry/);
    assert.match(ui.el('progress').textContent,/38 saved on disk.*1 pending/);
    service.failWrites=false;
    await ui.el('save').fire('click');
    await ui.settle();
    assert.equal(service.entries[offline.id]?.note,'Keep this even if the first save fails.');
    const imported=editRows[38];
    const text=imported.district+' '+imported.id+' · Preserve my imported shelf.\n';
    ui.el('importFile').files=[{name:'LP-individual-block-rulings.txt',text:async()=>text}];
    await ui.el('importFile').fire('change');
    await ui.settle();
    assert.equal(service.entries[imported.id]?.note,'Preserve my imported shelf.');
    assert.equal(Object.keys(service.entries).length,40);
    listedCount(ui.el('progress').textContent,40);

    const otherTab=makeEditor(service);
    await otherTab.settle();
    await ui.change('choose',offline.id);
    await otherTab.change('choose',offline.id);
    await ui.change('notes','The first tab saved this line.','input');
    await ui.settle();
    await otherTab.change('notes','Conflicting edit in another tab.','input');
    await otherTab.settle();
    assert.equal(service.entries[offline.id].note,'The first tab saved this line.');
    assert.equal(otherTab.el('notes').value,'Conflicting edit in another tab.');
    assert.match(otherTab.el('saveState').textContent,/another revision/i);
    const backup=vm.runInContext('backupData()',otherTab.context);
    const conflict=backup.entries.find(row => row.id === offline.id);
    assert.equal(conflict.note,'Conflicting edit in another tab.');
    assert.equal(conflict.lastSaved.note,'The first tab saved this line.');
    await otherTab.el('save').fire('click');
    await otherTab.settle();
    assert.equal(service.entries[offline.id].note,conflict.note);
    assert.match(otherTab.el('saveState').textContent,/saved on disk/i);

    service.loseReceipt=true;
    await otherTab.change('notes','Committed before a disconnect.','input');
    await otherTab.settle();
    const committedRevision=service.entries[offline.id].revision;
    assert.equal(service.entries[offline.id].note,'Committed before a disconnect.');
    assert.match(otherTab.el('progress').textContent,/1 pending/);
    await otherTab.el('save').fire('click');
    await otherTab.settle();
    assert.equal(service.entries[offline.id].revision,committedRevision,'A lost receipt should not create a second revision');
    assert.match(otherTab.el('progress').textContent,/0 pending/);
    console.log(JSON.stringify({status:'PASS',test:'production editor with isolated DOM and simulated HTTP receipts',
        distinctBlocks:40,rapidUnsavedNavigations:36,reload:true,filteredBulkExport:true,
        unfinishedEntry:true,failedWriteRetried:true,legacyTextImport:true,
        staleWriterPreservedBothVersions:true,lostReceiptRetryIsIdempotent:true}));
}
main().catch(error=>{console.error(error);process.exitCode=1;});
