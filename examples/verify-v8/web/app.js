'use strict';

const byId = id => document.getElementById(id);
const params = new URLSearchParams(location.search);
document.documentElement.classList.toggle('enlarged',params.get('scale') === '2');
const view = params.get('view');
const storageKey = 'maintenance-1.request';
const docsKey = 'maintenance-1.deleted';

// One fictional request per isolated exercise. Local service and outbox are
// deliberately separate. Only the service's record can confirm completion.
function requestEditor() {
  const mode = params.get('mode');
  const form = document.querySelector('#request form');
  const required = [byId('title'), byId('location')];
  const fields = [...required, byId('description'), byId('attachment')];
  const save = byId('save');
  const recover = byId('recover');
  const request = JSON.parse(localStorage.getItem(storageKey)) ||
    {draft: {}, state: 'draft', queued: null, calls: 0, admissions: 0};
  const key = 'maintenance-1.service';
  const persist = () => localStorage.setItem(storageKey, JSON.stringify(request));
  const service = () => JSON.parse(localStorage.getItem(key));
  const messages = {
    draft: '', denied: 'You do not have permission to save.',
    rejected: 'Check the title and save again.', syncing: 'Syncing…',
    queued: 'Queued locally. Reconnect to send.',
    interrupted: 'Delivery interrupted. Check the result before retrying.',
    uncertain: 'Delivery unknown. Check the result before retrying.',
    synced: 'Synchronized with the fictional service.',
  };
  function status(state) {
    request.state = state;
    persist();
    const locked = !['draft', 'rejected'].includes(state);
    for (const field of [...fields, byId('remove')]) field.disabled = locked;
    save.disabled = locked;
    recover.hidden = !['queued', 'interrupted', 'uncertain'].includes(state);
    recover.textContent = state === 'queued' ? 'Reconnect' : 'Check result';
    byId('feedback').textContent = messages[state];
    byId('feedback').dataset.state = state;
  }
  function invalid(field, message) {
    const error = byId(field.id + '-error');
    error.hidden = !message;
    if (message) {
      error.textContent = message;
      field.setAttribute('aria-invalid', 'true');
      field.setAttribute('aria-describedby', error.id);
    } else {
      field.removeAttribute('aria-invalid');
      field.removeAttribute('aria-describedby');
    }
  }
  for (const field of fields) {
    field.value = request.draft[field.id] || '';
    field.addEventListener('input', () => {
      if (field === byId('attachment')) {
        const failed = field.value === 'Broken.pdf';
        byId('file-error').hidden = !failed;
        if (failed) field.value = request.draft.attachment || '';
      }
      request.draft[field.id] = field.value;
      if (field.hasAttribute('aria-invalid') && field.value.trim()) {
        invalid(field, '');
        if (field.id === 'title' && request.state === 'rejected') status('draft');
      }
      persist();
    });
  }
  byId('remove').onclick = () => {
    byId('attachment').value = '';
    byId('attachment').dispatchEvent(new Event('input'));
  };
  function send(payload, outcome) {
    request.calls++;
    status('syncing');
    if (outcome === 'interrupted') return status('interrupted');
    if (outcome === 'rejected') {
      status('rejected');
      invalid(byId('title'), 'Choose a different title.');
      byId('title').focus();
      return;
    }
    if (!service()) localStorage.setItem(key, JSON.stringify({id: 'request-01', ...payload}));
    if (outcome === 'uncertain') return status('uncertain');
    request.queued = null;
    status('synced');
  }
  form.onsubmit = event => {
    event.preventDefault();
    if (save.disabled) return;
    const missing = required.filter(field => !field.value.trim());
    for (const field of missing) invalid(field, field.id === 'title' ? 'Enter a title.' : 'Choose a location.');
    const first = required.find(field => field.hasAttribute('aria-invalid'));
    if (first) {
      first.focus();
      first.scrollIntoView({block:'center'});
      return;
    }
    if (mode === 'offline') {
      request.queued = {...request.draft};
      request.admissions++;
      status('queued');
    } else {
      send(request.draft, request.calls === 0 ? mode : null);
    }
  };
  recover.onclick = () => {
    if (request.state === 'queued') send(request.queued, null);
    else if (service()) status('synced');
    else {
      status('draft');
      byId('feedback').textContent = 'No request received. Save to retry.';
      save.focus();
    }
  };
  status(mode === 'denied' ? 'denied' : request.state === 'syncing' ? 'uncertain' : request.state);
  if (request.state === 'rejected') invalid(byId('title'), 'Choose a different title.');
}

const titles = ['Inspection report', 'Repair estimate', 'Warranty', 'Invoice',
  'Service notes', 'Material quote', 'Inspection report', 'Site plan', 'Work order'];
const removed = JSON.parse(localStorage.getItem(docsKey) || '[]');
const documents = titles.map((title, index) => ({
  id: 'doc-0' + (index + 1), title, workshop: index % 2 ? 'South workshop' : 'North workshop'
})).filter(item => !removed.includes(item.id));

function documentList() {
  const count = Number(params.get('count') ?? documents.length);
  const rows = documents.slice(0, Number.isInteger(count) && count >= 0 ? count : documents.length);
  const query = byId('query');
  const filter = byId('filter');
  const sort = byId('sort');
  const previous = byId('previous');
  const next = byId('next');
  const size = 5;
  let page = Number(params.get('page')) || 1;
  for (const control of [query, filter, sort]) {
    if (params.has(control.id)) control.value = params.get(control.id);
    control.oninput = () => {
      params.set(control.id, control.value);
      page = 1;
      render();
    };
  }
  function render() {
    const search = query.value.trim().toLowerCase();
    const visible = rows.filter(item => item.title.toLowerCase().includes(search) &&
      (!filter.value || item.workshop === filter.value));
    if (sort.value === 'Name') {
      visible.sort((a, b) => a.title.localeCompare(b.title, 'en') || a.id.localeCompare(b.id, 'en'));
    }
    page = Math.max(1, Math.min(Math.floor(page), Math.ceil(visible.length / size)));
    params.set('page', page);
    history.replaceState(null, '', '?' + params);
    const start = (page - 1) * size;
    const slice = visible.slice(start, start + size);
    byId('range').textContent = visible.length ?
      (start + 1) + '–' + (start + slice.length) + ' of ' + visible.length : 'No documents found';
    previous.disabled = page === 1;
    next.disabled = start + size >= visible.length;
    byId('records').start = start + 1;
    byId('records').replaceChildren(...slice.map(item => {
      const li = document.createElement('li');
      const link = document.createElement('a');
      const detail = new URLSearchParams(params);
      detail.set('view', 'cards');
      detail.set('id', item.id);
      link.href = '?' + detail;
      link.dataset.record = item.id;
      link.textContent = item.title;
      const note = document.createElement('span');
      note.textContent = item.id + ' · ' + item.workshop;
      link.append(note);
      li.append(link);
      return li;
    }));
  }
  previous.onclick = () => { page--; render(); };
  next.onclick = () => { page++; render(); };
  render();
}

function card() {
  const item = documents.find(row => row.id === (params.get('id') || 'doc-01'));
  const list = new URLSearchParams(params);
  list.set('view', 'list');
  list.delete('id');
  byId('back').href = '?' + list;
  if (!item) {
    byId('name').textContent = 'Document unavailable';
    document.querySelector('.metadata').hidden = true;
    byId('delete').hidden = true;
    return;
  }
  byId('name').textContent = item.title;
  byId('kind').textContent = params.has('long') ? 'Inspection certificate' : 'PDF';
  byId('workshop').textContent = item.id + ' · ' + item.workshop;
  byId('subject').textContent = item.title + ' · ' + item.id;
  const dialog = document.querySelector('dialog');
  byId('delete').onclick = () => dialog.showModal();
  dialog.onclose = () => {
    if (dialog.returnValue !== 'delete') return;
    localStorage.setItem(docsKey, JSON.stringify([...removed, item.id]));
    location.replace(byId('back').href);
  };
}

const route = view === 'cards' || view === 'list' ? view : 'request';
byId(route).hidden = false;
if (route === 'list') documentList();
else if (route === 'cards') card();
else requestEditor();
