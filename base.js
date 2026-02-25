(function () {
  // Year in footer
  const yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = new Date().getFullYear();

  // --- Active nav item highlight ---
  function normalizeHref(href) {
    try {
      const u = new URL(href, window.location.href);
      const file = (u.pathname.split('/').pop() || 'index.html');
      return file + (u.hash || '');
    } catch {
      return href;
    }
  }

  function computeActiveTarget() {
    const file = (window.location.pathname.split('/').pop() || 'index.html');

    // Index sections
    if (file === '' || file === 'index.html') {
      const h = window.location.hash || '';
      if (h === '#about' || h === '#research' || h === '#team') return 'index.html' + h;
      return 'index.html';
    }

    // Research line pages should highlight Research
    if (file.startsWith('research-')) return 'index.html#research';

    return file;
  }

  function setActiveNav() {
    const target = computeActiveTarget();
    const links = document.querySelectorAll('nav a');
    links.forEach(a => a.classList.remove('nav-active'));

    // Prefer exact match on file+hash if possible
    const normalizedTarget = normalizeHref(target);

    for (const a of links) {
      const n = normalizeHref(a.getAttribute('href') || '');
      if (n === normalizedTarget) {
        a.classList.add('nav-active');
        return;
      }
    }

    // Fallback: match only by filename
    const targetFile = normalizedTarget.split('#')[0];
    for (const a of links) {
      const n = normalizeHref(a.getAttribute('href') || '');
      if (n.split('#')[0] === targetFile && targetFile !== 'index.html') {
        a.classList.add('nav-active');
        return;
      }
    }
  }

  setActiveNav();
  window.addEventListener('hashchange', setActiveNav);

  // --- Language persistence across pages (checkbox + localStorage) ---
  const langSwitch = document.getElementById('lang-switch');
  const saved = localStorage.getItem('gia_lang'); // 'pt' or 'en'
  if (langSwitch && saved === 'en') langSwitch.checked = true;

  const getLang = () => (langSwitch ? (langSwitch.checked ? 'en' : 'pt') : ((localStorage.getItem('gia_lang') === 'en') ? 'en' : 'pt'));

  function emitLang() {
    // Let page-specific scripts re-render on language changes
    const lang = getLang();
    document.documentElement.lang = lang === 'en' ? 'en' : 'pt-BR';
    window.dispatchEvent(new CustomEvent('gia:lang', { detail: { lang: lang } }));
  }

  // Emit current language on load
  emitLang();

  if (langSwitch) {
    langSwitch.addEventListener('change', () => {
      localStorage.setItem('gia_lang', getLang());
      emitLang();
    });
  }
  // --- Scroll Reveal Animation ---
  const observerOptions = {
    root: null,
    rootMargin: '0px',
    threshold: 0.1
  };

  const observer = new IntersectionObserver((entries, observer) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target); // Only animate once
      }
    });
  }, observerOptions);

  function observeElements() {
    const elements = document.querySelectorAll('.reveal');
    elements.forEach(el => observer.observe(el));
  }

  // Run on load
  document.addEventListener('DOMContentLoaded', observeElements);
  // Also expose for dynamic content to call
  // also expose for dynamic content to call
  window.initScrollReveal = observeElements;


  // --- Stats Counter Animation ---
  function animateStats() {
    const stats = document.querySelectorAll('.stat-number');
    stats.forEach(counter => {
      const target = +counter.getAttribute('data-target');
      const duration = 2000; // 2 seconds
      const increment = target / (duration / 16); // 60fps

      let current = 0;
      const update = () => {
        current += increment;
        if (current < target) {
          counter.textContent = Math.ceil(current);
          requestAnimationFrame(update);
        } else {
          counter.textContent = target;
        }
      };
      update();
    });
  }

  // Trigger stats when they appear
  const statsSection = document.querySelector('.stats-bar');
  if (statsSection) {
    const statsObserver = new IntersectionObserver((entries) => {
      if (entries[0].isIntersecting) {
        animateStats();
        statsObserver.disconnect();
      }
    });
    statsObserver.observe(statsSection);
  }

})();
