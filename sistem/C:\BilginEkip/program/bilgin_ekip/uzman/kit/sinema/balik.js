/* Canlı / doğa: omurgasıyla yüzen balık, su ışığı, takip kamerası. Balık, kuş, yılan, denizanası, kurt, ip, dokunaç gibi kıvrılarak hareket eden her şey için. */
const N = 22, L = 17;                                     // omurga: 22 eklem, araları 17 birim
const en = u => 46 * Math.pow(Math.sin(Math.PI * Math.min(1, u * .9 + .1)), .7) * (1 - u * .55) + 3;   // u: 0 baş, 1 kuyruk → yarı genişlik
const rota = t => [620 * Math.sin(t * .55), 260 * Math.sin(t * 1.1 + .6)];                            // baş nereye gider

SAHNE({
  ad: 'Yüzen balık', sure: 8, tohum: 7, isinma: 2.5,
  kamera: { hiz: 3.2, dolu: .42, yakin: 1.5 },
  ses: { ortam: 'su', surekli: 'su', olaylar: { atil: { tur: 'hisirti', guc: .5 } } },

  kur(r) { const b = rota(0); return { o: Y.omurga(N, L, b[0], b[1]), hiz: 0, toz: Y.tozKur(r, 170), bal: Y.parcaciklar() }; },

  adim(S, dt, t, olay) {
    const h = rota(t), b = S.o[0], ex = b[0], ey = b[1], a = Math.atan2(h[1] - b[1], h[0] - b[0]), sal = Math.sin(t * 9) * 40;
    b[0] += (h[0] - b[0]) * 4 * dt - Math.sin(a) * sal * dt; b[1] += (h[1] - b[1]) * 4 * dt + Math.cos(a) * sal * dt;
    Y.surukle(S.o, L);
    const v = Math.hypot(b[0] - ex, b[1] - ey) / dt;
    if (v > 330 && S.hiz <= 330) olay('atil', v / 500, { yan: b[0] / 900 });
    S.hiz = v;
    if (S.r() < dt * 5) Y.sac(S.bal, { x: b[0], y: b[1] - 20, vx: S.r() * 30 - 15, vy: -60 - S.r() * 60, r: 3 + S.r() * 5, omur: 2.5 });
    Y.parcacikAdim(S.bal, dt);
  },
  sesGucu: S => S.hiz / 900,
  ozne: S => { const x = S.o.map(p => p[0]), y = S.o.map(p => p[1]); return [Math.min(...x) - 90, Math.min(...y) - 95, Math.max(...x) + 60, Math.max(...y) + 95]; },

  arka(c, S, t) { Y.arkaplan(c, ['#2a9bb8', '#0b4a6b', '#031425'], 1.1); Y.isinlar(c, t); },

  ciz(c, S, t) {
    Y.toz(c, S.toz, t);
    for (const p of S.bal) { c.strokeStyle = `rgba(210,245,255,${.5 * (1 - p.yas / p.omur)})`; c.lineWidth = 1.6; c.beginPath(); c.arc(p.x, p.y, p.r, 0, Y.TAU); c.stroke(); }
    const o = S.o, son = o[N - 1], ka = Y.yon(o, N - 2) + Math.PI + Math.sin(t * 9 - 2.2) * .35;
    // kuyruk yüzgeci: gövdeye gecikmeli
    c.save(); c.translate(son[0], son[1]); c.rotate(ka); let g = c.createLinearGradient(0, -70, 0, 70); g.addColorStop(0, '#ffd08a'); g.addColorStop(1, '#a8341a'); c.fillStyle = g; c.globalAlpha = .9;
    c.beginPath(); c.moveTo(-14, 0); c.quadraticCurveTo(50, -30, 112, -80); c.quadraticCurveTo(80, 0, 112, 80); c.quadraticCurveTo(50, 30, -14, 0); c.fill();
    c.strokeStyle = 'rgba(120,30,10,.35)'; c.lineWidth = 2; for (let i = -3; i <= 3; i++) { c.beginPath(); c.moveTo(4, i * 2); c.quadraticCurveTo(50, i * 9, 92, i * 20); c.stroke(); } c.restore();
    // yan yüzgeçler
    for (const yn of [-1, 1]) { const p = o[6]; c.save(); c.translate(p[0], p[1]); c.rotate(Y.yon(o, 6)); c.scale(1, yn); c.rotate(.25 * Math.sin(t * 5 + yn)); g = c.createLinearGradient(0, 20, -40, 110); g.addColorStop(0, yn < 0 ? '#ffc27a' : '#d9602a'); g.addColorStop(1, 'rgba(255,190,120,.25)'); c.fillStyle = g; c.beginPath(); c.moveTo(12, 26); c.quadraticCurveTo(-10, 95, -78, 112); c.quadraticCurveTo(-60, 60, -26, 24); c.fill(); c.restore(); }
    // gövde: boydan renk geçişi; hacim() ışığı hep sol üstten verir
    g = c.createLinearGradient(o[0][0], o[0][1], son[0], son[1]); g.addColorStop(0, '#ffb45a'); g.addColorStop(.35, '#f47a2a'); g.addColorStop(1, '#b8321a');
    let yan; Y.golgeli(c, () => { c.fillStyle = g; yan = Y.govde(c, o, en, 1.7); c.fill(); });
    // pullar ve suyun parıltısı yalnız gövdenin içinde
    c.save(); Y.govde(c, o, en, 1.7); c.clip(); Y.hacim(c, yan); const [A, B] = yan;
    for (let i = 4; i < N - 2; i++) for (let j = -2; j <= 2; j++) { const s = (j + 2 + (i % 2) * .5) / 4.6; c.strokeStyle = `rgba(255,235,200,${.2 - .03 * Math.abs(j)})`; c.lineWidth = 1.6; c.beginPath(); c.arc(A[i][0] * (1 - s) + B[i][0] * s, A[i][1] * (1 - s) + B[i][1] * s, 9, .4, 3.6); c.stroke(); }
    c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 7; i++) { const p = o[2 + i * 2], q = Math.sin(t * 2.1 + i * 2.4); c.strokeStyle = `rgba(255,250,220,${.06 + .05 * q})`; c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); c.moveTo(p[0] - 30, p[1] - 46); c.quadraticCurveTo(p[0] + 20 * q, p[1] - 10, p[0] + 30, p[1] + 30); c.stroke(); } c.restore();
    // solungaç ve göz
    c.save(); c.translate(o[1][0], o[1][1]); c.rotate(Y.yon(o, 1)); c.strokeStyle = 'rgba(110,25,10,.45)'; c.lineWidth = 3; c.beginPath(); c.arc(-44, 0, 30, -1.1, 1.1); c.stroke();
    c.fillStyle = '#fff7e2'; c.beginPath(); c.arc(6, -15, 9.5, 0, Y.TAU); c.fill(); c.fillStyle = '#10131c'; c.beginPath(); c.arc(8.5, -15, 5.8, 0, Y.TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(7, -17.5, 2, 0, Y.TAU); c.fill(); c.restore();
  },
  on(c, S, t) { Y.vinyet(c, .6); },
});
