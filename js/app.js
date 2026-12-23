import { Q, fmt, evaluate } from './exact.js';
import { singaporeLine } from './clock.js';
import { CATEGORIES, convert } from './units.js';
import { loadRates, cachedRates, quickTip, errText, exampleAmount, sym, currencyName, stdDigits } from './currency.js';

export const VERSION = '1.2.0';
const $ = (id) => document.getElementById(id);

// ---------- Saved state ----------
const DEFAULTS = {
  screen: 'calc', dp: 2, clock24: false, calcFx: true,
  expr: '', justEvaluated: false,
  unitCat: 'length', unitFrom: 'm', unitValue: '1',
  fxFrom: 'JPY', fxTo: 'SGD', fxAmount: '1000', fxRecent: ['JPY', 'HKD', 'USD', 'MYR', 'CNY', 'EUR'],
};
const state = { ...DEFAULTS, ...JSON.parse(localStorage.getItem('ec.state') || '{}') };
let history = JSON.parse(localStorage.getItem('ec.history') || '[]');
const save = () => localStorage.setItem('ec.state', JSON.stringify(state));
const saveHistory = () => localStorage.setItem('ec.history', JSON.stringify(history.slice(0, 100)));
// Round to the chosen decimal places, but never show a non-zero value as 0:
// tiny values get 3 significant figures instead (e.g. 1 m² = 0.000247 acres).
function num(q, opts, maxDp = state.dp) {
  q = Q.from(q);
  let s = fmt(q, maxDp, opts);
  if (!q.isZero() && /^-?0(\.0*)?$/.test(s)) {
    let dp = maxDp;
    while (/^-?0(\.0*)?$/.test(fmt(q, dp, { group: false })) && dp < 30) dp++;
    s = fmt(q, dp + 2, opts);
  }
  return s;
}

// Copy buttons. Values are copied as shown (same rounding) but without thousands
// separators, so they paste as numbers into spreadsheets, bank apps and forms.
function setCopy(btn, v) {
  btn.copyValue = v;
  clearTimeout(btn.copyTimer);
  btn.textContent = 'Copy';
  btn.disabled = !v;
}
async function copyFrom(btn) {
  const v = btn.copyValue;
  if (!v) return;
  let msg = 'Copied ✓';
  try { await navigator.clipboard.writeText(v); } catch { msg = 'Copy failed'; }
  if (btn.copyValue !== v) return;   // the value changed meanwhile
  btn.textContent = msg;
  clearTimeout(btn.copyTimer);
  btn.copyTimer = setTimeout(() => { btn.textContent = 'Copy'; }, 1500);
}

// Amount fields accept plain numbers or simple sums like "3×12.5".
function readAmount(text) {
  const s = text.replace(/,/g, '').replace(/\*/g, '×').replace(/\//g, '÷').trim();
  return s ? evaluate(s) : null;
}

// ---------- Screens ----------
function show(screen) {
  state.screen = screen; save();
  document.querySelectorAll('.screen').forEach((s) => (s.hidden = s.id !== screen));
  document.querySelectorAll('.tabs button').forEach((b) => b.classList.toggle('active', b.dataset.screen === screen));
  if (screen === 'calc') renderCalcFx();   // the currency pair may have changed
  if (screen === 'fx') renderFx();
  if (screen === 'units') renderUnits();
}
document.querySelectorAll('.tabs button').forEach((b) => (b.onclick = () => show(b.dataset.screen)));

// ---------- Clock ----------
function tick() {
  const now = new Date();
  $('clock-time').textContent = now.toLocaleTimeString('en-SG', {
    hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: !state.clock24,
  });
  $('clock-date').textContent = now.toLocaleDateString('en-SG', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' });
  const sg = singaporeLine(now, { clock24: state.clock24 });   // only when abroad in another time zone
  $('clock-sg').hidden = !sg;
  if (sg) $('clock-sg').textContent = sg;
  setTimeout(tick, 1000 - (Date.now() % 1000) + 5);
}

// ---------- Calculator ----------
const OPS = ['+', '−', '×', '÷'];
const last = () => state.expr.slice(-1);
const openCount = () => [...state.expr].filter((c) => c === '(').length - [...state.expr].filter((c) => c === ')').length;
const currentNumber = () => (state.expr.match(/[\d.]*$/) || [''])[0];

// Best-effort value of an unfinished expression, for the live preview.
function preview(expr) {
  let e = expr.replace(/[+−×÷(]+$/, '');
  e += ')'.repeat(Math.max(0, [...e].filter((c) => c === '(').length - [...e].filter((c) => c === ')').length));
  return e ? evaluate(e) : null;
}

// Change the sign of the last number or bracket (or of the one about to be typed).
// After + or − the operator itself flips: 8+3 becomes 8−3, the same as 8+(−3).
function changeSign(expr) {
  let start = expr.length;
  if (expr[start - 1] === '%') start--;
  if (expr[start - 1] === ')') {
    let depth = 0;
    do { start--; depth += expr[start] === ')' ? 1 : expr[start] === '(' ? -1 : 0; } while (depth);
  } else {
    while (/[\d.]/.test(expr[start - 1] ?? '')) start--;
  }
  const head = expr.slice(0, start), tail = expr.slice(start);
  const prev = head.slice(-1), rest = head.slice(0, -1);
  if (prev === '+') return rest + '−' + tail;
  if (prev !== '−' && prev !== '-') return head + '−' + tail;
  const isSign = rest === '' || /[(×÷]$/.test(rest);   // a sign, not a subtraction
  return rest + (isSign ? '' : '+') + tail;
}

function press(k) {
  const fresh = state.justEvaluated;
  state.justEvaluated = false;
  // The single bracket key closes an open bracket when that makes sense, else opens one.
  if (k === '()') k = !fresh && openCount() > 0 && /[\d.)%]/.test(last()) ? ')' : '(';
  if (/\d/.test(k)) {
    if (fresh) state.expr = '';
    if (/[)%]/.test(last())) state.expr += '×';
    if (currentNumber() === '0') state.expr = state.expr.slice(0, -1);
    state.expr += k;
  } else if (k === '.') {
    if (fresh) state.expr = '';
    if (currentNumber().includes('.')) return;
    if (/[)%]/.test(last())) state.expr += '×';
    state.expr += currentNumber() === '' ? '0.' : '.';
  } else if (OPS.includes(k)) {
    if (state.expr === '' || last() === '(') { if (k === '−') state.expr += k; }
    else if (OPS.includes(last())) {
      const prev = state.expr.slice(-2, -1);
      if (k === '−' && (last() === '×' || last() === '÷')) state.expr += k;          // e.g. 5 × −3
      else if (OPS.includes(prev)) state.expr = state.expr.slice(0, -2) + k;
      else state.expr = state.expr.slice(0, -1) + k;
    } else state.expr += k;
  } else if (k === '(') {
    if (fresh) state.expr = '';
    if (/[\d.)%]/.test(last())) state.expr += '×';
    state.expr += '(';
  } else if (k === ')') {
    if (openCount() > 0 && !OPS.includes(last()) && last() !== '(') state.expr += ')';
  } else if (k === '%') {
    if (/[\d.)]/.test(last())) state.expr += '%';
  } else if (k === '⌫') {
    state.expr = fresh ? '' : state.expr.slice(0, -1);
  } else if (k === '±') {
    state.expr = changeSign(state.expr);
    state.justEvaluated = fresh;   // a finished result stays a result
  } else if (k === 'C') {
    state.expr = '';
  } else if (k === '=') {
    if (fresh) { state.justEvaluated = true; return; }   // don't repeat the same sum
    return equals();
  }
  renderCalc();
}

function equals() {
  if (!state.expr) return;
  let e = state.expr.replace(/[+−×÷(]+$/, '');
  e += ')'.repeat(Math.max(0, openCount()));
  if (!e) return;
  try {
    const v = evaluate(e);
    const exact = fmt(v, 15, { group: false });
    history.unshift({ expr: e, value: exact });
    saveHistory();
    state.expr = exact;
    state.justEvaluated = true;
    renderCalc();
    renderHistory();
  } catch (err) {
    $('result').textContent = err.message;
    $('result').classList.add('error');
    setCopy($('copy'), null);
    renderCalcFx();
  }
}

// Show numbers in the expression with thousands separators.
const prettyExpr = (e) => e.replace(/\d+(\.\d*)?/g, (m) => {
  const [i, f] = m.split('.');
  return i.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (f !== undefined ? '.' + f : '');
});

function renderCalc() {
  save();
  const r = $('result');
  r.classList.remove('error');
  $('expr').textContent = state.justEvaluated ? '' : prettyExpr(state.expr);
  try {
    const v = preview(state.expr);
    r.textContent = v ? num(v) : '0';
    r.classList.toggle('dim', !state.justEvaluated && !!state.expr);
    setCopy($('copy'), v && num(v, { group: false }));
  } catch { setCopy($('copy'), null); /* keep the last preview while typing, but don't offer it for copying */ }
  $('expr').scrollLeft = 1e6;
  renderCalcFx();
}

// The result converted with the pair chosen in Currency, e.g. "¥8,500 ≈ S$68.51".
function renderCalcFx() {
  const line = $('calc-fx');
  line.hidden = !state.calcFx;
  line.textContent = '';
  const { fxFrom: from, fxTo: to } = state;
  if (!state.calcFx || !$('copy').copyValue || !rateOf(from) || !rateOf(to)) return;
  const v = preview(state.expr);
  if (!v || v.isZero()) return;
  const money = (c, q, opts) => num(q, opts).replace(/^(-?)/, (m) => m + sym(c));
  line.textContent = `${money(from, v)} ≈ ${money(to, v.mul(cross(from, to)), { minDp: Math.min(state.dp, stdDigits(to)) })}`;
}

function renderHistory() {
  const ol = $('history');
  ol.replaceChildren(...history.slice(0, 100).reverse().map((h) => {
    const li = document.createElement('li');
    li.innerHTML = `<span class="h-expr"></span><span class="h-val"></span>`;
    li.querySelector('.h-expr').textContent = prettyExpr(h.expr) + ' =';
    li.querySelector('.h-val').textContent = num(h.value);
    li.title = 'Tap to use this result';
    li.onclick = () => useValue(h.value);
    return li;
  }));
  ol.scrollTop = ol.scrollHeight;
}

// Put a history result into the current expression.
function useValue(v) {
  const neg = v.startsWith('-');
  if (state.justEvaluated || state.expr === '') state.expr = v;
  else if (OPS.includes(last()) || last() === '(') state.expr += neg && last() !== '(' ? `(${v})` : v;
  else state.expr += '×' + (neg ? `(${v})` : v);
  state.justEvaluated = false;
  renderCalc();
}

document.querySelectorAll('.keypad button, #back').forEach((b) => (b.onclick = () => press(b.dataset.k)));
$('copy').onclick = () => copyFrom($('copy'));

// Clear the history, offering Undo for a few seconds in the same place.
let cleared = null, clearedTimer;
function endUndo() {
  cleared = null;
  clearTimeout(clearedTimer);
  $('hist-clear').textContent = 'Clear';
}
$('hist-clear').onclick = () => {
  if (cleared) {
    history = [...history, ...cleared];   // keep anything calculated since
    endUndo();
  } else if (history.length) {
    cleared = history;
    history = [];
    $('hist-clear').textContent = 'Undo';
    clearedTimer = setTimeout(endUndo, 8000);
  }
  saveHistory();
  renderHistory();
};

const KEYMAP = { '*': '×', x: '×', '/': '÷', '-': '−', Enter: '=', Backspace: '⌫', Escape: 'C', Delete: 'C', F9: '±', ',': '.' };
document.addEventListener('keydown', (ev) => {
  if (state.screen === 'calc' && (ev.ctrlKey || ev.metaKey) && !ev.altKey && !ev.shiftKey
      && ev.key.toLowerCase() === 'c' && !String(getSelection())) {   // selected text copies as usual
    ev.preventDefault();
    copyFrom($('copy'));
    return;
  }
  if (state.screen !== 'calc' || ev.ctrlKey || ev.metaKey || ev.altKey) return;
  const k = KEYMAP[ev.key] ?? ev.key;
  if (/^[\d.()+=%]$/.test(k) || ['×', '÷', '−', '⌫', '±', 'C'].includes(k)) {
    ev.preventDefault();
    press(k);
  }
});

// ---------- Units ----------
const cat = () => CATEGORIES.find((c) => c.id === state.unitCat) ?? CATEGORIES[0];

function buildUnitControls() {
  $('unit-cats').replaceChildren(...CATEGORIES.map((c) => {
    const b = document.createElement('button');
    b.textContent = c.name;
    b.onclick = () => {
      state.unitCat = c.id;
      state.unitFrom = { length: 'm', weight: 'kg', temp: '°C', volume: 'L', area: 'm²', speed: 'km/h' }[c.id];
      renderUnits();
    };
    b.dataset.id = c.id;
    return b;
  }));
}

function renderUnits() {
  const c = cat();
  if (!c.units.some((u) => u[0] === state.unitFrom)) state.unitFrom = c.units[0][0];
  save();
  document.querySelectorAll('#unit-cats button').forEach((b) => b.classList.toggle('active', b.dataset.id === c.id));
  const sel = $('unit-from');
  sel.replaceChildren(...c.units.map(([id, name]) => new Option(`${id} · ${name}`, id)));
  sel.value = state.unitFrom;
  if (document.activeElement !== $('unit-value')) $('unit-value').value = state.unitValue;

  let v = null;
  try { v = readAmount(state.unitValue); } catch { /* typing */ }
  $('unit-list').replaceChildren(...c.units.filter((u) => u[0] !== state.unitFrom).map(([id, name]) => {
    const li = document.createElement('li');
    const out = v ? convert(c, v, state.unitFrom, id) : null;
    li.innerHTML = `<span class="r-val"></span><span class="r-unit"><b></b><small></small></span><button class="link copy"></button>`;
    li.querySelector('.r-val').textContent = out ? num(out) : '–';
    li.querySelector('b').textContent = id;
    li.querySelector('small').textContent = name;
    const copy = li.querySelector('.copy');
    copy.setAttribute('aria-label', `Copy ${name}`);
    setCopy(copy, out && num(out, { group: false }));
    copy.onclick = (e) => { e.stopPropagation(); copyFrom(copy); };
    li.onclick = () => {
      if (out) state.unitValue = num(out, { group: false });
      state.unitFrom = id;
      renderUnits();
    };
    return li;
  }));
}

$('unit-value').addEventListener('input', (e) => { state.unitValue = e.target.value; renderUnits(); });
$('unit-from').addEventListener('change', (e) => { state.unitFrom = e.target.value; renderUnits(); });

// ---------- Currency ----------
let fx = cachedRates();
let fxStatus = fx ? 'cached' : 'none';

const rateOf = (c) => fx?.rates?.[c];                    // per 1 SGD
const cross = (from, to) => Q.from(rateOf(to)).div(Q.from(rateOf(from))); // `to` per 1 `from`
const sig = (x) => Number(x.toPrecision(6)).toLocaleString('en', { maximumSignificantDigits: 6 });

function fillCurrencySelects() {
  if (!fx) return;
  const codes = Object.keys(fx.rates).sort();
  for (const id of ['fx-from', 'fx-to']) {
    const sel = $(id), v = id === 'fx-from' ? state.fxFrom : state.fxTo;
    sel.replaceChildren(...codes.map((c) => new Option(`${c} · ${currencyName(c)}`, c)));
    sel.value = v;
  }
}

function useCurrency(c) {
  // Tapping a recent currency converts between it and S$.
  if (state.fxFrom === 'SGD') state.fxTo = c; else state.fxFrom = c;
  if (state.fxFrom === state.fxTo) state.fxTo = 'SGD';
  remember(c);
  renderFx();
}

function remember(c) {
  if (c === 'SGD') return;
  state.fxRecent = [c, ...state.fxRecent.filter((x) => x !== c)].slice(0, 6);
}

function tipLine(from, to, amount) {
  const r = cross(from, to).toNumber();
  const t = quickTip(r);
  const ex = amount && amount.toNumber() > 0 ? amount.toNumber() : exampleAmount(r);
  const d = stdDigits(to);
  const f = (x) => sym(to) + x.toLocaleString('en', { maximumFractionDigits: d, minimumFractionDigits: 0 });
  const exTxt = sym(from) + ex.toLocaleString('en', { maximumFractionDigits: stdDigits(from) });
  const div = document.createElement('div');
  div.className = 'tip';
  div.innerHTML = `<div class="tip-head"></div><div class="tip-rule"></div><div class="tip-err"></div>`;
  div.querySelector('.tip-head').textContent = `${sym(from).trim()} → ${sym(to).trim()}`;
  div.querySelector('.tip-rule').textContent = t.text || 'Same number';
  div.querySelector('.tip-err').textContent =
    `Error: ${errText(t.err)}. ${exTxt} ≈ ${f(ex * t.f)} by the tip; exact ${f(ex * r)}.`;
  return div;
}

// Ten round prices around everyday spending (e.g. ¥100 to ¥100,000), converted.
function renderPriceList(from, to, rate) {
  const mid = Math.max(100, exampleAmount(rate.toNumber()));
  const digits = stdDigits(to);
  $('fx-list-head').textContent = `Price list: ${from} → ${to}`;
  $('fx-list').replaceChildren(...[1, 2, 5, 10, 20, 50, 100, 200, 500, 1000].map((m) => {
    const price = Q.from(mid).mul(m).div(100);
    const li = document.createElement('li');
    li.innerHTML = '<span></span><b></b>';
    li.querySelector('span').textContent = fmt(price, 0);
    li.querySelector('b').textContent = num(price.mul(rate), { minDp: digits }, digits);
    return li;
  }));
}

function renderFx() {
  save();
  fillCurrencySelects();
  const status = $('fx-status');
  if (!fx) {
    $('fx-result').textContent = '–';
    $('fx-rate').textContent = '';
    $('fx-list').replaceChildren();
    setCopy($('fx-copy'), null);
    $('fx-tips').textContent = 'Rates are needed: connect to the internet and tap “Refresh rates”.';
    status.textContent = fxStatus === 'loading' ? 'Loading rates…' : 'No rates yet';
    return;
  }
  if (!rateOf(state.fxFrom)) state.fxFrom = 'JPY';
  if (!rateOf(state.fxTo)) state.fxTo = 'SGD';

  $('fx-recent').replaceChildren(...state.fxRecent.filter(rateOf).map((c) => {
    const b = document.createElement('button');
    b.textContent = c;
    b.classList.toggle('active', c === state.fxFrom || c === state.fxTo);
    b.onclick = () => useCurrency(c);
    return b;
  }));
  if (document.activeElement !== $('fx-amount')) $('fx-amount').value = state.fxAmount;

  const { fxFrom: from, fxTo: to } = state;
  const rate = cross(from, to);
  let amount = null;
  try { amount = readAmount(state.fxAmount); } catch { /* typing */ }
  const minDp = Math.min(state.dp, stdDigits(to));
  const converted = amount && amount.mul(rate);
  $('fx-result').textContent = converted ? num(converted, { minDp }) : '–';
  setCopy($('fx-copy'), converted && num(converted, { minDp, group: false }));
  renderPriceList(from, to, rate);
  const src = [fx.src[from], fx.src[to]].includes('ER') ? 'open.er-api.com' : 'ECB';
  const date = src === 'ECB' ? fx.ecbDate : fx.erDate;
  $('fx-rate').textContent = `1 ${from} = ${sig(rate.toNumber())} ${to} · 1 ${to} = ${sig(1 / rate.toNumber())} ${from} · ${src}, ${date ?? '?'}`;

  $('fx-tips').replaceChildren(
    tipLine(from, to, amount),
    tipLine(to, from, null),   // reverse direction: a round example amount
  );

  const age = new Date(fx.fetchedAt).toLocaleString('en-SG', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  status.textContent = fxStatus === 'loading' ? 'Updating rates…'
    : fxStatus === 'offline' ? `Offline: using rates saved ${age}`
    : `Rates saved ${age}`;
  $('set-rates').textContent = `ECB date ${fx.ecbDate ?? '–'}; other currencies ${fx.erDate ?? '–'}. Saved on this device ${age}.`;
}

async function refreshRates(force) {
  fxStatus = 'loading';
  if (state.screen === 'fx') renderFx();
  try {
    const r = await loadRates({ force });
    fx = r; fxStatus = r.status;
  } catch {
    fxStatus = fx ? 'offline' : 'none';
  }
  renderCalcFx();
  if (state.screen === 'fx') renderFx(); else if (fx) renderFxSettingsOnly();
}
function renderFxSettingsOnly() {
  const age = new Date(fx.fetchedAt).toLocaleString('en-SG', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  $('set-rates').textContent = `ECB date ${fx.ecbDate ?? '–'}; other currencies ${fx.erDate ?? '–'}. Saved on this device ${age}.`;
}

$('fx-amount').addEventListener('input', (e) => { state.fxAmount = e.target.value; renderFx(); });
$('fx-from').addEventListener('change', (e) => { state.fxFrom = e.target.value; remember(state.fxFrom); renderFx(); });
$('fx-to').addEventListener('change', (e) => { state.fxTo = e.target.value; remember(state.fxTo); renderFx(); });
$('fx-swap').onclick = () => {
  let amount = null;
  try { amount = readAmount(state.fxAmount); } catch { /* ignore */ }
  if (amount && fx) state.fxAmount = fmt(amount.mul(cross(state.fxFrom, state.fxTo)), state.dp, { group: false });
  [state.fxFrom, state.fxTo] = [state.fxTo, state.fxFrom];
  renderFx();
};
$('fx-copy').onclick = () => copyFrom($('fx-copy'));
$('fx-refresh').onclick = () => refreshRates(true);

// ---------- Settings ----------
function renderSettings() {
  $('set-dp').replaceChildren(...[0, 1, 2, 3, 4, 5].map((n) => {
    const b = document.createElement('button');
    b.textContent = n;
    b.classList.toggle('active', n === state.dp);
    b.onclick = () => { state.dp = n; save(); renderSettings(); renderCalc(); renderHistory(); };
    return b;
  }));
  document.querySelectorAll('#set-clock button').forEach((b) => {
    b.classList.toggle('active', (b.dataset.v === '24') === state.clock24);
    b.onclick = () => { state.clock24 = b.dataset.v === '24'; save(); renderSettings(); };
  });
  document.querySelectorAll('#set-calcfx button').forEach((b) => {
    b.classList.toggle('active', (b.dataset.v === 'on') === state.calcFx);
    b.onclick = () => { state.calcFx = b.dataset.v === 'on'; save(); renderSettings(); renderCalcFx(); };
  });
  $('version').textContent = VERSION;
}

// ---------- Start ----------
buildUnitControls();
renderSettings();
renderCalc();
renderHistory();
show(state.screen);   // reopen the last-used screen
tick();
refreshRates(false);
window.addEventListener('online', () => refreshRates(true));

// Updates: check whenever the app is opened or brought back to the front
// (Android often resumes an app instead of restarting it), and reload once
// when a new version has taken over, so it shows straight away.
if ('serviceWorker' in navigator) {
  const hadController = !!navigator.serviceWorker.controller;
  let reloaded = false;
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (hadController && !reloaded) { reloaded = true; location.reload(); }
  });
  navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then((reg) => {
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') reg.update().catch(() => {});
    });
  });
}
