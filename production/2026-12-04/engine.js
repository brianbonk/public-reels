// Vertical 9:16 reel engine (1080x1920). Morphing central panel, word-by-word text, burned-in captions.
// Page contract: canvas #c, window.renderAt(t), window.TOTAL, window.ready, window.EVENTS.
(function () {
const W = 1080, H = 1920, CX = 480;               // content centre shifted left to clear the right 150px UI column
const q = new URLSearchParams(location.search), SCALE = parseFloat(q.get('scale') || '1');
const cv = document.getElementById('c'); cv.width = W * SCALE; cv.height = H * SCALE; const ctx = cv.getContext('2d');
const C = { bg: '#0D1117', bg2: '#11161D', panel: '#161B22', panel2: '#1C2230', line: '#30363D', text: '#E6EDF3', muted: '#8B949E',
  blue: '#58A6FF', green: '#3FB950', amber: '#D29922', red: '#F85149', purple: '#BC8CFF', teal: '#39C5CF', dim: '#484F58' };
const SANS = 'Inter, "DM Sans", system-ui, sans-serif', MONO = '"JetBrains Mono", "DejaVu Sans Mono", monospace';
const clamp01 = v => Math.max(0, Math.min(1, v)), lerp = (a, b, k) => a + (b - a) * k, prog = (t, a, b) => clamp01((t - a) / (b - a));
const outCubic = k => 1 - Math.pow(1 - clamp01(k), 3), inOut = k => { k = clamp01(k); return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
const outExpo = k => (k = clamp01(k)) === 1 ? 1 : 1 - Math.pow(2, -10 * k);

// ---------- drawing helpers (all coordinates in 1080x1920 space) ----------
function words(c, str, x, y, lt, o = {}) {   // word-by-word blur-to-sharp rise; align centre by default
  const { size = 64, weight = 700, color = C.text, t0 = 0, stagger = 0.06, dur = 0.45, align = 'center', font = SANS, maxW = 860, lh = 1.18, grad = false } = o;
  c.save(); c.font = `${weight} ${size}px ${font}`; c.textBaseline = 'alphabetic';
  const ws = str.split(' '), sp = c.measureText(' ').width; const lines = [[]]; let lw = 0;
  ws.forEach(w => { const m = c.measureText(w).width; if (lw > 0 && lw + sp + m > maxW) { lines.push([]); lw = 0; } lines[lines.length - 1].push(w); lw += (lw > 0 ? sp : 0) + m; });
  let i = 0; const total = lines.length * size * lh;
  lines.forEach((ln, li) => {
    const lwid = ln.reduce((a, w) => a + c.measureText(w).width, 0) + sp * (ln.length - 1);
    let xx = align === 'center' ? x - lwid / 2 : align === 'right' ? x - lwid : x; const yy = y + li * size * lh - (o.vcenter ? total / 2 - size * 0.8 : 0);
    ln.forEach(w => {
      const e = outCubic(prog(lt, t0 + i * stagger, t0 + i * stagger + dur)); const mw = c.measureText(w).width;
      if (e > 0) { c.save(); c.globalAlpha *= e; const b = (1 - e) * 10; if (b > 0.3) c.filter = `blur(${b * SCALE}px)`;
        if (grad) { const g = c.createLinearGradient(0, yy - size * 0.8, 0, yy + size * 0.1); g.addColorStop(0, color); g.addColorStop(0.55, color); g.addColorStop(1, '#9AA4B2'); c.fillStyle = g; } else c.fillStyle = color;
        c.fillText(w, xx, yy + (1 - e) * size * 0.35); c.restore(); }
      xx += mw + sp; i++;
    });
  });
  c.restore(); return y + lines.length * size * lh;
}
function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); }
function chip(c, x, y, text, col, a = 1, o = {}) {   // centred pill
  const { size = 34, pad = 26, fill = true, strike = 0, mono = false } = o; c.save(); c.globalAlpha *= a; c.font = `600 ${size}px ${mono ? MONO : SANS}`;
  const w = c.measureText(text).width + pad * 2, h = size * 1.75; rr(c, x - w / 2, y - h / 2, w, h, h / 2);
  c.fillStyle = fill ? col + '26' : 'transparent'; c.fill(); c.lineWidth = 3; c.strokeStyle = col; c.stroke();
  c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y + 1);
  if (strike > 0) { c.strokeStyle = C.red; c.lineWidth = 6; c.beginPath(); c.moveTo(x - w / 2 - 8, y); c.lineTo(x - w / 2 - 8 + (w + 16) * clamp01(strike), y); c.stroke(); }
  c.restore(); return w;
}
function box(c, x, y, w, h, o = {}) { const { fill = C.panel2, stroke = C.line, r = 22, lw = 3, a = 1 } = o; c.save(); c.globalAlpha *= a; rr(c, x, y, w, h, r); c.fillStyle = fill; c.fill(); if (stroke) { c.lineWidth = lw; c.strokeStyle = stroke; c.stroke(); } c.restore(); }
function label(c, text, x, y, o = {}) { const { size = 36, weight = 600, color = C.text, align = 'center', font = SANS, a = 1, base = 'middle' } = o; c.save(); c.globalAlpha *= a; c.font = `${weight} ${size}px ${font}`; c.fillStyle = color; c.textAlign = align; c.textBaseline = base; c.fillText(text, x, y); c.restore(); }
function toggle(c, x, y, on, a = 1) {   // on: 0..1
  c.save(); c.globalAlpha *= a; const w = 110, h = 60; rr(c, x - w / 2, y - h / 2, w, h, h / 2);
  c.fillStyle = on > 0.5 ? mix(C.dim, C.green, on) : mix(C.dim, C.green, on); c.fill();
  c.beginPath(); c.arc(x - w / 2 + h / 2 + (w - h) * on, y, h / 2 - 7, 0, Math.PI * 2); c.fillStyle = '#fff'; c.fill(); c.restore();
}
function hex(h) { h = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)); }
function mix(a, b, k) { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp01(k)))).join(',')})`; }
function arrow(c, x0, y0, x1, y1, k, col = C.blue, lw = 6, head = true) {
  k = clamp01(k); if (k <= 0) return; const x = lerp(x0, x1, k), y = lerp(y0, y1, k); c.save(); c.strokeStyle = col; c.fillStyle = col; c.lineWidth = lw; c.lineCap = 'round';
  c.beginPath(); c.moveTo(x0, y0); c.lineTo(x, y); c.stroke();
  if (head && k > 0.15) { const a = Math.atan2(y1 - y0, x1 - x0), s = 22; c.beginPath(); c.moveTo(x, y); c.lineTo(x - s * Math.cos(a - 0.45), y - s * Math.sin(a - 0.45)); c.lineTo(x - s * Math.cos(a + 0.45), y - s * Math.sin(a + 0.45)); c.closePath(); c.fill(); }
  c.restore();
}
function tick(c, x, y, k, col = C.green, s = 1) { k = clamp01(k); if (k <= 0) return; c.save(); c.strokeStyle = col; c.lineWidth = 8 * s; c.lineCap = 'round'; c.lineJoin = 'round';
  const p = [[x - 18 * s, y], [x - 4 * s, y + 15 * s], [x + 22 * s, y - 16 * s]]; c.beginPath(); c.moveTo(...p[0]);
  if (k < 0.4) c.lineTo(lerp(p[0][0], p[1][0], k / 0.4), lerp(p[0][1], p[1][1], k / 0.4)); else { c.lineTo(...p[1]); const m = (k - 0.4) / 0.6; c.lineTo(lerp(p[1][0], p[2][0], m), lerp(p[1][1], p[2][1], m)); }
  c.stroke(); c.restore(); }
function cross(c, x, y, k, col = C.red, s = 1) { k = clamp01(k); if (k <= 0) return; c.save(); c.strokeStyle = col; c.lineWidth = 8 * s; c.lineCap = 'round'; const r = 16 * s;
  const a = clamp01(k * 2), b = clamp01(k * 2 - 1); c.beginPath(); c.moveTo(x - r, y - r); c.lineTo(x - r + 2 * r * a, y - r + 2 * r * a); if (b > 0) { c.moveTo(x + r, y - r); c.lineTo(x + r - 2 * r * b, y - r + 2 * r * b); } c.stroke(); c.restore(); }
// syntax-coloured code, typed over time. lines: array of strings. chars per second cps.
const KW = /^(CREATE|TABLE|ALTER|COLUMN|SELECT|FROM|AS|NULL|NOT|expression|meta|true|false|Type|IsParameterQuery|IsParameterQueryRequired)$/;
const TY = /^(varchar|int|bigint|smallint|decimal|float|real|datetime2|char|varbinary|numeric)$/;
function code(c, lines, x, y, lt, o = {}) {
  const { size = 34, cps = 40, t0 = 0, lh = 1.55, hl = -1, hlK = 0, caret = true } = o; c.save(); c.font = `500 ${size}px ${MONO}`; c.textBaseline = 'alphabetic';
  let budget = Math.max(0, (lt - t0) * cps), lastX = x, lastY = y, done = true;
  lines.forEach((ln, i) => {
    const yy = y + i * size * lh; if (i === hl && hlK > 0) { c.save(); c.globalAlpha = 0.25 * clamp01(hlK); c.fillStyle = C.blue; c.fillRect(x - 14, yy - size * 1.05, (c.measureText(ln).width + 28) * clamp01(hlK), size * 1.45); c.restore(); }
    const show = Math.min(ln.length, Math.floor(budget)); budget -= ln.length; if (show < ln.length) done = false; if (show <= 0 && i > 0 && budget < 0) return;
    const s = ln.slice(0, show); let xx = x; (s.match(/\s+|[A-Za-z_]+|\d+|'[^']*'?|"[^"]*"?|./g) || []).forEach(tok => {
      c.fillStyle = KW.test(tok) ? C.blue : TY.test(tok) ? C.purple : /^\d+$/.test(tok) ? C.amber : /^['"]/.test(tok) ? C.green : /^--/.test(tok) ? C.muted : C.text;
      c.fillText(tok, xx, yy); xx += c.measureText(tok).width; });
    lastX = xx; lastY = yy;
  });
  if (caret && !done && Math.floor(lt * 2.5) % 2 === 0) { c.fillStyle = C.blue; c.fillRect(lastX + 3, lastY - size * 0.85, 4, size); }
  c.restore();
}

// ---------- the reel ----------
// spec = { lines:[...], shots:[{panel:[x,y,w,h,r], head:'kicker', draw(c, lt, P, d)}], wps, end:{signoff} }
window.REEL = function (spec) {
  const WPS = spec.wps || 2.3, GAP = 0.45, LEAD = 0.25;
  const TM = window.TIMING && spec.n != null ? window.TIMING[String(spec.n)] : null;   // real voiceover timings, when present
  const durs = TM ? TM.durs.slice() : spec.lines.map(l => l.split(' ').length / WPS + GAP);
  const starts = []; let acc = LEAD; durs.forEach(d => { starts.push(acc); acc += d; });
  const TOTAL = acc + 1.6; const TRD = 0.7;
  // captions: chunks of up to 4 words, time proportional to word count
  const caps = []; spec.lines.forEach((l, i) => { if (i === spec.lines.length - 1 && !spec.capLast) return;
    if (TM) { const ws = TM.words[i]; let k = 0;   // chunks of up to 4 spoken words, timed from the word timings
      while (k < ws.length) { let n = Math.min(4, ws.length - k); if (ws.length - k - n === 1) n = Math.min(n + 1, 5);
        const end = k + n < ws.length ? ws[k + n][1] : ws[k + n - 1][2];
        caps.push({ text: ws.slice(k, k + n).map(x => x[0]).join(' '), t0: starts[i] + ws[k][1], t1: starts[i] + end }); k += n; }
      return; }
    const w = l.split(' '); const per = (durs[i] - GAP) / w.length; let k = 0;
    while (k < w.length) { let n = Math.min(4, w.length - k); if (w.length - k - n === 1) n = Math.min(n + 1, 5);
      caps.push({ text: w.slice(k, k + n).join(' '), t0: starts[i] + k * per, t1: starts[i] + (k + n) * per }); k += n; } });
  window.EVENTS = starts.map((t, i) => ({ name: 'shot' + (i + 1), t }));
  window.TOTAL = TOTAL; window.STARTS = starts;
  const shots = spec.shots; const N = shots.length;
  function bg(c, t) {
    c.fillStyle = C.bg; c.fillRect(0, 0, W, H);
    c.save(); c.strokeStyle = 'rgba(88,166,255,0.06)'; c.lineWidth = 2; const g = 90, o = (t * 9) % g; c.beginPath();
    for (let x = -g + o; x < W + g; x += g) { c.moveTo(x, 0); c.lineTo(x, H); } for (let y = -g + o; y < H + g; y += g) { c.moveTo(0, y); c.lineTo(W, y); } c.stroke();
    const rg = c.createRadialGradient(CX, 830, 50, CX, 830, 900); rg.addColorStop(0, 'rgba(88,166,255,0.10)'); rg.addColorStop(1, 'rgba(13,17,23,0)'); c.fillStyle = rg; c.fillRect(0, 0, W, H);
    const vg = c.createLinearGradient(0, 1250, 0, H); vg.addColorStop(0, 'rgba(13,17,23,0)'); vg.addColorStop(1, 'rgba(5,7,10,0.9)'); c.fillStyle = vg; c.fillRect(0, 1250, W, H - 1250); c.restore();
    // brand strip (safe zone: below 250px)
    c.save(); c.globalAlpha = 0.85; label(c, 'ProBI', 60, 290, { size: 30, weight: 800, color: C.blue, align: 'left' }); label(c, '·  ' + spec.pillar, 160, 290, { size: 28, weight: 500, color: C.muted, align: 'left' }); c.restore();
  }
  function panelAt(k) { const p = shots[k].panel || [CX - 420, 470, 840, 760, 36]; return { x: p[0], y: p[1], w: p[2], h: p[3], r: p[4] ?? 36 }; }
  function drawShot(c, k, lt, P, a) {
    if (a <= 0) return; c.save(); c.globalAlpha = a; rr(c, P.x, P.y, P.w, P.h, P.r); c.clip();
    shots[k].draw(c, lt, P, durs[k]); c.restore();
    if (shots[k].head) { c.save(); c.globalAlpha = a; words(c, shots[k].head, CX, 400, lt, { size: 58, weight: 800, t0: 0.05, grad: true, maxW: 860 }); c.restore(); }
  }
  function render(t) {
    const c = ctx; c.setTransform(SCALE, 0, 0, SCALE, 0, 0); bg(c, t);
    let k = 0; for (let i = 0; i < N; i++) if (t >= starts[i] - TRD / 2) k = i;
    const tr0 = starts[k] - TRD / 2, e = k > 0 ? inOut(prog(t, tr0, tr0 + TRD)) : 1;
    // gentle continuous push on the stage
    const z = 1 + 0.01 * Math.sin(t * 0.21) + 0.0008 * t; c.save(); c.translate(CX, 850); c.scale(z, z); c.translate(-CX, -850);
    const A = panelAt(Math.max(0, k - 1)), B = panelAt(k); const P = k > 0 && e < 1 ? { x: lerp(A.x, B.x, e), y: lerp(A.y, B.y, e), w: lerp(A.w, B.w, e), h: lerp(A.h, B.h, e), r: lerp(A.r, B.r, e) } : B;
    // panel body
    c.save(); c.shadowColor = 'rgba(0,0,0,0.5)'; c.shadowBlur = 50; c.shadowOffsetY = 20; rr(c, P.x, P.y, P.w, P.h, P.r); c.fillStyle = C.panel; c.fill(); c.restore();
    rr(c, P.x, P.y, P.w, P.h, P.r); c.lineWidth = 3; c.strokeStyle = C.line; c.stroke();
    if (k > 0 && e < 1) { const lp = t - starts[k - 1]; drawShot(c, k - 1, lp, P, 1 - clamp01(e * 2)); drawShot(c, k, Math.max(0, t - starts[k]), P, clamp01(e * 2 - 1)); }
    else drawShot(c, k, Math.max(0, t - starts[k]), P, 1);
    c.restore();
    // captions (safe area: above y = 1520)
    const cap = caps.find(x => t >= x.t0 - 0.02 && t < x.t1 + (caps[caps.indexOf(x) + 1] && caps[caps.indexOf(x) + 1].t0 - x.t1 < 0.6 ? 0 : 0.35));
    if (cap) { const le = outCubic(prog(t, cap.t0 - 0.02, cap.t0 + 0.18)); c.save(); c.globalAlpha = le; c.font = `800 60px ${SANS}`; c.textAlign = 'center'; c.textBaseline = 'middle';
      const lines = wrap(c, cap.text, 820); lines.forEach((ln, i) => { const y = 1400 + (i - (lines.length - 1) / 2) * 74 + (1 - le) * 14; const w = c.measureText(ln).width;
        c.fillStyle = 'rgba(5,7,10,0.72)'; rr(c, CX - w / 2 - 22, y - 40, w + 44, 80, 16); c.fill(); c.fillStyle = '#FFFFFF'; c.fillText(ln, CX, y + 2); }); c.restore(); }
    // end card overlay
    const te = acc - durs[N - 1] + 0.2; if (t > te) { const k2 = outCubic(prog(t, te, te + 0.8));
      c.save(); c.globalAlpha = k2; label(c, '@brianboenk', CX, 1215, { size: 50, weight: 800, color: C.blue }); c.restore(); }
  }
  function wrap(c, s, mw) { const w = s.split(' '); const out = ['']; w.forEach(x => { const tr = out[out.length - 1] ? out[out.length - 1] + ' ' + x : x; if (c.measureText(tr).width > mw && out[out.length - 1]) out.push(x); else out[out.length - 1] = tr; }); return out; }
  window.renderAt = t => render(t);
  window.ready = Promise.all([document.fonts.load(`700 60px Inter`), document.fonts.load(`500 34px "JetBrains Mono"`)]).catch(() => {}).then(() => { render(parseFloat(q.get('t') || '0')); return true; });
};
window.K = { C, W, H, CX, SANS, MONO, clamp01, lerp, prog, outCubic, inOut, outExpo, words, rr, chip, box, label, toggle, arrow, tick, cross, code, mix };
})();
