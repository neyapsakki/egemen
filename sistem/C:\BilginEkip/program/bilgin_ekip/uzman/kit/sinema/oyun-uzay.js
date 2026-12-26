/* OYUN (telefonda parmakla, bilgisayarda okla): gemiyle göktaşlarından kaç, yıldız topla. Topla / kaç / yakala / vur türü tek parmak oyunları için. */
OYUN({
  ad: 'Yıldız Yolu', anlatim: 'Yıldızları topla, göktaşlarından kaç', can: 3, renk: '#ffd166',

  kur(r) { return { x: 0, v: 0, y: 480, dus: [], iz: Y.parcaciklar(), sonra: .6, koruma: 0, gok: Array.from({ length: 110 }, () => [(r() - .5) * 900, (r() - .5) * 1500, r() * .9 + .1]) }; },

  adim(S, dt, g, o) {
    const ist = g.yon ? g.yon * 760 : g.basili ? Y.kis((g.x - S.x) * 9, -900, 900) : 0;            // ok tuşu ya da parmağın olduğu yer
    S.v += (ist - S.v) * Math.min(1, dt * 12); S.x = Y.kis(S.x + S.v * dt, -390, 390); S.koruma -= dt;
    S.sonra -= dt; if (S.sonra <= 0) { S.sonra = .75 / o.zorluk; const iyi = S.r() < .45; S.dus.push({ iyi, x: (S.r() - .5) * 760, y: -800, r: iyi ? 30 : 34 + S.r() * 34, h: (330 + S.r() * 160) * Math.sqrt(o.zorluk), d: S.r() * 6, dd: (S.r() - .5) * 3, k: Array.from({ length: 9 }, () => .78 + S.r() * .3) }); }
    for (let i = S.dus.length - 1; i >= 0; i--) { const q = S.dus[i]; q.y += q.h * dt; q.d += q.dd * dt; const yakin = Math.hypot(q.x - S.x, q.y - S.y) < q.r + 36;
      if (yakin && q.iyi) { o.puan += 1; o.ses('cin', 700 + (o.puan % 8) * 60); o.yazi(q.x, q.y, '+1', '#ffd166'); for (let j = 0; j < 12; j++) Y.sac(S.iz, { x: q.x, y: q.y, vx: (S.r() - .5) * 420, vy: (S.r() - .5) * 420, r: 7, omur: .6, renk: '#ffe08a' }); S.dus.splice(i, 1); }
      else if (yakin && S.koruma <= 0) { S.koruma = 1.4; o.canGit(); for (let j = 0; j < 24; j++) Y.sac(S.iz, { x: S.x, y: S.y, vx: (S.r() - .5) * 700, vy: (S.r() - .5) * 700, r: 12, omur: .7, renk: '#ff8a5c' }); S.dus.splice(i, 1); }
      else if (q.y > 860) S.dus.splice(i, 1); }
    Y.sac(S.iz, { x: S.x + (S.r() - .5) * 14, y: S.y + 50, vx: -S.v * .1, vy: 260, r: 13, buyu: -14, omur: .45, renk: '#6fc3ff' }); Y.parcacikAdim(S.iz, dt);
  },
  /* denetçi bununla oynar: en yakın yıldıza git, göktaşı yaklaşırsa kaç */
  bot(S) { const kaya = S.dus.filter(q => !q.iyi && q.y > -250 && q.y < S.y + 60 && Math.abs(q.x - S.x) < q.r + 95).sort((a, b) => b.y - a.y)[0], y = S.dus.filter(q => q.iyi && q.y < S.y).sort((a, b) => b.y - a.y)[0]; return { x: kaya ? S.x + (S.x >= kaya.x ? 1 : -1) * (Math.abs(S.x) > 330 && S.x * (S.x - kaya.x) > 0 ? -400 : 260) : y ? y.x : 0 }; },

  arka(c, S, t) { Y.arkaplan(c, ['#1a1446', '#0c0b26', '#05060f'], 1.4); Y.parilti(c, 660, 380, 520, '#7a3cff', .20); Y.parilti(c, 180, 1100, 460, '#1c7dff', .16); for (const [x, y, z] of S.gok) { const q = ((y + t * 130 * z + 750) % 1500 + 1500) % 1500; c.fillStyle = `rgba(220,230,255,${.25 + .6 * z})`; c.fillRect(x + 450, q, 1 + 2.4 * z, 1 + 5 * z); } },
  ciz(c, S, t) {
    Y.parcacikCiz(c, S.iz, '#ffffff', .75);
    for (const q of S.dus) { c.save(); c.translate(q.x, q.y); if (q.iyi) { Y.parilti(c, 0, 0, 78, '#ffd166', .5); c.rotate(q.d); c.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, r = i % 2 ? 14 : 32; c.lineTo(Math.sin(a) * r, -Math.cos(a) * r); } c.closePath(); const g = c.createLinearGradient(-20, -30, 20, 30); g.addColorStop(0, '#fff6c9'); g.addColorStop(1, '#ffab1f'); c.fillStyle = g; c.fill(); }
      else { const n = q.k.map((k, i) => { const a = i / q.k.length * Y.TAU + q.d; return [Math.cos(a) * q.r * k * 1.12, Math.sin(a) * q.r * k * 1.12]; }); Y.yumusak(c, n, true); const g = c.createRadialGradient(-q.r * .4, -q.r * .45, 2, 0, 0, q.r * 1.2); g.addColorStop(0, '#c9a58c'); g.addColorStop(.5, '#7d5c50'); g.addColorStop(1, '#2f2026'); c.fillStyle = g; c.fill(); c.fillStyle = 'rgba(25,14,18,.4)'; for (const [a, d, r] of [[1, .4, .2], [3, .5, .15], [5, .3, .12]]) { c.beginPath(); c.arc(Math.cos(a + q.d) * q.r * d, Math.sin(a + q.d) * q.r * d, q.r * r, 0, Y.TAU); c.fill(); } } c.restore(); }
    c.save(); c.translate(S.x, S.y); c.rotate(S.v * .00035); if (S.koruma > 0) c.globalAlpha = .45 + .4 * Math.sin(t * 40); Y.golgeli(c, () => { c.beginPath(); c.moveTo(0, -62); c.quadraticCurveTo(26, -20, 22, 34); c.lineTo(58, 52); c.lineTo(20, 48); c.lineTo(-20, 48); c.lineTo(-58, 52); c.lineTo(-22, 34); c.quadraticCurveTo(-26, -20, 0, -62); const g = c.createLinearGradient(-40, 0, 44, 0); g.addColorStop(0, '#f5f8ff'); g.addColorStop(.5, '#b9c8e6'); g.addColorStop(1, '#5a6b94'); c.fillStyle = g; c.fill(); }, { dx: 0, dy: 10, bulanik: 20 }); Y.kure(c, 0, -14, 13, '#3aa8ff'); c.restore();
  },
});
