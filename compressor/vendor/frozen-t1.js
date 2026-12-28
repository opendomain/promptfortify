// Token method: Hugging Face tokenizer, then arithmetic coding guided by a shared table.
// FROZEN: the vocabulary, the table and every number in this file define what "t1-" links mean.
// Any change to them breaks existing links, so publish changes under a new prefix (t2-) and keep this one.
// Token IDs -> arithmetic coding, guided by a shared table of which token tends to follow which.
// Uses only + - * / and floor, which every browser computes identically.
class TokenCodec {
  constructor(bytes, V = 8193, { D = 0.9, k0 = 777.6, k1 = 7.78 } = {}) {
    Object.assign(this, { V, END: V - 1, D, k0, k1 });
    let p = 0; const vi = () => { let n = 0, s = 0, b; do { b = bytes[p++]; n += (b & 127) * 2 ** s; s += 7; } while (b > 127); return n; };
    const get = () => { const n = vi(), w = new Uint16Array(n), c = new Uint32Array(n); let q = 0, t = 0; for (let i = 0; i < n; i++) w[i] = q += vi(); for (let i = 0; i < n; i++) t += c[i] = vi(); return { w, c, t }; };
    this.uni = get(); this.next = Array.from({ length: V }, get);
    const u = this.uni, base = new Float64Array(V).fill(0.5 * u.w.length / V / u.t);
    u.w.forEach((w, i) => base[w] += (u.c[i] - 0.5) / u.t); this.base = base;
  }
  start() { return { n: 0, seen: new Map(), pairs: new Map(), prev: -1 }; }
  // Whole-number share for every token out of TOTAL, given what came before.
  shares(s) {
    const { V, D, k0, k1 } = this, P = new Float64Array(V), z0 = s.n + k0, a = s.n ? k0 / z0 : 1;
    const st = this.next[s.prev + 1], dy = s.pairs.get(s.prev);
    let m = 1; if (st.t) m = D * st.w.length / st.t;
    const z1 = dy ? k1 * dy.size : 0, dn = dy ? dy.n : 0, m2 = dy ? z1 / (dn + z1) : 1;
    const f = m * m2, g = a * f, base = this.base;
    for (let i = 0; i < V; i++) P[i] = base[i] * g;
    if (s.n) for (const [w, c] of s.seen) P[w] += c / z0 * f;
    if (st.t) for (let i = 0; i < st.w.length; i++) P[st.w[i]] += (st.c[i] - D) / st.t * m2;
    if (dy) for (const [w, c] of dy) P[w] += c / (dn + z1);
    const F = new Uint32Array(V + 1), room = TOTAL - V - 64; let sum = 0;
    for (let i = 0; i < V; i++) { F[i] = sum; sum += 1 + Math.floor(P[i] * room); }
    F[V] = TOTAL; if (sum > TOTAL) throw new Error('model overflow'); return F;
  }
  learn(s, w) {
    s.seen.set(w, (s.seen.get(w) || 0) + 1); s.n++;
    let d = s.pairs.get(s.prev); if (!d) { d = new Map(); d.n = 0; s.pairs.set(s.prev, d); }
    d.set(w, (d.get(w) || 0) + 1); d.n++; s.prev = w;
  }
  encode(ids) {
    const s = this.start(), bits = []; let lo = 0, hi = TOP - 1, wait = 0;
    const out = b => { bits.push(b); while (wait) { bits.push(1 - b); wait--; } };
    for (const w of [...ids, this.END]) {
      const F = this.shares(s), r = hi - lo + 1; hi = lo + Math.floor(r * F[w + 1] / TOTAL) - 1; lo += Math.floor(r * F[w] / TOTAL);
      for (;;) { if (hi < HALF) out(0); else if (lo >= HALF) { out(1); lo -= HALF; hi -= HALF; } else if (lo >= Q && hi < 3 * Q) { wait++; lo -= Q; hi -= Q; } else break; lo *= 2; hi = hi * 2 + 1; }
      this.learn(s, w);
    }
    wait++; out(lo < Q ? 0 : 1); while (bits.length % 6) bits.push(0);
    let t = ''; for (let i = 0; i < bits.length; i += 6) t += A64[bits.slice(i, i + 6).reduce((a, b) => a * 2 + b, 0)];
    return t;
  }
  decode(text, max = 200000) {
    let i = 0; const s = this.start(), ids = [], n = text.length * 6;
    const bit = () => { const v = i < n ? A64.indexOf(text[i / 6 | 0]) >> 5 - i % 6 & 1 : 0; if (i++ > n + 64) throw new Error('cut off'); return v; };
    let lo = 0, hi = TOP - 1, x = 0; for (let k = 0; k < BITS; k++) x = x * 2 + bit();
    while (ids.length < max) {
      const F = this.shares(s), r = hi - lo + 1, v = Math.floor(((x - lo + 1) * TOTAL - 1) / r);
      let a = 0, b = this.V; while (b - a > 1) { const m = a + b >> 1; if (F[m] <= v) a = m; else b = m; }
      if (a === this.END) return ids; ids.push(a);
      hi = lo + Math.floor(r * F[a + 1] / TOTAL) - 1; lo += Math.floor(r * F[a] / TOTAL);
      for (;;) { if (hi < HALF); else if (lo >= HALF) { lo -= HALF; hi -= HALF; x -= HALF; } else if (lo >= Q && hi < 3 * Q) { lo -= Q; hi -= Q; x -= Q; } else break; lo *= 2; hi = hi * 2 + 1; x = x * 2 + bit(); }
      this.learn(s, a);
    }
    throw new Error('too long');
  }
}
const BITS = 31, TOP = 2 ** BITS, HALF = TOP / 2, Q = TOP / 4, TOTAL = 2 ** 21, A64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';

// 18-bit check on the text, so a cut-off or altered link is refused instead of opening as wrong text.
function textCheck(bytes) {
  let h = 0x811C9DC5;
  for (const b of bytes) h = Math.imul(h ^ b, 0x01000193) >>> 0;
  h = (h ^ h >>> 18) & 0x3FFFF;
  return A64[h >> 12] + A64[h >> 6 & 63] + A64[h & 63];
}
// Token number -> bytes, read from the vocabulary file, so opening a link does not need the tokenizer itself.
function vocabularyBytes(json) {
  const plain = b => b >= 33 && b <= 126 || b >= 161 && b <= 172 || b >= 174, toByte = new Map(); let extra = 0;
  for (let b = 0; b < 256; b++) toByte.set(String.fromCodePoint(plain(b) ? b : 256 + extra++), b);
  const list = [];
  for (const [t, id] of Object.entries(JSON.parse(json).model.vocab)) list[id] = Uint8Array.from([...t], c => toByte.get(c));
  return list;
}
const MAX_TOKENS = 10000;
class TokenMethod {
  constructor(model, json) { this.codec = new TokenCodec(model); this.words = vocabularyBytes(json); }
  bytes(ids) {
    const out = new Uint8Array(ids.reduce((n, i) => n + this.words[i].length, 0)); let p = 0;
    for (const i of ids) { out.set(this.words[i], p); p += this.words[i].length; }
    return out;
  }
  // Returns null when this method does not apply. Every result is decoded and compared before it is used.
  pack(text, tokenizer) {
    const ids = tokenizer.encode(text, { addSpecialTokens: false, encodeSpecialTokens: true }).ids;
    if (ids.length > MAX_TOKENS) return null;
    const packed = textCheck(new TextEncoder().encode(text)) + this.codec.encode(ids);
    try { return this.unpack(packed) === text ? packed : null; } catch { return null; }
  }
  unpack(packed) {
    if (!/^[\w-]{4,}$/.test(packed)) throw new Error('bad characters');
    const bytes = this.bytes(this.codec.decode(packed.slice(3), MAX_TOKENS));
    if (textCheck(bytes) !== packed.slice(0, 3)) throw new Error('check failed');
    return new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
  }
}

