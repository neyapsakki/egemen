/* Sinema çekirdeği (2.7): saat, kamera, ışık, omurga, kumaş, parçacık, 3 boyut izdüşümü, yazı. DEĞİŞTİRME; sahneyi kendi dosyanda SAHNE({...}) ile yaz.
   Dünya birimi: ortası 0,0; y aşağı; yakınlık 1 iken 1 birim = 1 piksel. Her şey yalnız kare numarasına bağlıdır: Math.random ve Date YASAK, r() kullan. */
(function () {
'use strict';
const TAU = Math.PI * 2, kis = (v, a, b) => v < a ? a : v > b ? b : v;
function rast(t) { return () => { t |= 0; t = t + 0x6D2B79F5 | 0; let r = Math.imul(t ^ t >>> 15, 1 | t); r = r + Math.imul(r ^ r >>> 7, 61 | r) ^ r; return ((r ^ r >>> 14) >>> 0) / 4294967296; }; }
const RK = {};
function renk(s) { if (RK[s]) return RK[s]; let m = /^#(..)(..)(..)$/.exec(s), a = 1, l; if (m) l = m.slice(1).map(x => parseInt(x, 16)); else { m = /^#(.)(.)(.)$/.exec(s); if (m) l = m.slice(1).map(x => parseInt(x + x, 16)); else { l = (s.match(/[\d.]+/g) || [255, 255, 255]).map(Number); if (l.length > 3) a = l[3]; } } return RK[s] = [l[0], l[1], l[2], a]; }
const Y = {
  TAU, kis,
  /* 0→1 yumuşak geçiş: x, a'dan b'ye giderken */
  gecis(a, b, x) { const u = kis((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); },
  karis(a, b, u, saydam) { const p = renk(a), q = renk(b), f = i => Math.round(p[i] + (q[i] - p[i]) * u); return `rgba(${f(0)},${f(1)},${f(2)},${saydam === undefined ? p[3] + (q[3] - p[3]) * u : saydam})`; },
  saydam(a, s) { const p = renk(a); return `rgba(${p[0]},${p[1]},${p[2]},${s})`; },
  acik(a, u) { return u >= 0 ? Y.karis(a, '#ffffff', u, renk(a)[3]) : Y.karis(a, '#000000', -u, renk(a)[3]); },
  /* pürüzsüz gürültü -1..1 (1-3 boyut) */
  gurultu(x, y = 0, z = 0) { const h = (a, b, d) => { let n = Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(d, 1274126177) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 2147483648 - 1; }, f = Math.floor, s = u => u * u * (3 - 2 * u), X = f(x), Q = f(y), Z = f(z), u = s(x - X), v = s(y - Q), w = s(z - Z), l = (a, b, t) => a + (b - a) * t, d = q => l(l(h(X, Q, q), h(X + 1, Q, q), u), l(h(X, Q + 1, q), h(X + 1, Q + 1, q), u), v); return l(d(Z), d(Z + 1), w); },
  /* kritik sönümlü yay: o={x,v} hedefe yumuşak gider, taşmaz. sert: 2 ağır … 12 çevik */
  yay(o, hedef, sert, dt) { const a = sert * sert * (hedef - o.x) - 2 * sert * o.v; o.v += a * dt; o.x += o.v * dt; return o.x; },

  /* ---- arka plan ve ışık (ekran koordinatı: 0..W, 0..H) ---- */
  arkaplan(c, renkler, aci = 1.2) { const { W, H } = Y, a = Math.cos(aci) * W / 2, b = Math.sin(aci) * H / 2, g = c.createLinearGradient(W / 2 - a, H / 2 - b, W / 2 + a, H / 2 + b); renkler.forEach((r, i) => g.addColorStop(i / Math.max(1, renkler.length - 1), r)); c.fillStyle = g; c.fillRect(0, 0, W, H); },
  isinlar(c, t, { n = 7, renk = '#aaebff', guc = .16, egim = .24 } = {}) { const { W, H } = Y; c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < n; i++) { const p = W * (i + .5) / n - W * egim * .5 + Math.sin(t * .4 + i * 1.7) * W * .03, a = guc / 5 * (.65 + .35 * Math.sin(t * .7 + i * 2.3)), g = c.createLinearGradient(p, 0, p + W * egim * .5, H * .95); g.addColorStop(0, Y.saydam(renk, a)); g.addColorStop(1, Y.saydam(renk, 0)); c.fillStyle = g; for (let q = 1; q <= 5; q++) { const e = W * .011 * q, f = W * .026 * q; c.beginPath(); c.moveTo(p - e, 0); c.lineTo(p + e, 0); c.lineTo(p + W * egim + f, H); c.lineTo(p + W * egim - f, H); c.fill(); } } c.restore(); },
  vinyet(c, guc = .55) { const { W, H } = Y, g = c.createRadialGradient(W / 2, H * .48, Math.min(W, H) * .4, W / 2, H / 2, Math.hypot(W, H) * .56); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,4,12,${guc})`); c.fillStyle = g; c.fillRect(0, 0, W, H); },

  /* ---- çizim ---- */
  parilti(c, x, y, r, renk = '#ffffff', guc = .6) { c.save(); c.globalCompositeOperation = 'lighter'; const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, Y.saydam(renk, guc)); g.addColorStop(.35, Y.saydam(renk, guc * .35)); g.addColorStop(1, Y.saydam(renk, 0)); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore(); },
  /* ışığı sol üstten alan küre */
  kure(c, x, y, r, rk) { const g = c.createRadialGradient(x - r * .38, y - r * .42, r * .05, x, y, r); g.addColorStop(0, Y.acik(rk, .75)); g.addColorStop(.35, Y.acik(rk, .15)); g.addColorStop(.8, Y.acik(rk, -.35)); g.addColorStop(1, Y.acik(rk, -.6)); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); },
  golgeli(c, ciz, { dx = 22, dy = 34, bulanik = 38, koyu = .5 } = {}) { c.save(); c.shadowColor = `rgba(0,6,18,${koyu})`; c.shadowBlur = bulanik; c.shadowOffsetX = dx; c.shadowOffsetY = dy; ciz(); c.restore(); },
  /* yumuşak zemin gölgesi (yatık elips) */
  zeminGolge(c, x, y, en, boy, koyu = .45) { c.save(); c.translate(x, y); c.scale(1, boy / en); const g = c.createRadialGradient(0, 0, 0, 0, 0, en); g.addColorStop(0, `rgba(0,0,0,${koyu})`); g.addColorStop(.55, `rgba(0,0,0,${koyu * .5})`); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(-en, -en, 2 * en, 2 * en); c.restore(); },
  /* noktalardan geçen yumuşak çizgi / kapalı şekil (yalnız yolu kurar; ardından fill / stroke) */
  yumusak(c, n, kapali) { c.beginPath(); const l = n.length, o = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (kapali) { let m = o(n[l - 1], n[0]); c.moveTo(m[0], m[1]); for (let i = 0; i < l; i++) { m = o(n[i], n[(i + 1) % l]); c.quadraticCurveTo(n[i][0], n[i][1], m[0], m[1]); } c.closePath(); } else { c.moveTo(n[0][0], n[0][1]); for (let i = 1; i < l - 1; i++) { const m = i < l - 2 ? o(n[i], n[i + 1]) : n[i + 1]; c.quadraticCurveTo(n[i][0], n[i][1], m[0], m[1]); } if (l === 2) c.lineTo(n[1][0], n[1][1]); } },
  ok(c, x1, y1, x2, y2, rk = '#ffd36b', kal = 5) { const u = Math.hypot(x2 - x1, y2 - y1); if (u < 2) return; const a = Math.atan2(y2 - y1, x2 - x1), b = Math.min(kal * 3.6, u * .5); c.save(); c.strokeStyle = c.fillStyle = rk; c.lineWidth = kal; c.lineCap = 'round'; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2 - Math.cos(a) * b * .8, y2 - Math.sin(a) * b * .8); c.stroke(); c.translate(x2, y2); c.rotate(a); c.beginPath(); c.moveTo(0, 0); c.lineTo(-b, -b * .5); c.lineTo(-b * .75, 0); c.lineTo(-b, b * .5); c.fill(); c.restore(); },
  /* EKRANA yazı. x,y piksel; sığmazsa 2-3 satıra bölünür, yine sığmazsa küçülür. hiza: left center right */
  yazi(c, metin, x, y, { boy = 46, renk: rk = '#ffffff', hiza = 'center', kalin = 700, gorunur = 1, golge = true, en } = {}) { if (gorunur <= .003) return; c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = kis(gorunur, 0, 1); c.textAlign = hiza; c.textBaseline = 'middle'; const pay = Y.W * .045, yer = Math.min(en || 1e9, hiza === 'left' ? Y.W - pay - x : hiza === 'right' ? x - pay : 2 * Math.min(x - pay, Y.W - pay - x)); const f = b => c.font = `${kalin} ${b}px "Segoe UI",Inter,"Noto Sans",Arial,sans-serif`; f(boy); let sat = [metin]; const gen = m => c.measureText(m).width; if (gen(metin) > yer && / /.test(metin)) { const kel = metin.split(' '); for (const n of [2, 3]) { if (gen(metin) <= yer * (n - 1) * .97) break; const hed = gen(metin) / n * 1.08; sat = ['']; for (const w of kel) { const u = sat[sat.length - 1]; if (u && gen(u + ' ' + w) > Math.max(hed, 0) && sat.length < n) sat.push(w); else sat[sat.length - 1] = u ? u + ' ' + w : w; } } } const g = Math.max(...sat.map(gen)); if (g > yer) { boy = Math.max(12, boy * yer / g); f(boy); } if (golge) { c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = boy * .35; c.shadowOffsetY = boy * .06; } c.fillStyle = rk; const ara = boy * 1.2, ust = y - ara * (sat.length - 1) / 2; sat.forEach((m, i) => c.fillText(m, x, ust + i * ara)); const gg = Math.max(...sat.map(gen)), sx = hiza === 'left' ? x : hiza === 'right' ? x - gg : x - gg / 2; Y._yazilar.push([metin, sx, ust - boy * .6, sx + gg, ust + ara * (sat.length - 1) + boy * .6, boy]); c.restore(); },
  /* alt yazı: t, bas..son saniyeleri arasında görünür */
  altyazi(c, t, bas, son, metin, ek = {}) { Y.yazi(c, metin, Y.W / 2, Y.H * (ek.yer || .88), { boy: Y.H * .043, kalin: 600, ...ek, gorunur: Y.gecis(bas, bas + .5, t) * (1 - Y.gecis(son - .5, son, t)) }); },

  /* ---- omurga: baş hedefe gider, gövde ardından gelir (balık, yılan, kuyruk, ip, dokunaç) ---- */
  omurga(n, boy, x = 0, y = 0, aci = 0) { return Array.from({ length: n }, (_, i) => [x - Math.cos(aci) * boy * i, y - Math.sin(aci) * boy * i]); },
  surukle(o, boy) { for (let i = 1; i < o.length; i++) { const p = o[i - 1], q = o[i], dx = q[0] - p[0], dy = q[1] - p[1], d = Math.hypot(dx, dy) || 1; q[0] = p[0] + dx / d * boy; q[1] = p[1] + dy / d * boy; } },
  yon(o, i) { const p = o[Math.max(0, i - 1)], q = o[Math.min(o.length - 1, i + 1)]; return Math.atan2(p[1] - q[1], p[0] - q[0]); },
  /* omurganın iki yanı; en(u): u=0 baş … 1 kuyruk için yarı genişlik */
  yanlar(o, en) { const A = [], B = []; for (let i = 0; i < o.length; i++) { const a = Y.yon(o, i), e = en(i / (o.length - 1)); A.push([o[i][0] - Math.sin(a) * e, o[i][1] + Math.cos(a) * e]); B.push([o[i][0] + Math.sin(a) * e, o[i][1] - Math.cos(a) * e]); } return [A, B]; },
  /* gövde yolu: burun yuvarlak, kenarlar yumuşak (sonra c.fill()) */
  govde(c, o, en, burun = 1) { const [A, B] = Y.yanlar(o, en), a = Y.yon(o, 0), e = en(0) * burun, u = [o[0][0] + Math.cos(a) * e, o[0][1] + Math.sin(a) * e]; Y.yumusak(c, [u, ...A.map((p, i) => i ? p : [p[0] + Math.cos(a) * e * .55, p[1] + Math.sin(a) * e * .55]), ...B.map((p, i) => i ? p : [p[0] + Math.cos(a) * e * .55, p[1] + Math.sin(a) * e * .55]).reverse()], true); return [A, B]; },

  /* gövdeye yuvarlaklık: ışık hep sol üstten. Önce govde()+clip; yan = govde()'nin döndürdüğü [A,B] */
  hacim(c, [A, B], koyu = .62, parlak = .5) { for (let i = 0; i < A.length - 1; i++) { const p = A[i], q = B[i], dx = q[0] - p[0], dy = q[1] - p[1], d = Math.hypot(dx, dy); if (d < 1.5) continue; const g = c.createLinearGradient(p[0], p[1], q[0], q[1]), ux = dx / d, uy = dy / d, m = -.55 * ux - .62 * uy; for (let k = 0; k <= 8; k++) { const s = k / 4 - 1, l = kis(s * m + .56 * Math.sqrt(Math.max(0, 1 - s * s)), -1, 1), u = l - .42; g.addColorStop(k / 8, u >= 0 ? `rgba(255,250,232,${(u / .58 * parlak).toFixed(3)})` : `rgba(28,4,14,${(Math.min(1, -u / .9) * koyu).toFixed(3)})`); } const r = A[i + 1], w = B[i + 1], x = (r[0] + w[0] - p[0] - q[0]) * .06, y = (r[1] + w[1] - p[1] - q[1]) * .06, e = i ? 0 : 3.2; c.fillStyle = g; c.beginPath(); c.moveTo(p[0] - x * 8 * e + ux * -4, p[1] - y * 8 * e + uy * -4); c.lineTo(q[0] - x * 8 * e + ux * 4, q[1] - y * 8 * e + uy * 4); c.lineTo(w[0] + ux * 4, w[1] + uy * 4); c.lineTo(r[0] - ux * 4, r[1] - uy * 4); c.fill(); } },

  /* ---- kumaş / ağ / ip (Verlet) ---- */
  kumas(sutun, satir, aralik, x = 0, y = 0, sabit = (i, j) => j === 0) { const p = [], b = []; for (let j = 0; j < satir; j++) for (let i = 0; i < sutun; i++) { p.push({ x: x + i * aralik, y: y + j * aralik, z: 0, ex: x + i * aralik, ey: y + j * aralik, ez: 0, s: !!sabit(i, j) }); if (i) b.push([j * sutun + i, j * sutun + i - 1, aralik]); if (j) b.push([j * sutun + i, (j - 1) * sutun + i, aralik]); } return { p, b, sutun, satir }; },
  kumasAdim(k, dt, { cekim = 900, kuvvet = null, sonum = .992, tur = 10 } = {}) { for (const q of k.p) { if (q.s) continue; const f = kuvvet ? kuvvet(q) : [0, 0, 0], vx = (q.x - q.ex) * sonum, vy = (q.y - q.ey) * sonum, vz = (q.z - q.ez) * sonum; q.ex = q.x; q.ey = q.y; q.ez = q.z; q.x += vx + f[0] * dt * dt; q.y += vy + (cekim + f[1]) * dt * dt; q.z += vz + (f[2] || 0) * dt * dt; } for (let n = 0; n < tur; n++) for (const [i, j, u] of k.b) { const a = k.p[i], b = k.p[j], dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1, f = (d - u) / d * (a.s || b.s ? 1 : .5); if (!a.s) { a.x += dx * f; a.y += dy * f; a.z += dz * f; } if (!b.s) { b.x -= dx * f; b.y -= dy * f; b.z -= dz * f; } } },

  /* ---- parçacık: buhar, kıvılcım, un tozu, baloncuk, yağmur ---- */
  parcaciklar() { return []; },
  sac(l, o) { l.push({ x: 0, y: 0, vx: 0, vy: 0, yas: 0, omur: 2, r: 8, buyu: 0, cekim: 0, surt: 0, ...o }); },
  parcacikAdim(l, dt) { for (let i = l.length - 1; i >= 0; i--) { const p = l[i]; p.yas += dt; if (p.yas >= p.omur) { l[i] = l[l.length - 1]; l.pop(); continue; } p.vy += p.cekim * dt; const s = Math.exp(-p.surt * dt); p.vx *= s; p.vy *= s; p.x += p.vx * dt; p.y += p.vy * dt; p.r += p.buyu * dt; } },
  parcacikCiz(c, l, rk = '#ffffff', guc = .3, ekle = true) { c.save(); if (ekle) c.globalCompositeOperation = 'lighter'; for (const p of l) { const u = p.yas / p.omur, g0 = guc * Math.sin(Math.PI * Math.min(1, u * 1.02)), r = p.r; if (r < 4) { c.fillStyle = Y.saydam(p.renk || rk, g0); c.beginPath(); c.arc(p.x, p.y, r, 0, TAU); c.fill(); } else { const g = c.createRadialGradient(p.x, p.y, 0, p.x, p.y, r); g.addColorStop(0, Y.saydam(p.renk || rk, g0)); g.addColorStop(1, Y.saydam(p.renk || rk, 0)); c.fillStyle = g; c.fillRect(p.x - r, p.y - r, 2 * r, 2 * r); } } c.restore(); },
  /* havada / suda asılı toz: kur içinde bir kez tozKur, çizimde toz */
  tozKur(r, n = 140, en = 2600, boy = 1600) { return Array.from({ length: n }, () => [(r() - .5) * en, (r() - .5) * boy, r() * .8 + .2, r() * 6]); },
  toz(c, l, t, rk = '#c8f0ff', guc = .3) { c.save(); c.globalCompositeOperation = 'lighter'; for (const [a, b, z, f] of l) { c.fillStyle = Y.saydam(rk, guc * (.3 + .7 * z)); c.beginPath(); c.arc(a + Math.sin(t * .3 + f) * 30, b + Math.cos(t * .25 + f) * 22, 1 + 2.2 * z, 0, TAU); c.fill(); } c.restore(); },

  /* ---- 3 boyut izdüşümü: const p = Y.uc(donus, egim, uzaklik); p(x,y,z) → [ekranX, ekranY, ölçek, derinlik]  (y yukarı) ---- */
  uc(donus, egim, uzaklik = 1600, odak = 1500) { const a = Math.cos(donus), b = Math.sin(donus), d = Math.cos(egim), e = Math.sin(egim); return (x, y, z) => { const X = a * x + b * z, Z = -b * x + a * z, Q = d * y - e * Z, D = e * y + d * Z + uzaklik, s = odak / Math.max(60, D); return [X * s, -Q * s, s, D]; }; },
  _yazilar: [], W: 1920, H: 1080,
};
window.Y = Y;

window.SAHNE = function (tanim) {
  const T = Object.assign({ ad: 'Sahne', sure: 8, boy: [1920, 1080], tohum: 7, isinma: 1.5, ses: {} }, tanim), KA = Object.assign({ hiz: 3, yakin: 1.45, uzak: .55, dolu: .5, ileri: .2, sabit: false }, tanim.kamera || {});
  const DT = 1 / 60, N = Math.round(T.sure * 60), ON = Math.round(T.isinma * 60), t0 = () => (k - ON) * DT;
  const tuval = document.createElement('canvas'); Y.W = tuval.width = T.boy[0]; Y.H = tuval.height = T.boy[1]; tuval.id = 'sahne'; document.body.appendChild(tuval);
  const c = tuval.getContext('2d', { alpha: false }); let S, K, k, olaylar, sesler;
  const olay = (ad, guc = 1, ek = {}) => { const t = t0(); if (t >= 0) olaylar.push({ t: +t.toFixed(4), ad, guc: kis(+guc || 0, 0, 1), ...ek }); };
  function kutu() { const o = T.ozne && T.ozne(S, t0()); return o && o.length === 4 && o.every(Number.isFinite) ? o : null; }
  function hedefKam() { const o = kutu(); if (KA.sabit || !o) return [0, 0, KA.sabit ? (KA.yakinlik || 1) : 1]; const w = Math.max(20, o[2] - o[0]), h = Math.max(20, o[3] - o[1]); return [(o[0] + o[2]) / 2, (o[1] + o[3]) / 2, kis(Math.min(Y.W * KA.dolu / w, Y.H * KA.dolu * 1.25 / h), KA.uzak, KA.yakin) * (T.yakinlik ? T.yakinlik(t0(), S) : 1)]; }
  function sifirla() { k = 0; olaylar = []; sesler = []; const r = rast(T.tohum); S = T.kur ? T.kur(r) || {} : {}; S.r = rast(T.tohum + 99); const h = hedefKam(); K = { x: { x: h[0], v: 0 }, y: { x: h[1], v: 0 }, z: { x: h[2], v: 0 }, e: [h[0], h[1]] }; while (k < ON) adim(); }
  function adim() { const t = t0(); if (T.adim) T.adim(S, DT, t, olay); const h = hedefKam(), vx = (h[0] - K.e[0]) / DT, vy = (h[1] - K.e[1]) / DT; K.e = [h[0], h[1]]; const g = KA.hiz; Y.yay(K.x, h[0] + kis(vx, -900, 900) * KA.ileri, g, DT); Y.yay(K.y, h[1] + kis(vy, -900, 900) * KA.ileri, g, DT); Y.yay(K.z, h[2], g * .6, DT); if (t >= 0) sesler.push(T.sesGucu ? +kis(T.sesGucu(S, t) || 0, 0, 1).toFixed(3) : 0); k++; }
  function ciz() { const t = t0(); Y._yazilar = []; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.shadowColor = 'transparent'; c.filter = 'none'; if (T.arka) { c.save(); T.arka(c, S, t); c.restore(); } else { c.fillStyle = '#0b1220'; c.fillRect(0, 0, Y.W, Y.H); }
    c.save(); c.setTransform(K.z.x, 0, 0, K.z.x, Y.W / 2 - K.x.x * K.z.x, Y.H / 2 - K.y.x * K.z.x); if (T.ciz) T.ciz(c, S, t); c.restore(); c.setTransform(1, 0, 0, 1, 0, 0); if (T.on) { c.save(); T.on(c, S, t); c.restore(); } }
  const D = window.sahne = { ad: T.ad, sure: T.sure, kareSayisi: N, boy: T.boy, ses: T.ses,
    kare(n) { const h = n + ON; if (h < k || !S) sifirla(); while (k < h) adim(); ciz(); },
    /* çizmeden baştan sona koşar: ses için olaylar */
    izle() { sifirla(); while (k < ON + N) adim(); const r = { olaylar: olaylar.slice(), guc: sesler.slice(0, N) }; sifirla(); return r; },
    kutu() { const o = kutu(); if (!o) return null; const f = (x, y) => [(x - K.x.x) * K.z.x + Y.W / 2, (y - K.y.x) * K.z.x + Y.H / 2]; return [...f(o[0], o[1]), ...f(o[2], o[3])]; }, yazilar() { return Y._yazilar; } };
  sifirla();
  if (location.hash === '#kare') return;
  /* canlı oynatma: dokun = durdur / sürdür; ses düğmesi paketlenmiş sesle eş zamanlı */
  const st = document.createElement('style'); st.textContent = 'html,body{margin:0;height:100%;background:#05080f;overflow:hidden}body{display:flex;align-items:center;justify-content:center}#sahne{max-width:100vw;max-height:100vh;width:auto;height:auto;display:block}#ses{position:fixed;right:14px;bottom:14px;min-width:48px;height:48px;border:0;border-radius:24px;padding:0 18px;font:600 16px "Segoe UI",sans-serif;color:#fff;background:rgba(15,23,42,.72);cursor:pointer}'; document.head.appendChild(st);
  let oyna = true, bas = performance.now(), n0 = 0; const sesEl = window.SES_VERI ? new Audio(window.SES_VERI) : null; if (sesEl) sesEl.loop = false; let sesli = false;
  const no = () => n0 + (oyna ? (performance.now() - bas) * .06 : 0);
  if (sesEl) { const b = document.createElement('button'); b.id = 'ses'; b.textContent = 'Sesi aç'; b.onclick = e => { e.stopPropagation(); sesli = !sesli; b.textContent = sesli ? 'Sesi kapat' : 'Sesi aç'; if (sesli && oyna) { sesEl.currentTime = no() / 60; sesEl.play().catch(() => 0); } else sesEl.pause(); }; document.body.appendChild(b); }
  tuval.onclick = () => { if (oyna) { n0 = no(); oyna = false; if (sesEl) sesEl.pause(); } else { bas = performance.now(); oyna = true; if (sesli) { sesEl.currentTime = n0 / 60; sesEl.play().catch(() => 0); } } };
  (function don() { let n = Math.floor(no()); if (n >= N) { n0 = 0; bas = performance.now(); n = 0; if (sesli) { sesEl.currentTime = 0; sesEl.play().catch(() => 0); } } if (oyna) D.kare(n); requestAnimationFrame(don); })();
};
})();
