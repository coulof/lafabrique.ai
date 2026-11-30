(() => {
  // "/" focuses the Find field
  const q = document.getElementById('q');
  document.addEventListener('keydown', e => {
    if (e.key === '/' && q && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); }
  });

  // Find: Pagefind, loaded on first focus
  const box = document.getElementById('results');
  if (q && box) {
    let pf = null, tick = 0;
    const esc = t => String(t).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const load = async () => { if (!pf) { try { pf = await import('/pagefind/pagefind.js'); } catch (e) { pf = false; } } return pf; };
    const close = () => { box.hidden = true; box.innerHTML = ''; };
    q.addEventListener('focus', load, { once: true });
    q.addEventListener('input', async () => {
      const term = q.value.trim(), mine = ++tick;
      if (!term) return close();
      const api = await load();
      if (mine !== tick) return;
      box.hidden = false;
      if (!api) { box.innerHTML = '<p class="mk">Search is built with the site. Run <code>task build</code> and serve public/.</p>'; return; }
      const found = await api.search(term);
      const rows = await Promise.all(found.results.slice(0, 8).map(r => r.data()));
      if (mine !== tick) return;
      box.innerHTML = rows.length
        ? rows.map(d => `<a href="${esc(d.url)}"><b>${esc(d.meta.title || d.url)}</b><small class="mk">${d.excerpt}</small></a>`).join('')
        : '<p class="mk">Nothing in the range matches. Try harvester, csi or gpu.</p>';
    });
    q.addEventListener('keydown', e => {
      if (e.key === 'Escape') { close(); q.blur(); }
      if (e.key === 'Enter') { const a = box.querySelector('a'); if (a) location.href = a.href; }
    });
    document.addEventListener('click', e => { if (!e.target.closest('.find')) close(); });
  }

  // copy buttons
  document.querySelectorAll('.copy').forEach(b => b.addEventListener('click', async () => {
    const t = b.closest('.code').querySelector('pre').innerText;
    try { await navigator.clipboard.writeText(t); b.textContent = 'Copied'; } catch (e) { b.textContent = 'Select and copy'; }
    setTimeout(() => (b.textContent = 'Copy'), 1600);
  }));

  // contents rail: active section, mobile toggle
  const links = [...document.querySelectorAll('.toc a')];
  const heads = links.map(a => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  if (heads.length && 'IntersectionObserver' in window) {
    const spy = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
    }), { rootMargin: '0px 0px -70% 0px' });
    heads.forEach(h => spy.observe(h));
  }
  const tg = document.querySelector('.railtoggle');
  if (tg) tg.addEventListener('click', () => {
    const open = tg.closest('.rail').classList.toggle('open');
    tg.setAttribute('aria-expanded', open);
  });
})();
