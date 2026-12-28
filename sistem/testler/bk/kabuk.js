/* Firefox «browser» API'sinin test kabuğu: arka plan ve içerik betiği ayrı kapsamlarda, aynı sayfada çalışır. */
(function () {
  var store = {}, chg = [], bgL = [], csL = [], tabs = [], alarms = [];
  function kopya(x) { return x === undefined ? undefined : JSON.parse(JSON.stringify(x)); }
  var storage = { local: {
    get: function (k) { var o = {}; var ad = k == null ? Object.keys(store) : typeof k === 'string' ? [k] : Array.isArray(k) ? k : Object.keys(k);
      ad.forEach(function (a) { if (a in store) o[a] = kopya(store[a]); }); return Promise.resolve(o); },
    set: function (o) { var c = {}; Object.keys(o).forEach(function (a) { c[a] = { oldValue: store[a], newValue: kopya(o[a]) }; store[a] = kopya(o[a]); });
      setTimeout(function () { chg.forEach(function (f) { f(c, 'local'); }); }); return Promise.resolve(); },
    remove: function (k) { (Array.isArray(k) ? k : [k]).forEach(function (a) { delete store[a]; }); setTimeout(function () { chg.forEach(function (f) { f({}, 'local'); }); }); return Promise.resolve(); }
  }, onChanged: { addListener: function (f) { chg.push(f); } } };
  function cagir(l, m, s) {
    for (var i = 0; i < l.length; i++) { var r = l[i](kopya(m), s); if (r !== undefined) return Promise.resolve(r).then(kopya); }
    return Promise.reject(new Error('Dinleyen yok'));
  }
  var manifest = { version: '1.0.0' };
  window.__bg = { runtime: { onMessage: { addListener: function (f) { bgL.push(f); } }, onStartup: { addListener: function () {} }, openOptionsPage: function () { tabs.push('secenekler'); return Promise.resolve(); }, getManifest: function () { return manifest; } },
    storage: storage, tabs: { create: function (o) { tabs.push(o.url); return Promise.resolve({ id: 2 }); }, sendMessage: function (id, m) { return cagir(csL, m, { id: 'bg' }); } },
    browserAction: { onClicked: { addListener: function (f) { window.__eylem = f; } } }, alarms: { create: function (a) { alarms.push(a); }, onAlarm: { addListener: function (f) { window.__alarm = f; } } } };
  window.__cs = { runtime: { sendMessage: function (m) { return cagir(bgL, m, { url: location.href, tab: { id: 1 } }); }, onMessage: { addListener: function (f) { csL.push(f); } }, getManifest: function () { return manifest; } },
    storage: storage };
  window.__test = { store: store, tabs: tabs, bgCagir: function (m, url) { return cagir(bgL, m, { url: url }); } };
})();
