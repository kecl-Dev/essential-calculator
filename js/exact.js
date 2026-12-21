// Exact arithmetic with fractions (BigInt numerator / denominator).
// Avoids floating-point errors such as 0.1 + 0.2 = 0.30000000000000004.

const abs = (x) => (x < 0n ? -x : x);
function gcd(a, b) {
  a = abs(a); b = abs(b);
  while (b) [a, b] = [b, a % b];
  return a || 1n;
}

export class Q {
  constructor(n, d = 1n) {
    if (d === 0n) throw new Error('Cannot divide by zero');
    if (d < 0n) { n = -n; d = -d; }
    const g = gcd(n, d);
    this.n = n / g;
    this.d = d / g;
  }

  // Accepts "12", "-3.25", "1.2e-5", "3/4" or a JS number.
  static from(v) {
    if (v instanceof Q) return v;
    let s = typeof v === 'number' ? String(v) : String(v).trim().replace(/,/g, '');
    if (s.includes('/')) {
      const [a, b] = s.split('/');
      return Q.from(a).div(Q.from(b));
    }
    const m = /^([+-]?)(\d*)(?:\.(\d*))?(?:e([+-]?\d+))?$/i.exec(s);
    if (!m || (m[2] === '' && (m[3] ?? '') === '')) throw new Error('Not a number: ' + s);
    const [, sign, whole, frac = '', exp = '0'] = m;
    let n = BigInt((whole || '0') + frac);
    let d = 10n ** BigInt(frac.length);
    const e = Number(exp);
    if (e > 0) n *= 10n ** BigInt(e); else if (e < 0) d *= 10n ** BigInt(-e);
    return new Q(sign === '-' ? -n : n, d);
  }

  add(o) { o = Q.from(o); return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { o = Q.from(o); return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { o = Q.from(o); return new Q(this.n * o.n, this.d * o.d); }
  div(o) { o = Q.from(o); if (o.n === 0n) throw new Error('Cannot divide by zero'); return new Q(this.n * o.d, this.d * o.n); }
  neg() { return new Q(-this.n, this.d); }
  isZero() { return this.n === 0n; }
  toNumber() { return Number(this.n) / Number(this.d); }

  // Round half away from zero to dp places; returns a plain digit string.
  toFixed(dp) {
    const scale = 10n ** BigInt(dp);
    const scaled = abs(this.n) * scale;
    let q = scaled / this.d;
    if (2n * (scaled % this.d) >= this.d) q += 1n;
    let s = q.toString().padStart(dp + 1, '0');
    if (dp > 0) s = s.slice(0, -dp) + '.' + s.slice(-dp);
    return (this.n < 0n && q !== 0n ? '-' : '') + s;
  }
}

// Format for display: round to maxDp, trim trailing zeros down to minDp,
// and add thousands separators.
export function fmt(q, maxDp, { minDp = 0, group = true } = {}) {
  let s = Q.from(q).toFixed(maxDp);
  let [int, frac = ''] = s.split('.');
  while (frac.length > minDp && frac.endsWith('0')) frac = frac.slice(0, -1);
  if (group) int = int.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  return frac ? `${int}.${frac}` : int;
}

// Evaluate an expression using + − × ÷, % and brackets, with normal precedence.
// As on ordinary calculators, "+ 15%" and "− 15%" mean 15% of what comes before
// (8000 − 15% = 6800); anywhere else 15% is simply 0.15 (200 × 15% = 30).
export function evaluate(expr) {
  const tokens = expr.replace(/\s+/g, '').match(/\d+\.?\d*|\.\d+|[-+×÷*/()−%]/g) || [];
  if (tokens.join('') !== expr.replace(/\s+/g, '')) throw new Error('Invalid expression');
  let i = 0;
  let barePercent = false;   // was the last product just a percentage, e.g. "15%"?
  const peek = () => tokens[i];
  const next = () => tokens[i++];

  function primary() {
    let v = atom();
    while (peek() === '%') { next(); v = v.div(100); }
    return v;
  }
  function atom() {
    const t = next();
    if (t === undefined) throw new Error('Incomplete');
    if (t === '(') {
      const v = sum();
      if (next() !== ')') throw new Error('Missing )');
      return v;
    }
    if (t === '-' || t === '−') return primary().neg();
    if (t === '+') return primary();
    if (/^[\d.]/.test(t)) return Q.from(t);
    throw new Error('Unexpected ' + t);
  }
  function product() {
    let v = primary();
    barePercent = tokens[i - 1] === '%';
    while (['×', '÷', '*', '/'].includes(peek())) {
      const op = next();
      v = op === '×' || op === '*' ? v.mul(primary()) : v.div(primary());
      barePercent = false;
    }
    return v;
  }
  function sum() {
    let v = product();
    while (['+', '-', '−'].includes(peek())) {
      const op = next();
      let t = product();
      if (barePercent) t = t.mul(v);
      v = op === '+' ? v.add(t) : v.sub(t);
    }
    return v;
  }
  const v = sum();
  if (i < tokens.length) throw new Error('Unexpected ' + tokens[i]);
  return v;
}
