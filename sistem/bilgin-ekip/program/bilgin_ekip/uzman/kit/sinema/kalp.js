/* Vücut / makine çalışması: iki zamanlı atan kalp, akan kan taneleri, altta kalp grafiği (EKG). Pompa, motor, nabız, organ gibi ritimle çalışan ve içinden bir şey akan işler için. */
const NABIZ = 72;                                                   // dakikadaki atış
const EVRE = t => ((t * NABIZ / 60) % 1 + 1) % 1;                   // 0..1 atışın neresinde
const tepe = (u, m, g) => Math.exp(-(((u - m) / g) ** 2));
const kulak = u => tepe(u, .10, .055), karin = u => u < .22 ? 0 : Math.sin(Math.PI * Y.kis((u - .22) / .34, 0, 1)) ** 1.5;       // önce kulakçık, sonra karıncık kasılır
const ekg = u => .13 * tepe(u, .08, .028) - .14 * tepe(u, .195, .009) + 1 * tepe(u, .215, .010) - .26 * tepe(u, .237, .010) + .26 * tepe(u, .47, .045);

SAHNE({
  ad: 'Kalp nasıl atar', sure: 10, tohum: 9, isinma: 1,
  kamera: { sabit: true },
  ses: { muzik: 'umut', olaylar: { lub: { tur: 'kalp', hz: 46, guc: 1 }, dub: { tur: 'kalp', hz: 66, guc: .55, uzun: .28 } } },

  kur(r) { return { onceki: 0, kan: Array.from({ length: 70 }, () => ({ u: r(), h: .13 + r() * .05, k: r() * 2 - 1, y: r() })), leke: Array.from({ length: 26 }, () => [r() * 420 - 210, r() * 460 - 190, r() * 60 + 30, r()]) }; },
  adim(S, dt, t, olay) {
    const u = EVRE(t); if (S.onceki < .24 && u >= .24) olay('lub', 1); if (S.onceki < .56 && u >= .56) olay('dub', .8); S.onceki = u;
    const it = karin(u) * 1.9 + .25; for (const p of S.kan) p.u = (p.u + p.h * it * dt * 2) % 1;                                   // kan, karıncık kasılınca hızlanır
  },
  arka(c, S, t) { Y.arkaplan(c, ['#1c2f52', '#101b35', '#070d1c'], 1.2); Y.parilti(c, Y.W * .5, Y.H * .42, 640 + 60 * karin(EVRE(t)), '#d6405a', .30 + .16 * karin(EVRE(t))); },

  ciz(c, S, t) {
    const u = EVRE(t), a = kulak(u), k = karin(u); c.translate(0, -120);
    // damarlar: yol + ışık şeridi + içinde akan kan
    const boru = (n, en, r1, r2) => { for (const [w, q] of [[en, r2], [en * .78, r1], [en * .2, Y.saydam(Y.acik(r1, .6), .55)]]) { c.save(); c.strokeStyle = q; c.lineWidth = w; c.lineCap = 'butt'; if (w < en * .5) c.translate(-en * .14, -en * .12); Y.yumusak(c, n, false); c.stroke(); c.restore(); } };
    const aort = [[20, -120], [10, -230], [40, -330], [140, -350], [205, -270], [214, -150], [214, 40]], akc = [[-40, -120], [-20, -215], [-90, -290], [-230, -300], [-330, -285]], ust = [[-150, -60], [-158, -200], [-160, -390]];
    boru(ust, 58, '#4668b4', '#24376e'); boru(aort, 66, '#d23f4a', '#7c1824'); boru(akc, 60, '#5478c6', '#2a4180');
    // gövde: kulakçıklar, karıncıklar (kasılınca daralır, burulur)
    const s = 1 - .085 * k; c.save(); c.rotate(.05 * k); c.scale(s, 1 - .05 * k);
    const kulakcik = (x, y, r, rk) => { const q = r * (1 - .13 * a + .04 * k), g = c.createRadialGradient(x - q * .4, y - q * .5, q * .1, x, y, q); g.addColorStop(0, Y.acik(rk, .5)); g.addColorStop(.5, rk); g.addColorStop(1, Y.acik(rk, -.55)); c.fillStyle = g; c.beginPath(); c.ellipse(x, y, q, q * .84, -.35 * Math.sign(x), 0, Y.TAU); c.fill(); };
    kulakcik(-150, -68, 108, '#a03a55'); kulakcik(142, -84, 98, '#c2414f');
    const govde = () => { c.beginPath(); c.moveTo(-20, -128); c.bezierCurveTo(-130, -165, -255, -60, -226, 60); c.bezierCurveTo(-200, 170, -70, 262, 48, 318); c.bezierCurveTo(92, 334, 118, 306, 140, 262); c.bezierCurveTo(212, 140, 262, 20, 196, -78); c.bezierCurveTo(150, -144, 50, -150, -20, -128); c.closePath(); };
    Y.golgeli(c, () => { const g = c.createRadialGradient(-80, -70, 20, 10, 40, 340); g.addColorStop(0, '#ff9a8c'); g.addColorStop(.28, '#e0505a'); g.addColorStop(.65, '#a8222f'); g.addColorStop(1, '#4e0a16'); c.fillStyle = g; govde(); c.fill(); }, { koyu: .6 });
    c.save(); govde(); c.clip();
    for (const [x, y, r, q] of S.leke) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, q > .5 ? 'rgba(80,0,14,.22)' : 'rgba(255,170,150,.14)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
    for (let i = -7; i <= 8; i++) { c.strokeStyle = `rgba(255,190,180,${.05 + .05 * k})`; c.lineWidth = 3; c.beginPath(); c.moveTo(i * 34 - 60, -150); c.bezierCurveTo(i * 38, 0, i * 26 + 60, 160, 70, 330); c.stroke(); }                 // kas lifleri
    c.lineCap = 'round'; for (const [r, w, d] of [['#f2c26b', 13, 0], ['#8c1520', 7, 9], ['#3b5aa6', 5, -9]]) { c.strokeStyle = r; c.lineWidth = w; c.beginPath(); c.moveTo(20 + d, -130); c.bezierCurveTo(-26 + d, -20, 30 + d, 120, 72 + d, 318); c.stroke(); c.lineWidth = w * .5; for (const [x, y, x2, y2] of [[0, -20, 96, 60], [18, 90, 120, 170], [-4, 20, -120, 70], [26, 140, -60, 190]]) { c.beginPath(); c.moveTo(x + d, y); c.quadraticCurveTo((x + x2) / 2 + d, y + 6, x2, y2); c.stroke(); } }      // yüzey damarları
    c.globalCompositeOperation = 'lighter'; Y.parilti(c, -110, -60, 130, '#fff0e8', .34); Y.parilti(c, 90, 20, 90, '#ffd8d0', .12); c.restore(); c.restore();
    // kan taneleri: mavi gelir, kırmızı gider
    const yer = (n, v) => { const q = v * (n.length - 1), i = Math.min(n.length - 2, Math.floor(q)), f = q - i; return [n[i][0] + (n[i + 1][0] - n[i][0]) * f, n[i][1] + (n[i + 1][1] - n[i][1]) * f]; };
    S.kan.forEach((p, i) => { const [yol, v, rk] = i % 3 === 0 ? [aort, p.u, '#ff7a78'] : i % 3 === 1 ? [akc, p.u, '#9db8ff'] : [ust, 1 - p.u, '#9db8ff'], [x, y] = yer(yol, v), g = Math.sin(Math.PI * v); c.globalAlpha = .9 * Y.gecis(0, .25, g); Y.kure(c, x + p.k * 13, y + p.k * 11, 8.5, rk); }); c.globalAlpha = 1;
  },

  on(c, S, t) {
    Y.vinyet(c, .5); const x0 = Y.W * .14, x1 = Y.W * .86, y = Y.H * .80, L = 4;              // kalp grafiği: son 4 saniye
    c.lineWidth = 1; c.strokeStyle = 'rgba(130,170,230,.13)'; for (let i = 0; i <= 28; i++) { const x = x0 + (x1 - x0) * i / 28; c.beginPath(); c.moveTo(x, y - 110); c.lineTo(x, y + 50); c.stroke(); } for (let j = 0; j <= 3; j++) { c.beginPath(); c.moveTo(x0, y - 110 + j * 53); c.lineTo(x1, y - 110 + j * 53); c.stroke(); }
    c.save(); c.lineJoin = 'round'; c.globalCompositeOperation = 'lighter'; for (const [w, g] of [[12, .10], [4, .95]]) { const q = c.createLinearGradient(x0, 0, x1, 0); q.addColorStop(0, 'rgba(94,234,190,0)'); q.addColorStop(.2, `rgba(94,234,190,${g})`); q.addColorStop(1, `rgba(94,234,190,${g})`); c.strokeStyle = q; c.lineWidth = w; c.beginPath(); for (let i = 0; i <= 900; i++) { const v = i / 900; c.lineTo(x0 + (x1 - x0) * v, y - 95 * ekg(EVRE(t - L * (1 - v)))); } c.stroke(); } c.restore();
    Y.parilti(c, x1, y - 95 * ekg(EVRE(t)), 34, '#a7f3d0', .9);
    const u = EVRE(t); Y.yazi(c, 'Nabız ' + NABIZ, Y.W * .86, Y.H * .13, { boy: 46, hiza: 'right', renk: '#a7f3d0' });
    Y.yazi(c, 'Kulakçıklar kasılır', Y.W * .07, Y.H * .13, { boy: 38, hiza: 'left', gorunur: .35 + .65 * kulak(u) }); Y.yazi(c, 'Karıncıklar kasılır, kan pompalanır', Y.W * .07, Y.H * .195, { boy: 38, hiza: 'left', gorunur: .35 + .65 * karin(u), en: 470 });
    Y.altyazi(c, t, .5, 5, 'Mavi: vücuttan dönen, oksijeni az kan', { yer: .93 }); Y.altyazi(c, t, 5.2, 9.8, 'Kırmızı: oksijen dolu, vücuda giden kan', { yer: .93 });
  },
});
