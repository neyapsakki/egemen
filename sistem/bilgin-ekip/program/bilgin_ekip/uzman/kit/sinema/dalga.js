/* Bilim / ders: uzayda ilerleyen elektromanyetik dalga (3 boyutlu, dönen bakış, oklar, etiketler). Dalga, alan, yörünge, atom, mıknatıs, vektör gibi «görünmeyeni gösterme» işleri için. */
const DALGABOYU = 620, HIZ = 300, GENLIK = 235, UZUN = 1500;           // birim: ekran birimi; HIZ: dalganın saniyede aldığı yol
const alan = (x, t) => Math.sin(Y.TAU * (x - HIZ * t) / DALGABOYU);    // E ve B aynı anda tepe yapar, birbirine diktir
const E_RENK = '#ff6b5e', B_RENK = '#4fb4ff', YON = '#ffd36b';

SAHNE({
  ad: 'Elektromanyetik dalga', sure: 12, tohum: 3, isinma: 1,
  kamera: { sabit: true },
  ses: { ortam: 'uzay', muzik: 'gizem', olaylar: { tepe: { tur: 'cin', hz: 523, guc: .35, uzun: 1.4 } } },

  kur(r) { return { yildiz: Array.from({ length: 260 }, () => [r() * Y.W, r() * Y.H, r() * 1.5 + .3, r() * 6]), son: 0 }; },

  adim(S, dt, t, olay) { const v = alan(UZUN / 2, t); if (v > .98 && S.son <= .98) olay('tepe', .8, { yan: .5 }); S.son = v; },     // sağ uca her tepe vardığında çın

  arka(c, S, t) {
    Y.arkaplan(c, ['#0a1430', '#060b1c', '#02040b'], 1.3);
    for (const [x, y, r, f] of S.yildiz) { c.fillStyle = `rgba(200,220,255,${.25 + .25 * Math.sin(t * 1.3 + f)})`; c.beginPath(); c.arc(x, y, r, 0, Y.TAU); c.fill(); }
    Y.parilti(c, Y.W * .5, Y.H * .5, Y.W * .42, '#2850a8', .22);
  },

  ciz(c, S, t) {
    const p = Y.uc(-.5 + .55 * Y.gecis(1, 11, t), .30 + .10 * Math.sin(t * .35), 2100, 1750);   // dönüş, eğim, uzaklık, odak
    // zemin ızgarası
    c.lineWidth = 1; for (let i = -6; i <= 6; i++) { for (const [a, b] of [[p(i * 160, -330, -500), p(i * 160, -330, 500)], [p(-960, -330, i * 83), p(960, -330, i * 83)]]) { c.strokeStyle = `rgba(110,150,230,${.17 - Math.abs(i) * .018})`; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); } }
    // ilerleme ekseni
    const e0 = p(-UZUN / 2 - 90, 0, 0), e1 = p(UZUN / 2 + 170, 0, 0); Y.ok(c, e0[0], e0[1], e1[0], e1[1], YON, 4);
    // iki alan: her biri yüzey + oklar + parlak tepe çizgisi. Yön kuralı: E yukarı iken B bize doğru (z eksi), dalga sağa → E × B = ilerleme
    for (const [rk, f] of [[B_RENK, v => [0, -v]], [E_RENK, v => [v, 0]]]) {
      const n = 120, uc = []; for (let i = 0; i <= n; i++) { const x = (i / n - .5) * UZUN, [y, z] = f(alan(x, t) * GENLIK); uc.push(p(x, y, z)); }
      const a = p(-UZUN / 2, 0, 0), b = p(UZUN / 2, 0, 0); c.fillStyle = Y.saydam(rk, .13); c.beginPath(); c.moveTo(a[0], a[1]); for (const q of uc) c.lineTo(q[0], q[1]); c.lineTo(b[0], b[1]); c.fill();
      for (let i = 0; i <= 40; i++) { const x = (i / 40 - .5) * UZUN, [y, z] = f(alan(x, t) * GENLIK), k = p(x, 0, 0), q = p(x, y, z); Y.ok(c, k[0], k[1], q[0], q[1], Y.saydam(rk, .85), 3.2 * k[2]); }
      c.save(); c.globalCompositeOperation = 'lighter'; c.lineJoin = 'round'; for (const [w, g] of [[16, .10], [8, .22], [3, .95]]) { c.strokeStyle = Y.saydam(rk, g); c.lineWidth = w; c.beginPath(); uc.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke(); } c.restore();
    }
    S.et = [e1[0] + Y.W / 2, e1[1] + Y.H / 2];      // ok ucunun ekrandaki yeri
  },

  on(c, S, t) {
    Y.vinyet(c, .5); const g = Y.gecis(.4, 1.4, t);
    [['Elektrik alanı (E)', E_RENK], ['Manyetik alan (B)', B_RENK], ['İlerleme yönü', YON]].forEach(([ad, rk], i) => { const y = 90 + i * 54; c.globalAlpha = g; c.fillStyle = rk; c.beginPath(); c.arc(110, y, 11, 0, Y.TAU); c.fill(); c.globalAlpha = 1; Y.yazi(c, ad, 138, y, { boy: 32, hiza: 'left', gorunur: g }); });
    Y.yazi(c, 'ışık hızı', S.et[0], S.et[1] - 74, { boy: 28, renk: YON, gorunur: g });
    Y.altyazi(c, t, .5, 4, 'Elektrik ve manyetik alan birbirine diktir'); Y.altyazi(c, t, 4.2, 8, 'İkisi aynı anda büyür, aynı anda küçülür'); Y.altyazi(c, t, 8.2, 11.8, 'Dalga boşlukta ışık hızıyla ilerler: saniyede 300.000 km');
  },
});
