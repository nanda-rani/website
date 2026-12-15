'use strict';
// Native details work even when JavaScript is unavailable. Enhance with clipboard copy.
document.querySelectorAll('.copy-button').forEach(button => {
  button.hidden = false;
  button.addEventListener('click', async () => {
    const body = button.closest('.citation-body');
    const pre = body.querySelector('pre');
    const status = body.querySelector('.copy-status');
    try {
      await navigator.clipboard.writeText(pre.textContent);
      status.textContent = 'Copied.';
    } catch (error) {
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(pre);
      selection.removeAllRanges(); selection.addRange(range);
      status.textContent = 'Citation selected. Use your keyboard to copy.';
    }
  });
});
// Preserve bookmarks to original single-page section URLs.
const legacy = Object.freeze({patents:'publications.html#patents',publications:'publications.html',teaching:'teaching.html',presentation:'activities.html#talks',talks:'activities.html#talks',awards:'activities.html#awards',volunteer:'activities.html#volunteer','peer-review':'activities.html#peer-review',review:'activities.html#peer-review'});
function followLegacyAnchor() {
  if (!document.querySelector('main.home')) return;
  const key = location.hash.slice(1);
  if (Object.prototype.hasOwnProperty.call(legacy,key)) location.replace(legacy[key]);
}
followLegacyAnchor(); window.addEventListener('hashchange',followLegacyAnchor);

// Unified publication browser: all records exist in the static HTML.
const pubList = document.getElementById('publication-list');
if (pubList) {
  const controls = document.getElementById('publication-controls');
  const buttons = Array.from(controls.querySelectorAll('[data-kind]'));
  const search = document.getElementById('pub-search');
  const year = document.getElementById('pub-year');
  const more = document.getElementById('pub-more');
  const count = document.getElementById('pub-count');
  const empty = document.getElementById('pub-empty');
  const records = Array.from(pubList.querySelectorAll('article.publication'));
  const batch = 10;
  let kind = 'all', limit = batch;
  const indexed = records.map(el => ({el, text: Array.from(el.querySelectorAll('.pub-heading,.authors,.pub-venue')).map(n=>n.textContent).join(' ').toLowerCase()}));
  function update() {
    const query = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const matched = indexed.filter(({el,text}) => (kind==='all'||el.dataset.kind===kind) && (year.value==='all'||el.dataset.year===year.value) && query.every(word=>text.includes(word)));
    const visible = new Set(matched.slice(0,limit).map(x=>x.el));
    records.forEach(el=>{el.hidden=!visible.has(el);});
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.kind===kind)));
    count.textContent=`Showing ${Math.min(limit,matched.length)} of ${matched.length} publications`;
    empty.hidden=matched.length!==0;
    more.hidden=limit>=matched.length;
  }
  function reset() {limit=batch;update();}
  buttons.forEach(b=>b.addEventListener('click',()=>{kind=b.dataset.kind;reset();}));
  search.addEventListener('input',reset);year.addEventListener('change',reset);
  more.addEventListener('click',()=>{const old=records.filter(el=>!el.hidden).length;limit+=batch;update();const next=records.filter(el=>!el.hidden)[old];if(next){next.tabIndex=-1;next.focus({preventScroll:true});next.scrollIntoView({block:'nearest'});}});
  function revealAnchor() {
    const id=location.hash.slice(1);
    const target=records.find(el=>el.id===id);
    const oldKinds={journals:'journal',conferences:'conference',preprints:'preprint',chapters:'chapter'};
    if(target||Object.prototype.hasOwnProperty.call(oldKinds,id)){
      kind=target?'all':oldKinds[id];search.value='';year.value='all';limit=target?Math.max(batch,records.indexOf(target)+1):batch;update();
      (target||document.getElementById('papers')).scrollIntoView();
    }
  }
  controls.hidden=false;update();revealAnchor();window.addEventListener('hashchange',revealAnchor);
}

// Independently scrollable records, with a full-list escape hatch for touch and keyboard users.
document.querySelectorAll('.record-panel').forEach(panel => {
  const region = panel.querySelector('.record-scroll');
  const controls = panel.querySelector('.record-panel-controls');
  const toggle = panel.querySelector('.record-expand');
  const hint = panel.querySelector('.scroll-hint');
  function updatePanel() {
    const expanded = panel.classList.contains('is-expanded');
    const overflow = region.scrollHeight > region.clientHeight + 1;
    controls.hidden = !expanded && !overflow;
    region.tabIndex = overflow && !expanded ? 0 : -1;
    hint.textContent = region.scrollTop + region.clientHeight >= region.scrollHeight - 2 ? 'End of list' : 'Scroll to see more';
    toggle.setAttribute('aria-expanded', String(expanded));
    toggle.textContent = expanded ? 'Return to compact list' : 'Show full list';
  }
  toggle.addEventListener('click', () => {
    const expanded = panel.classList.toggle('is-expanded');
    if (!expanded) region.scrollTop = 0;
    updatePanel();
  });
  region.addEventListener('scroll', updatePanel, {passive:true});
  window.addEventListener('resize', updatePanel);
  if ('ResizeObserver' in window) new ResizeObserver(updatePanel).observe(region);
  updatePanel();
});
