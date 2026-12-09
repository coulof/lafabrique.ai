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

  // Lightbox: click a post image or diagram to view it full size (native <dialog>, no dependency)
  const zoomables = [...document.querySelectorAll('article img, .hero img, figure.diagram .dg svg')]
    .filter(el => !el.closest('a'));
  if (zoomables.length && typeof HTMLDialogElement === 'function') {
    let dlg;
    const build = () => {
      dlg = document.createElement('dialog');
      dlg.className = 'lb';
      dlg.setAttribute('aria-label', 'Enlarged image');
      dlg.innerHTML = '<button class="lb-x mk" type="button">Close</button><div class="lb-view"></div><p class="lb-cap mk"></p>';
      document.body.append(dlg);
      dlg.addEventListener('click', e => {
        if (e.target === dlg) dlg.close();
        else if (e.target.closest('.lb-x')) dlg.close();
        else if (e.target.matches('.lb-view img')) dlg.querySelector('.lb-view').classList.toggle('full');
      });
      dlg.addEventListener('close', () => { dlg.querySelector('.lb-view').replaceChildren(); });
    };
    const open = el => {
      if (el.tagName === 'IMG' && el.naturalWidth && el.naturalWidth < 120) return; // icons, badges
      if (!dlg) build();
      const view = dlg.querySelector('.lb-view');
      view.classList.remove('full');
      view.replaceChildren(el.cloneNode(true));
      const clone = view.firstChild;
      if (clone.tagName === 'IMG') { clone.removeAttribute('loading'); clone.removeAttribute('class'); }
      dlg.querySelector('.lb-cap').textContent = (el.closest('figure')?.querySelector('figcaption')?.textContent || el.getAttribute('alt') || '').replace(/^(Fig\. \d+|Film \d+)/, '$1 ').trim();
      dlg.showModal();
    };
    zoomables.forEach(el => {
      el.classList.add('zoomable');
      el.addEventListener('click', () => open(el));
      if (el.tagName === 'svg') {
        // a diagram holds its own text, so it cannot be labelled as a button: keyboard users get a real one,
        // visible only while it has focus
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'zoombtn mk'; b.textContent = 'Enlarge diagram';
        b.addEventListener('click', () => open(el));
        el.closest('.dg').after(b);
      } else {
        el.setAttribute('tabindex', '0');
        el.setAttribute('role', 'button');
        el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(el); } });
      }
    });
  }

  // story charts: complete without script; with it, parts appear once the figure scrolls into view
  const stories = document.querySelectorAll('figure.diagram svg.lf-play');
  if (stories.length && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const countUp = (el, delay) => {
      const to = Number(el.dataset.count), digits = Number(el.dataset.decimals || 0), suffix = el.dataset.suffix || '';
      const show = v => (el.textContent = v.toFixed(digits) + suffix);
      let start;
      const tick = now => {
        start ??= now + delay;
        const t = Math.min(Math.max((now - start) / 700, 0), 1);
        show(to * (1 - (1 - t) ** 3));
        if (t < 1) requestAnimationFrame(tick);
      };
      show(0);
      requestAnimationFrame(tick);
    };
    const seen = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      seen.unobserve(e.target);
      const svg = e.target.querySelector('svg.lf-play');
      svg.classList.add('play');
      svg.querySelectorAll('[data-count]').forEach(el => {
        const i = Number(el.closest('.st')?.style.getPropertyValue('--i') || 0);
        countUp(el, i * 220);
      });
    }), { threshold: 0.4 });
    stories.forEach(svg => { svg.classList.add('armed'); seen.observe(svg.closest('.dg')); });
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
