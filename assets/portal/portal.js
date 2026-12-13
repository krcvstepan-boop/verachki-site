'use strict';

const $ = selector => document.querySelector(selector);
const page = document.body.dataset.page;

// Preserve incoming links from the former single-page site.
if (page === 'index') {
  const anchors = {
    'st-1': 'history.html', 'st-2': 'places.html', 'st-3': 'entropy.html',
    'hronika': 'incidents.html', 'st-4': 'rules.html', 'st-5': 'structure.html',
    'colophon': 'contacts.html', 'manifest-h': 'about.html#manifest'
  };
  const redirect = () => {
    const key = location.hash.slice(1);
    if (Object.hasOwn(anchors, key)) location.replace(anchors[key]);
  };
  redirect();
  window.addEventListener('hashchange', redirect);
}

function bindDialog(dialog) {
  let returnTo;
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', e => {
    if (e.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => returnTo?.focus({preventScroll:true}));
  return trigger => {
    returnTo = trigger;
    dialog.showModal();
  };
}

const menu = $('#menu-dialog');
if (menu.showModal) {
  const open = bindDialog(menu);
  const trigger = $('#menu-open');
  trigger.hidden = false;
  trigger.addEventListener('click', () => open(trigger));
  matchMedia('(min-width: 1041px)').addEventListener('change', e => {
    if (e.matches && menu.open) menu.close();
  });
  window.addEventListener('pagehide', () => menu.close());
}

const viewer = $('#viewer');
if (viewer?.showModal) {
  const show = bindDialog(viewer);
  const pane = viewer.querySelector('.canvas');
  const img = new Image();
  const less = viewer.querySelector('[data-step="-1"]');
  const more = viewer.querySelector('[data-step="1"]');
  let step = 0;
  let ratio;
  const scales = [1, 1.5, 2, 3, 4, 6];
  function resize(next) {
    const x = (pane.scrollLeft + pane.clientWidth / 2) / Math.max(1,pane.scrollWidth);
    const y = (pane.scrollTop + pane.clientHeight / 2) / Math.max(1,pane.scrollHeight);
    step = Math.min(scales.length - 1, Math.max(0,next));
    const fit = Math.min(pane.clientWidth - 30, (pane.clientHeight - 30) * ratio);
    img.style.width = Math.floor(fit * scales[step]) + 'px';
    viewer.querySelector('output').value = Math.round(scales[step] * 100) + '%';
    less.disabled = step === 0;
    more.disabled = step === scales.length - 1;
    pane.scrollLeft = step ? x * pane.scrollWidth - pane.clientWidth / 2 : 0;
    pane.scrollTop = step ? y * pane.scrollHeight - pane.clientHeight / 2 : 0;
  }
  for (const link of document.querySelectorAll('[data-zoom]')) {
    link.addEventListener('click', e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      const source = link.querySelector('img');
      ratio = Number(source.getAttribute('width')) / Number(source.getAttribute('height'));
      img.alt = source.alt;
      img.src = link.href;
      pane.replaceChildren(img);
      show(link);
      resize(0);
    });
  }
  less.onclick = () => resize(step-1);
  more.onclick = () => resize(step+1);
  viewer.addEventListener('keydown', e => {
    if (['+', '=', '-'].includes(e.key) && !e.ctrlKey && !e.metaKey) {
      e.preventDefault();
      resize(step + (e.key === '-' ? -1 : 1));
    }
  });
  window.addEventListener('resize', () => { if (viewer.open) resize(step); });
}

if (page === 'documents') {
  const filters = $('.filters');
  const buttons = [...filters.querySelectorAll('button')];
  const rows = [...document.querySelectorAll('[data-kind]')];
  function selectType() {
    const selected = new URL(location.href).searchParams.get('type');
    const type = buttons.some(b => b.dataset.filter === selected) ? selected : '';
    buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.filter === type));
    rows.forEach(row => row.hidden = !!type && row.dataset.kind !== type);
    $('#count').textContent = 'Показано документов — ' + rows.filter(row => !row.hidden).length;
  }
  buttons.forEach(b => b.onclick = () => {
    if (b.getAttribute('aria-pressed') === 'true') return;
    const url = new URL(location.href);
    if (b.dataset.filter) url.searchParams.set('type',b.dataset.filter);
    else url.searchParams.delete('type');
    history.pushState(null,'',url);
    selectType();
  });
  filters.hidden = false;
  selectType();
  window.addEventListener('popstate',selectType);
}

if (page === 'search' && window.portalIndex) {
  const field = $('#query');
  const form = field.form;
  const status = $('#message');
  const results = $('#results');
  const clear = form.querySelector('[type=reset]');
  const normalize = value => value.toLocaleLowerCase('ru').replace(/ё/g,'е').replace(/[^\p{L}\d]+/gu,' ').trim();
  const make = (tag,text) => {
    const element = document.createElement(tag);
    element.textContent = text;
    return element;
  };
  function render() {
    const query = new URL(location.href).searchParams.get('q');
    field.value = (query || '').slice(0,field.maxLength);
    clear.hidden = !field.value;
    results.replaceChildren();
    $('.hints').hidden = false;
    if (query === null) {
      status.textContent = '';
      return;
    }
    if (query.length > field.maxLength) {
      status.textContent = 'Запрос слишком длинный. Оставлены первые 160 знаков. Уточните запрос и нажмите «Найти».';
      return;
    }
    if (!normalize(query)) {
      status.textContent = 'Введите слово или название материала.';
      field.focus();
      return;
    }
    const words = [...new Set(normalize(query).split(' '))];
    const hits = [];
    for (const item of window.portalIndex) {
      const title = normalize(item.title);
      const full = normalize(item.title + ' ' + item.section + ' ' + item.text);
      if (!words.every(word => full.includes(word))) continue;
      const body = item.text.toLowerCase().replace(/ё/g,'е');
      const positions = words.map(word => body.indexOf(word)).filter(n => n >= 0);
      let start = positions.length ? Math.max(0,Math.min(...positions) - 48) : 0;
      if (start) start = body.lastIndexOf(' ',start) + 1;
      const summary = normalize(item.title + ' ' + item.section + ' ' + (item.summary || item.text));
      const snippet = words.every(word => summary.includes(word)) ? (item.summary || item.text) :
        (start ? '…' : '') + item.text.slice(start,start+210) + (body.length > start+210 ? '…' : '');
      hits.push({item,snippet,score:words.filter(word => title.includes(word)).length});
    }
    status.textContent = hits.length ? 'Найдено материалов — ' + hits.length :
      'Ничего не найдено. Проверьте написание или попробуйте другое слово.';
    $('.hints').hidden = !!hits.length;
    for (const {item,snippet} of hits.sort((a,b) => b.score-a.score)) {
      const hit = document.createElement('section');
      hit.className = 'hit';
      const label = make('span',item.section);
      label.className = 'tag';
      const heading = document.createElement('h2');
      const link = make('a',item.title);
      link.href = item.url;
      heading.append(link);
      hit.append(label,heading,make('p',snippet));
      results.append(hit);
    }
  }
  function change(value) {
    const url = new URL(location.href);
    url.search = '';
    if (value !== null) url.searchParams.set('q',value);
    if (url.href !== location.href) history.pushState(null,'',url);
    render();
  }
  form.hidden = false;
  field.oninput = () => clear.hidden = !field.value;
  form.onsubmit = e => { e.preventDefault(); change(field.value.trim()); };
  form.onreset = e => { e.preventDefault(); change(null); field.focus(); };
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape' || menu.open) return;
    e.preventDefault();
    if (field.value || location.search) form.reset();
    else if (document.referrer && new URL(document.referrer).origin === location.origin && history.length > 1) history.back();
    else location.href = 'index.html';
  });
  window.addEventListener('popstate',render);
  render();
  if (!location.search) field.focus({preventScroll:true});
}
