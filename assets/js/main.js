(() => {
  // "/" focuses the Find field
  const q = document.getElementById('q');
  document.addEventListener('keydown', e => {
    if (e.key === '/' && q && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); }
  });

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
