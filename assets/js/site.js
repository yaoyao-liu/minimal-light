(() => {
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- theme toggle ---- */
  document.querySelectorAll('.theme-toggle').forEach(btn => btn.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch (e) {}
  }));

  /* ---- nav shadow ---- */
  const nav = document.querySelector('.nav');
  const onScroll = () => nav && nav.classList.toggle('scrolled', scrollY > 8);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---- scroll reveal ---- */
  const revealEls = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduced) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { threshold: .12 });
    revealEls.forEach((el, i) => { el.style.setProperty('--d', (i % 4) * 0.06 + 's'); io.observe(el); });
  } else revealEls.forEach(el => el.classList.add('in'));

  /* ---- scroll spy ---- */
  const links = [...document.querySelectorAll('.nav ul a[href^="#"]')];
  if (links.length && 'IntersectionObserver' in window) {
    const map = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
    const spy = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { links.forEach(l => l.classList.remove('active')); map.get(e.target.id)?.classList.add('active'); }
    }), { rootMargin: '-45% 0px -50% 0px' });
    map.forEach((_, id) => { const s = document.getElementById(id); s && spy.observe(s); });
  }

  /* ---- spotlight on research cards ---- */
  document.querySelectorAll('.card').forEach(c => c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }));

  /* ---- publication filters ---- */
  const filters = document.querySelectorAll('.filters button');
  filters.forEach(b => b.addEventListener('click', () => {
    filters.forEach(x => x.setAttribute('aria-pressed', x === b));
    const f = b.dataset.filter;
    document.querySelectorAll('.pub').forEach(p => { p.hidden = !(f === 'all' || p.dataset.type === f); });
  }));

  /* ---- news expand ---- */
  const more = document.querySelector('.more-btn');
  if (more) more.addEventListener('click', () => {
    const list = document.querySelector('.news');
    const collapsed = list.classList.toggle('collapsed');
    more.textContent = collapsed ? 'Show all news' : 'Show less';
  });


  /* ---- play demo videos only while visible ---- */
  const vids = document.querySelectorAll('video[data-inview]');
  if (vids.length && 'IntersectionObserver' in window && !reduced) {
    const vio = new IntersectionObserver(es => es.forEach(e => {
      const v = e.target;
      if (e.isIntersecting) v.play().catch(() => {}); else v.pause();
    }), { threshold: .4 });
    vids.forEach(v => vio.observe(v));
  }

  /* ---- bibtex copy ---- */
  const copy = document.querySelector('.bib button');
  if (copy) copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(document.querySelector('.bib pre').innerText); copy.textContent = 'Copied ✓'; }
    catch (e) { copy.textContent = 'Press Ctrl+C'; }
    setTimeout(() => (copy.textContent = 'Copy'), 1600);
  });
})();
