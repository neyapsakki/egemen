/* Ürün tanıtımı: sıcak ışıkta, dumanı tüten somun ekmek; kamera yavaşça yaklaşır, yazılar gelir. Reklam, açılış, menü, «taze çıktı» duyurusu gibi işler için. */
const YAZI1 = 'Fırından yeni çıktı', YAZI2 = 'Her sabah taze', MARKA = 'Mahalle Fırını';
const CIZIK = 5;                                   // üstteki bıçak izi sayısı

SAHNE({
  ad: 'Taze ekmek', sure: 10, tohum: 5, isinma: 3,
  kamera: { hiz: 1.6, dolu: .5, yakin: 1.5 },
  yakinlik: t => 1 + .16 * Y.gecis(0, 9, t),        // yavaş yaklaşma
  ses: { ortam: 'firin', muzik: 'sicak', olaylar: { yazi: { tur: 'cin', hz: 784, guc: .4, uzun: 1.6 }, catirti: { tur: 'tik', hz: 2400, guc: .35 } } },

  kur(r) {
    const un = Array.from({ length: 150 }, () => { const a = r() * Y.TAU, u = Math.sqrt(r()); return [Math.cos(a) * u * 330, Math.sin(a) * u * 105, r() * 2.2 + .5, r()]; });
    const leke = Array.from({ length: 90 }, () => { const a = r() * Y.TAU, u = Math.sqrt(r()); return [Math.cos(a) * u * 320, Math.sin(a) * u * 140, r() * 30 + 10, r()]; });
    return { un, leke, buhar: Y.parcaciklar(), toz: Y.tozKur(r, 90, 2200, 1200), bitti: {} };
  },
  adim(S, dt, t, olay) {
    if (S.r() < dt * 34) Y.sac(S.buhar, { x: (S.r() - .5) * 420, y: -120 - S.r() * 40, vx: (S.r() - .5) * 26, vy: -70 - S.r() * 55, r: 26, buyu: 38, omur: 3.6, surt: .12 });
    for (const p of S.buhar) p.vx += Y.gurultu(p.x * .011 + 40, p.y * .007 + t * .35, 2.5) * 120 * dt;
    Y.parcacikAdim(S.buhar, dt);
    for (const [ad, an] of [['yazi', 1.2], ['yazi', 5.2], ['yazi', 8]]) if (t >= an && !S.bitti[an]) { S.bitti[an] = 1; olay(ad, .8); }
    if (t > 0 && t < 4 && S.r() < dt * 2.2) olay('catirti', S.r(), { yan: S.r() * 2 - 1, hz: 1800 + S.r() * 2200 });
  },
  ozne: () => [-390, -300, 390, 170],

  arka(c, S, t) {
    Y.arkaplan(c, ['#4a2410', '#2a1208', '#120703'], 1.35);
    Y.parilti(c, Y.W * .22, Y.H * .16, Y.W * .5, '#ff9a3c', .42 + .03 * Math.sin(t * 7) * Math.sin(t * 3.1));        // fırın ağzının ışığı
    Y.isinlar(c, t * .5, { n: 4, renk: '#ffcf8a', guc: .14, egim: .3 });
  },
  ciz(c, S, t) {
    // ahşap tezgâh
    let g = c.createLinearGradient(0, 60, 0, 700); g.addColorStop(0, '#8a5528'); g.addColorStop(.25, '#6b3d1a'); g.addColorStop(1, '#2c1507'); c.fillStyle = g; c.fillRect(-2600, 60, 5200, 1400);
    c.strokeStyle = 'rgba(30,12,3,.38)'; for (let i = 0; i < 9; i++) { const y = 74 + i * i * 9 + i * 20; c.lineWidth = 1.5 + i * .5; c.beginPath(); for (let x = -1500; x <= 1500; x += 60) c.lineTo(x, y + Y.gurultu(x * .004, i * 3.1) * (5 + i * 2)); c.stroke(); }
    g = c.createRadialGradient(-330, 90, 20, -330, 90, 1100); g.addColorStop(0, 'rgba(255,190,110,.42)'); g.addColorStop(1, 'rgba(255,190,110,0)'); c.fillStyle = g; c.fillRect(-2600, 60, 5200, 1400);
    Y.zeminGolge(c, 60, 150, 480, 70, .7); Y.zeminGolge(c, 10, 158, 345, 20, .95);
    // somun: alt kabuk, üst kabuk, ışık
    const som = () => { c.beginPath(); c.moveTo(-370, 70); c.bezierCurveTo(-385, -70, -215, -205, 0, -208); c.bezierCurveTo(215, -205, 385, -70, 370, 70); c.bezierCurveTo(362, 140, 300, 160, 190, 160); c.lineTo(-190, 160); c.bezierCurveTo(-300, 160, -362, 140, -370, 70); c.closePath(); };
    g = c.createRadialGradient(-150, -150, 30, 0, 0, 440); g.addColorStop(0, '#f6c578'); g.addColorStop(.3, '#dd9440'); g.addColorStop(.62, '#b0601f'); g.addColorStop(.88, '#73340e'); g.addColorStop(1, '#451c07'); c.fillStyle = g; som(); c.fill();
    c.save(); som(); c.clip();
    for (const [x, y, r, u] of S.leke) { const q = c.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, u > .5 ? 'rgba(90,36,8,.20)' : 'rgba(255,205,130,.13)'); q.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = q; c.fillRect(x - r, y - r, 2 * r, 2 * r); }     // kabuğun lekeleri
    for (let i = 0; i < CIZIK; i++) {                                              // bıçak izleri: açılmış, içi açık renk, kenarı kalkık
      const u = (i + .5) / CIZIK * 2 - 1, x = u * 292, k = 1 - u * u, h = 58 + 66 * k, y = -52 - 72 * k; c.save(); c.translate(x, y); c.rotate(.42 + u * .22);
      const kes = e => { c.beginPath(); c.moveTo(0, -h); c.quadraticCurveTo(e, 0, 0, h); c.quadraticCurveTo(-e, 0, 0, -h); };
      c.fillStyle = 'rgba(66,24,4,.75)'; c.save(); c.translate(5, 6); kes(50); c.fill(); c.restore(); const q = c.createLinearGradient(-24, 0, 26, 0); q.addColorStop(0, '#c98238'); q.addColorStop(.45, '#fbe2ae'); q.addColorStop(1, '#e0a257'); c.fillStyle = q; kes(42); c.fill();
      c.strokeStyle = 'rgba(150,84,30,.35)'; c.lineWidth = 1.6; for (let j = -3; j <= 3; j++) { c.beginPath(); c.moveTo(-15 + Math.abs(j) * 3, j * h * .22); c.quadraticCurveTo(0, j * h * .22 + 5, 15 - Math.abs(j) * 3, j * h * .22 - 2); c.stroke(); }
      c.strokeStyle = 'rgba(255,226,170,.75)'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, -h); c.quadraticCurveTo(-42, 0, 0, h); c.stroke(); c.restore();
    }
    for (const [x, y, r, u] of S.un) { c.fillStyle = `rgba(255,246,228,${.28 + .4 * u})`; c.beginPath(); c.arc(x, y - 92 + 18 * Math.abs(x) / 330 * Math.abs(x) / 100, r, 0, Y.TAU); c.fill(); }                         // un serpintisi
    g = c.createLinearGradient(0, 40, 0, 165); g.addColorStop(0, 'rgba(40,12,2,0)'); g.addColorStop(1, 'rgba(40,12,2,.72)'); c.fillStyle = g; c.fillRect(-400, 40, 800, 130); c.restore();
    c.save(); c.globalCompositeOperation = 'lighter'; c.strokeStyle = 'rgba(255,214,150,.5)'; c.lineWidth = 5; c.filter = 'blur(3px)'; c.beginPath(); c.moveTo(-352, 10); c.bezierCurveTo(-330, -90, -200, -190, -20, -201); c.stroke(); c.restore();          // sol üst kenar ışığı
    Y.parcacikCiz(c, S.buhar, '#ffeedd', .075, false); Y.toz(c, S.toz, t, '#ffd9a0', .35);
  },
  on(c, S, t) {
    Y.vinyet(c, .62); const k = Y.gecis(7.8, 8.6, t);
    Y.altyazi(c, t, 1, 4.6, YAZI1, { boy: 74, yer: .87, kalin: 700, renk: '#fff1d8' }); Y.altyazi(c, t, 5, 7.8, YAZI2, { boy: 74, yer: .87, kalin: 700, renk: '#fff1d8' });
    Y.yazi(c, MARKA, Y.W / 2, Y.H * .87, { boy: 84, renk: '#ffd691', gorunur: k });
  },
});
