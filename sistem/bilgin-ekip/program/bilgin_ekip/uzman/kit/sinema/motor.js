/* Makine kesiti: dört zamanlı motor; krank, biyel, piston ve supaplar gerçek geometriyle birbirine bağlı döner. Pompa, kompresör, kol-krank, dişli, mekanizma, «makinenin içi nasıl çalışır» işleri için. */
const R = 78, L = 262, CAP = 176, DEVIR = 34;        // krank yarıçapı, biyel boyu, silindir çapı (birim) ve gösterilen devir (dakikada; yavaş ki izlenebilsin)
const KY = 235, BAS = -205;                           // krank merkezinin ve silindir tavanının yüksekliği
const ZAMAN = [['1  Emme', 'Emme supabı açık, karışım içeri dolar', '#5cc8ff'], ['2  Sıkıştırma', 'Supaplar kapalı, karışım sıkışır', '#c9a6ff'], ['3  Ateşleme', 'Buji çakar, gaz pistonu iter: iş burada yapılır', '#ff8a3c'], ['4  Egzoz', 'Egzoz supabı açık, yanık gaz çıkar', '#9aa7b8']];
const aci = t => t * DEVIR / 60 * Y.TAU;             // krankın açısı; 0 = piston en üstte. Bir çevrim iki tur (4π)
const pim = a => KY - R * Math.cos(a) - Math.sqrt(L * L - (R * Math.sin(a)) ** 2);      // piston piminin yüksekliği: kol-krank bağıntısı
const evre = a => ((a / Math.PI) % 4 + 4) % 4;       // 0-1 emme, 1-2 sıkıştırma, 2-3 ateşleme, 3-4 egzoz
const kaldir = (e, b) => Math.sin(Math.PI * Y.kis(e - b, 0, 1)) ** .8 * 26;              // supabın açıklığı
const celik = (c, x0, x1, a, b) => { const g = c.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, b); g.addColorStop(.28, a); g.addColorStop(.42, '#ffffff'); g.addColorStop(.6, a); g.addColorStop(1, b); return g; };

SAHNE({
  ad: 'Dört zamanlı motor nasıl çalışır', sure: 14, tohum: 11, isinma: 0,
  kamera: { sabit: true },
  ses: { surekli: 'motor', olaylar: { cak: { tur: 'vurus', hz: 70, guc: .9 }, supap: { tur: 'tik', hz: 1500, guc: .25 } } },
  sesGucu: (S, t) => .12 + .25 * S.yanma,

  kur(r) { return { e: 0, yanma: 0, gaz: Y.parcaciklar(), kiv: 0, tane: Array.from({ length: 64 }, () => [r() * 2 - 1, r(), r(), r() * 6]) }; },
  adim(S, dt, t, olay) {
    const a = aci(Math.max(0, t)), e = evre(a);
    if (S.e < 2 && e >= 2 && e < 3) { olay('cak', 1); S.yanma = 1; S.kiv = 1; } if (S.e > 3.5 && e < .5 || S.e < 3 && e >= 3) olay('supap', .6); S.e = e;
    S.yanma *= Math.exp(-dt * 2.2); S.kiv *= Math.exp(-dt * 9);
    if (e < 1 && S.r() < dt * 40) Y.sac(S.gaz, { x: -165 + S.r() * 20, y: BAS - 58 + S.r() * 12, vx: 210, vy: 20, r: 8, buyu: 4, omur: .5, renk: '#6fd0ff' });
    if (e >= 3 && S.r() < dt * 70) Y.sac(S.gaz, { x: 46 + S.r() * 14, y: BAS - 30, vx: 90 + S.r() * 70, vy: -70 - S.r() * 40, r: 10, buyu: 18, omur: 1.3, renk: '#98a2b0', surt: .6 });
    Y.parcacikAdim(S.gaz, dt);
  },

  arka(c, S, t) { Y.arkaplan(c, ['#243247', '#141d2c', '#080c14'], 1.2); Y.parilti(c, Y.W * .5, Y.H * .3, 760, '#5b86c9', .20); },

  ciz(c, S, t) {
    c.translate(0, -34); c.scale(1.2, 1.2);
    const a = aci(t), e = evre(a), py = pim(a), kx = R * Math.sin(a), ky = KY - R * Math.cos(a), ust = py - 64, r = CAP / 2;
    // gövde kesiti: kanallı silindir duvarları ve karter
    c.fillStyle = '#3c4a5e'; c.beginPath(); c.roundRect(-r - 58, BAS - 74, CAP + 116, 74, 14); c.fill();
    for (const y of [-1, 1]) { const x = y * (r + 29); c.fillStyle = celik(c, x - 29, x + 29, '#8c9bb0', '#3a475a'); c.fillRect(x - 29, BAS, 58, 318); c.fillStyle = 'rgba(72,170,255,.38)'; for (let i = 0; i < 4; i++) { c.beginPath(); c.roundRect(x - 13, BAS + 24 + i * 62, 26, 44, 10); c.fill(); } }      // mavi: soğutma suyu
    c.strokeStyle = '#4a5a70'; c.lineWidth = 26; c.beginPath(); c.arc(0, KY, 138, -.95, Math.PI + .95); c.stroke(); c.fillStyle = 'rgba(8,12,20,.65)'; c.beginPath(); c.arc(0, KY, 125, 0, Y.TAU); c.fill(); c.fillStyle = 'rgba(214,150,40,.55)'; c.beginPath(); c.arc(0, KY, 125, .55, Math.PI - .55); c.fill();                     // karterdeki yağ
    // yanma odası: zamanın rengi, ateşlemede parlar
    const z = Math.min(3, Math.floor(e)), sik = Y.kis(1 - (ust - BAS) / (2 * R + 20), 0, 1); c.fillStyle = Y.saydam(ZAMAN[z][2], z === 1 ? .16 + .34 * sik : z === 2 ? .20 + .55 * S.yanma : .16); c.fillRect(-r, BAS, CAP, ust - BAS);
    c.save(); c.beginPath(); c.rect(-r, BAS, CAP, ust - BAS); c.clip(); Y.parilti(c, 0, BAS + 10, 210, '#ffb14a', S.yanma); Y.parilti(c, 0, BAS + 6, 90, '#fff6d8', S.yanma); c.restore();
    // gaz taneleri: silindirin hacmine yayılır; hacim küçülünce kendiliğinden sıklaşır (sıkıştırma böyle görülür)
    S.tane.forEach(([u, v, w, f], i) => { const dolu = e < 1 ? Y.gecis(w * .8, w * .8 + .2, e) * Y.gecis(0, .3, e) : e < 3 ? 1 : 1 - Y.gecis(w * .75, w * .75 + .25, e - 3); if (dolu < .02) return; const x = u * (r - 12) + Math.sin(t * 5 + f) * 3, y = BAS + 12 + v * Math.max(4, ust - BAS - 24) + Math.cos(t * 4 + f) * 2, rk = e < 2 ? '#8fdcff' : e < 3 ? Y.karis('#ff9d45', '#fff0b0', S.yanma) : '#a9b2bf'; c.fillStyle = Y.saydam(rk, .9 * dolu); c.beginPath(); c.arc(x, y, 4.2, 0, Y.TAU); c.fill(); });
    // supaplar, kanallar, buji
    for (const [x, b, rk] of [[-46, 0, '#5cc8ff'], [46, 3, '#9aa7b8']]) { const k = kaldir(e, b), yn = Math.sign(x); c.strokeStyle = Y.saydam(rk, .55); c.lineWidth = 34; c.beginPath(); c.moveTo(x, BAS - 6); c.quadraticCurveTo(x, BAS - 52, x + yn * 125, BAS - 56); c.stroke(); c.fillStyle = celik(c, x - 7, x + 7, '#cfd8e3', '#6b7788'); c.fillRect(x - 5, BAS - 128 + k, 10, 128); c.beginPath(); c.moveTo(x - 30, BAS + 9 + k); c.lineTo(x + 30, BAS + 9 + k); c.lineTo(x + 7, BAS - 9 + k); c.lineTo(x - 7, BAS - 9 + k); c.fill(); c.strokeStyle = '#b9c4d2'; c.lineWidth = 4; for (let i = 0; i < 5; i++) { const y = BAS - 122 + k + i * (44 - k) / 5; c.beginPath(); c.moveTo(x - 15, y); c.lineTo(x + 15, y + 5); c.stroke(); } }
    c.fillStyle = '#f2f4f7'; c.fillRect(-8, BAS - 118, 16, 62); c.fillStyle = '#8b96a5'; c.fillRect(-11, BAS - 58, 22, 60); c.fillStyle = '#c9d2dd'; c.fillRect(-3, BAS, 6, 9); if (S.kiv > .05) { Y.parilti(c, 0, BAS + 12, 46, '#a9dcff', S.kiv); c.strokeStyle = `rgba(255,255,255,${S.kiv})`; c.lineWidth = 2.5; c.beginPath(); c.moveTo(0, BAS + 8); c.lineTo(5, BAS + 14); c.lineTo(-3, BAS + 19); c.lineTo(2, BAS + 26); c.stroke(); }
    Y.parcacikCiz(c, S.gaz, '#ffffff', .34);
    // krank: karşı ağırlık, kol, muylu
    c.save(); c.translate(0, KY); c.rotate(a); let g = c.createRadialGradient(-20, 30, 10, 0, 40, 130); g.addColorStop(0, '#b9c4d2'); g.addColorStop(1, '#4a5666'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, 108, .42, Math.PI - .42); c.lineTo(-34, -R - 6); c.arc(0, -R, 34, Math.PI, 0); c.closePath(); c.fill(); c.restore();
    // biyel: krank muylusundan piston pimine
    const ba = Math.atan2(kx, ky - py); c.save(); c.translate(0, py); c.rotate(-ba); g = c.createLinearGradient(-26, 0, 26, 0); g.addColorStop(0, '#6d7b8d'); g.addColorStop(.4, '#e9eef4'); g.addColorStop(1, '#66738a'); c.fillStyle = g; c.beginPath(); c.moveTo(-13, 10); c.lineTo(-20, L - 24); c.lineTo(20, L - 24); c.lineTo(13, 10); c.fill(); c.fillStyle = 'rgba(40,52,68,.45)'; c.beginPath(); c.moveTo(-5, 34); c.lineTo(-9, L - 48); c.lineTo(9, L - 48); c.lineTo(5, 34); c.fill(); for (const [y, q] of [[0, 25], [L, 40]]) { c.fillStyle = g; c.beginPath(); c.arc(0, y, q, 0, Y.TAU); c.fill(); } c.restore();
    Y.kure(c, kx, ky, 25, '#8794a6'); Y.kure(c, 0, KY, 22, '#5d6a7c');
    // piston: gövde, segmanlar, pim
    c.save(); c.globalAlpha = .93; c.fillStyle = celik(c, -r + 3, r - 3, '#c3ccd8', '#6a7688'); c.beginPath(); c.roundRect(-r + 3, ust, CAP - 6, 116, [8, 8, 16, 16]); c.fill(); c.restore(); for (let i = 0; i < 3; i++) { c.fillStyle = i === 2 ? '#8a6a34' : '#2c3644'; c.fillRect(-r, ust + 13 + i * 15, CAP, 6); } c.fillStyle = 'rgba(30,40,54,.55)'; c.beginPath(); c.arc(0, py, 30, 0, Y.TAU); c.fill(); Y.kure(c, 0, py, 17, '#aab5c4');
  },

  on(c, S, t) {
    Y.vinyet(c, .5); const e = evre(aci(t)), z = Math.min(3, Math.floor(e));
    ZAMAN.forEach(([ad, , rk], i) => { const y = Y.H * .30 + i * 92, s = i === z; c.fillStyle = s ? Y.saydam(rk, .22) : 'rgba(255,255,255,.04)'; c.beginPath(); c.roundRect(Y.W * .055, y - 34, 400, 68, 12); c.fill(); c.fillStyle = Y.saydam(rk, s ? 1 : .35); c.fillRect(Y.W * .055, y - 34, 7, 68); if (s) c.fillRect(Y.W * .055, y + 30, 400 * (e - z), 4); Y.yazi(c, ad, Y.W * .055 + 30, y, { boy: 38, hiza: 'left', gorunur: s ? 1 : .45 }); });
    Y.yazi(c, ZAMAN[z][1], Y.W / 2, Y.H * .945, { boy: 42, kalin: 600 }); Y.yazi(c, 'Bir çevrim = krankın iki turu', Y.W * .945, Y.H * .12, { boy: 32, hiza: 'right', kalin: 600, renk: '#c6d2e2' });
  },
});
