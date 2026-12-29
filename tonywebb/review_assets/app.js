'use strict';
const $ = id => document.getElementById(id);
let state = {items: [], pages: null, token: '', types: [], reasons: {}, selected: null, dirty: false, limit: 100, busy: false};
let loadSequence = 0;
const labels = {date_confirmed: 'Date confirmed', pending: 'Pending', approved: 'Approved', rejected: 'Rejected', deferred: 'Deferred', needs_recheck: 'Evidence changed'};
const statusLabel = i => labels[i.status] + (i.matches_willis ? ' · matches Willis' : '');
const esc = text => String(text ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
function notice(message = '', error = false) { $('notice').textContent = message; $('notice').className = error ? 'error' : ''; }
async function api(path, body) {
  const options = body === undefined ? {} : {method: 'POST', headers: {'Content-Type': 'application/json', 'X-Review-Token': state.token}, body: JSON.stringify(body)};
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'The request could not finish');
  return data;
}
function markDirty() { state.dirty = true; $('save-state').textContent = 'Unsaved changes'; }
function addingEntry() { return Boolean($('add-form') && !$('add-form').hidden && $('add-title').value.trim()); }
function canLeave() { return !(state.dirty || addingEntry()) || window.confirm('There are unsaved edits. Leave this entry without saving them?'); }
function pageCheck(collection, page) { return state.pages?.[collection]?.[page] || {status: 'unchecked', revision: 0, lost: []}; }
// The order entries appear on the page; a page's transcription comes first and
// entries with no known place (added by hand, or not re-imported yet) come last.
function byPage(a, b) {
  const place = i => i.kind === 'transcript' ? -1 : i.position ?? Number.MAX_SAFE_INTEGER;
  return a.page-b.page || place(a)-place(b) || a.title.localeCompare(b.title) || (a.date || '').localeCompare(b.date || '');
}
function filtered() {
  const term = $('search').value.trim().toLowerCase(), mode = $('status').value;
  return state.items.filter(i => i.collection === $('collection').value &&
    ($('kind').value === 'all' || i.kind === $('kind').value) &&
    (mode === 'inactive' ? !i.active : i.active) &&
    (['all', 'inactive'].includes(mode) || (mode === 'open' ? ['pending', 'deferred', 'date_confirmed', 'needs_recheck'].includes(i.status) : i.status === mode)) &&
    !(i.status === 'date_confirmed' && $('focus').value === 'Date conflict') &&
    i.reasons.some(reason => reason.includes($('focus').value)) &&
    (!$('page-check').value || pageCheck(i.collection, i.page).status === $('page-check').value) &&
    (!term || (/^\d+$/.test(term) ? i.page === Number(term) : i.title.toLowerCase().includes(term) || i.reasons.join(' ').toLowerCase().includes(term))))
    .sort(byPage);
}
function renderQueue() {
  const rows = filtered();
  $('queue-count').textContent = rows.length.toLocaleString() + ' items';
  $('queue').innerHTML = rows.slice(0, state.limit).map(i => `<button class="queue-item ${state.selected?.id === i.id ? 'selected' : ''}" data-id="${esc(i.id)}"><span class="item-top"><span>Page ${i.page} · ${i.kind === 'index' ? 'Index' : 'Text'}</span><span>${esc(statusLabel(i))}</span></span><strong>${esc(i.title)}</strong><small>${esc(i.reasons.join(' · '))}</small></button>`).join('') || '<p class="muted">No items match these filters.</p>';
  $('more').hidden = rows.length <= state.limit;
  const collectionItems = state.items.filter(i => i.active && i.collection === $('collection').value);
  const pageNumbers = [...new Set(collectionItems.map(i => i.page))];
  $('count-pages').textContent = state.pages ? pageNumbers.filter(p => pageCheck($('collection').value, p).status === 'complete').length + ' / ' + pageNumbers.length : '—';
  for (const [id, status] of [['count-open','pending'], ['count-approved','approved'], ['count-deferred','deferred'], ['count-recheck','needs_recheck']]) {
    $(id).textContent = collectionItems.filter(i => i.status === status || (status === 'pending' && i.status === 'date_confirmed')).length.toLocaleString();
  }
}
async function refresh() {
  // The desk may still be running an older server, which sends no page checks.
  const data = await api('/api/queue');
  state.version = data.queue_version;
  state.pages = data.pages || null; $('page-check').disabled = !state.pages;
  state.items = data.items; state.token = data.token; state.types = data.content_types; state.reasons = data.date_reasons;
  $('reason-report').disabled = false;
  const warnings = data.import?.warnings || [];
  $('import-info').innerHTML = `<p>Decisions: ${esc(data.database)}</p><p>Last import: ${esc(data.import?.created_at || 'No sources imported yet')}</p><p>Original source files are read-only. Re-run the import command after processing new model output.</p><details><summary>${warnings.length} import warnings</summary><ul>${warnings.map(w => `<li>${esc(w)}</li>`).join('')}</ul></details>`;
  renderQueue();
  if (!state.items.length) notice('No candidates imported yet. Run: uv run tonywebb review import');
}
function badge(text, type = '') { return `<span class="badge ${type}">${esc(text)}</span>`; }
function reasonPicker(legend) {
  const buttons = Object.entries(state.reasons).map(([key, label]) =>
    `<button type="button" data-date-reason="${esc(key)}" aria-pressed="false">${esc(label)}</button>`);
  return `<fieldset class="date-reasons"><legend>${esc(legend)} (optional)</legend>${buttons.join(' ')}</fieldset>`;
}
function selectedReason(container) {
  return container?.querySelector('[data-date-reason][aria-pressed="true"]')?.dataset.dateReason || null;
}
document.addEventListener('click', event => {
  const button = event.target.closest('button[data-date-reason]');
  if (!button) return;
  const select = button.getAttribute('aria-pressed') === 'false';
  for (const other of button.closest('fieldset').querySelectorAll('button')) {
    other.setAttribute('aria-pressed', String(select && other === button));
  }
  if (button.closest('#workspace')) markDirty();
});
function groupedCandidates(candidates) {
  const groups = new Map();
  for (const c of candidates) {
    const key = JSON.stringify(c.value);
    if (!groups.has(key)) groups.set(key, {value: c.value, sources: [], reference: false});
    const group = groups.get(key); group.sources.push(c.source.replace(/^.*\//, '').replace(/^match_index_/, '').replace('.csv', '')); group.reference ||= c.reference;
  }
  return [...groups.values()].sort((a,b) => Number(b.reference)-Number(a.reference) || b.sources.length-a.sources.length);
}
async function selectItem(id, force = false) {
  if (state.busy || (!force && !canLeave())) return;
  const request = ++loadSequence;
  try {
    const item = await api('/api/items/' + id);
    let transcript = null;
    if (item.transcript_id) transcript = await api('/api/items/' + item.transcript_id);
    if (request !== loadSequence) return;
    state.selected = item; state.dirty = false;
    $('save-state').textContent = 'Saved on this computer';
    renderItem(item, transcript); renderQueue();
  } catch(error) { notice(error.message, true); }
}
function renderItem(item, transcript) {
  const p = item.payload, v = item.value, isText = item.kind === 'transcript';
  const candidates = groupedCandidates(p.candidates || []);

  let editor = isText ? `<label>Corrected transcription<textarea id="edit-text" class="transcript" spellcheck="false">${esc(v.text)}</textarea></label><p class="hint">Approval covers this complete page. Use a reading below to patch a uniquely located passage, or edit the text directly. Save a draft if review is unfinished.</p>` :
    `<label>Title / matchup<textarea id="edit-title" rows="2">${esc(v.matchup)}</textarea></label><div class="field-grid"><label>Date<input id="edit-date" value="${esc(v.date)}" placeholder="YYYYMMDD" maxlength="8" inputmode="numeric"></label><label>Source page<input id="edit-page" type="number" min="1" value="${v.page}" readonly></label></div><p class="hint">Use YYYYMMDD; 00 for an unknown month/day; blank if unknown.</p><label>Content type<select id="edit-type">${state.types.map(t => `<option value="${esc(t)}" ${t === v.content_type ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></label>`;
  const variants = isText ? `<details><summary>Alternative full-page transcriptions (${p.alternatives.length})</summary><p class="hint">Replacing the whole page overwrites the editor's current text.</p>${p.alternatives.map((a,i) => `<details><summary>${esc(a.source)}</summary><pre>${esc(a.text)}</pre><button data-alternative="${i}">Use this whole page</button></details>`).join('')}</details>` :
    `<div class="panel"><h3>Candidate readings</h3><p class="hint">Reference entries are suggestions until you approve them here. Source counts are not confidence scores.</p>${p.added ? '<p>You added this entry from the scan. No imported source lists it under this title.</p>' : ''}${candidates.map((c,i) => `<div class="candidate">${c.reference ? badge('Reference index') : ''}<p>${esc(c.value.matchup)}</p><p class="${c.value.date !== v.date ? 'different' : ''}">${esc(c.value.date || 'Unknown date')} · ${esc(c.value.content_type)}</p><div class="sources">${esc(c.sources.join(' · '))}</div><button data-candidate="${i}">Use this reading</button></div>`).join('')}</div>`;
  const disputes = isText ? `<div class="panel"><h3>Logged OCR discrepancies (${p.disputes.length})</h3><p class="hint">These are historical machine decisions, not human approvals. A reading is only applied automatically when the current passage appears exactly once in the editor.</p>${p.arithmetic_flags.map(f => `<p class="stale-note">Arithmetic flag: printed total ${esc(f.printed_total)}, computed sum ${esc(f.computed_sum)}. Preserve what is printed.</p>`).join('')}${p.notes.map(n => `<p class="hint">${esc(n)}</p>`).join('')}${p.disputes.map((d,i) => `<details class="dispute"><summary>Dispute ${esc(d.id)} · ${esc(d.resolution)} · ${esc((d.chosen || '').slice(0,100))}</summary><p class="hint">Before: ${esc(d.context_before)}</p><p>Current logged reading</p><pre>${esc(d.chosen)}</pre>${Object.entries(d.variants).map(([source,text],j) => `<div class="reading"><span class="sources">${esc(source)}</span><pre>${esc(text)}</pre><button data-dispute="${i}" data-reading="${j}">Apply this passage</button></div>`).join('')}<p class="hint">After: ${esc(d.context_after)}</p></details>`).join('')}</div>` : '';
  $('workspace').innerHTML = `<div class="item-heading"><div><p class="eyebrow">${esc(item.collection.match(/\d{4}/)?.[0])} COLLECTION · SOURCE PAGE ${item.page} · ${isText ? 'TRANSCRIPTION' : 'INDEX ENTRY'}</p><h2>${esc(p.title)}</h2>${p.reasons.map(r => badge(r)).join('')}</div><div>${badge(statusLabel(item), item.stale ? 'warn' : item.status === 'approved' ? 'good' : '')}</div></div>
    ${item.stale ? '<div class="stale-note">The evidence changed after your last decision. Your saved correction is preserved below. Compare the new evidence and approve again when satisfied.</div>' : ''}
    ${!item.active ? '<div class="stale-note">This candidate is no longer in the imported sources. Its history is preserved, but it is excluded from exports.</div>' : ''}
    ${item.active ? '<button class="cutting-launch" id="cutting-launch">Review dates for this cutting…</button>' : ''}
    <div class="desk"><div class="evidence"><div class="panel"><div class="panel-heading"><h3>Original page</h3><button id="zoom">Zoom scan</button></div><div class="scan-viewport" id="scan-viewport"><img id="scan" src="${esc(p.image_url)}" alt="Original ${esc(item.collection)} cutting, page ${item.page}"></div><p class="scan-help" id="scan-help">Scroll to inspect the scan. <a href="${esc(p.image_url)}" target="_blank" rel="noopener">Open full image ↗</a></p></div>
    ${transcript ? `<details class="panel"><summary>Read the working transcription</summary><pre>${esc(transcript.value.text)}</pre><button id="open-transcript">Review this transcription page</button></details>` : ''}${variants}${disputes}</div>
    <div><div class="panel editor"><h3>Your ${isText ? 'page' : 'entry'}</h3>${editor}${isText ? '' : reasonPicker('Date correction reason')}<label>Review note<textarea id="edit-note" rows="2" placeholder="Optional: evidence, uncertainty, or reason for a correction">${esc(item.decision?.note || '')}</textarea></label><div class="actions"><button class="primary" id="approve">Approve & next</button><button id="defer">Save draft / defer</button>${!isText ? '<button class="danger" id="reject">Reject entry</button>' : ''}${item.decision || item.matches_willis ? '<button id="reopen">Reopen review</button>' : ''}</div><p class="hint">Decisions are saved to the local database. Ctrl/⌘ + Enter approves; Ctrl/⌘ + S saves a draft.</p></div>
    <div class="panel" id="page-panel" hidden></div>
    <details class="panel"><summary>Decision history (${item.history.length})</summary>${item.history.length ? item.history.map((d,i) => `<div class="history-entry"><strong>${esc(labels[d.status])}</strong><p>${esc(new Date(d.created_at).toLocaleString())}</p>${d.date_reason ? badge(state.reasons[d.date_reason]) : ''}<p>${esc(d.note)}</p><details><summary>Saved value</summary><pre>${esc(isText ? d.value.text : JSON.stringify(d.value,null,2))}</pre></details><button data-restore="${i}">Restore into editor</button></div>`).join('') : '<p class="muted">No human decision saved yet.</p>'}</details><details class="panel"><summary>Imported baseline</summary><pre>${esc(isText ? p.baseline.text : JSON.stringify(p.baseline,null,2))}</pre><button id="baseline">Restore baseline into editor</button></details></div></div>`;
  $('scan').addEventListener('error', () => { $('scan-help').prepend(document.createTextNode('The archive image could not load. Check your internet connection or open the image directly. ')); });
  if ($('cutting-launch')) $('cutting-launch').onclick = () => openCutting(item, isText ? v.text : transcript?.value.text);
  $('zoom').onclick = () => { const zoomed = $('scan-viewport').classList.toggle('zoomed'); $('zoom').textContent = zoomed ? 'Fit scan' : 'Zoom scan'; };
  if ($('open-transcript')) $('open-transcript').onclick = () => selectItem(transcript.id);
  $('workspace').querySelectorAll('input,textarea,select').forEach(el => el.addEventListener('input', markDirty));
  $('workspace').querySelectorAll('[data-candidate]').forEach(b => b.onclick = () => setValue(candidates[Number(b.dataset.candidate)].value));
  $('workspace').querySelectorAll('[data-alternative]').forEach(b => b.onclick = () => {
    if (window.confirm('Replace the entire editor text with this transcription?')) setValue({text: p.alternatives[Number(b.dataset.alternative)].text});
  });
  $('workspace').querySelectorAll('[data-dispute]').forEach(b => b.onclick = () => {
    const d = p.disputes[Number(b.dataset.dispute)], replacement = Object.values(d.variants)[Number(b.dataset.reading)];
    const text = $('edit-text').value, start = d.chosen ? text.indexOf(d.chosen) : -1;
    const end = start + (d.chosen || '').length;
    if (start < 0 || text.indexOf(d.chosen, end) >= 0 || (start > 0 && text[start-1] !== '\n') || (end < text.length && text[end] !== '\n')) {
      notice('This passage is missing or appears more than once. Locate it in the editor and make the correction manually.', true); return;
    }
    $('edit-text').value = text.slice(0,start) + replacement + text.slice(start + d.chosen.length);
    $('edit-text').focus(); $('edit-text').setSelectionRange(start, start + replacement.length); markDirty();
    notice('Passage applied to the editor. Save a draft, or approve the page when all discrepancies are reviewed.');
  });
  $('workspace').querySelectorAll('[data-restore]').forEach(b => b.onclick = () => {
    setValue(item.history[Number(b.dataset.restore)].value);
    notice('Earlier value restored into the editor. Save to record a new decision; history will be preserved.');
  });
  $('baseline').onclick = () => setValue(p.baseline);
  $('approve').onclick = () => save('approved', true);
  $('defer').onclick = () => save('deferred', true);
  if ($('reject')) $('reject').onclick = () => save('rejected', true);
  if ($('reopen')) $('reopen').onclick = () => {
    if (window.confirm('Reopen this item using the imported baseline? Your earlier corrections remain in decision history.')) save('pending', false);
  };
  renderPagePanel(item);
  if (!item.active) $('workspace').querySelectorAll('input,textarea,select,.actions button,[data-date-reason]').forEach(el => el.disabled = true);
}
function pageEntries(item) {
  return state.items.filter(i => i.active && i.kind === 'index' && i.collection === item.collection && i.page === item.page)
    .sort(byPage);
}
function scanKept() { return Boolean(document.querySelector('.desk.keep-scan')); }
function keepScan(on) {
  document.querySelector('.desk').classList.toggle('keep-scan', on);
  $('keep-scan').setAttribute('aria-pressed', String(on));
}
// Every entry on this page beside the scan, so gaps can be spotted and filled.
function renderPagePanel(item) {
  const panel = $('page-panel');
  if (!state.pages || !item.active) return;
  const entries = pageEntries(item), check = pageCheck(item.collection, item.page);
  const waiting = entries.filter(i => !['approved', 'rejected'].includes(i.status)).length;
  const status = {complete: badge('Page complete', 'good'), recheck: badge('Check again', 'warn'), unchecked: badge('Not marked complete')}[check.status];
  panel.hidden = false;
  panel.innerHTML = `<div class="panel-heading"><h3>All entries on page ${item.page} (${entries.length})</h3>${status}</div>
    ${check.status === 'recheck' ? `<p class="stale-note">Listed when you checked this page, but no longer in the sources: ${esc(check.lost.join('; '))}. Add any that belong here, then mark the page again.</p>` : ''}
    <div class="page-list">${entries.map(i => `<button data-page-entry="${esc(i.id)}" class="${i.id === item.id ? 'selected' : ''} ${i.status === 'rejected' ? 'rejected' : ''}"><span>${esc(i.title)}</span><small>${esc(i.date || 'No date')} · ${esc(i.content_type)} · ${esc(statusLabel(i))}</small></button>`).join('') || '<p class="muted">No entries on this page yet.</p>'}</div>
    <div class="actions"><button id="keep-scan" aria-pressed="${scanKept()}">Keep scan beside list</button><button id="add-open">Add missing entry</button>${check.status === 'complete' ? '<button id="page-reopen">Remove complete mark</button>' : '<button id="page-complete">Mark page complete</button>'}</div>
    <p class="hint">Mark the page complete when every match on the scan is in this list.${waiting ? ` ${waiting} still ${waiting === 1 ? 'needs its' : 'need their'} own review.` : ''}</p>
    <form id="add-form" hidden><h3>Add missing entry to page ${item.page}</h3>
      <label>Title / matchup<textarea id="add-title" rows="2" maxlength="3000"></textarea></label>
      <div class="field-grid"><label>Date<input id="add-date" placeholder="YYYYMMDD" maxlength="8" inputmode="numeric"></label>
      <label>Content type<select id="add-type">${state.types.map(t => `<option value="${esc(t)}" ${t === 'match information' ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></label></div>
      <p class="hint">Use YYYYMMDD; 00 for an unknown month/day; blank if unknown.</p>
      <label>Review note<input id="add-note" placeholder="Optional: where it is on the page"></label>
      <p id="add-error" role="alert"></p>
      <div class="actions"><button type="submit" class="primary">Add & approve</button><button type="button" id="add-cancel">Cancel</button></div></form>`;
  panel.querySelectorAll('[data-page-entry]').forEach(b => b.onclick = () => selectItem(b.dataset.pageEntry));
  $('keep-scan').onclick = () => { keepScan(!scanKept()); $('page-panel').scrollIntoView({block: 'nearest'}); };
  $('add-open').onclick = () => { keepScan(true); $('add-form').hidden = false; $('add-title').focus(); };
  $('add-cancel').onclick = () => { $('add-form').reset(); $('add-form').hidden = true; $('add-open').focus(); };
  $('add-form').onsubmit = event => { event.preventDefault(); addEntry(item); };
  if ($('page-complete')) $('page-complete').onclick = () => markPage(item, true, entries);
  if ($('page-reopen')) $('page-reopen').onclick = () => markPage(item, false, entries);
}
// Both actions redraw only this panel, so unsaved edits to the open entry survive.
async function pageAction(item, action, onError) {
  if (state.busy) return;
  state.busy = true;
  const buttons = $('page-panel').querySelectorAll('button');
  buttons.forEach(b => b.disabled = true);
  try {
    const message = await action();
    await refresh();
    renderPagePanel(item);
    notice(message);
  } catch(error) { onError(error.message); buttons.forEach(b => b.disabled = false); }
  finally { state.busy = false; }
}
function addEntry(item) {
  $('add-error').textContent = '';
  return pageAction(item, async () => {
    const saved = await api('/api/entries', {collection: item.collection, page: item.page, note: $('add-note').value,
      value: {matchup: $('add-title').value, date: $('add-date').value.trim(), content_type: $('add-type').value}});
    return `Added and approved: ${saved.value.matchup}.`;
  }, message => { $('add-error').textContent = message; });
}
function markPage(item, complete, entries) {
  if (addingEntry()) { notice('Add or cancel the missing entry before marking this page.', true); return; }
  return pageAction(item, async () => {
    await api('/api/page-check', {collection: item.collection, page: item.page, complete,
      revision: pageCheck(item.collection, item.page).revision,
      entries: entries.filter(i => i.status !== 'rejected').map(i => i.id)});
    return complete ? `Page ${item.page} marked complete.` : `Complete mark removed from page ${item.page}.`;
  }, message => notice(message, true));
}
function setValue(value) {
  if (state.selected.kind === 'transcript') $('edit-text').value = value.text;
  else { $('edit-title').value = value.matchup; $('edit-date').value = value.date; $('edit-page').value = value.page; $('edit-type').value = value.content_type; }
  markDirty();
}
function editedValue() {
  return state.selected.kind === 'transcript' ? {text: $('edit-text').value} : {matchup: $('edit-title').value, date: $('edit-date').value.trim(), page: Number($('edit-page').value), content_type: $('edit-type').value};
}
async function save(status, advance) {
  if (state.busy || !state.selected?.active) return;
  if (addingEntry()) { notice('Add or cancel the missing entry before saving this one.', true); return; }
  const item = state.selected, before = filtered(), position = before.findIndex(i => i.id === item.id);
  const next = before[position + 1];
  state.busy = true;
  $('workspace').querySelectorAll('input,textarea,select,button').forEach(b => b.disabled = true);
  try {
    const saved = await api('/api/items/' + item.id, {status, value: editedValue(), date_reason: selectedReason($('workspace')), note: $('edit-note').value, revision: item.revision, evidence_hash: item.evidence_hash});
    state.dirty = false; $('save-state').textContent = 'Saved on this computer';
    notice(`${labels[status]} — decision saved to disk.`);
    const cached = state.items.find(row => row.id === saved.id);
    const current = state.version && saved.prior_queue_version.every((n, i) => n === state.version[i]);
    if (cached && current && saved.kind === 'index' && saved.revision === saved.queue_version[1]) {
      cached.status = saved.status;
      cached.matches_willis = saved.matches_willis;
      cached.title = saved.value.matchup;
      state.version = saved.queue_version;
      renderQueue();
    } else {
      await refresh();
    }
    state.busy = false;
    const remaining = filtered();
    if (advance && !remaining.length) {
      ++loadSequence;
      state.selected = null;
      $('workspace').innerHTML = '<div class="empty"><h2>Queue complete</h2><p>Choose another review focus or status to continue.</p></div>';
    } else {
      const nextItem = remaining.find(row => row.id === next?.id) || remaining.find(row => row.id !== item.id);
      await selectItem(advance && nextItem ? nextItem.id : item.id, true);
    }
  } catch(error) { notice(error.message, true); }
  finally { state.busy = false; $('workspace').querySelectorAll('input,textarea,select,button').forEach(b => b.disabled = !state.selected?.active); }
}
$('queue').onclick = e => { const button = e.target.closest('[data-id]'); if (button) selectItem(button.dataset.id); };
$('kind').addEventListener('change', () => { $('focus').value = ''; renderQueue(); });
$('focus').addEventListener('change', () => {
  const reason = $('focus').value;
  if (reason && reason !== 'spot check' && $('kind').value !== 'all') {
    $('kind').value = ['unresolved OCR', 'arithmetic flags'].includes(reason) ? 'transcript' : 'index';
  }
  state.limit = 100;
  renderQueue();
});
for (const id of ['kind','status','search','page-check']) $(id).addEventListener('input', () => { state.limit = 100; renderQueue(); });
let previousCollection = $('collection').value;
$('collection').addEventListener('change', () => {
  if (state.busy || !canLeave()) { $('collection').value = previousCollection; return; }
  previousCollection = $('collection').value; ++loadSequence;
  state.selected = null; state.dirty = false; state.limit = 100;
  $('save-state').textContent = 'Saved on this computer';
  $('workspace').innerHTML = '<div class="empty"><h2>Select an entry to begin</h2><p>Compare readings with the scan, save your decision, and move on.</p></div>';
  renderQueue();
});
$('more').onclick = () => { state.limit += 100; renderQueue(); };
$('refresh').onclick = async () => {
  if (state.busy || !canLeave()) return;
  try { await refresh(); if (state.selected) await selectItem(state.selected.id, true); notice('Loaded the latest imported sources and saved decisions.'); }
  catch(error) { notice(error.message, true); }
};
$('export').onclick = async () => {
  if (state.busy) return;
  if (state.dirty) { notice('Save your current edits before regenerating outputs.', true); return; }
  $('export').disabled = true; notice('Regenerating a new output snapshot…');
  try {
    const result = await api('/api/export', {});
    $('export-path').textContent = result.path;
    $('export-summary').innerHTML = Object.entries(result.manifest.collections).map(([c,s]) => `<p><strong>${esc(c.match(/\d{4}/)?.[0])}</strong>: ${s.corrected_index_rows} corrected entries · ${s.approved_index_rows} approved entries · ${s.pending_items} items still pending</p>`).join('');
    $('export-dialog').showModal(); notice('Output snapshot saved. Original files are unchanged.');
  } catch(error) { notice(error.message, true); }
  finally { $('export').disabled = false; }
};
$('close-dialog').onclick = () => $('export-dialog').close();
window.addEventListener('beforeunload', e => { if (state.dirty || addingEntry()) { e.preventDefault(); e.returnValue = ''; } });
document.addEventListener('keydown', e => {
  if (document.querySelector('dialog[open]') || !state.selected || !(e.ctrlKey || e.metaKey)) return;
  if (e.target.closest?.('#add-form')) {  // these keys must not approve the entry behind the form
    if (e.key === 'Enter') { e.preventDefault(); $('add-form').requestSubmit(); }
    if (e.key.toLowerCase() === 's') e.preventDefault();
    return;
  }
  if (e.key === 'Enter') { e.preventDefault(); save('approved', true); }
  if (e.key.toLowerCase() === 's') { e.preventDefault(); save('deferred', false); }
});
refresh().catch(error => notice(error.message, true));

// The source data identifies pages. The reviewer identifies the cutting's members.
const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
let cuttingSession;
function cuttingStep(preview) {
  $('cutting-choose').hidden = preview;
  $('cutting-preview').hidden = !preview;
  $('cutting-show').hidden = preview;
  $('cutting-back').hidden = !preview;
  $('cutting-apply').hidden = !preview;
  $('cutting-error').textContent = '';
}
function batchBusy(busy) {
  cuttingSession.busy = busy;
  for (const id of ['cutting-close','cutting-show','cutting-back','cutting-apply']) $(id).disabled = busy;
  $('cutting-choose').inert = busy;
}
async function openCutting(item, text) {
  if (state.busy || state.dirty) { notice('Save your current entry edits before reviewing cutting dates.', true); return; }
  ++loadSequence;
  cuttingSession = {anchor: item.id};
  $('cutting-members').replaceChildren();
  $('cutting-reason').innerHTML = reasonPicker('Reason for all selected entries');
  $('cutting-label').value = '';
  $('cutting-date').value = '';
  $('cutting-text').textContent = text || 'No transcription available.';
  $('cutting-location').innerHTML = esc(item.collection.split('_').pop()) + ' · Page ' + item.page +
    ' · <a target="_blank" rel="noopener" href="' + esc(item.payload.image_url) + '">Open source scan ↗</a>';
  cuttingStep(false);
  $('cutting-dialog').showModal();
  batchBusy(true);
  try {
    const entries = await api('/api/cutting/' + item.id);
    cuttingSession.entries = entries;
    $('cutting-members').innerHTML = entries.map((entry, i) => {
      const v = entry.value, disabled = entry.eligible ? '' : 'disabled';
      return '<div class="cutting-member"><label><input type="checkbox" data-member="' + i + '" ' + disabled + '>' +
        esc(v.matchup) + '<small>' + esc(v.content_type) + ' · ' + esc(labels[entry.status]) +
        ' · Current ' + esc(v.date || 'unknown') + ' · Sources ' + esc(entry.dates.map(d => d || 'unknown').join(', ')) +
        '</small></label><select aria-label="Date rule for ' + esc(v.matchup) + '" ' + disabled + '>' +
        '<option value="cutting">Cutting date</option>' + weekdays.map((day, n) =>
          '<option value="previous-' + n + '">Previous ' + day + '</option>').join('') + '</select></div>';
    }).join('') || '<p>No index entries on this page.</p>';
  } catch (error) { $('cutting-error').textContent = error.message; }
  finally { batchBusy(false); }
}
function memberBoxes() { return [...$('cutting-members').querySelectorAll('input:not(:disabled)')]; }
$('cutting-all').onclick = () => memberBoxes().forEach(box => box.checked = true);
$('cutting-none').onclick = () => memberBoxes().forEach(box => box.checked = false);
$('cutting-dialog').addEventListener('cancel', event => { if (cuttingSession.busy) event.preventDefault(); });
$('cutting-close').onclick = () => $('cutting-dialog').close();
$('cutting-back').onclick = () => cuttingStep(false);
$('cutting-show').onclick = async () => {
  if (!$('cutting-date').reportValidity()) return;
  const selections = memberBoxes().filter(box => box.checked).map(box => {
    const {id, revision, evidence_hash} = cuttingSession.entries[Number(box.dataset.member)];
    return {id, revision, evidence_hash, rule: box.closest('.cutting-member').querySelector('select').value};
  });
  if (!selections.length) { $('cutting-error').textContent = 'Select the entries that belong to this cutting.'; return; }
  const request = {anchor: cuttingSession.anchor, cutting: $('cutting-label').value.trim(),
    date_reason: selectedReason($('cutting-reason')), cutting_date: $('cutting-date').value.replaceAll('-', ''), selections};
  batchBusy(true);
  try {
    const result = await api('/api/cutting-preview', request);
    cuttingSession.approval = {...request, preview: result.preview};
    $('cutting-preview-title').textContent = [request.cutting, $('cutting-date').value, selections.length + ' selected', state.reasons[request.date_reason]].filter(Boolean).join(' · ');
    $('cutting-changes').innerHTML = result.changes.map(c => '<tr><td>' + esc(c.title) + '<small>' + esc(c.content_type) +
      '</small></td><td>' + esc(c.before || 'unknown') + '</td><td>' + esc(c.after) +
      '<small>' + (c.rule === 'cutting' ? 'Cutting date' : 'Previous ' + weekdays[Number(c.rule.slice(-1))]) +
      '</small></td><td>' + esc(labels[c.status]) + '</td></tr>').join('');
    $('cutting-apply').textContent = 'Approve ' + selections.length + (selections.length === 1 ? ' date' : ' dates');
    cuttingStep(true);
    $('cutting-dialog').scrollTop = 0;
  } catch (error) { $('cutting-error').textContent = error.message; }
  finally { batchBusy(false); }
};
$('cutting-apply').onclick = async () => {
  batchBusy(true);
  let saved;
  try { saved = await api('/api/cutting-approve', cuttingSession.approval); }
  catch (error) { $('cutting-error').textContent = error.message; return; }
  finally { batchBusy(false); }
  $('cutting-dialog').close();
  notice('Saved ' + saved.count + (saved.count === 1 ? ' date decision.' : ' date decisions.'));
  state.busy = true;
  try { await refresh(); }
  catch (error) { notice('Dates saved. Refresh the queue to see the changes.', true); }
  finally { state.busy = false; }
  await selectItem(cuttingSession.anchor, true);
};

let undoPreview = null;
let undoBusy = false;
function undoControls(busy) {
  undoBusy = busy;
  $('undo-batches').disabled = busy || !$('undo-batches').options.length;
  $('undo-preview').disabled = $('undo-batches').disabled;
  $('undo-confirm').disabled = busy || !undoPreview?.count;
  $('undo-results').inert = busy;
  $('undo-close').disabled = busy;
}
function skippedCards(changes) {
  const rows = changes.filter(row => row.review_key);
  if (!rows.length) return '';
  const names = {matchup:'Title', date:'Index date', content_type:'Content type', page:'Page', status:'Review status', note:'Note'};
  function format(field, value) {
    if (field === 'status') return esc(labels[value] || value);
    return esc(value || (field === 'date' ? 'Unknown' : 'Empty'));
  }
  const cards = rows.map(row => {
    const edits = Object.entries(row.edits).map(([field, [before, after]]) =>
      '<tr><th scope="row">' + esc(names[field] || field) + '</th><td>' + format(field, before) +
      '</td><td>' + format(field, after) + '</td></tr>').join('');
    const dates = 'Before batch: ' + esc(row.earlier_date === null ? 'Unavailable' : row.earlier_date || 'Unknown') +
      ' · Batch: ' + esc(row.batch_date || 'Unknown') + ' · Current: ' + esc(row.current_date || 'Unknown');
    const pendingHint = row.current_status === 'pending' ? '<p>Restoring a date marks the date confirmed and leaves the entry open for full review.</p>' : '';
    return '<details class="skip-card"><summary>' + esc(row.title) + ' · ' + esc(row.flags.join(' · ')) +
      '</summary><p>' + dates + '</p>' + (edits ? '<table><thead><tr><th>Field</th><th>At batch approval</th><th>Current</th></tr></thead><tbody>' + edits +
      '</tbody></table>' : '<p>The current fields match their values at batch approval.</p>') + pendingHint + reasonPicker('Reason for this decision') +
      '<div class="actions"><button data-skipped="' + esc(row.id) + '" data-choice="keep">Keep current date</button>' +
      '<button data-skipped="' + esc(row.id) + '" data-choice="restore" ' + (row.earlier_date === null ? 'disabled' : '') +
      '>Restore earlier date</button></div></details>';
  });
  return '<section><h3>Review skipped entries (' + rows.length + ')</h3>' + cards.join('') + '</section>';
}

async function previewUndo() {
  undoPreview = null;
  const batch = $('undo-batches').value;
  $('undo-results').replaceChildren();
  $('undo-confirm').textContent = 'Undo batch';
  if (!batch) {
    $('undo-message').textContent = 'No approved date batches in this collection yet.';
    undoControls(false);
    return;
  }
  undoControls(true);
  $('undo-message').textContent = 'Loading undo preview…';
  try {
    const result = await api('/api/date-undo-preview', {batch});
    const rows = result.changes.map(row => {
      const reason = row.flags.length ? row.flags.join(' · ') : 'Will revert';
      return '<tr><td>' + esc(row.title) + '</td><td>' + esc(row.batch_date || 'Unknown') +
        '</td><td>' + esc(row.current_date || 'Unknown') + '<small>' + esc(labels[row.current_status]) +
        '</small></td><td>' + esc(row.result_date || 'Unknown') + '<small>' + esc(labels[row.result_status]) +
        '</small></td><td>' + esc(reason) + (row.skip_reason ? '<small>' + esc(state.reasons[row.skip_reason]) + '</small>' : '') + '</td></tr>';
    });
    $('undo-results').innerHTML = skippedCards(result.changes) + '<table><thead><tr><th>Entry</th><th>Batch date</th><th>Current</th>' +
      '<th>After undo</th><th>Action</th></tr></thead><tbody>' + rows.join('') + '</tbody></table>' +
      (result.count ? '<div id="undo-reason">' + reasonPicker('Reason for reverting eligible entries') + '</div>' : '');
    $('undo-message').textContent = result.count + ' to revert · ' + result.skipped + ' to keep as shown';
    $('undo-confirm').textContent = 'Undo ' + result.count + (result.count === 1 ? ' entry' : ' entries');
    undoPreview = {batch, preview: result.preview, count: result.count, changes: result.changes};
  } catch (error) { $('undo-message').textContent = error.message; }
  finally { undoControls(false); }
}
$('batch-history').onclick = async () => {
  if (state.busy || state.dirty) { notice('Save your open edits before reviewing batch history.', true); return; }
  ++loadSequence;
  undoPreview = null;
  $('undo-batches').replaceChildren();
  $('undo-results').replaceChildren();
  $('undo-dialog').showModal();
  $('undo-message').textContent = 'Loading date batches…';
  undoControls(true);
  try {
    const batches = await api('/api/date-batches/' + encodeURIComponent($('collection').value));
    for (const b of batches) {
      const label = [b.cutting_date, b.cutting, 'p. ' + b.page, new Date(b.created_at).toLocaleString(),
        b.total + (b.total === 1 ? ' entry' : ' entries'), b.batch.slice(0, 8)];
      if (b.undone) label.push(b.undone + ' undone');
      $('undo-batches').add(new Option(label.join(' · '), b.batch));
    }
    await previewUndo();
  } catch (error) { $('undo-message').textContent = error.message; undoControls(false); }
};
$('undo-batches').onchange = previewUndo;
$('undo-preview').onclick = previewUndo;
$('undo-close').onclick = () => $('undo-dialog').close();
$('undo-dialog').addEventListener('cancel', e => { if (undoBusy) e.preventDefault(); });
$('undo-confirm').onclick = async () => {
  if (undoBusy || !undoPreview?.count) return;
  undoControls(true);
  const {batch, preview} = undoPreview;
  undoPreview = null;
  let result;
  try { result = await api('/api/date-undo', {batch, preview, date_reason: selectedReason($('undo-reason'))}); }
  catch (error) { $('undo-message').textContent = error.message; return; }
  finally { undoControls(false); }
  const hasSkippedReviews = result.changes.some(row => row.review_key);
  if (hasSkippedReviews) await previewUndo();
  else $('undo-dialog').close();
  notice('Batch undo saved. Reverted ' + result.count + ' · Skipped ' + result.skipped + '.');
  state.busy = true;
  try { await refresh(); }
  catch (error) { notice('Undo saved. Refresh the desk to see the changes.', true); }
  finally { state.busy = false; }
  if (state.selected) await selectItem(state.selected.id, true);
};

$('undo-results').onclick = async event => {
  const button = event.target.closest('button[data-skipped]');
  if (!button || undoBusy || !undoPreview) return;
  const row = undoPreview.changes.find(entry => entry.id === button.dataset.skipped);
  if (!row?.review_key) return;
  undoControls(true);
  try {
    await api('/api/date-skip-review', {batch: undoPreview.batch, item: row.id,
      action: button.dataset.choice, date_reason: selectedReason(button.closest('.skip-card')), review_key: row.review_key});
  } catch (error) {
    $('undo-message').textContent = error.message;
    undoPreview = null;
    undoControls(false);
    return;
  }
  const saved = (button.dataset.choice === 'keep' ? 'Kept the current date for ' : 'Restored the earlier date for ') + row.title + '.';
  try {
    await refresh();
    if (state.selected) await selectItem(state.selected.id, true);
  } catch (error) { notice('Date decision saved. Refresh the desk to update the queue.', true); }
  await previewUndo();
  $('undo-message').textContent = saved + ' ' + $('undo-message').textContent;
};

let reportRequest = 0;
let reportReason = null;
function reportDate(value) {
  if (value === null) return 'Not recorded';
  if (!value) return 'Unknown';
  const year = value.slice(0, 4), month = value.slice(4, 6), day = value.slice(6);
  return [year, month === '00' ? null : month, day === '00' ? null : day].filter(Boolean).join('-');
}
function reasonGroups(groups) {
  const count = groups.reduce((sum, g) => sum + g.entries.length, 0);
  if (!count) return '<p>No saved decisions for this reason in this collection.</p>';
  const kinds = {batch: 'Batch approval', undo: 'Batch undo', keep: 'Kept current date', restore: 'Restored earlier date'};
  return `<p>${count} tagged ${count === 1 ? 'decision' : 'decisions'}. Dates show the entry immediately before and after each decision.</p>` +
    groups.map(group => {
      const name = group.cutting || 'Cutting unrecorded';
      const context = [group.collection.split('_').pop(), 'Page ' + group.page];
      if (group.batch) context.push('Cutting date ' + reportDate(group.cutting_date), 'Batch ' + group.batch.slice(0, 8));
      const rows = group.entries.map(entry => `<tr><th scope="row">${esc(entry.title)}</th>
        <td>${esc(reportDate(entry.before))}</td><td>${esc(reportDate(entry.after))}</td>
        <td>${esc(kinds[entry.action] || labels[entry.status])}<small>${esc(new Date(entry.created_at).toLocaleString())}</small></td></tr>`).join('');
      return `<section class="reason-group"><h3>${esc(name)}</h3><p>${esc(context.join(' · '))}</p>
        <div class="reason-table"><table><thead><tr><th>Entry</th><th>Original date</th><th>Corrected date</th><th>Decision</th></tr></thead>
        <tbody>${rows}</tbody></table></div></section>`;
    }).join('');
}
async function showReasonReport(reason = null) {
  reportReason = reason;
  $('reason-heading').textContent = reason ? state.reasons[reason] : 'Date correction reasons';
  $('reason-back').hidden = !reason;
  $('reason-intro').hidden = Boolean(reason);
  $('reason-dialog').classList.toggle('show-entries', Boolean(reason));
  const request = ++reportRequest;
  const collection = $('reason-collection').value;
  const results = $('reason-counts');
  results.textContent = 'Loading saved reasons…';
  try {
    const query = new URLSearchParams({collection});
    if (reason) query.set('reason', reason);
    const rows = await api('/api/date-reasons?' + query);
    if (request !== reportRequest) return;
    if (reason) {
      results.innerHTML = reasonGroups(rows);
      return;
    }
    if (!rows.length) {
      results.textContent = 'No reasons recorded for this selection yet. Choose a reason when saving a date decision to start the tally.';
      return;
    }
    results.innerHTML = '<table><thead><tr><th>Reason</th><th>Entry decisions</th><th>Review actions</th></tr></thead><tbody>' +
      rows.map(row => `<tr><th scope="row"><button type="button" data-report-reason="${esc(row.reason)}">${esc(state.reasons[row.reason])}</button></th><td>${row.decisions}</td><td>${row.actions}</td></tr>`).join('') + '</tbody></table>';
  } catch (error) { if (request === reportRequest) results.textContent = error.message; }
}
$('reason-report').onclick = () => {
  const scope = $('reason-collection');
  if (scope.options.length === 1) {
    for (const option of $('collection').options) scope.add(new Option(option.text, option.value));
  }
  $('reason-dialog').showModal();
  showReasonReport();
};
$('reason-counts').onclick = event => {
  const reason = event.target.closest('[data-report-reason]')?.dataset.reportReason;
  if (reason) {
    showReasonReport(reason);
    $('reason-heading').focus();
  }
};
$('reason-back').onclick = async () => {
  const previous = reportReason;
  await showReasonReport();
  if (!reportReason) $('reason-counts').querySelector(`[data-report-reason="${previous}"]`)?.focus();
};
$('reason-collection').onchange = () => showReasonReport(reportReason);
$('reason-close').onclick = () => $('reason-dialog').close();
