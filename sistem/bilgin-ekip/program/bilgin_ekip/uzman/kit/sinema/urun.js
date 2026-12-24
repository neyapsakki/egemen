/* Ürün / yemek / dükkân tanıtımı: GERÇEK FOTOĞRAF üstüne yavaş kamera, buhar, ışık geçişi, yazı ve müzik. Ekmek, tatlı, tabak, vitrin, araç gibi gerçek görünmesi gereken her şey için; fotoğraf kullanıcıdan ya da resim_uret'ten gelir. */
const YAZILAR = [[.8, 4.2, 'Fırından yeni çıktı'], [4.6, 7.6, 'Her sabah taze']], MARKA = 'Mahalle Fırını';
const BUHAR = { x: .5, y: .42, en: .45, guc: 1 };         // buharın çıktığı yer (fotoğrafın eni / boyu 0..1), genişliği; istenmiyorsa guc: 0
const BAKIS = [[.50, .50, 1.00], [.50, .46, 1.16]];       // kamera: başta ve sonda [x, y, yakınlık] (fotoğrafta ürünün ortası)

SAHNE({
  ad: 'Ürün tanıtımı', sure: 10, boy: [1080, 1920], tohum: 5, isinma: 3,      // yatay video için boy: [1920, 1080]
  foto: { urun: 'urun.jpg' },                                                // bu dosya .js'in yanında durmalı
  kamera: { sabit: true },
  ses: { ortam: 'firin', muzik: 'sicak', olaylar: { yazi: { tur: 'cin', hz: 784, guc: .35, uzun: 1.6 } } },

  kur(r) { return { buhar: Y.parcaciklar(), toz: Y.tozKur(r, 60, Y.W * 1.2, Y.H * 1.2), son: -1 }; },
  /* fotoğrafın ekrandaki yeri: ekranı tam doldurur, taşan kenar kırpılır, kamera asla fotoğrafın dışına çıkmaz */
  adim(S, dt, t, olay) {
    const u = Y.gecis(0, 10, t), k = BAKIS[0].map((v, i) => v + (BAKIS[1][i] - v) * u), f = Y.foto.urun, o = Math.max(Y.W / f.width, Y.H / f.height) * k[2], w = f.width * o, h = f.height * o;
    S.yer = { x: Y.kis(Y.W / 2 - k[0] * w, Y.W - w, 0), y: Y.kis(Y.H / 2 - k[1] * h, Y.H - h, 0), w, h };
    const b = S.yer, g = Math.min(Y.W, Y.H) / 1080;
    if (BUHAR.guc && S.r() < dt * 24 * BUHAR.guc) Y.sac(S.buhar, { x: b.x + (BUHAR.x + (S.r() - .5) * BUHAR.en) * b.w, y: b.y + BUHAR.y * b.h, vx: (S.r() - .5) * 24 * g, vy: (-80 - S.r() * 60) * g, r: 30 * g, buyu: 46 * g, omur: 3.6, surt: .1 });
    for (const p of S.buhar) p.vx += Y.gurultu(p.x * .008 / g + 40, p.y * .006 / g + t * .35, 2.5) * 120 * g * dt;
    Y.parcacikAdim(S.buhar, dt);
    const n = YAZILAR.filter(y => t >= y[0]).length + (t >= 8); if (n > S.son && S.son >= 0) olay('yazi', .8); S.son = n;
  },
  arka(c, S, t) {
    const b = S.yer; c.imageSmoothingQuality = 'high'; c.drawImage(Y.foto.urun, b.x, b.y, b.w, b.h);
    Y.parcacikCiz(c, S.buhar, '#fff4e6', .050, false);
    c.globalCompositeOperation = 'soft-light'; Y.arkaplan(c, ['rgba(255,190,110,.35)', 'rgba(255,150,60,.10)', 'rgba(20,8,0,.35)'], 1.2); c.globalCompositeOperation = 'screen';
    const x = Y.W * (-.6 + 2.2 * Y.gecis(1.5, 6.5, t)), g = c.createLinearGradient(x - Y.W * .3, 0, x + Y.W * .3, Y.H * .25); g.addColorStop(0, 'rgba(255,220,160,0)'); g.addColorStop(.5, 'rgba(255,220,160,.13)'); g.addColorStop(1, 'rgba(255,220,160,0)'); c.fillStyle = g; c.fillRect(0, 0, Y.W, Y.H);      // ürünün üstünden geçen ışık
    c.globalCompositeOperation = 'source-over'; c.translate(Y.W / 2, Y.H / 2); Y.toz(c, S.toz, t, '#ffd9a0', .35);
  },
  on(c, S, t) {
    Y.vinyet(c, .42); const g = c.createLinearGradient(0, Y.H * .66, 0, Y.H); g.addColorStop(0, 'rgba(12,5,0,0)'); g.addColorStop(1, 'rgba(12,5,0,.78)'); c.fillStyle = g; c.fillRect(0, Y.H * .66, Y.W, Y.H * .34);
    const b = Math.min(Y.W, Y.H * .7) * .078; for (const [a, z, m] of YAZILAR) Y.altyazi(c, t, a, z, m, { boy: b, yer: .87, kalin: 700, renk: '#fff3dc' });
    Y.yazi(c, MARKA, Y.W / 2, Y.H * .87, { boy: b * 1.2, renk: '#ffd691', gorunur: Y.gecis(7.8, 8.6, t) });
  },
});
