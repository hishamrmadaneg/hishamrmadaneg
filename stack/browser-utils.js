// Browser utilities — Hisham Ramadan
// Patterns used on Arabic RTL sites: lazy reveal, debounced search,
// EGP formatting, and a lightweight event bus. No dependencies.

/** Debounce: run fn only after `wait` ms of silence. */
export function debounce(fn, wait = 250) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}

/** Format Egyptian pounds with Arabic locale digits when requested. */
export function formatEGP(amount, { arabicDigits = false } = {}) {
  const locale = arabicDigits ? "ar-EG" : "en-EG";
  return new Intl.NumberFormat(locale, {
    style: "currency",
    currency: "EGP",
    maximumFractionDigits: 0,
  }).format(amount);
}

/** Reveal elements with .reveal as they enter the viewport (once). */
export function initReveal(selector = ".reveal") {
  const els = document.querySelectorAll(selector);
  if (!("IntersectionObserver" in window)) {
    els.forEach((el) => el.classList.add("in"));
    return;
  }
  const io = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      }
    },
    { threshold: 0.15, rootMargin: "0px 0px -40px 0px" }
  );
  els.forEach((el) => io.observe(el));
}

/** Tiny pub/sub for decoupled UI modules. */
export const bus = {
  _map: new Map(),
  on(event, handler) {
    if (!this._map.has(event)) this._map.set(event, new Set());
    this._map.get(event).add(handler);
    return () => this._map.get(event)?.delete(handler);
  },
  emit(event, payload) {
    this._map.get(event)?.forEach((h) => h(payload));
  },
};

/** Fetch JSON with timeout + one retry — flaky mobile networks in mind. */
export async function fetchJSON(url, { timeout = 8000, retries = 1 } = {}) {
  for (let attempt = 0; attempt <= retries; attempt++) {
    const ctrl = new AbortController();
    const id = setTimeout(() => ctrl.abort(), timeout);
    try {
      const res = await fetch(url, { signal: ctrl.signal });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      if (attempt === retries) throw err;
    } finally {
      clearTimeout(id);
    }
  }
}

/** Live search filter over a list of cards (title in data-title). */
export function initCardSearch(input, cards) {
  const apply = debounce((q) => {
    const needle = q.trim().toLowerCase();
    cards.forEach((card) => {
      const hit = card.dataset.title.toLowerCase().includes(needle);
      card.style.display = hit ? "" : "none";
    });
  }, 150);
  input.addEventListener("input", (e) => apply(e.target.value));
}

/** Countdown to a Cairo-time deadline, Arabic labels. */
export function countdown(deadlineISO, el) {
  const end = new Date(deadlineISO).getTime();
  const tick = () => {
    const diff = Math.max(0, end - Date.now());
    const d = Math.floor(diff / 86400000);
    const h = Math.floor((diff % 86400000) / 3600000);
    const m = Math.floor((diff % 3600000) / 60000);
    const s = Math.floor((diff % 60000) / 1000);
    el.textContent = `${d} يوم ${h} ساعة ${m} دقيقة ${s} ثانية`;
    if (diff > 0) requestAnimationFrame(() => setTimeout(tick, 250));
  };
  tick();
}

/** Copy text with fallback for older WebViews. */
export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand("copy");
    ta.remove();
    return ok;
  }
}
