/* roobethub.com — motion + interactions */

// ===== conversion tracking =====
// Every affiliate click is an event, tagged with where on the page it came from,
// so GA4 can tell you which section actually drives sign-ups.
(function () {
  const ev = (name, params) => {
    if (window.gtag) window.gtag('event', name, params);
  };
  window.rrTrack = ev;

  // a readable name for the block the link sits in
  const whereFrom = (el) => {
    const sec = el.closest('[id]');
    if (sec && sec.id) return sec.id;
    const named = el.closest('.bn,.promo,.vip-band,.hero,.modal,.mega-menu,.menu,nav,footer,' +
      '.cta-banner,.pd-info,.banner,.card,.detail,.rwbar');
    if (!named) return 'page';
    return (named.className || named.tagName).toString().split(' ')[0].replace(/^\./, '') || 'page';
  };

  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href]');
    if (!a) return;
    const href = a.getAttribute('href') || '';
    const label = (a.textContent || '').trim().slice(0, 60);
    const from = whereFrom(a);

    if (/roobet\.com/i.test(href)) {
      const code = /ref=elite/i.test(href) ? 'ELITE' : (/ref=daily/i.test(href) ? 'DAILY' : 'none');
      ev('affiliate_click', { code: code, link_text: label, section: from, page_path: location.pathname });
      return;
    }
    const outbound = [
      [/t\.me\//i, 'telegram'], [/discord\.(gg|com)/i, 'discord'],
      [/kick\.com/i, 'kick'], [/youtube\.com|youtu\.be/i, 'youtube'],
      [/slotessentials\./i, 'slotessentials'], [/howtokyc\.com/i, 'kyc_guide'],
    ];
    for (const [re, name] of outbound) {
      if (re.test(href)) {
        ev('outbound_click', { destination: name, link_text: label, section: from, page_path: location.pathname });
        return;
      }
    }
  }, { capture: true });

  // on-site actions worth counting as micro-conversions
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-vt-open],[data-mc-open],#rf-enter,[data-mc-drop]');
    if (!b) return;
    const kind = b.hasAttribute('data-vt-open') ? 'vip_transfer_open'
      : b.hasAttribute('data-mc-open') ? 'merch_claim_open'
      : b.id === 'rf-enter' ? 'raffle_enter_click' : 'merch_upload_click';
    ev(kind, { page_path: location.pathname });
  }, { capture: true });
})();

(function () {
  const isHome = document.body.classList.contains('home');
  // sticky nav
  const nav = document.querySelector('nav');
  const onScroll = () => nav.classList.toggle('scrolled', window.scrollY > 24);
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // mobile menu — full-screen panel, locks the page behind it
  const burger = document.querySelector('.burger');
  const links = document.querySelector('.nav-links');
  const setMenu = (on) => {
    links.classList.toggle('open', on);
    document.body.classList.toggle('nav-lock', on);
    if (burger) burger.setAttribute('aria-expanded', on ? 'true' : 'false');
  };
  if (burger) burger.addEventListener('click', () => setMenu(!links.classList.contains('open')));
  if (links) links.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && links && links.classList.contains('open')) setMenu(false);
  });
  // reset when the viewport grows back past the mobile breakpoint
  const mq = window.matchMedia('(min-width:1025px)');
  const onMq = () => { if (mq.matches) setMenu(false); };
  mq.addEventListener ? mq.addEventListener('change', onMq) : mq.addListener(onMq);

  // rewards dropdown (desktop: click toggles as well as hover; mobile: always open)
  document.querySelectorAll('.dropdown > button').forEach(b => {
    b.addEventListener('click', () => {
      const open = b.parentElement.classList.toggle('open');
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
  document.addEventListener('click', e => {
    document.querySelectorAll('.dropdown.open').forEach(d => {
      if (!d.contains(e.target)) {
        d.classList.remove('open');
        const btn = d.querySelector('button');
        if (btn) btn.setAttribute('aria-expanded', 'false');
      }
    });
  });

  // scroll reveal
  if (isHome) {
    document.querySelectorAll('.rv').forEach(el => el.classList.add('on'));
  } else {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    document.querySelectorAll('.rv').forEach(el => io.observe(el));
  }

  // animated counters  <span data-count="100000" data-prefix="$">
  const fmt = n => n.toLocaleString('en-US');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cio = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      cio.unobserve(e.target);
      const el = e.target, target = +el.dataset.count,
        pre = el.dataset.prefix || '', suf = el.dataset.suffix || '',
        t0 = performance.now(), dur = isHome ? 950 : 1600;
      const tick = now => {
        const p = Math.min((now - t0) / dur, 1),
          ease = 1 - Math.pow(1 - p, 3);
        el.textContent = pre + fmt(Math.round(target * ease)) + suf;
        if (p < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    });
  }, { threshold: 0.4 });
  if (!reduceMotion) document.querySelectorAll('[data-count]').forEach(el => cio.observe(el));

  // milestone progress bars
  const mio = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      mio.unobserve(e.target);
      const bar = e.target.querySelector('.bar i');
      if (bar) setTimeout(() => bar.style.width = bar.dataset.w + '%', 150);
    });
  }, { threshold: 0.3 });
  document.querySelectorAll('.mile').forEach(el => mio.observe(el));

  // card tilt
  if (!isHome) {
    document.querySelectorAll('.card').forEach(card => {
      card.addEventListener('mousemove', ev => {
        const r = card.getBoundingClientRect(),
          x = (ev.clientX - r.left) / r.width - 0.5,
          y = (ev.clientY - r.top) / r.height - 0.5;
        card.style.transform = `translateY(-6px) rotateX(${-y * 4}deg) rotateY(${x * 4}deg)`;
      });
      card.addEventListener('mouseleave', () => card.style.transform = '');
    });
  }

  // countdown  <span data-deadline="monthly|weekly|daily">
  function next(kind) {
    const n = new Date();
    if (kind === 'daily') {
      const d = new Date(Date.UTC(n.getUTCFullYear(), n.getUTCMonth(), n.getUTCDate() + 1));
      return d;
    }
    if (kind === 'weekly') { // Sunday 00:00 UTC = Saturday 19:00 EST
      const d = new Date(Date.UTC(n.getUTCFullYear(), n.getUTCMonth(), n.getUTCDate()));
      d.setUTCDate(d.getUTCDate() + ((7 - d.getUTCDay()) % 7 || 7));
      while (d.getUTCDay() !== 0) d.setUTCDate(d.getUTCDate() + 1);
      return d;
    }
    if (kind === 'nextstream') {
      const nyNow = new Date(n.toLocaleString('en-US', { timeZone: 'America/New_York' }));
      const off = n - nyNow;                       // UTC minus NY wall clock
      const t = new Date(nyNow);
      t.setHours(14, 45, 0, 0);
      while (t <= nyNow || t.getDay() === 0) {     // Sunday off
        t.setDate(t.getDate() + 1);
        t.setHours(14, 45, 0, 0);
      }
      try {
        const cap = document.getElementById('sched-cap');
        if (cap) {
          const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
          const notes = { Tue: ' · Community Day', Sat: ' · Slot Tournament' };
          const d = days[t.getDay()];
          const today = nyNow.getDate() === t.getDate() ? 'Today' : (t.getDate() - nyNow.getDate() === 1 ? 'Tomorrow' : d);
          cap.textContent = today + ' · 2:45 PM EST' + (notes[d] || '');
          document.querySelectorAll('.day').forEach(el => {
            el.classList.toggle('next', el.dataset.day === d);
          });
        }
      } catch (e) {}
      return new Date(t.getTime() + off);
    }
    if (kind === 'period16') { // leaderboard period: 16th 00:00 UTC -> next 16th
      const t = Date.UTC(n.getUTCFullYear(), n.getUTCMonth(), 16);
      return new Date(n.getTime() < t ? t : Date.UTC(n.getUTCFullYear(), n.getUTCMonth() + 1, 16));
    }
    return new Date(Date.UTC(n.getUTCFullYear(), n.getUTCMonth() + 1, 1)); // monthly
  }
  // fixed-date countdowns, e.g. the promo deadline
  document.querySelectorAll('[data-deadline-iso]').forEach(el => {
    const target = new Date(el.dataset.deadlineIso).getTime();
    if (isNaN(target)) return;
    const upd = () => {
      let s = Math.max(0, (target - Date.now()) / 1000 | 0);
      const d = s / 86400 | 0; s %= 86400;
      const h = s / 3600 | 0; s %= 3600;
      const m = s / 60 | 0; s %= 60;
      el.textContent = d > 0 ? `${d}d ${h}h ${m}m` : `${h}h ${m}m ${s}s`;
    };
    upd(); setInterval(upd, 1000);
  });

  document.querySelectorAll('[data-deadline]').forEach(el => {
    const target = next(el.dataset.deadline);
    const upd = () => {
      let s = Math.max(0, (target - Date.now()) / 1000 | 0);
      const d = s / 86400 | 0; s %= 86400;
      const h = s / 3600 | 0; s %= 3600;
      const m = s / 60 | 0; s %= 60;
      el.textContent = `${d}d ${h}h ${m}m ${s}s`;
    };
    upd(); setInterval(upd, 1000);
  });
})();

// Load decorative walkthrough videos only when they are close to view. This keeps
// their poster and media requests out of the critical homepage load.
(function () {
  const videos = document.querySelectorAll('video[data-lazy-video]');
  if (!videos.length) return;
  const io = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      const video = entry.target;
      if (entry.isIntersecting) {
        if (!video.src) {
          if (video.dataset.poster) video.poster = video.dataset.poster;
          video.src = video.dataset.src;
          video.load();
        }
        video.play().catch(() => {});
      } else if (!video.paused) {
        video.pause();
      }
    });
  }, { rootMargin: '240px 0px', threshold: 0.01 });
  videos.forEach(video => io.observe(video));
})();

// point shop card flip
document.querySelectorAll('.flip').forEach(c => {
  c.addEventListener('click', e => {
    if (e.target.closest('a')) return;
    c.classList.toggle('flipped');
  });
});

// entry promo modal (once per session)
(function () {
  const m = document.getElementById('promo-modal');
  if (!m) return;
  try { if (sessionStorage.getItem('promoShown')) return; } catch (e) {}

  let done = false, engaged = false, lastY = 0, idle = null;
  const close = () => m.classList.remove('show');

  function teardown() {
    document.removeEventListener('mouseout', onLeave);
    window.removeEventListener('blur', onBlur);
    window.removeEventListener('scroll', onScroll);
    clearTimeout(idle);
  }
  const open = () => {
    if (done) return;
    done = true;
    try { sessionStorage.setItem('promoShown', '1'); } catch (e) {}
    m.classList.add('show');
    if (window.rrTrack) window.rrTrack('promo_modal_shown', { page_path: location.pathname });
    teardown();
  };

  // desktop: the pointer leaves through the top of the window
  function onLeave(e) { if (e.clientY <= 4 && !e.relatedTarget) open(); }
  // desktop fallback: they tab away after engaging
  function onBlur() { if (engaged) open(); }
  // mobile has no exit intent, so use engagement: a fast upward flick back toward
  // the top (reaching for Back), or a long dwell after reading a fair way down
  function onScroll() {
    const y = window.scrollY;
    const depth = (y + window.innerHeight) / document.documentElement.scrollHeight;
    if (depth > 0.45) engaged = true;
    if (engaged && y < lastY - 90 && y < 500) open();
    lastY = y;
    clearTimeout(idle);
    if (engaged) idle = setTimeout(open, 45000);
  }

  document.addEventListener('mouseout', onLeave);
  window.addEventListener('blur', onBlur);
  window.addEventListener('scroll', onScroll, { passive: true });

  m.querySelector('.modal-x').addEventListener('click', close);
  m.addEventListener('click', e => { if (e.target === m) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
})();

// ===== watch page: player docks to the top when you scroll past it =====
(function () {
  const frame = document.getElementById('stream-frame');
  if (!frame) return;

  // a spacer holds the layout open while the player is docked, so nothing jumps
  // stays in flow at zero height so it always reports where the player belongs
  const spacer = document.createElement('div');
  spacer.className = 'stream-spacer';
  frame.parentNode.insertBefore(spacer, frame);

  let docked = false, naturalH = 0;

  const dock = (on) => {
    if (on === docked) return;
    if (on) naturalH = frame.offsetHeight;
    docked = on;
    spacer.style.height = on ? naturalH + 'px' : '0px';
    frame.classList.toggle('is-docked', on);
    // let the fixed position apply before the slide-down transition starts
    if (on) requestAnimationFrame(() => frame.classList.add('dock-in'));
    else frame.classList.remove('dock-in');
  };

  // the iframe is never moved in the DOM — only restyled — so it never reloads
  const onScroll = () => {
    const top = spacer.getBoundingClientRect().top;
    const h = naturalH || frame.offsetHeight;
    if (!docked && top < -h * 0.6) dock(true);
    else if (docked && top > -24) dock(false);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();

  // control to jump back to the full-size player
  const x = document.createElement('button');
  x.type = 'button';
  x.className = 'dock-x';
  x.title = 'Back to the full player';
  x.innerHTML = '&#10530;';
  x.addEventListener('click', () => {
    dock(false);
    spacer.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  frame.appendChild(x);
})();

// ===== floating mini player — follows you off the watch page =====
(function () {
  const onWatch = !!document.getElementById('stream-frame');
  const KEY = 'rrMini';          // '1' once they've been on /watch this session
  const OFF = 'rrMiniClosed';    // set when they dismiss it
  const POS = 'rrMiniPos';

  const get = k => { try { return sessionStorage.getItem(k); } catch (e) { return null; } };
  const set = (k, v) => { try { sessionStorage.setItem(k, v); } catch (e) {} };

  // being on the watch page arms it for the rest of the session
  if (onWatch) { set(KEY, '1'); return; }
  if (get(KEY) !== '1' || get(OFF) === '1') return;


  let el = null;

  function build() {
    if (el) return;
    el = document.createElement('div');
    el.className = 'mini';
    el.innerHTML =
      '<div class="mini-bar">' +
        '<span class="mini-t"><span class="live-dot"></span>DailyGambling <i>muted</i></span>' +
        '<a class="mini-b mini-full" href="/watch" title="Back to the stream">&#10530;</a>' +
        '<button class="mini-b mini-x" type="button" title="Close">&times;</button>' +
      '</div>' +
      // no autoplay: the stream restarting with sound on every page load is horrible.
      // It loads paused and muted — one click inside plays it.
      '<div class="mini-v"><iframe src="https://player.kick.com/dailygambling?autoplay=false&muted=true" ' +
        'title="DailyGambling live stream" allowfullscreen ' +
        'allow="fullscreen; picture-in-picture; encrypted-media"></iframe></div>';
    document.body.appendChild(el);

    // restore position
    try {
      const p = JSON.parse(get(POS) || 'null');
      if (p && typeof p.x === 'number') place(p.x, p.y);
    } catch (e) {}

    el.querySelector('.mini-x').addEventListener('click', () => {
      set(OFF, '1');
      el.remove();
      el = null;
    });

    // drag by the title bar
    const bar = el.querySelector('.mini-bar');
    let sx = 0, sy = 0, ox = 0, oy = 0, moved = false;
    const down = (e) => {
      if (e.target.closest('.mini-b')) return;
      const t = e.touches ? e.touches[0] : e;
      const r = el.getBoundingClientRect();
      sx = t.clientX; sy = t.clientY; ox = r.left; oy = r.top; moved = false;
      document.addEventListener('mousemove', move);
      document.addEventListener('touchmove', move, { passive: false });
      document.addEventListener('mouseup', up);
      document.addEventListener('touchend', up);
      el.classList.add('is-drag');
    };
    const move = (e) => {
      const t = e.touches ? e.touches[0] : e;
      if (e.cancelable) e.preventDefault();
      moved = true;
      place(ox + (t.clientX - sx), oy + (t.clientY - sy));
    };
    const up = () => {
      document.removeEventListener('mousemove', move);
      document.removeEventListener('touchmove', move);
      document.removeEventListener('mouseup', up);
      document.removeEventListener('touchend', up);
      el.classList.remove('is-drag');
      if (moved) {
        const r = el.getBoundingClientRect();
        set(POS, JSON.stringify({ x: r.left, y: r.top }));
      }
    };
    bar.addEventListener('mousedown', down);
    bar.addEventListener('touchstart', down, { passive: true });
  }

  function place(x, y) {
    const r = el.getBoundingClientRect();
    const maxX = window.innerWidth - r.width - 8;
    const maxY = window.innerHeight - r.height - 8;
    el.style.left = Math.max(8, Math.min(x, maxX)) + 'px';
    el.style.top = Math.max(8, Math.min(y, maxY)) + 'px';
    el.style.right = 'auto';
    el.style.bottom = 'auto';
  }

  // only float it while the stream is actually live
  window.addEventListener('rrLiveData', (e) => {
    const live = e.detail && e.detail.live === true;
    if (live) { build(); requestAnimationFrame(() => el && el.classList.add('on')); }
    else if (el) { el.remove(); el = null; }
  });
})();

// ===== live content overrides from the admin panel =====
// The HTML already contains the build-time values, so this only *replaces* things
// the admin has changed. If the fetch fails, the page is still correct.
(function () {
  const needsPromo = document.querySelector('[data-promo-slot]');
  const needsTrans = document.getElementById('tr-stats');
  if (!needsPromo && !needsTrans) return;

  const esc = s => String(s == null ? '' : s)
    .replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  // admin text may contain <b> for emphasis; allow only that
  const light = s => esc(s).replace(/&lt;(\/?b)&gt;/g, '<$1>');

  const ladderHtml = (p) => {
    if (!p.ladder || !p.ladder.length) return '';
    const at = Math.max(0, Math.min(p.at | 0, p.ladder.length - 1));
    const pct = p.ladder.length < 2 ? 0 : Math.round(at / (p.ladder.length - 1) * 100);
    const steps = p.ladder.map((s, k) =>
      '<span class="pl-step' + (k <= at ? ' is-on' : '') + (k === at ? ' is-now' : '') +
      '"><i></i><b>' + esc(s) + '</b></span>').join('');
    return '<div class="pladder"><div class="pl-track"><i style="width:' + pct + '%"></i></div>' +
      '<div class="pl-steps">' + steps + '</div>' +
      (p.foot ? '<span class="pl-foot">' + esc(p.foot) + '</span>' : '') + '</div>';
  };

  fetch('/api/content')
    .then(r => (r.ok ? r.json() : null))
    .then(d => {
      if (!d) return;

      // ---- transparency figures ----
      const t = d.transparency;
      if (t && needsTrans) {
        const setTile = (sel, val) => {
          const el = document.querySelector(sel);
          if (el && val) el.textContent = val;
        };
        // the headline is a rolling counter driven by build.py; admin can't override it
        if (!document.getElementById('tr-given')) {
          setTile('.trh-v', t.given_away);
          setTile('.trh-n', t.given_away_note);
        }
        if (t.milestones_paid) {
          setTile('[data-tile="milestones"] .trs-v', t.milestones_paid);
          setTile('[data-tile="milestones"] .trs-n', t.milestones_note);
        }
        const merch = document.getElementById('tr-merch');
        if (merch && typeof t.merch_baseline === 'number') merch.dataset.base = t.merch_baseline;

        if (Array.isArray(t.payouts) && t.payouts.length) {
          const list = document.querySelector('.pay-list');
          if (list) {
            const ICON = { cash: 'coins', merch: 'shirt', spins: 'spin', bonus: 'star' };
            const COLOR = { cash: 'gold', merch: 'cyan', spins: 'green', bonus: 'violet' };
            list.innerHTML = t.payouts.map(([who, what, amt, when, kind]) =>
              '<div class="pay-row" data-c="' + (COLOR[kind] || 'gold') + '">' +
              '<span class="pay-ic" data-i="' + (ICON[kind] || 'coins') + '"></span>' +
              '<span class="pay-who">' + esc(who) + '</span>' +
              '<span class="pay-what">' + esc(what) + '</span>' +
              '<b class="pay-amt">' + esc(amt) + '</b>' +
              '<span class="pay-when">' + esc(when) + '</span></div>').join('');
            // reuse an icon already on the page rather than shipping a second copy of the set
            const src = {};
            document.querySelectorAll('.mega-item .mi svg').forEach(s => {
              const k = s.closest('.mega-item')?.getAttribute('href') || '';
              if (/leaderboard/.test(k)) src.coins = s.outerHTML;
              if (/merch/.test(k)) src.shirt = s.outerHTML;
              if (/free-spins/.test(k)) src.spin = s.outerHTML;
              if (/elite-points/.test(k)) src.star = s.outerHTML;
            });
            list.querySelectorAll('.pay-ic').forEach(el => {
              el.innerHTML = src[el.dataset.i] || src.coins || '';
            });
          }
        }
      }

      // ---- promotions ----
      const promos = d.promos;
      if (promos && needsPromo) {
        document.querySelectorAll('[data-promo-slot]').forEach(slot => {
          const kind = slot.getAttribute('data-promo-slot');
          const list = kind === 'past' ? promos.past : promos.active;
          if (!Array.isArray(list)) return;

          if (kind === 'past' || kind === 'active') {
            if (kind === 'active' && !list.length) return;  // keep the built empty state
            slot.innerHTML = list.map(p =>
              '<article class="promo' + (kind === 'past' ? ' is-expired' : '') + ' rv on" data-c="' + esc(p.c) + '">' +
              '<div class="pr-head"><span class="pr-ic"></span>' +
              (kind === 'past'
                ? '<span class="pr-badge is-done">&#10003; Paid out</span>'
                : '<span class="pr-badge is-live"><span class="live-dot"></span>Live now</span>') +
              '</div>' +
              '<p class="pr-prize">' + esc(p.prize) +
              (p.unit ? '<span class="pr-unit">' + esc(p.unit) + '</span>' : '') + '</p>' +
              '<h3>' + esc(p.title) + '</h3>' +
              '<ul class="pr-terms">' + (p.terms || []).map(x => '<li>' + light(x) + '</li>').join('') + '</ul>' +
              ladderHtml(p) +
              '<div class="pr-foot"><span class="pr-when">' + esc(p.window) + '</span></div>' +
              '</article>').join('');
          }
        });
      }
    })
    .catch(() => { /* built-in values stand */ });
})();

// ===== rolling "paid to players" counters ([data-roll]) =====
// base (tallied at `since`) + rate per month, advanced continuously.
(function () {
  const els = document.querySelectorAll('[data-roll]');
  if (!els.length) return;
  const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fmt = n => '$' + Math.floor(n).toLocaleString('en-US');
  els.forEach(el => {
    const base = parseFloat(el.dataset.base) || 0;
    const rate = parseFloat(el.dataset.rate) || 0;
    const since = Date.parse(el.dataset.since) || Date.now();
    const perMs = rate / (30.436875 * 86400000);       // average month length
    const now = () => base + Math.max(0, Date.now() - since) * perMs;
    const tick = () => { el.textContent = fmt(now()); setTimeout(tick, 1000); };
    if (reduce) return tick();
    // roll up from ~97% on first view, then keep climbing
    const start = now() * 0.97, dur = 1600, t0 = performance.now();
    (function intro(ts) {
      const p = Math.min(1, ((ts || t0) - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(start + (now() - start) * e);
      if (p < 1) requestAnimationFrame(intro); else tick();
    })(t0);
  });
})();

// ===== homepage hero: live top 3 (names only; prizes are fixed) =====
(function () {
  const slots = document.querySelectorAll('[data-hero-pod]');
  if (!slots.length) return;
  fetch('/api/leaderboard')
    .then(r => (r.ok ? r.json() : null))
    .then(d => {
      if (!d || !Array.isArray(d.entries)) return;
      d.entries.forEach(e => {
        const el = document.querySelector('[data-hero-pod="' + e.rank + '"]');
        if (el && e.username) el.textContent = e.username;
      });
    })
    .catch(() => { /* build-time snapshot stays */ });
})();

// ===== transparency report: live aggregate figures =====
(function () {
  const wrap = document.getElementById('tr-stats');
  if (!wrap) return;
  const $ = id => document.getElementById(id);
  const stamp = t => 'Shipped-claim count refreshed ' +
    new Date(t || Date.now()).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) +
    ' · headline total remains an estimate';

  // the tile is already rendered with the historical baseline; live claims add on top
  const el = $('tr-merch');
  const base = parseInt(el.dataset.base, 10) || 0;

  fetch('/api/stats')
    .then(r => (r.ok ? r.json() : null))
    .then(d => {
      if (!d) throw new Error('no data');
      const live = d.merchClaims ? (d.merchClaims.shipped || 0) : 0;
      el.textContent = String(base + live);
      $('tr-updated').textContent = stamp(d.generated);
    })
    .catch(() => {
      $('tr-updated').textContent = 'Live shipped-claim count is temporarily unavailable; the historical baseline is shown. The headline total remains an estimate.';
    });
})();

// ===== merch product page: gallery, pickers, claim =====
(function () {
  const gal = document.querySelector('[data-gallery]');
  const modal = document.getElementById('mc-modal');
  if (!gal && !modal) return;

  const state = { shirt: '', size: '', color: '' };

  // ---- gallery ----
  if (gal) {
    const main = gal.querySelector('.pg-img');
    const thumbs = [...gal.querySelectorAll('.pg-thumb')];
    const srcs = thumbs.map(t => t.dataset.src);
    let i = 0;
    if (srcs.length < 2) gal.querySelector('.pg-main').classList.add('pg-single');

    const show = (n) => {
      i = (n + srcs.length) % srcs.length;
      main.style.opacity = '0';
      setTimeout(() => { main.src = srcs[i]; main.style.opacity = '1'; }, 110);
      thumbs.forEach((t, k) => t.classList.toggle('is-on', k === i));
    };
    thumbs.forEach((t, k) => t.addEventListener('click', () => show(k)));
    const prev = gal.querySelector('.pg-prev'), next = gal.querySelector('.pg-next');
    if (prev) prev.addEventListener('click', () => show(i - 1));
    if (next) next.addEventListener('click', () => show(i + 1));

    const zoom = gal.querySelector('.pg-zoom');
    if (zoom) zoom.addEventListener('click', () => {
      const box = document.createElement('div');
      box.className = 'pg-box';
      box.innerHTML = '<img alt="">';
      box.querySelector('img').src = srcs[i];
      box.addEventListener('click', () => box.remove());
      document.addEventListener('keydown', function esc(e) {
        if (e.key === 'Escape') { box.remove(); document.removeEventListener('keydown', esc); }
      });
      document.body.appendChild(box);
    });
  }

  // ---- colorway + size pickers ----
  const pickOne = (sel, cls, onPick) => {
    const wrap = document.querySelector(sel);
    if (!wrap) return;
    const btns = [...wrap.querySelectorAll(cls)];
    btns.forEach(b => b.addEventListener('click', () => {
      btns.forEach(x => x.classList.toggle('is-on', x === b));
      onPick(b);
    }));
    const on = btns.find(b => b.classList.contains('is-on'));
    if (on) onPick(on);
  };
  const colorOut = document.querySelector('[data-color-out]');
  pickOne('[data-colorways]', '.pd-swatch', b => {
    state.color = b.dataset.name || '';
    if (colorOut) colorOut.textContent = state.color;
  });
  pickOne('[data-sizes]', '.pd-size', b => { state.size = b.textContent.trim(); });

  if (!modal) return;

  // ---- claim modal ----
  const form = document.getElementById('mc-form');
  const done = document.getElementById('mc-done');
  const errBox = document.getElementById('mc-err');
  const submit = document.getElementById('mc-submit');
  const shots = [];
  let pending = 0;

  const showErr = (m) => { errBox.textContent = m; errBox.hidden = !m; };

  const open = () => {
    document.getElementById('mc-shirt').textContent = state.shirt || '—';
    document.getElementById('mc-size').textContent = state.size || '—';
    document.getElementById('mc-color').textContent = state.color || '—';
    modal.hidden = false;
    document.body.classList.add('vt-lock');
    requestAnimationFrame(() => modal.classList.add('on'));
  };
  const close = () => {
    modal.classList.remove('on');
    document.body.classList.remove('vt-lock');
    setTimeout(() => { modal.hidden = true; }, 200);
  };
  document.querySelectorAll('[data-mc-open]').forEach(b => {
    b.addEventListener('click', () => { state.shirt = b.dataset.shirt || state.shirt; open(); });
  });
  modal.querySelectorAll('[data-mc-close]').forEach(b => b.addEventListener('click', close));
  modal.addEventListener('click', e => { if (e.target === modal) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !modal.hidden) close(); });

  const compress = (file) => new Promise((res, rej) => {
    const fr = new FileReader();
    fr.onerror = () => rej(new Error('could not read file'));
    fr.onload = () => {
      const im = new Image();
      im.onerror = () => rej(new Error('not a valid image'));
      im.onload = () => {
        const max = 1800, s = Math.min(1, max / Math.max(im.width, im.height));
        const w = Math.round(im.width * s), h = Math.round(im.height * s);
        const cv = document.createElement('canvas');
        cv.width = w; cv.height = h;
        const cx = cv.getContext('2d');
        cx.fillStyle = '#0a0f1f'; cx.fillRect(0, 0, w, h);
        cx.drawImage(im, 0, 0, w, h);
        res({ data: cv.toDataURL('image/jpeg', 0.84).split(',')[1], preview: cv.toDataURL('image/jpeg', 0.5) });
      };
      im.src = fr.result;
    };
    fr.readAsDataURL(file);
  });

  const strip = modal.querySelector('[data-mc-thumbs]');
  const addFile = async (file) => {
    if (!/^image\//.test(file.type)) return showErr('Only image files can be uploaded.');
    if (shots.length >= 4) return showErr('Four screenshots is plenty.');
    showErr('');
    const el = document.createElement('div');
    el.className = 'vt-thumb load';
    el.innerHTML = '<span class="sp">…</span>';
    strip.appendChild(el);
    const entry = { url: null };
    shots.push(entry);
    pending++; submit.disabled = true;
    try {
      const { data, preview } = await compress(file);
      const im = new Image(); im.src = preview; el.prepend(im);
      const r = await fetch('/api/vip-upload', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: file.name, data })
      });
      const d = await r.json();
      if (!r.ok || !d.url) throw new Error(d.error || 'upload failed');
      entry.url = d.url;
      el.classList.remove('load');
      el.querySelector('.sp').remove();
      const rm = document.createElement('button');
      rm.type = 'button'; rm.className = 'rm'; rm.innerHTML = '&times;';
      rm.addEventListener('click', () => {
        const k = shots.indexOf(entry); if (k > -1) shots.splice(k, 1);
        el.remove();
      });
      el.appendChild(rm);
    } catch (e) {
      el.classList.add('bad');
      const k = shots.indexOf(entry); if (k > -1) shots.splice(k, 1);
      setTimeout(() => el.remove(), 2000);
      showErr('That screenshot did not upload: ' + (e.message || e));
    } finally {
      pending--; if (pending <= 0) submit.disabled = false;
    }
  };

  const zone = modal.querySelector('[data-mc-drop]');
  const input = zone.querySelector('input[type="file"]');
  zone.addEventListener('click', () => input.click());
  zone.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.click(); }
  });
  input.addEventListener('change', () => { [...input.files].forEach(addFile); input.value = ''; });
  ['dragenter', 'dragover'].forEach(t => zone.addEventListener(t, e => { e.preventDefault(); zone.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => zone.addEventListener(t, e => { e.preventDefault(); zone.classList.remove('over'); }));
  zone.addEventListener('drop', e => [...(e.dataTransfer ? e.dataTransfer.files : [])].forEach(addFile));

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (pending > 0) return showErr('Hang on — your screenshot is still uploading.');
    const val = n => (form.elements[n] ? form.elements[n].value.trim() : '');
    const proof = shots.map(s => s.url).filter(Boolean);
    if (!val('roobet')) return showErr('Add your Roobet username.');
    if (!proof.length) return showErr('Upload a screenshot of the max win.');
    if (!val('discord') && !val('telegram')) return showErr('Add your Discord or Telegram so we can reach you.');
    if (!state.size) return showErr('Pick a size first.');
    showErr('');
    submit.disabled = true;
    const label = submit.textContent;
    submit.textContent = 'Submitting…';
    try {
      const r = await fetch('/api/merch-claim', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          shirt: state.shirt, size: state.size, color: state.color,
          roobet: val('roobet'), discord: val('discord'), telegram: val('telegram'),
          notes: val('notes'), website: val('website'), proof
        })
      });
      const d = await r.json();
      if (!r.ok || !d.ok) throw new Error(d.error || 'submission failed');
      document.getElementById('mc-ref').textContent = d.ref || d.id;
      form.hidden = true; done.hidden = false;
      if (window.gtag) window.gtag('event', 'merch_claim_submit');
    } catch (e2) {
      showErr(e2.message || String(e2));
      submit.disabled = false;
      submit.textContent = label;
    }
  });
})();

// ===== VIP transfer form =====
(function () {
  const modal = document.getElementById('vt-modal');
  if (!modal) return;

  const form = document.getElementById('vt-form');
  const done = document.getElementById('vt-done');
  const errBox = document.getElementById('vt-err');
  const submit = document.getElementById('vt-submit');
  const files = { proof: [], stats: [] };   // [{url, el}]
  let pending = 0;

  // ---- open / close ----
  const open = () => {
    modal.hidden = false;
    document.body.classList.add('vt-lock');
    requestAnimationFrame(() => modal.classList.add('on'));
    const f = modal.querySelector('input[name="roobet"]');
    if (f) setTimeout(() => f.focus(), 220);
  };
  const close = () => {
    modal.classList.remove('on');
    document.body.classList.remove('vt-lock');
    setTimeout(() => { modal.hidden = true; }, 200);
  };
  document.querySelectorAll('[data-vt-open]').forEach(b => b.addEventListener('click', open));
  modal.querySelectorAll('[data-vt-close]').forEach(b => b.addEventListener('click', close));
  modal.addEventListener('click', e => { if (e.target === modal) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !modal.hidden) close(); });
  if (location.hash === '#transfer') open();

  const showErr = (msg) => {
    errBox.textContent = msg;
    errBox.hidden = !msg;
    if (msg) errBox.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  };

  // ---- shrink images in the browser so uploads are fast and never hit the size cap ----
  const compress = (file) => new Promise((resolve, reject) => {
    const fr = new FileReader();
    fr.onerror = () => reject(new Error('could not read file'));
    fr.onload = () => {
      const img = new Image();
      img.onerror = () => reject(new Error('not a valid image'));
      img.onload = () => {
        const max = 1800;
        const scale = Math.min(1, max / Math.max(img.width, img.height));
        const w = Math.round(img.width * scale), h = Math.round(img.height * scale);
        const cv = document.createElement('canvas');
        cv.width = w; cv.height = h;
        const cx = cv.getContext('2d');
        cx.fillStyle = '#0a0f1f'; cx.fillRect(0, 0, w, h);
        cx.drawImage(img, 0, 0, w, h);
        resolve({ data: cv.toDataURL('image/jpeg', 0.84).split(',')[1], preview: cv.toDataURL('image/jpeg', 0.5) });
      };
      img.src = fr.result;
    };
    fr.readAsDataURL(file);
  });

  const addFile = async (kind, file) => {
    if (!/^image\//.test(file.type)) return showErr('Only image files can be uploaded.');
    if (files[kind].length >= 6) return showErr('Six screenshots per section is plenty.');
    if (file.size > 15 * 1024 * 1024) return showErr('That image is very large — please use one under 15MB.');
    showErr('');

    const thumbs = modal.querySelector('[data-vt-thumbs="' + kind + '"]');
    const el = document.createElement('div');
    el.className = 'vt-thumb load';
    el.innerHTML = '<span class="sp">…</span>';
    thumbs.appendChild(el);

    const entry = { url: null, el };
    files[kind].push(entry);
    pending++; submit.disabled = true;

    try {
      const { data, preview } = await compress(file);
      const im = new Image(); im.src = preview; el.prepend(im);
      const r = await fetch('/api/vip-upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: file.name, data })
      });
      const d = await r.json();
      if (!r.ok || !d.url) throw new Error(d.error || 'upload failed');
      entry.url = d.url;
      el.classList.remove('load');
      el.querySelector('.sp').remove();
      const rm = document.createElement('button');
      rm.type = 'button'; rm.className = 'rm'; rm.innerHTML = '&times;';
      rm.setAttribute('aria-label', 'Remove screenshot');
      rm.addEventListener('click', () => {
        files[kind] = files[kind].filter(x => x !== entry);
        el.remove();
      });
      el.appendChild(rm);
    } catch (e) {
      el.classList.add('bad');
      el.querySelector('.sp').textContent = '!';
      files[kind] = files[kind].filter(x => x !== entry);
      setTimeout(() => el.remove(), 2200);
      showErr('That screenshot did not upload: ' + (e.message || e));
    } finally {
      pending--;
      if (pending <= 0) submit.disabled = false;
    }
  };

  // ---- drop zones ----
  modal.querySelectorAll('[data-vt-drop]').forEach(zone => {
    const kind = zone.getAttribute('data-vt-drop');
    const input = zone.querySelector('input[type="file"]');
    zone.addEventListener('click', () => input.click());
    zone.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.click(); }
    });
    input.addEventListener('change', () => {
      [...input.files].forEach(f => addFile(kind, f));
      input.value = '';
    });
    ['dragenter', 'dragover'].forEach(t => zone.addEventListener(t, e => {
      e.preventDefault(); zone.classList.add('over');
    }));
    ['dragleave', 'drop'].forEach(t => zone.addEventListener(t, e => {
      e.preventDefault(); zone.classList.remove('over');
    }));
    zone.addEventListener('drop', e => {
      [...(e.dataTransfer ? e.dataTransfer.files : [])].forEach(f => addFile(kind, f));
    });
  });

  // ---- submit ----
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (pending > 0) return showErr('Hang on — your screenshots are still uploading.');

    const val = (n) => (form.elements[n] ? form.elements[n].value.trim() : '');
    const proof = files.proof.map(f => f.url).filter(Boolean);
    const stats = files.stats.map(f => f.url).filter(Boolean);

    if (!val('roobet')) return showErr('Add your Roobet username.');
    if (!val('prevCasino')) return showErr('Tell us which casino you are transferring from.');
    if (!proof.length) return showErr('Upload a screenshot of your Roobet account showing the DAILY or ELITE code.');
    if (!stats.length) return showErr('Upload your stats from the casino you are transferring from.');
    if (!val('discord') && !val('telegram')) return showErr('Add your Discord or Telegram so we can reach you.');
    showErr('');

    submit.disabled = true;
    const label = submit.textContent;
    submit.textContent = 'Submitting…';
    try {
      const r = await fetch('/api/vip-transfer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          roobet: val('roobet'), prevCasino: val('prevCasino'),
          discord: val('discord'), telegram: val('telegram'),
          notes: val('notes'), website: val('website'),
          proof, stats
        })
      });
      const d = await r.json();
      if (!r.ok || !d.ok) throw new Error(d.error || 'submission failed');
      document.getElementById('vt-ref').textContent = d.ref || d.id;
      form.hidden = true;
      done.hidden = false;
      if (window.gtag) window.gtag('event', 'vip_transfer_submit');
    } catch (e2) {
      showErr(e2.message || String(e2));
      submit.disabled = false;
      submit.textContent = label;
    }
  });
})();

// ===== live leaderboard =====
(function () {
  const tbl = document.getElementById('lb-table');
  if (!tbl) return;
  const body = document.getElementById('lb-body');
  const wrap = document.getElementById('lb-wrap');
  const btn = document.getElementById('lb-toggle');
  const search = document.getElementById('lb-search');
  const stamp = document.getElementById('lb-updated');
  const tiers = window.LB_TIERS || [];
  let rows = [];

  const usd = n => '$' + n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const esc = s => String(s).replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
  const tierOf = r => tiers.find(t => r >= t.from && r <= t.to) || { prize: '—', points: 0 };

  function paint(filter) {
    const q = (filter || '').trim().toLowerCase();
    const list = q ? rows.filter(e => e.username.toLowerCase().includes(q)) : rows;
    if (!list.length) {
      body.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:36px">' +
        (q ? 'No player matches “' + esc(filter) + '”. Usernames are masked — try the first 3 letters.' : 'Standings will appear here shortly.') + '</td></tr>';
      return;
    }
    body.innerHTML = list.map(e => {
      const t = tierOf(e.rank), spins = String(t.prize).indexOf('Spins') > -1;
      const medal = e.rank <= 3 ? ['🥇', '🥈', '🥉'][e.rank - 1] : e.rank;
      return '<tr class="' + (e.rank <= 3 ? 'lb-top' : '') + '">' +
        '<td>' + medal + '</td>' +
        '<td>' + esc(e.username) + '</td>' +
        '<td class="lb-wager">' + usd(e.wagered) + '</td>' +
        '<td class="' + (spins ? 'lb-spins' : 'gold-td') + '">' + t.prize + '</td>' +
        '<td class="col-pts">⭐ ' + t.points.toLocaleString('en-US') + '</td>' +
        '</tr>';
    }).join('');
    // searching always shows every match
    if (q) wrap.classList.add('open');
  }

  function render(entries, live, updated) {
    if (!entries || !entries.length) return false;
    rows = entries.slice().sort((a, b) => a.rank - b.rank);
    rows.slice(0, 3).forEach(e => {
      const el = document.querySelector('[data-pod="' + e.rank + '"]');
      if (el) el.innerHTML = '<b>' + esc(e.username) + '</b><br><span style="color:var(--muted);font-size:.85rem">' + usd(e.wagered) + ' wagered</span>';
    });
    paint(search ? search.value : '');
    if (stamp) {
      stamp.innerHTML = live
        ? '<span class="lb-dot"></span> Live · updated ' + new Date(updated || Date.now()).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' })
        : 'Showing last saved standings';
    }
    return true;
  }

  // live first — the snapshot is only a safety net
  fetch('/api/leaderboard')
    .then(r => (r.ok ? r.json() : null))
    .then(d => {
      if (!(d && d.entries && d.entries.length && render(d.entries, true, d.updated))) throw new Error('no live data');
    })
    .catch(() => { render(window.LB_DATA && window.LB_DATA.entries, false); });

  if (search) search.addEventListener('input', () => paint(search.value));

  btn.addEventListener('click', () => {
    const open = wrap.classList.toggle('open');
    btn.textContent = open ? 'Show Top 10 Only' : 'Show Full Top 100';
    if (!open) document.getElementById('standings').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
})();

// ===== live status: nav pill + toast + watch page =====
(function () {
  const pill = document.getElementById('live-pill');
  const status = document.getElementById('watch-status');
  const onWatch = !!document.getElementById('stream-frame');
  let toastShown = false;

  function showToast() {
    if (toastShown || onWatch || sessionStorage.getItem('liveToastClosed')) return;
    toastShown = true;
    const t = document.createElement('div');
    t.className = 'live-toast';
    t.innerHTML = '<span class="live-dot"></span>' +
      '<div><b>DailyGambling is LIVE</b>' +
      '<p>Watch on site &amp; earn ELITE Points for your watch time.</p></div>' +
      '<a class="btn btn-gold" href="/watch">Watch</a>' +
      '<button class="toast-x" aria-label="Dismiss">&times;</button>';
    document.body.appendChild(t);
    requestAnimationFrame(() => setTimeout(() => t.classList.add('show'), 50));
    t.querySelector('.toast-x').addEventListener('click', () => {
      t.classList.remove('show');
      sessionStorage.setItem('liveToastClosed', '1');
      setTimeout(() => t.remove(), 500);
    });
  }

  function apply(live, d) {
    if (pill) pill.classList.toggle('on', live === true);
    const badge = document.getElementById('badge-live');
    const vc = document.getElementById('badge-viewers');
    const st = document.getElementById('stream-title');
    if (badge) badge.classList.toggle('on', live === true);
    const chatLive = document.getElementById('chat-live');
    if (chatLive) chatLive.hidden = live !== true;
    if (vc) {
      const n = d && typeof d.viewers === 'number' ? d.viewers : null;
      if (live === true && n !== null) { vc.textContent = n.toLocaleString('en-US') + ' watching'; vc.hidden = false; }
      else vc.hidden = true;
    }
    if (st && live === true && d && d.title) st.textContent = d.title;
    if (status) {
      status.innerHTML = live === true
        ? '<span class="live-dot"></span> LIVE NOW'
        : (live === false ? '💤 Currently offline — replays and next stream on Kick' : '📺 Stream status unavailable');
      status.classList.toggle('is-live', live === true);
    }
    if (live === true) showToast();
    window.dispatchEvent(new CustomEvent('rrLiveData', { detail: d || { live: live } }));
  }

  function check() {
    fetch('/api/live')
      .then(r => (r.ok ? r.json() : null))
      .then(d => apply(d ? d.live : null, d))
      .catch(() => apply(null));
  }
  check();
  setTimeout(check, 8000);
  setInterval(check, 120000);
})();

// ===== live raffle widget (giveaways page) =====
(function () {
  const w = document.getElementById('raffle-widget');
  if (!w) return;
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[<>&"]/g, c => ({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]));

  function countdown(el, endsAt) {
    const upd = () => {
      let s = Math.max(0, (endsAt - Date.now()) / 1000 | 0);
      const d = s / 86400 | 0; s %= 86400;
      const h = s / 3600 | 0; s %= 3600;
      const m = s / 60 | 0;
      el.textContent = `${d}d ${h}h ${m}m`;
    };
    upd(); setInterval(upd, 30000);
  }

  function render(d) {
    const r = d && d.raffle;
    if (!r) {
      $('rf-title').textContent = 'No raffle live right now';
      $('rf-info').innerHTML = 'Next drop is never far away — follow the <a href="https://discord.gg/slotessentials" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">Discord</a> and watch <a href="https://kick.com/dailygambling" target="_blank" rel="noopener" style="color:var(--gold);font-weight:700">DailyGambling live</a> so you never miss one.';
      $('rf-actions').innerHTML = '';
      $('rf-meta').textContent = '';
      return;
    }
    // closed but not yet drawn — don't render an expired raffle as if it's live
    if (!r.drawn && Date.now() > r.endsAt) {
      $('rf-title').textContent = 'Entries are closed';
      $('rf-info').innerHTML = esc(r.title) + ' has ended &mdash; winners are being drawn and will be ' +
        'announced live on <a href="https://kick.com/dailygambling" target="_blank" rel="noopener" ' +
        'style="color:var(--gold);font-weight:700">stream</a>. The next raffle opens shortly.';
      $('rf-actions').innerHTML =
        '<a class="btn btn-gold" href="https://kick.com/dailygambling" target="_blank" rel="noopener">Watch the draw on Kick</a>' +
        '<a class="btn btn-ghost" href="https://discord.gg/dailygamba" target="_blank" rel="noopener">Get notified in Discord</a>';
      $('rf-meta').textContent = 'Free to enter · one entry per Kick account · active players only.';
      return;
    }
    if (r.drawn) {
      $('rf-title').textContent = `🏁 ${r.title} — Winners`;
      $('rf-info').innerHTML = (r.prize ? `<b style="color:var(--gold)">${esc(r.prize)}</b> — ` : '') + 'congratulations to:';
      $('rf-actions').innerHTML = r.winners.map(x => `<span class="btn btn-ghost" style="cursor:default">🎉 ${esc(x)}</span>`).join('');
      $('rf-meta').textContent = 'Winners are contacted by the VIP team. Next raffle soon!';
      return;
    }
    $('rf-title').textContent = `🎟️ ${r.title}`;
    $('rf-info').innerHTML = (r.prize ? `Prize: <b style="color:var(--gold)">${esc(r.prize)}</b><br>` : '') +
      `<span style="font-size:.95rem">Ends in <b style="color:var(--gold)" id="rf-cd">—</b> · <b>${d.count}</b> entries</span>`;
    countdown($('rf-cd'), r.endsAt);
    if (d.entered) {
      $('rf-actions').innerHTML = `<span class="btn btn-gold" style="cursor:default">✅ You're in, ${esc(d.me.username)} — good luck!</span>`;
      $('rf-meta').textContent = 'One entry per Kick account. Winners announced right here.';
    } else if (d.me) {
      $('rf-actions').innerHTML = `<button class="btn btn-gold btn-lg pulse" id="rf-enter">Enter Raffle — Free</button>`;
      $('rf-meta').textContent = `Signed in as ${d.me.username} via Kick.`;
      $('rf-enter').addEventListener('click', () => {
        fetch('/api/raffle', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'enter' }) })
          .then(r => r.json()).then(load);
      });
    } else {
      $('rf-actions').innerHTML = `<a class="btn btn-gold btn-lg pulse" href="/api/kick/login">Sign in with Kick to Enter</a>`;
      $('rf-meta').textContent = 'Free to enter · one entry per Kick account · active players only.';
    }
  }

  function load() {
    fetch('/api/raffle').then(r => r.ok ? r.json() : null).then(render)
      .catch(() => {
        $('rf-title').textContent = 'Raffle temporarily unavailable';
        $('rf-info').textContent = 'Check back shortly.';
      });
  }
  load();
})();

// ===== latest YouTube uploads =====
(function () {
  const grid = document.getElementById('yt-grid');
  if (!grid) return;
  const esc = s => String(s).replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
  const ago = iso => {
    const d = Math.floor((Date.now() - new Date(iso)) / 86400000);
    if (isNaN(d)) return '';
    return d <= 0 ? 'today' : d === 1 ? '1 day ago' : d < 30 ? d + ' days ago' : Math.floor(d / 30) + ' mo ago';
  };
  fetch('/api/youtube?limit=8')
    .then(r => (r.ok ? r.json() : null))
    .then(d => {
      if (!d || !d.videos || !d.videos.length) throw new Error('none');
      grid.innerHTML = d.videos.map((v, i) =>
        `<a class="vid-card" style="animation-delay:${i * 60}ms" href="${esc(v.url)}" target="_blank" rel="noopener">
           <div class="vid-thumb"><img src="${esc(v.thumbnail)}" alt="${esc(v.title)}" loading="lazy"></div>
           <div class="meta"><h3>${esc(v.title)}</h3><p class="sub">${ago(v.published)}${v.views ? ' · ' + v.views.toLocaleString('en-US') + ' views' : ''}</p></div>
         </a>`).join('');
    })
    .catch(() => {
      grid.innerHTML = '<a class="card" href="https://www.youtube.com/@dailygamba" target="_blank" rel="noopener" style="grid-column:1/-1;text-align:center"><div class="ic" style="margin:0 auto 12px">▶</div><h3>Watch on YouTube</h3><p>Head to the channel for the latest full sessions and bonus hunts.</p></a>';
    });
})();

// ===== watch page: live stats + honest session tracker =====
(function () {
  if (!document.getElementById('stream-frame')) return;
  const $ = id => document.getElementById(id);
  const RATE_PTS = 50, RATE_MIN = 15;          // 50 ELITE Points per 15 minutes
  let liveNow = false, startedAt = null, secs = 0;

  try { secs = parseInt(sessionStorage.getItem('watchSecs') || '0', 10) || 0; } catch (e) {}

  function paintSession() {
    const lLabel = $('er-l-label'), lFig = $('er-l-fig'), right = $('er-r'), bar = $('sess-barwrap');
    if (!lFig) return;
    const mins = Math.floor(secs / 60);
    const show = liveNow && secs > 0;
    if (right) right.hidden = !show;
    if (bar) bar.hidden = !show;
    if (!show) {
      if (lLabel) lLabel.textContent = 'Earn rate';
      lFig.innerHTML = '50<i>pts / 15 min</i>';
      return;
    }
    if (lLabel) lLabel.textContent = 'This session';
    lFig.innerHTML = mins + '<i>min</i>';
    $('sess-pts').textContent = (Math.floor(mins / RATE_MIN) * RATE_PTS).toLocaleString('en-US');
    const fill = $('sess-bar');
    if (fill) fill.style.width = (((mins % RATE_MIN) / RATE_MIN) * 100) + '%';
  }

  function paintUptime() {
    const el = $('ls-uptime');
    if (!el) return;
    if (!liveNow || !startedAt) { el.hidden = true; return; }
    let s = Math.max(0, Math.floor((Date.now() - startedAt) / 1000));
    const h = Math.floor(s / 3600); s %= 3600;
    const m = Math.floor(s / 60); s %= 60;
    el.querySelector('b').textContent = `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    el.hidden = false;
  }

  window.addEventListener('rrLiveData', e => {
    const d = e.detail || {};
    liveNow = d.live === true;
    startedAt = d.started ? new Date(d.started).getTime() : null;
    const w = $('ls-watching');
    if (w) {
      if (liveNow && typeof d.viewers === 'number') { w.querySelector('b').textContent = d.viewers.toLocaleString('en-US'); w.hidden = false; }
      else w.hidden = true;
    }
    paintUptime(); paintSession();
    try {
      const days = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
      const nyDay = days[new Date(new Date().toLocaleString('en-US',{timeZone:'America/New_York'})).getDay()];
      document.querySelectorAll('.day').forEach(el => el.classList.toggle('on', liveNow && el.dataset.day === nyDay));
    } catch (e) {}
  });

  setInterval(() => {
    if (!liveNow || document.hidden) return;
    secs += 1;
    try { sessionStorage.setItem('watchSecs', String(secs)); } catch (e) {}
    if (secs % 10 === 0) paintSession();
  }, 1000);
  setInterval(paintUptime, 1000);
})();

// ===== recent clips (Kick, falling back to YouTube) =====
(function () {
  const grid = document.getElementById('clip-grid');
  if (!grid) return;
  const esc = s => String(s).replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
  const dur = s => (typeof s === 'number' ? Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0') : null);
  const ago = iso => {
    const d = Math.floor((Date.now() - new Date(iso)) / 86400000);
    if (isNaN(d)) return '';
    return d <= 0 ? 'today' : d === 1 ? '1d' : d < 7 ? d + 'd' : d < 30 ? Math.floor(d / 7) + 'w' : Math.floor(d / 30) + 'mo';
  };
  fetch('/api/clips?limit=4')
    .then(r => (r.ok ? r.json() : null))
    .then(d => {
      if (!d || !d.clips || !d.clips.length) throw new Error('none');
      grid.innerHTML = d.clips.map((c, i) => {
        const meta = [c.views ? (c.views > 999 ? (c.views / 1000).toFixed(1) + 'K views' : c.views + ' views') : null,
                      c.created ? ago(c.created) : null].filter(Boolean).join(' · ');
        const d2 = dur(c.duration);
        return `<a class="vid-card" style="animation-delay:${i * 60}ms" href="${esc(c.url)}" target="_blank" rel="noopener">
          <div class="vid-thumb">${c.thumbnail ? `<img src="${esc(c.thumbnail)}" alt="${esc(c.title)}" loading="lazy">` : ''}
          ${d2 ? `<span class="vid-dur">${d2}</span>` : ''}</div>
          <div class="meta"><h3>${esc(c.title)}</h3>${meta ? `<p class="sub">${meta}</p>` : ''}</div></a>`;
      }).join('');
    })
    .catch(() => {
      grid.innerHTML = '<a class="card" href="https://kick.com/dailygambling/clips" target="_blank" rel="noopener" style="grid-column:1/-1;text-align:center"><div class="ic" style="margin:0 auto 12px">🎬</div><h3>Clips live on Kick</h3><p>Browse every max win, bonus buy and giveaway moment on the Kick channel.</p></a>';
    });
})();

// ===== click-to-copy codes ([data-copy]) =====
(function () {
  document.querySelectorAll('[data-copy]').forEach(el => {
    const status = document.createElement('span');
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    status.style.cssText = 'display:block;font-size:.85rem;line-height:1.5;margin-top:6px;color:var(--muted)';
    el.parentElement.insertAdjacentElement('beforeend', status);
    el.addEventListener('click', async () => {
      const code = el.dataset.copy;
      el.classList.remove('copied');
      try {
        if (!navigator.clipboard || !navigator.clipboard.writeText) throw new Error('Clipboard unavailable');
        await navigator.clipboard.writeText(code);
        el.classList.add('copied');
        status.textContent = 'Copied code ' + code + '.';
        setTimeout(() => el.classList.remove('copied'), 1400);
      } catch {
        status.textContent = 'Could not copy automatically. Enter code ' + code + ' manually.';
      }
    });
  });
})();

// ===== feature promo: day calendar (past / today) =====
(function () {
  const cal = document.querySelector('.pf-cal');
  if (!cal) return;
  const start = new Date(cal.dataset.start + 'T00:00:00');
  const days = parseInt(cal.dataset.days, 10) || 0;
  const now = new Date();
  const day = Math.floor((new Date(now.getFullYear(), now.getMonth(), now.getDate()) - start) / 86400000) + 1;
  cal.querySelectorAll('.pf-day').forEach(el => {
    const d = +el.dataset.d;
    if (d < day) el.classList.add('is-past');
    if (d === day) el.classList.add('is-today');
  });
  const n = cal.querySelector('.pf-cal-n');
  if (n) n.textContent = day < 1 ? 'Starts soon' : day > days ? 'Finished' : 'Day ' + day + ' of ' + days;
})();
