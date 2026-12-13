const drafts = Object.create(null);
const saved = Object.create(null);
const pending = new Map();
const writing = new Map();
const problems = new Map();
const timers = new Map();
const byId = new Map(all.map(row => [row.id, row]));
const queueKey = 'lp-block-review-d114-pending-v2/';
const blank = () => ({choice:'', note:'', text:''});
const filled = d => Boolean(d && (d.choice || d.note || d.text));
const ready = d => d.choice === 'proposed' || (d.choice === 'custom' && Boolean(d.note.trim()));
const same = (a, b) => ['choice','note','text'].every(k => (a?.[k] || '') === (b?.[k] || ''));
const adviceCache = new Map();
function advice(row) {
  if (!adviceCache.has(row.id)) adviceCache.set(row.id, terrainAdvice(row, all));
  return adviceCache.get(row.id);
}
let connected = false, inventoryDirty = true, connectionError = '', localFault = false;

function effective(id) {
  const value = pending.get(id) || saved[id];
  if (filled(value)) drafts[id] = value; else delete drafts[id];
  inventoryDirty = true;
}
function stage(id, value) {
  const revision = pending.get(id)?.revision ?? saved[id]?.revision ?? 0;
  const entry = {...value, revision};
  pending.set(id, entry);
  if (!problems.get(id)?.conflict) problems.delete(id);
  try { localStorage.setItem(queueKey + id, JSON.stringify(entry)); } catch { localFault = true; }
  effective(id);
  updateInventory();
}
function description(entry) {
  if (entry.choice === 'proposed') return entry.text + (entry.note ? '\n' + entry.note : '');
  return entry.note || '(treatment selected, description still empty)';
}
function line(row, entry) {
  const state = pending.has(row.id) ? '[Pending save] ' : '';
  return row.district + ' ' + row.id + ' · ' + state + (ready(entry) ? '' : '[Unfinished] ') + description(entry);
}
function updateInventory() {
  const diskCount = Object.values(saved).filter(filled).length;
  const count = Object.keys(drafts).length;
  const incomplete = Object.values(drafts).filter(d => !ready(d)).length;
  $('progress').textContent = diskCount + ' saved on disk · ' + pending.size + ' pending';
  $('inventoryLabel').textContent = 'Draft inventory (' + count + ' of ' + all.length + ' blocks, ' + incomplete + ' unfinished)';
  $('storageState').textContent = connectionError || (connected ? 'Each edit saves automatically to the project. Open the inventory to see the exact text.' : 'Connecting to the project draft file…');
  if (problems.size) $('storageState').textContent += ' Save needs attention for ' + [...problems.keys()].join(', ') + '. Your entries are available in the backup.';
  if (localFault && pending.size) $('storageState').textContent += ' Browser backup is unavailable. Keep this tab open until the project confirms the saves.';
  if ($('inventory').open && inventoryDirty) {
    putList('draftList', all.filter(r => drafts[r.id]).map(r => line(r, drafts[r.id])));
    inventoryDirty = false;
  }
}
function showSaveState(id) {
  const problem = problems.get(id);
  $('savedWords').textContent = filled(saved[id]) ? 'On disk · ' + description(saved[id]) : '';
  $('priorRevisions').href = '/api/history?id=' + encodeURIComponent(id);
  $('priorRevisions').hidden = !saved[id]?.revision;
  $('saveState').textContent = problem?.message || (pending.has(id) ? 'Waiting for a disk receipt.' :
    filled(saved[id]) ? 'Saved on disk · revision ' + saved[id].revision + (ready(saved[id]) ? '.' : ' · unfinished entry.') :
    'No draft for this block.');
}
function acceptServer(id, entry) {
  if (entry && entry.revision >= (saved[id]?.revision || 0)) saved[id] = entry;
  effective(id);
}
function dropPending(id, value) {
  if (pending.get(id) !== value) return;
  pending.delete(id);
  try { localStorage.removeItem(queueKey + id); } catch { localFault = true; }
  effective(id);
}
async function syncSaved() {
  try {
    const response = await fetch('/api/drafts', {cache:'no-store'});
    if (!response.ok) throw Error('Project draft file is unavailable.');
    const data = await response.json();
    for (const [id, d] of Object.entries(data.entries)) if (byId.has(id)) acceptServer(id, d);
    connected = true;
    connectionError = '';
  } catch {
    connectionError = 'Could not read the project draft file. The disk count is the last one this tab verified. Open the local review service or export a backup.';
  }
  updateInventory();
}
async function saveBlock(id) {
  clearTimeout(timers.get(id)); timers.delete(id);
  if (writing.has(id)) return writing.get(id);
  if (!pending.has(id) || problems.get(id)?.conflict) return;
  const task = (async () => {
    while (pending.has(id)) {
      const entry = pending.get(id);
      try {
        const response = await fetch('/api/drafts', {method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({id,...entry})});
        if (!response.ok && response.status !== 409) throw Error('The project could not save this block. Use Save now to retry.');
        const data = await response.json();
        if (response.status === 409 && !same(entry, data.entry)) {
          if (data.entry) acceptServer(id, data.entry);
          problems.set(id, {conflict:true, message:'Another revision is on disk: ' + (filled(data.entry) ? description(data.entry) : '(cleared)') +
            '. Your edit is still here. Choose Save now to keep your version or export both versions in the backup.'});
          break;
        }
        acceptServer(id, data.entry);
        if (pending.get(id) === entry) dropPending(id, entry);
        else {
          const next = {...pending.get(id), revision:data.entry.revision};
          pending.set(id, next);
          try { localStorage.setItem(queueKey + id, JSON.stringify(next)); } catch { localFault = true; }
          effective(id);
        }
        connected = true; connectionError = ''; problems.delete(id);
      } catch (err) {
        problems.set(id,{message:'No disk receipt for this edit. Use Save now to retry or download an editable backup.'});
        break;
      }
    }
  })();
  writing.set(id, task);
  try { await task; } finally { writing.delete(id); updateInventory(); if (selected?.id === id) showSaveState(id); }
}
async function flushAll() {
  await Promise.all([...pending.keys()].map(saveBlock));
}
function capture() {
  const id = selected.id;
  const choice = $('choice').value, note = $('notes').value;
  const text = choice === 'proposed' ? (drafts[id]?.choice === 'proposed' ? drafts[id].text : advice(selected).suggestion) : '';
  stage(id, {choice,note,text});
  showSaveState(id);
  clearTimeout(timers.get(id));
  timers.set(id, setTimeout(() => saveBlock(id), 220));
}
$('choice').onchange = capture;
$('notes').oninput = capture;
$('notes').onblur = () => { if (selected) saveBlock(selected.id); };
$('save').onclick = async () => {
  const id = selected.id;
  if (problems.get(id)?.conflict) {
    const entry = {...pending.get(id),revision:saved[id]?.revision || 0};
    pending.delete(id); problems.delete(id); stage(id,entry);
  }
  if (!pending.has(id) && !same(drafts[id], {choice:$('choice').value,note:$('notes').value,text:drafts[id]?.text || ''})) capture();
  await saveBlock(id);
};
$('clear').onclick = async () => {
  if (!selected) return;
  const id = selected.id;
  stage(id,blank()); show(selected); await saveBlock(id); refresh(id);
};
$('inventory').ontoggle = updateInventory;
function backupData() {
  return {format:'lp-individual-drafts-v2',entries:all.filter(r => drafts[r.id] || pending.has(r.id)).map(r =>
    ({id:r.id, district:r.district, ...((drafts[r.id] || pending.get(r.id))), pending:pending.has(r.id),
      ...(pending.has(r.id) && saved[r.id] ? {lastSaved:saved[r.id]} : {})}))};
}
function download(text, name, type) {
  const url=URL.createObjectURL(new Blob([text],{type}));
  const link=document.createElement('a');link.href=url;link.download=name;link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
$('export').onclick = async () => {
  await flushAll(); await syncSaved();
  const rows = all.filter(r => drafts[r.id]);
  $('reply').value = rows.map(r => line(r,drafts[r.id])).join('\n');
  $('exportTitle').textContent = rows.length + ' block drafts · ' + pending.size + ' pending changes';
  $('copyStatus').textContent = '';
  $('package').showModal();
};
$('download').onclick = () => download($('reply').value + '\n','LP-individual-block-rulings.txt','text/plain;charset=utf-8');
$('backup').onclick = () => download(JSON.stringify(backupData(),null,2),'LP-block-drafts.json','application/json');
function importData(raw) {
  let entries;
  if (raw.trimStart().startsWith('{')) {
    const backup = JSON.parse(raw);
    if (backup.format !== 'lp-individual-drafts-v2' || !Array.isArray(backup.entries)) throw Error('Unknown backup format.');
    entries = backup.entries;
  } else {
    entries = [];
    for (const s of raw.replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').trimEnd().split('\n')) {
      const m = /^(LP-E\d+) (\d+\/\d+) · (.*)$/.exec(s);
      if (m) entries.push({district:m[1],id:m[2],line:m[3]});
      else if (entries.length) entries[entries.length-1].line += '\n' + s;
      else throw Error('Expected an LP block ruling at the start of the file.');
    }
    entries = entries.map(entry => {
      const row = byId.get(entry.id), rawText = entry.line.replace(/^\[Pending save\] /,'');
      if (!row) throw Error('Unknown block ' + entry.id);
      if (rawText.startsWith('[Unfinished] ')) return {...entry,choice:'',note:rawText.slice('[Unfinished] '.length),text:''};
      for (const proposed of [row.proposal, advice(row).suggestion]) {
        if (rawText === proposed) return {...entry,choice:'proposed',text:proposed,note:''};
      }
      return {...entry,choice:'custom',note:rawText,text:''};
    });
  }
  const seen = new Set();
  for (const e of entries) {
    if (byId.get(e.id)?.district !== e.district || !['','custom','proposed'].includes(e.choice) ||
        typeof e.note !== 'string' || typeof e.text !== 'string' || seen.has(e.id)) throw Error('Invalid or duplicate block entry.');
    seen.add(e.id);
  }
  const conflicts = [];
  for (const e of entries) {
    if (!filled(e) || same(drafts[e.id],e)) continue;
    if (drafts[e.id]) {conflicts.push(e.id);continue;}
    stage(e.id,{choice:e.choice,note:e.note,text:e.text});
  }
  return conflicts;
}
$('importFile').onchange = async event => {
  try {
    const file = event.target.files[0]; if (!file) return;
    await syncSaved();
    const conflicts = importData(await file.text());
    await flushAll(); refresh(selected?.id || preferred);
    $('feedback').textContent = conflicts.length ? 'Existing drafts kept for ' + conflicts.join(', ') + '. Compare those entries with the import.' : 'Imported entries are in the inventory.';
  } catch (err) { $('feedback').textContent = 'Import failed. ' + err.message; }
  event.target.value = '';
};
async function startReview() {
  await syncSaved();
  for (const id of byId.keys()) {
    try {
      const raw = localStorage.getItem(queueKey + id);
      if (raw) {
        const entry = JSON.parse(raw);
        if (!['','custom','proposed'].includes(entry.choice) || typeof entry.note !== 'string' ||
            typeof entry.text !== 'string' || !Number.isInteger(entry.revision)) throw Error();
        if (!pending.has(id)) pending.set(id,entry);
        effective(id);
      }
    } catch { localFault = true; }
  }
  refresh(preferred);
  await flushAll();
}
window.addEventListener('focus', async () => {
  await syncSaved();
  if (selected && !pending.has(selected.id)) show(selected);
});
window.addEventListener('beforeunload', event => {
  if (pending.size) {event.preventDefault();event.returnValue='';}
});
