// Exchange rates (cached for offline use) and mental-maths quick tips.

const KEY = 'ec.rates';
const MAX_AGE_MS = 6 * 60 * 60 * 1000; // refresh when older than 6 hours

// Rates are stored as "units of currency per 1 SGD".
export function cachedRates() {
  try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; }
}

async function getJson(url) {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), 8000);
  try {
    const r = await fetch(url, { signal: ctl.signal, cache: 'no-store' });
    if (!r.ok) throw new Error(`${r.status} ${url}`);
    return await r.json();
  } finally { clearTimeout(t); }
}

// ECB rates (via Frankfurter) are the primary source; open.er-api.com fills in
// currencies the ECB does not publish (e.g. TWD, VND, AED).
export async function loadRates({ force = false } = {}) {
  const cached = cachedRates();
  if (!force && cached && Date.now() - cached.fetchedAt < MAX_AGE_MS) return { ...cached, status: 'cached' };

  const [ecb, er] = await Promise.allSettled([
    getJson('https://api.frankfurter.dev/v1/latest?base=SGD'),   // the old .app address blocks browser requests
    getJson('https://open.er-api.com/v6/latest/SGD'),
  ]);
  const rates = { SGD: 1 }, src = { SGD: 'ECB' };
  let ecbDate = null, erDate = null;
  if (er.status === 'fulfilled' && er.value.result === 'success') {
    for (const [c, v] of Object.entries(er.value.rates)) { rates[c] = v; src[c] = 'ER'; }
    erDate = new Date(er.value.time_last_update_unix * 1000).toISOString().slice(0, 10);
  }
  if (ecb.status === 'fulfilled' && ecb.value.rates) {
    for (const [c, v] of Object.entries(ecb.value.rates)) { rates[c] = v; src[c] = 'ECB'; }
    ecbDate = ecb.value.date;
    src.SGD = 'ECB';   // the base currency: open.er-api.com lists it too
  }
  if (Object.keys(rates).length < 2) {
    if (cached) return { ...cached, status: 'offline' };
    throw new Error('No exchange rates yet: connect to the internet once.');
  }
  const data = { rates, src, ecbDate, erDate, fetchedAt: Date.now() };
  localStorage.setItem(KEY, JSON.stringify(data));
  return { ...data, status: 'fresh' };
}

// ---------- Quick tips ----------
const WORDS = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'];
const shiftText = (s) => s < 0
  ? `drop ${WORDS[-s]} zero${s < -1 ? 's' : ''} (÷ ${(10 ** -s).toLocaleString('en')})`
  : `add ${WORDS[s]} zero${s > 1 ? 's' : ''} (× ${(10 ** s).toLocaleString('en')})`;
const clean = (x) => String(Number(x.toPrecision(4)));

// Find a simple rule whose factor f is close to r (multiply amount by r).
// Simpler rules win unless a harder rule is clearly more accurate.
export function quickTip(r) {
  const cands = [];
  for (let e = -8; e <= 8; e++) {
    const p = 10 ** e;
    for (let i = 10; i <= 99; i++) {          // × m, m = 1.0 … 9.9
      const m = i / 10, f = m * p;
      const score = i === 10 ? 0.5 : i % 10 === 0 ? 1 : 2;
      cands.push({ kind: 'mul', f, score });
    }
    for (let n = 2; n <= 20; n++) {           // ÷ n
      if (n === 10) continue;
      cands.push({ kind: 'div', n, e, f: p / n, score: n <= 12 ? 1.5 : 2.5 });
    }
  }
  let best = null;
  for (const c of cands) {
    c.err = c.f / r - 1;
    c.cost = c.score + 0.5 * Math.abs(c.err * 100);
    if (!best || c.cost < best.cost) best = c;
  }

  let steps;
  if (best.kind === 'div') {
    steps = [best.e !== 0 && shiftText(best.e), `÷ ${best.n}`];
  } else {
    // Smallest shift that leaves a multiplier between 0.1 and 10.
    let s = 0;
    while (best.f / 10 ** s >= 10) s++;
    while (best.f / 10 ** s < 0.1) s--;
    const c = clean(best.f / 10 ** s);
    steps = [s !== 0 && shiftText(s), c !== '1' && `× ${c}`];
  }
  return { f: best.f, err: best.err, text: steps.filter(Boolean).join(', then ') };
}

export function errText(err) {
  const pct = Math.abs(err * 100);
  if (pct < 0.1) return 'practically exact';
  return `about ${pct.toFixed(1)}% ${err < 0 ? 'low' : 'high'}`;
}

// A round example amount whose converted value is about 100.
export const exampleAmount = (r) => 10 ** Math.round(Math.log10(100 / r));

const SYMBOLS = {
  SGD: 'S$', USD: 'US$', JPY: '¥', HKD: 'HK$', CNY: 'CN¥', EUR: '€', GBP: '£', AUD: 'A$',
  NZD: 'NZ$', CAD: 'C$', MYR: 'RM', THB: '฿', KRW: '₩', TWD: 'NT$', INR: '₹', IDR: 'Rp',
  PHP: '₱', VND: '₫', CHF: 'CHF ',
};
export const sym = (c) => SYMBOLS[c] ?? c + ' ';

const names = typeof Intl.DisplayNames === 'function' ? new Intl.DisplayNames(['en'], { type: 'currency' }) : null;
export const currencyName = (c) => { try { return names?.of(c) ?? c; } catch { return c; } };
export function stdDigits(c) {
  try { return new Intl.NumberFormat('en', { style: 'currency', currency: c }).resolvedOptions().maximumFractionDigits; }
  catch { return 2; }
}
