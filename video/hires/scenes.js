// Forecasting Monthly Hires: every frame is a pure function of time, renderFrame(t). Plain canvas, no library.
// Times come from timings.js (voice), numbers from data.js (result files).
const cv = document.getElementById('c'), g = cv.getContext('2d'), W = 1920, H = 1080;
const C = {bg: '#0d1117', card: '#161c26', ink: '#eef1f5', dim: '#9aa4b4', faint: '#39424f', blue: '#62b0e8', amber: '#f6b73c', violet: '#a78bfa', red: '#f0716a', green: '#58c48d'};
const FONT = '"STIX Two Text","STIXGeneral",Georgia,serif';
const cl = x => Math.max(0, Math.min(1, x)), ez = x => { x = cl(x); return x * x * (3 - 2 * x); };
const P = (t, a, d = 0.7) => ez((t - a) / d), mix = (a, b, k) => a + (b - a) * k;
const SEC = TIMES.sections;
function q(s, phrase) {                                              // the moment a phrase is spoken in section s
  for (const [a, b, x] of SEC[s - 1].clauses) { const i = x.indexOf(phrase); if (i >= 0) return a + (b - a) * i / x.length; }
  throw new Error(`not in section ${s}: ${phrase}`);
}
function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let z = Math.imul(s ^ s >>> 15, 1 | s); z = z + Math.imul(z ^ z >>> 7, 61 | z) ^ z; return ((z ^ z >>> 14) >>> 0) / 4294967296; }; }
let GA = 1;                                                           // alpha of the current scene
const alpha = a => { g.globalAlpha = cl(a) * GA; };
function txt(s, x, y, o = {}) {
  const {size = 40, color = C.ink, align = 'center', a = 1, it = false, w = 400} = o;
  if (a <= 0) return; alpha(a); g.fillStyle = color; g.textAlign = align; g.textBaseline = 'alphabetic';
  g.font = `${it ? 'italic ' : ''}${w} ${size}px ${FONT}`; g.fillText(s, x, y);
}
function line(x1, y1, x2, y2, color, w = 2, a = 1, k = 1) {
  if (a <= 0 || k <= 0) return; alpha(a); g.strokeStyle = color; g.lineWidth = w; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x1, y1); g.lineTo(mix(x1, x2, k), mix(y1, y2, k)); g.stroke();
}
function dot(x, y, r, color, a = 1, stroke) {
  if (a <= 0 || r <= 0) return; alpha(a); g.beginPath(); g.arc(x, y, r, 0, 7);
  if (stroke) { g.fillStyle = C.bg; g.fill(); g.strokeStyle = color; g.lineWidth = stroke; g.stroke(); } else { g.fillStyle = color; g.fill(); }
}
function box(x, y, w, h, color, a = 1, fill, r = 14) {
  if (a <= 0) return; g.beginPath(); g.roundRect(x, y, w, h, r);
  if (fill) { alpha(a * fill); g.fillStyle = color; g.fill(); } alpha(a); g.strokeStyle = color; g.lineWidth = 2.5; g.stroke();
}
// Math: parts are [text, kind, colour]; kind i = italic, r = upright, b = subscript, p = superscript, s = big sum with index
function math(parts, x, y, size, a = 1, measure = false) {
  if (!measure && a <= 0) return x; if (!measure) alpha(a); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  for (const [s, k, c] of parts) {
    const small = k === 'b' || k === 'p', sz = small ? size * 0.6 : size;
    if (k === 's') {
      g.font = `400 ${size * 1.25}px ${FONT}`; const w = g.measureText('∑').width;
      if (!measure) { g.fillStyle = c || C.ink; g.fillText('∑', x, y + size * 0.1); g.font = `italic 400 ${size * 0.5}px ${FONT}`; g.textAlign = 'center'; g.fillText(s, x + w / 2, y + size * 0.72); g.textAlign = 'left'; }
      x += w + size * 0.14; continue;
    }
    g.font = `${k === 'r' ? '' : 'italic '}400 ${sz}px ${FONT}`;
    if (!measure) { g.fillStyle = c || C.ink; g.fillText(s, x, y + (k === 'b' ? size * 0.2 : k === 'p' ? -size * 0.38 : 0)); }
    x += g.measureText(s).width + (small ? size * 0.05 : 0);
  }
  return x;
}
function circle(x, y, rx, ry, color, k, w = 6) { if (k <= 0) return; alpha(1); g.strokeStyle = color; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.ellipse(x, y, rx, ry, -0.04, -2.2, -2.2 + 6.4 * k); g.stroke(); }
function heading(s, a) { txt(s, 110, 112, {size: 60, align: 'left', a}); }
function wrap(s, x, y, w, size, o = {}) { let l = '', n = 0; g.font = `${o.w || 400} ${size}px ${FONT}`; for (const k of s.split(' ')) { g.font = `${o.w || 400} ${size}px ${FONT}`; if (g.measureText(l + k).width > w) { txt(l.trim(), x, y + n++ * size * 1.2, {size, align: 'left', ...o}); l = ''; } l += k + ' '; } txt(l.trim(), x, y + n * size * 1.2, {size, align: 'left', ...o}); return n + 1; }
function camera(x, y, z, f) { g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-x, -y); f(); g.restore(); }

// ---------- 1. the question
const NEWS = [['The FINANCIAL', 'December 4, 2026', 'U.S. jobs report shows payrolls down 6,000 as unemployment dips to 4%'], ['KPMG Economics', 'December 1, 2026', 'Labor market shows signs of life'], ['Bureau of Labor Statistics', 'December 4, 2026', 'The Employment Situation: November 2026']];
const PAPERS = [['Macroeconomic Shocks and Their Propagation', 'V. A. Ramey', 'Handbook of Macroeconomics, 2016'], ['Labor Supply Factors and Economic Fluctuations', 'C. Foroni, F. Furlanetto, A. Lepetit', 'International Economic Review, 2018'],
  ['Explaining the Decline in the US Employment-to-Population Ratio', 'K. G. Abraham, M. S. Kearney', 'Journal of Economic Literature, 2020'], ['What Explains the 2007–2009 Drop in Employment?', 'A. Mian, A. Sufi', 'Econometrica, 2014']];
const CAUSES = [['Interest rates', 'Borrowing costs more, so firms hire less', 'Ramey', 'Higher interest'], ['Wages', 'Hiring gets more costly', 'Foroni and others', 'When workers'], ['Imports from China', 'Replaced factory jobs', 'Abraham & Kearney', 'Imports from China'],
  ['House prices', 'Families spend less, local businesses cut jobs', 'Mian & Sufi', 'And when house'], ['S&P 500', 'Stock prices react quickly to news', 'my own addition', 'I also tried']];
function s1(t) {
  const tn = q(1, 'Jobs have'), tb = q(1, 'But that small'), th = q(1, 'So I looked'), tc = q(1, 'Can we'), tp = q(1, 'First,'), end = SEC[0].end;
  txt("Lukas Sjoborg", 960, 560, {size: 70, a: P(t, 0, .5) * (1 - P(t, tn - .3, .4))});
  const un = P(t, q(1, 'unemployment was')), jb = P(t, q(1, 'yet the number')), out = P(t, tb, .6);
  NEWS.forEach(([pub, date, head], k) => {
    const a = P(t, tn + .1 + .75 * k, .6); if (a <= 0 || out >= 1) return; const x = 110 + 585 * k, y = mix(500, 170, a); GA = 1 - out;
    box(x, y, 535, 350, C.faint, a, 0, 10); alpha(a); g.fillStyle = '#f2efe8'; g.beginPath(); g.roundRect(x, y, 535, 350, 10); g.fill();
    txt(pub, x + 34, y + 58, {size: 30, align: 'left', color: '#8a3b2e', w: 700, a}); wrap(head, x + 34, y + 125, 470, 42, {color: '#1b1e24', w: 700, a}); txt(date, x + 34, y + 318, {size: 26, align: 'left', color: '#5c6270', a});
  });
  GA = 1 - out; txt('4.0%', 560, 800, {size: 190, color: C.blue, a: un}); txt('unemployment, November 2026', 560, 880, {size: 40, color: C.dim, a: un});
  txt('−6,000', 1360, 800, {size: 190, color: C.red, a: jb}); txt('jobs, November 2026', 1360, 880, {size: 40, color: C.dim, a: jb}); GA = 1;
  // the flows behind the small number
  const fl = P(t, tb + .4) * (1 - P(t, tc - .35, .5)), i1 = P(t, q(1, 'employers hired'), 1.4), i2 = P(t, q(1, 'while almost'), 1.2);
  if (fl > 0) {
    GA = fl; heading('Behind the small number', 1);
    const arrow = (x0, x1, y, c, k) => { if (k <= 0) return; const x = mix(x0, x1, k); alpha(.9); g.fillStyle = c; g.fillRect(x0, y - 75, Math.max(0, x - x0 - 60), 150); g.beginPath(); g.moveTo(x - 62, y - 125); g.lineTo(x, y); g.lineTo(x - 62, y + 125); g.fill(); };
    arrow(110, 720, 560, C.blue, i1); arrow(1200, 1810, 560, C.red, i2);
    box(760, 410, 400, 300, C.dim, 1, .08); txt('people', 960, 530, {size: 46}); txt('with a job', 960, 590, {size: 46});
    txt('5.4 million hired', 400, 770, {size: 56, color: C.blue, a: i1}); txt('almost as many leave', 1500, 770, {size: 56, color: C.red, a: i2}); txt('October 2026, seasonally adjusted', 960, 960, {size: 34, color: C.dim, a: i1}); GA = 1;
  }
  const ti = P(t, tc, .6) * (1 - P(t, tp - .1, .5)); txt('Forecasting Monthly Hires', 960, 520, {size: 120, a: ti}); txt("Can we forecast next month's change?", 960, 640, {size: 54, color: C.amber, a: ti}); txt('Lukas Sjoborg', 960, 780, {size: 42, color: C.dim, a: ti});
  // papers and table
  txt('What moves employment?', 960, 560, {size: 90, a: P(t, tp + .4) * (1 - P(t, q(1, 'I used four') - .3, .4))});
  const col = P(t, end - .9, .9), foc = k => P(t, q(1, CAUSES[k][3]) - .1, .4) * (1 - P(t, q(1, CAUSES[k + 1][3]) - .1, .4)), started = P(t, q(1, 'Higher interest') - .1, .4), all = P(t, q(1, 'I turned each'), .5);
  PAPERS.forEach(([ti_, au, jo], k) => {
    const a = P(t, q(1, 'I used four') + .22 * k, .6) * (1 - col), x = 110 + 432 * k, hot = foc(k) * (1 - all), dm = 1 - .45 * started * (1 - hot) * (1 - all); if (a <= 0) return; const y = mix(260, 90, P(t, q(1, 'Higher interest') - .5)) + (1 - a) * 80;
    alpha(a * dm); g.fillStyle = '#f7f5ef'; g.beginPath(); g.roundRect(x, y, 404, 300, 6); g.fill(); const o = {color: '#1b1e24', a: a * dm};
    const z = k === 2 ? 27 : 32, n = wrap(ti_, x + 26, y + 52, 366, z, {...o, w: 700}) * z / 32; txt(au, x + 26, y + 52 + n * 38 + 14, {...o, size: 24, align: 'left'}); txt(jo, x + 26, y + 274, {...o, size: 23, align: 'left', it: true, color: '#5c6270'}); box(x - 5, y - 5, 414, 310, C.amber, a * hot, 0, 9);
  });
  const ha = P(t, q(1, 'Higher interest') - .3) * (1 - col), X = [130, 600, 1450]; ['Cause', 'Why it moves employment', 'Paper'].forEach((s, k) => txt(s, X[k], 478, {size: 34, align: 'left', color: C.dim, a: ha})); line(110, 500, 1810, 500, C.faint, 3, ha);
  CAUSES.forEach(([c, why, p, cue], k) => {
    const a = P(t, q(1, cue) - .1, .5), y = mix(572 + 98 * k, 640, col), tx = 1 - cl(2.5 * col); if (a <= 0) return;
    txt(c, X[0], y, {size: 46, align: 'left', color: k === 4 ? C.violet : C.amber, a: a * tx, w: 600}); txt(why, X[1], y, {size: 42, align: 'left', a: P(t, q(1, cue) + .6) * tx}); txt(p, X[2], y, {size: 36, align: 'left', color: k === 4 ? C.violet : C.dim, it: k === 4, a: a * tx});
    line(mix(110, 170, col), y + 30, mix(1810, 1799, col), y + 30, C.faint, 1.5, a * (1 - col)); line(mix(110, 170, col), y + 30, mix(1810, 1799, col), y + 30, C.blue, mix(1.5, 4, col), a * col);
  });
}

// ---------- the hires chart, with a moving window
const HS = DATA.hires, BOX = {x: 170, y: 190, w: 1640, h: 720};
function chart(v, o = {}) {                                          // v = [year from, year to, low, high]
  const {a = 1, k = 1, flat = 0, color = C.blue, marks = 0, axes = 1} = o, X = x => BOX.x + (x - v[0]) / (v[1] - v[0]) * BOX.w, Y = y => BOX.y + BOX.h - (y - v[2]) / (v[3] - v[2]) * BOX.h;
  if (a <= 0) return [X, Y]; g.save();
  if (axes) { for (let y = Math.ceil(v[2]); y <= v[3]; y++) { line(BOX.x, Y(y), BOX.x + BOX.w, Y(y), C.faint, 1.2, a * axes * .7); txt(y, BOX.x - 24, Y(y) + 12, {size: 32, align: 'right', color: C.dim, a: a * axes}); }
    const st = v[1] - v[0] > 15 ? 5 : 1; for (let y = Math.ceil(v[0] / st) * st; y <= v[1]; y += st) txt(y, X(y), BOX.y + BOX.h + 50, {size: 32, color: C.dim, a: a * axes}); txt('million people hired each month (not seasonally adjusted)', BOX.x, BOX.y - 28, {size: 32, align: 'left', color: C.dim, a: a * axes}); }
  g.beginPath(); g.rect(BOX.x, BOX.y - 10, BOX.w + 4, BOX.h + 20); g.clip();
  const n = Math.floor(k * (HS.length - 1)); alpha(a); g.strokeStyle = color; g.lineWidth = 4; g.lineJoin = 'round'; g.beginPath(); HS.forEach(([x, y], i) => { if (i <= n) { const yy = mix(Y(y), 670, flat); i ? g.lineTo(X(x), yy) : g.moveTo(X(x), yy); } });
  if (flat > 0) g.lineTo(X(HS[HS.length - 1][0]), 670); g.stroke();
  if (marks) HS.forEach(([x, y, m]) => { if (m === 1) dot(X(x), Y(y), 9, C.amber, a * cl(marks)); if (m > 10) dot(X(x), Y(y), 9, C.violet, a * cl(marks - 1)); });
  g.restore(); return [X, Y];
}
const FULL = [2001, 2027, 2, 9.3], Z07 = [2004.5, 2012.5, 2, 7.2], Z20 = [2017.5, 2023, 3, 9.3], blend = (a, b, k) => a.map((x, i) => mix(x, b[i], k));
function s2(t) {
  const T = SEC[1].start, z1 = P(t, q(2, 'Hires fell'), 1.2), z2 = P(t, q(2, 'And in May') - .2, 1.2), z3 = P(t, q(2, 'The second is') - .4, 1.1), big = P(t, q(2, 'the month alone') - .2), v = blend(blend(blend(FULL, Z07, z1), Z20, z2), FULL, z3);
  const grow = P(t, T + .2, 2.2), mk = P(t, q(2, 'jump in'), .6) + P(t, q(2, 'fall in November'), .6), [X, Y] = chart(v, {flat: 1 - grow, marks: mk, axes: P(t, T + 1), a: 1 - .82 * big});
  const j = P(t, q(2, 'My main') + 1.6) * (1 - P(t, q(2, 'Two things') - .2, .5)); if (j > 0) { txt('JOLTS', 1240, 890, {size: 110, align: 'right', a: j, w: 600}); txt('monthly survey of employers', 1275, 846, {size: 40, align: 'left', color: C.dim, a: j}); txt('Bureau of Labor Statistics', 1275, 892, {size: 40, align: 'left', color: C.dim, a: j}); }
  heading('Hires follow the economy', P(t, q(2, 'The first is')) * (1 - P(t, q(2, 'The second is') - .4, .35))); heading('Hires follow the calendar', P(t, q(2, 'The second is'), .4));
  const c1 = P(t, q(2, 'between 2007') - .4, 1.1), f1 = 1 - cl(5 * z2); if (c1 > 0 && f1 > .02) { GA = f1; circle(X(2008.7), Y(4.4), 345, 300, C.amber, c1); txt('2007 average: 5.3 million', X(2004.7), Y(6.65), {size: 46, align: 'left', color: C.amber, a: c1}); txt('2009 average: 3.9 million', X(2010.1) + 60, Y(5.75), {size: 46, align: 'left', color: C.amber, a: c1}); GA = 1; }
  const c2 = P(t, q(2, 'as businesses'), .9), f2 = 1 - cl(5 * z3); if (c2 > 0 && f2 > .02) { GA = f2; circle(X(2020.3), Y(6.5), 105, 350, C.amber, c2); txt('May 2020: 8.7 million', X(2020.3) + 150, Y(8.6), {size: 50, align: 'left', color: C.amber, a: P(t, q(2, 'they doubled') - .3)}); txt('April 2020: 4.2 million', X(2020.3) + 150, Y(3.35), {size: 50, align: 'left', color: C.amber, a: c2}); GA = 1; }
  if (mk > 0) { GA = 1 - big; dot(1240, 88, 11, C.amber, cl(mk)); txt('January', 1264, 102, {size: 38, align: 'left', a: cl(mk)}); dot(1450, 88, 11, C.violet, cl(mk - 1)); txt('November, December', 1474, 102, {size: 38, align: 'left', a: cl(mk - 1)}); GA = 1; }
  if (big > 0) { const n = P(t, q(2, '92 percent') - .3, .5); txt('92%', 960, 590, {size: 300, color: C.amber, a: n}); txt('of the variation in monthly changes is explained by the month alone', 960, 700, {size: 50, a: big}); txt('(training years)', 960, 765, {size: 38, color: C.dim, a: big}); }
}

// ---------- 3. the split
const XT = x => 110 + (x - 2001) / (2026.833 - 2001) * 1700;
function s3(t) {
  const T = SEC[2].start, d = P(t, q(3, 'I also delayed') - .2); heading('A fair test', P(t, T)); const a0 = P(t, T + .1);
  alpha(.28 * a0); g.strokeStyle = C.blue; g.lineWidth = 3; g.beginPath(); HS.forEach(([x, y], i) => { const yy = 470 - (y - 2.8) * 36; i ? g.lineTo(XT(x), yy) : g.moveTo(XT(x), yy); }); g.stroke();
  line(110, 620, 1810, 620, C.dim, 4, a0, P(t, T + .1, 1.2));
  [[2001, 2016.5, 'Training', 'fit the models', 'January 2001 to June 2016', C.blue, 'first 60', '60%'], [2016.5, 2021.667, 'Validation', 'choose between them', 'July 2016 to August 2021', C.violet, 'next 20', '20%'], [2021.667, 2026.833, 'Test', 'final test', 'Sept 2021 to Oct 2026', C.amber, 'last 20', '20%']].forEach(([x0, x1, n, job, when, c, cue, pc]) => {
    const k = P(t, q(3, cue) - .1, .9); if (k <= 0) return; const a = XT(x0) + 3, w = XT(x1) - XT(x0) - 6, m = a + w / 2; alpha(1); g.fillStyle = c; g.beginPath(); g.roundRect(a, 560, w * k, 110, 8); g.fill();
    txt(pc, m, 635, {size: 60, color: C.bg, a: k, w: 700}); txt(n, m, 232, {size: 54, color: c, a: k, w: 600}); txt(job, m, 522, {size: 36, a: k}); txt(when, m, 716, {size: 29, color: C.dim, a: k});
  });
  const o = P(t, q(3, 'I ran that') + .1, .5); if (o > 0) { const x = 1640, y = 790; box(x - 46, y, 92, 66, C.amber, o, .25, 10); alpha(o); g.strokeStyle = C.amber; g.lineWidth = 9; g.beginPath(); g.arc(x + 30 * o, y - 14, 28, Math.PI, 0); g.lineTo(x + 58 * o + (1 - o) * 28, y - 4); g.stroke(); txt('opened once', x, y + 118, {size: 42, color: C.amber, a: o}); }
  if (d > 0) { const bx = [420, 700, 980], y = 800; ['2 months before', 'month before', 'month we forecast'].forEach((s, k) => { box(bx[k], y, 250, 70, k === 2 ? C.amber : C.dim, d, .12, 8); txt(s, bx[k] + 125, y + 46, {size: 31, a: d}); });
    const e = P(t, q(3, 'I also delayed') + .7), u = (x0, yy, s) => { line(1105, yy, x0, yy, C.green, 5, e, e); line(x0, yy, x0, y + 78, C.green, 5, e, e); txt(s, x0 - 22, yy + 13, {size: 31, align: 'right', color: C.green, a: e}); }; line(1105, 1030, 1105, y + 74, C.green, 5, e); u(825, 945, 'rates, pay, S&P 500'); u(545, 1030, 'imports, house prices'); txt('newest value used', 110, 850, {size: 31, align: 'left', color: C.dim, a: d}); }
}

// ---------- 4. the models
function s4(t) {
  const T = SEC[3].start; heading('Four kinds of model', P(t, T)); const cue = ['The simplest', 'Next is', 'SARIMAX adds', 'Last are'].map(s => q(4, s) - .15), fin = P(t, SEC[3].end - .8, .6);
  const i = 'i', r = 'r', b = 'b', p = 'p', SAR = [['(1 − B', r], ['12', p], [') ', r], ['y', i], ['t', b], ['  =  ', r]], MA = [['(1 + θB)(1 + ΘB', r], ['12', p], [') ', r], ['ε', i], ['t', b]], ADD = [['β (1 − B', r, C.amber], ['12', p, C.amber], [') ', r, C.amber], ['s', i, C.amber], ['t−1', b, C.amber], ['  +  ', r]];
  ['Simple averages', 'SARIMA', 'SARIMAX + S&P 500', 'Kalman filter'].forEach((n, k) => {
    const a = P(t, cue[k], .6); if (a <= 0) return; const x = 90 + 890 * (k % 2), y = 170 + 435 * (k > 1), z = k === 3 ? 1 : mix(1, .42, P(t, cue[k + 1], .5) * (1 - fin)), c = [C.blue, C.green, C.amber, C.violet][k]; GA = a * z; box(x, y, 850, 405, c, 1, .06, 16); txt(`${k + 1}. ${n}`, x + 36, y + 64, {size: 46, align: 'left', color: c, w: 600}); const mx = x + 36, my = y + 290;
    if (k === 0) { math([['ŷ', i], ['t', b], ['  =  ', r], ['m', i, C.blue], ['month', b, C.blue], ['  +  φ', r], ['1', b], [' e', i], ['t−1', b], ['  +  φ', r], ['2', b], [' e', i], ['t−2', b]], mx, y + 145, 50); DATA.season.forEach((s, j) => { alpha(1); g.fillStyle = C.blue; const h = s * 2.7 * P(t, cue[0] + .5 + .05 * j, .4); g.fillRect(mx + 64 * j, my - Math.max(h, 0), 42, Math.abs(h)); txt('JFMAMJJASOND'[j], mx + 64 * j + 21, y + 388, {size: 25, color: C.dim}); }); txt('month average', mx + 560, y + 195, {size: 27, align: 'left', color: C.blue}); }
    if (k === 1) { math([...SAR, ...MA], mx, y + 145, 50); line(mx, my, mx + 770, my, C.dim, 3); for (let j = 0; j < 13; j++) dot(mx + 20 + 60 * j, my, 11, j === 12 ? C.green : C.faint); const arc = (f, w) => { alpha(P(t, w)); g.strokeStyle = C.green; g.lineWidth = 4; const x1 = mx + 740, x0 = mx + 20 + 60 * f; g.beginPath(); g.ellipse((x0 + x1) / 2, my - 14, (x1 - x0) / 2, f ? 34 : 88, 0, Math.PI, 0); g.stroke(); }; arc(11, cue[1] + .8); arc(0, cue[1] + 1.6); txt('same month last year', mx, my + 55, {size: 30, align: 'left', color: C.dim}); txt('this month', mx + 770, my + 55, {size: 30, align: 'right', color: C.dim}); }
    if (k === 2) { math([...SAR, ...ADD], mx, y + 145, 50); math(MA, mx + 270, y + 215, 50); const w = [0, 8, 3, 14, 22, 18, 30, 12, 6, 20, 34, 40, 37, 52, 60]; alpha(1); g.strokeStyle = C.amber; g.lineWidth = 5; g.beginPath(); w.forEach((v, j) => g[j ? 'lineTo' : 'moveTo'](mx + 20 + 26 * j, y + 350 - v * 1.1)); g.stroke(); txt('S&P 500, past 12 months', mx + 425, y + 325, {size: 34, align: 'left', color: C.amber}); txt('(sketch, not data)', mx + 425, y + 365, {size: 26, align: 'left', color: C.dim}); }
    if (k === 3) { math([['x', i], ['t', b], ['  =  a x', i], ['t−1', b], ['  +  ', r], ['b·u', i, C.amber], ['t', b, C.amber], ['  +  w', i], ['t', b]], mx, y + 135, 48); txt('hidden trend', mx + 800, y + 135, {size: 30, align: 'right', color: C.dim}); math([['g', i], ['t', b], ['  =  x', i], ['t', b], ['  +  v', i], ['t', b]], mx, y + 200, 48); txt('what we see', mx + 800, y + 200, {size: 30, align: 'right', color: C.dim});
      const f = j => y + 285 - 34 * Math.sin(j / 5), nz = rng(4); alpha(1); g.strokeStyle = C.violet; g.lineWidth = 5; g.beginPath(); for (let j = 0; j <= 30; j++) g[j ? 'lineTo' : 'moveTo'](mx + 13 * j, f(j)); g.stroke(); for (let j = 0; j <= 30; j += 2) dot(mx + 13 * j, f(j) + 46 * (nz() - .5), 6, C.ink, .8);
      txt('simplified; sketch, not data', mx, y + 380, {size: 26, align: 'left', color: C.dim}); const u = P(t, q(4, 'I gave them')), w = P(t, q(4, 'Each filter')); txt('rates, pay, imports, house prices', mx + 800, y + 285, {size: 30, align: 'right', color: C.amber, a: u}); box(mx + 430, y + 322, 180, 54, C.amber, w, .12, 8); txt('with inputs', mx + 520, y + 359, {size: 29, a: w}); box(mx + 630, y + 322, 170, 54, C.dim, w, .1, 8); txt('twin: no b·u', mx + 715, y + 359, {size: 29, a: w}); }
    GA = 1;
  });
}

// ---------- 5 and 6. the tables
function tbl(rows, x, y, rh, w, size, hot, a, upto = 99) { rows.forEach(([r, n, v], k) => { const b = a * cl((upto - k) * 1.5); if (b <= 0) return; const yy = y + rh * k; if (hot(n)) box(x, yy - rh * .72, w, rh * .94, C.amber, b * hot(n), .14, 8); const o = {size, a: b * (hot(n) ? 1 : 1)}; txt(r, x + 60, yy, {...o, color: C.dim, align: 'right'}); txt(n, x + 100, yy, {...o, align: 'left'}); txt(v, x + w - 40, yy, {...o, align: 'right'}); line(x, yy + rh * .25, x + w, yy + rh * .25, C.faint, 1, b); }); }
function s5(t) {
  const T = SEC[4].start, rows = [0, 1, 2, 3].map(i => DATA.valid[i]), ch = P(t, q(5, 'but this was')); heading('Choosing on the validation years', P(t, T)); txt('typical error, percentage points (RMSE); lower is better', 110, 172, {size: 34, align: 'left', color: C.dim, a: P(t, T + .2)});
  const cov = P(t, q(5, 'These errors') + .3); GA = 1; tbl(rows, 110, 330, 112, 1050, 44, n => n === 'SARIMAX + S&P 500' ? ch : 0, 1, (t - T) * 4); tbl([DATA.valid[14]], 110, 815, 112, 1050, 44, () => 0, P(t, T + 1)); txt('⋮', 158, 740, {size: 44, color: C.dim, a: P(t, T + 1)});
  circle(1065, 315, 88, 46, C.amber, P(t, q(5, '9.3') - .1, .6)); circle(1065, 651, 88, 46, C.blue, P(t, q(5, '9.6') - .1, .6));
  if (cov > 0) { GA = cov; box(1260, 250, 560, 440, C.faint, 1, .15); txt('validation years', 1540, 305, {size: 34, color: C.dim}); const v = HS.filter(d => d[0] >= 2016.5 && d[0] < 2021.66), X = x => 1300 + (x - 2016.5) / 5.16 * 480, Y = y => 640 - (y - 3.8) * 58; alpha(1); g.strokeStyle = C.blue; g.lineWidth = 4; g.beginPath(); v.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](X(x), Y(y))); g.stroke(); circle(X(2020.33), Y(8.2), 42, 60, C.red, P(t, q(5, 'COVID') - .4, .6)); txt('COVID', X(2020.33) - 62, Y(8.1), {size: 38, color: C.red, align: 'right'}); GA = 1; }
  txt('Chosen: SARIMAX + S&P 500', 110, 960, {size: 60, align: 'left', color: C.amber, a: ch, w: 600});
}
function s6(t) {
  const T = SEC[5].start, R = DATA.test, y0 = 215, rh = 57, Yr = k => y0 + rh * k - 15, row = n => R.findIndex(r => r[1] === n), V = 1395;
  const stops = [[T, 960, 540, 1], [q(6, 'My chosen') + .6, 955, Yr(5), 1.7], [q(6, 'Plain SARIMA'), 955, Yr(4), 1.7], [q(6, 'The Kalman filters') - .1, 955, Yr(11) - 20, 1.7], [q(6, 'And the lowest'), 955, Yr(2.2), 1.7], [q(6, 'I only saw'), 960, 540, 1]];
  let [, x, y, z] = stops[0]; for (const s of stops.slice(1)) { const k = P(t, s[0], .9); x = mix(x, s[1], k); y = mix(y, s[2], k); z = mix(z, s[3], k); }
  camera(x, y, z, () => {
    const f = P(t, q(6, 'I only saw')); txt('The final test', 410, 100, {size: 56, align: 'left', a: P(t, T)}); txt('62 months, scored once; typical error (RMSE)', 1500, 100, {size: 32, align: 'right', color: C.dim, a: P(t, T + .2)});
    tbl(R, 410, y0, rh, 1090, 36, n => n === 'SARIMAX + S&P 500' ? .9 : 0, 1, (t - T) * 14);
    const c = (n, cue, col, d = 0) => circle(V + 32, Yr(row(n)) + 3, 62, 29, col, P(t, q(6, cue) + d, .6) * (1), 4);
    c('SARIMAX + S&P 500', '4.4 percent', C.amber); circle(459, Yr(5) + 3, 36, 29, C.amber, P(t, q(6, 'sixth'), .6), 4); c('Plain SARIMA', '4.2', C.blue);
    c('Seasonal Kalman + four causes', 'did worse', C.red); c('Seasonal Kalman, no inputs', 'their twins', C.green); c('Kalman + four causes', 'did worse', C.red, .5); c('Kalman, no inputs', 'their twins', C.green, .5); c('Month average + two lags', '3.5', C.green);
    if (f > 0) { g.save(); g.translate(1660, 196); g.rotate(-.06); box(-135, -40, 270, 70, C.red, f, .12, 8); txt('not confirmed', 0, 10, {size: 38, color: C.red, a: f}); g.restore(); }
  });
}

// ---------- 7. limitations
function s7(t) {
  heading('Limitations', P(t, SEC[6].start)); const cue = [q(7, 'I tested one'), q(7, 'I used today'), q(7, 'And COVID')];
  [['One series, 62 test months', 'Small gains could be missed'], ['Revised data, not first releases', 'A forecaster at the time saw other numbers'], ['COVID shaped the choice', 'May 2020 alone is 44% of its squared validation error']].forEach(([h, s], k) => {
    const a = P(t, cue[k], .6); if (a <= 0) return; const y = 330 + 250 * k; GA = a * (k === 2 ? 1 : mix(1, .5, P(t, cue[k + 1], .5))); const c = [C.blue, C.violet, C.red][k]; dot(220, y - 10, 78, c, 1, 5); alpha(1); g.strokeStyle = c; g.lineWidth = 6; g.beginPath();
    if (k === 0) HS.slice(-40).forEach(([, v], i) => g[i ? 'lineTo' : 'moveTo'](172 + 2.5 * i, y + 78 - 16 * v)); if (k === 1) { g.arc(220, y - 10, 36, .5, 5.6); g.moveTo(250, y - 54); g.lineTo(249, y - 30); g.lineTo(225, y - 31); } if (k === 2) { g.moveTo(170, y + 18); g.lineTo(208, y + 12); g.lineTo(220, y - 60); g.lineTo(234, y); g.lineTo(270, y + 10); } g.stroke();
    txt(h, 350, y, {size: 68, align: 'left', w: 600}); txt(s, 350, y + 58, {size: 40, align: 'left', color: C.dim}); GA = 1;
  });
}

// ---------- 8. the year as a ring
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], SEAS = ['#8fc7f3', '#8fc7f3', '#7fd39a', '#7fd39a', '#7fd39a', '#f7c95a', '#f7c95a', '#f7c95a', '#ee8f55', '#ee8f55', '#ee8f55', '#8fc7f3'];
function s8(t) {
  const T = SEC[7].start, fin = P(t, q(8, "That's why")), by = P(t, q(8, 'Thanks') + 1.1, .6), cx = 640, cy = 560, R = 255, turn = (1 - P(t, T, 2.4)) * -1.2; GA = 1 - by; heading('What I take away', P(t, T));
  alpha(1); g.strokeStyle = C.dim; g.lineWidth = 3; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.stroke(); const lit = P(t, q(8, 'the season'));
  DATA.season.forEach((v, m) => { const a = -Math.PI / 2 + m * Math.PI / 6 + turn, k = P(t, T + .2 + .09 * m, .6), r1 = R + v * 5.2 * k, hot = m === 0 || m === 11; alpha(k * (lit && !hot ? mix(1, .55, lit) : 1)); g.strokeStyle = SEAS[m]; g.lineWidth = 54; g.lineCap = 'butt'; g.beginPath(); g.moveTo(cx + R * Math.cos(a), cy + R * Math.sin(a)); g.lineTo(cx + r1 * Math.cos(a), cy + r1 * Math.sin(a)); g.stroke();
    const rl = v > 5 ? r1 + 34 : R + 48; txt(MON[m], cx + rl * Math.cos(a), cy + rl * Math.sin(a) + 12, {size: 34, a: k, w: hot ? 700 : 400}); });
  txt('outside the ring: hires rise', cx, cy - 5, {size: 24, color: C.dim, a: P(t, T + 1.4)}); txt('inside: hires fall', cx, cy + 30, {size: 24, color: C.dim, a: P(t, T + 1.4)});
  const e = P(t, q(8, 'The forces')), gone = P(t, q(8, 'no confirmed')), gs = P(t, q(8, 'and neither')); ['Interest rates', 'Pay', 'Imports from China', 'House prices', 'S&P 500'].forEach((s, k) => { const d = k === 4 ? gs : gone, aa = e * (1 - .6 * d) * (1 - fin); txt(s, 1240, 330 + 88 * k, {size: 54, align: 'left', color: d > .5 ? C.dim : C.amber, a: aa}); const w = (g.font = `400 54px ${FONT}`, g.measureText(s).width); line(1230, 312 + 88 * k, 1250 + w, 312 + 88 * k, C.red, 5, aa, d); }); txt('no confirmed gain one month ahead', 1240, 800, {size: 38, align: 'left', color: C.dim, a: gone * (1 - fin)});
  txt('The season helped most.', 1170, 520, {size: 62, align: 'left', color: C.amber, a: fin, w: 600}); txt('The extra inputs gave', 1170, 610, {size: 54, align: 'left', a: fin}); txt('no confirmed gain.', 1170, 675, {size: 54, align: 'left', a: fin}); GA = 1;
  txt('Forecasting Monthly Hires', 960, 480, {size: 96, a: by}); txt('Lukas Sjoborg, University of Pennsylvania', 960, 575, {size: 44, a: by}); txt('Narrated by Lukas Sjoborg. Animation coded with Claude. Data: BLS, FRED, Yahoo Finance.', 960, 700, {size: 34, color: C.dim, a: by});
}
const SCENES = [s1, s2, s3, s4, s5, s6, s7, s8];
function renderFrame(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; GA = 1; g.fillStyle = C.bg; g.fillRect(0, 0, W, H); let i = SEC.findIndex(s => t < s.end); if (i < 0) i = 7; SCENES[i](t);
  GA = 1; if (i !== 0 && i < 7) { const f = P(t, SEC[i].end - .3, .3); alpha(f); g.fillStyle = C.bg; g.fillRect(0, 0, W, H); }
}
