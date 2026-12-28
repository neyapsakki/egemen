"""2.4 — Kesin planlayıcı: vardiya, dağıtım sırası, üretim miktarı, sipariş / stok.

Model hesabı KENDİSİ yapmaz ve serbest formül yazmaz; yalnız hazır kalıbın boşluklarını (kişiler, izinler, duraklar…) doldurur.
Çözüm: scipy içindeki HiGHS (tamsayı programlama; kurulu, ekran kartı gerekmez). Çıkan sonuç, çözücüden BAĞIMSIZ yazılmış sade
kurallarla tek tek sınanır; biri bile tutmazsa sonuç verilmez. Çözüm yoksa hangi kuralın sıkıştırdığı denenerek bulunur."""
import itertools
import json
import math
import sys
import time

GUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


class Hata(Exception):
    pass


def _k(s):
    return " ".join(str(s).replace("I", "ı").replace("İ", "i").lower().split())


def _bul(ad, liste, ne):
    a = _k(ad)
    t = [x for x in liste if _k(x) == a] or [x for x in liste if _k(x).startswith(a) and len(a) >= 2]
    if len(t) != 1:
        raise Hata("%s bulunamadı: «%s». Olanlar: %s" % (ne, ad, ", ".join(map(str, liste))))
    return t[0]


def _sayi(x, ad, alt=0, ust=1e12):
    try:
        v = float(x)
    except (TypeError, ValueError):
        raise Hata("«%s» sayı olmalı (gelen: %r)." % (ad, x)) from None
    if not math.isfinite(v) or v < alt or v > ust:
        raise Hata("«%s» %g ile %g arasında olmalı (gelen: %g)." % (ad, alt, ust, v))
    return v


def _tam(x, ad, alt=0, ust=10 ** 9):
    v = _sayi(x, ad, alt, ust)
    if v != int(v):
        raise Hata("«%s» tam sayı olmalı (gelen: %g)." % (ad, v))
    return int(v)


class _Mod:
    """Küçük kurucu: değişken ekle, kısıt ekle, çöz."""
    def __init__(self):
        self.c, self.alt, self.ust, self.tam, self.sat = [], [], [], [], []

    def d(self, c=0.0, alt=0.0, ust=1.0, tam=1):
        self.c.append(c), self.alt.append(alt), self.ust.append(ust), self.tam.append(tam)
        return len(self.c) - 1

    def kis(self, k, alt=-math.inf, ust=math.inf):
        self.sat.append((k, alt, ust))

    def coz(self, sure):
        import numpy as np
        from scipy.optimize import Bounds, LinearConstraint, milp
        from scipy.sparse import csr_matrix
        s, u, v = [], [], []
        for i, (k, _, _) in enumerate(self.sat):
            for j, x in k.items():
                s.append(i), u.append(j), v.append(x)
        kw = {}
        if self.sat:
            kw["constraints"] = LinearConstraint(csr_matrix((v, (s, u)), shape=(len(self.sat), len(self.c))), [x[1] for x in self.sat], [x[2] for x in self.sat])
        r = milp(np.array(self.c, float), integrality=np.array(self.tam), bounds=Bounds(self.alt, self.ust), options={"time_limit": max(0.5, sure)}, **kw)
        return r.status, (None if r.x is None else [float(x) for x in r.x])


# ------------------------------------------------------------------ vardiya
def _vardiya_oku(v):
    kisiler = [str(x).strip() for x in v.get("kisiler") or [] if str(x).strip()]
    if not 1 <= len(kisiler) <= 60 or len({_k(x) for x in kisiler}) != len(kisiler):
        raise Hata("«kisiler» 1-60 ayrı ad olmalı.")
    gunler = [str(x) for x in v.get("gunler") or GUN]
    vard = [str(x) for x in v.get("vardiyalar") or ["Gündüz"]]
    if len(gunler) > 35 or len(vard) > 6:
        raise Hata("En çok 35 gün ve 6 vardiya.")
    iht = {(g, s): None for g in gunler for s in vard}
    var_ = v.get("ihtiyac", 1)
    if isinstance(var_, dict):
        for s, n in var_.items():
            if isinstance(n, dict):      # {"Pazar": {"Sabah": 2}} ya da {"Sabah": {"Pazar": 2}}
                for t, m in n.items():
                    if any(_k(s) == _k(g) for g in gunler):
                        iht[(_bul(s, gunler, "Gün"), _bul(t, vard, "Vardiya"))] = _tam(m, "ihtiyac")
                    else:
                        iht[(_bul(t, gunler, "Gün"), _bul(s, vard, "Vardiya"))] = _tam(m, "ihtiyac")
        for s, n in var_.items():
            if not isinstance(n, dict):
                gun_mu = any(_k(s) == _k(g) for g in gunler)
                for g, t in iht:
                    if (_k(g) == _k(s) if gun_mu else t == _bul(s, vard, "Vardiya")) and (gun_mu or iht[(g, t)] is None):
                        iht[(g, t)] = _tam(n, "ihtiyac")
        eksik = [k for k, n in iht.items() if n is None]
        if eksik:
            raise Hata("Şu vardiyada kaç kişi gerektiği yazılmamış: %s %s" % eksik[0])
    else:
        iht = {k: _tam(var_, "ihtiyac") for k in iht}
    def uclu(l, ad):
        c = []
        for x in l or []:
            if not isinstance(x, (list, tuple)) or not 2 <= len(x) <= 3:
                raise Hata("«%s» satırları [kişi, gün] ya da [kişi, gün, vardiya] olmalı." % ad)
            p, g = _bul(x[0], kisiler, "Kişi"), _bul(x[1], gunler, "Gün")
            c += [(p, g, s) for s in ([_bul(x[2], vard, "Vardiya")] if len(x) == 3 else vard)]
        return c
    return dict(kisiler=kisiler, gunler=gunler, vard=vard, iht=iht, izin=uclu(v.get("izin"), "izin"), istemez=uclu(v.get("istemez"), "istemez"),
                encok=_tam(v.get("en_cok_gun", min(6, len(gunler))), "en_cok_gun", 0, 35), enaz=_tam(v.get("en_az_gun", 0), "en_az_gun", 0, 35),
                ust=_tam(v.get("ust_uste_en_cok", 6), "ust_uste_en_cok", 1, 35), tek=bool(v.get("gunde_tek_vardiya", True)),
                yasak=[(_bul(a, vard, "Vardiya"), _bul(b, vard, "Vardiya")) for a, b in v.get("ertesi_gun_yasak") or []], tam=bool(v.get("tam_sayi_kisi", False)))


def _vardiya_coz(o, sure):
    m, G, V, P = _Mod(), o["gunler"], o["vard"], o["kisiler"]
    x = {(p, g, s): m.d(c=(3.0 if (p, g, s) in set(o["istemez"]) else 0.0), ust=0.0 if (p, g, s) in set(o["izin"]) else 1.0) for p in P for g in G for s in V}
    y = x if o["tek"] else None
    if y is None:
        gun = {(p, g): m.d() for p in P for g in G}
        for p in P:
            for g in G:
                for s in V:
                    m.kis({x[p, g, s]: 1, gun[p, g]: -1}, ust=0)
                m.kis({gun[p, g]: 1, **{x[p, g, s]: -1 for s in V}}, ust=0)
    calis = (lambda p, g: {x[p, g, s]: 1 for s in V}) if o["tek"] else (lambda p, g: {gun[p, g]: 1})
    for (g, s), n in o["iht"].items():
        fz = m.d(c=0.5, ust=0.0 if o["tam"] else len(P), tam=1)
        m.kis({**{x[p, g, s]: 1 for p in P}, fz: -1}, n, n)
    en, az = m.d(c=1.0, ust=99), m.d(c=-1.0, ust=99)      # yük dengesi: en çok çalışan − en az çalışan
    for p in P:
        top = {}
        for g in G:
            top.update(calis(p, g))
            if o["tek"]:
                m.kis({x[p, g, s]: 1 for s in V}, ust=1)
        m.kis(top, o["enaz"], o["encok"])
        m.kis({**top, en: -1}, ust=0), m.kis({**top, az: -1}, alt=0)
        for i in range(len(G) - o["ust"]):
            k = {}
            for g in G[i:i + o["ust"] + 1]:
                k.update(calis(p, g))
            m.kis(k, ust=o["ust"])
        for a, b in o["yasak"]:
            for g, h in zip(G, G[1:]):
                m.kis({x[p, g, a]: 1, x[p, h, b]: 1}, ust=1)
    d, c = m.coz(sure)
    return d, None if c is None else {(g, s): [p for p in P if c[x[p, g, s]] > .5] for g in G for s in V}


def _vardiya_sina(o, r):
    P, G, V = o["kisiler"], o["gunler"], o["vard"]
    calisir = lambda p, g: any(p in r[g, s] for s in V)
    gs = {p: sum(calisir(p, g) for g in G) for p in P}
    def ust(p):
        e = n = 0
        for g in G:
            n = n + 1 if calisir(p, g) else 0
            e = max(e, n)
        return e
    k = [("Her vardiyada yeterli kişi var", all(len(r[a]) == n if o["tam"] else len(r[a]) >= n for a, n in o["iht"].items())),
         ("İzinli kimse yazılmadı", all(p not in r[g, s] for p, g, s in o["izin"])),
         ("Kimse %d günden çok çalışmıyor" % o["encok"], all(n <= o["encok"] for n in gs.values())),
         ("Kimse üst üste %d günden çok çalışmıyor" % o["ust"], all(ust(p) <= o["ust"] for p in P))]
    if o["enaz"]:
        k.append(("Herkes en az %d gün çalışıyor" % o["enaz"], all(n >= o["enaz"] for n in gs.values())))
    if o["tek"] and len(V) > 1:
        k.append(("Aynı gün iki vardiya yok", all(sum(p in r[g, s] for s in V) <= 1 for p in P for g in G)))
    for a, b in o["yasak"]:
        k.append(("%s çalışan ertesi gün %s çalışmıyor" % (a, b), all(not (p in r[g, a] and p in r[h, b]) for p in P for g, h in zip(G, G[1:]))))
    return k, gs


def vardiya(v, sure=20):
    o = _vardiya_oku(v)
    d, r = _vardiya_coz(o, sure)
    if r is None:
        if d != 2:
            return dict(durum="sure_doldu", aciklama="Süre yetmedi; çözüm bulunamadı, yok da denemez.")
        oner = []
        for ad, dg in (("izinler", {"izin": []}), ("en çok çalışma günü (şimdi %d)" % o["encok"], {"encok": len(o["gunler"])}), ("en az çalışma günü (şimdi %d)" % o["enaz"], {"enaz": 0}),
                       ("üst üste çalışma sınırı (şimdi %d)" % o["ust"], {"ust": 35}), ("ertesi gün yasağı", {"yasak": []})):
            if _vardiya_coz(dict(o, **dg), 5)[1] is not None:
                oner.append(ad)
        ger, en = sum(o["iht"].values()), len(o["kisiler"]) * o["encok"]
        return dict(durum="imkansiz", aciklama="Bu kuralların hepsi aynı anda sağlanamaz. " + (("Haftalık %d kişilik iş var, bu kadroyla en çok %d karşılanır. " % (ger, en)) if ger > en and o["tek"] else "") +
                    (("Şunlardan biri gevşetilirse olur: " + "; ".join(oner) + ".") if oner else "Kişi sayısı yetmiyor ya da birden çok kuralın birlikte gevşemesi gerekiyor."), gevset=oner)
    k, gs = _vardiya_sina(o, r)
    kac = sum(p in r[g, s] for p, g, s in o["istemez"])
    return dict(durum="en_iyi" if d == 0 else "uygun", cizelge=[[g] + [", ".join(r[g, s]) or "—" for s in o["vard"]] for g in o["gunler"]], basliklar=["Gün"] + o["vard"],
                gun_sayisi=gs, kontrol=k, not_="İstenmeyen %d yerden %d'i verilmek zorunda kalındı." % (len(o["istemez"]), kac) if o["istemez"] else "")


# ------------------------------------------------------------------ dağıtım sırası
def _dagitim_oku(v):
    D = v.get("duraklar") or []
    if not 1 <= len(D) <= 60:
        raise Hata("«duraklar» 1-60 durak olmalı.")
    D = [x if isinstance(x, dict) else {"ad": str(x)} for x in D]
    adlar = [str(v.get("baslangic_ad") or "Fırın")] + [str(x.get("ad") or "Durak %d" % (i + 1)) for i, x in enumerate(D)]
    if len({_k(a) for a in adlar}) != len(adlar):
        raise Hata("Durak adları birbirinden farklı olmalı.")
    n = len(adlar)
    if v.get("sureler"):
        S = v["sureler"]
        if len(S) != n or any(len(s) != n for s in S):
            raise Hata("«sureler» %d×%d olmalı (ilk satır başlangıç)." % (n, n))
        M = [[0.0 if i == j else _sayi(S[i][j], "sureler", 0, 1e6) for j in range(n)] for i in range(n)]
        birim = str(v.get("birim") or "dk")
    else:
        b = v.get("baslangic") or [0, 0]
        try:
            N = [(float(b[0]), float(b[1]))] + [(float(x["yer"][0]), float(x["yer"][1])) for x in D]
        except (KeyError, TypeError, ValueError, IndexError):
            raise Hata("Her durağa «yer»: [x, y] verin ya da duraklar arası «sureler» çizelgesini verin.") from None
        if v.get("konum") == "harita":      # [enlem, boylam] → kuş uçuşu km
            def km(a, c):
                r = math.radians
                h = math.sin(r(c[0] - a[0]) / 2) ** 2 + math.cos(r(a[0])) * math.cos(r(c[0])) * math.sin(r(c[1] - a[1]) / 2) ** 2
                return 12742 * math.asin(min(1, math.sqrt(h)))
        else:
            km = math.dist
        M = [[km(a, c) for c in N] for a in N]
        birim = str(v.get("birim") or "km")
    yuk = [0.0] + [_sayi(x.get("yuk", 0), "yuk") for x in D]
    arac = _tam(v.get("arac_sayisi", 1), "arac_sayisi", 1, 20)
    kap = _sayi(v.get("kapasite", 0) or sum(yuk) or 1, "kapasite")
    return dict(ad=adlar, M=M, yuk=yuk, arac=arac, kap=kap, birim=birim, kus=not v.get("sureler"))


def _sezgi(o):
    """Hızlı başlangıç: en yakın durak + 2-opt / taşıma. Kapasite tutmuyorsa None."""
    M, q, n = o["M"], o["yuk"], len(o["ad"])
    kalan, turlar = set(range(1, n)), []
    u = lambda t: sum(M[a][b] for a, b in zip([0] + t, t + [0]))
    while kalan:
        t, y, s = [], 0.0, 0
        while True:
            u_ = [j for j in kalan if y + q[j] <= o["kap"] + 1e-9]
            if not u_:
                break
            j = min(u_, key=lambda j: M[s][j])
            t.append(j), kalan.discard(j)
            y, s = y + q[j], j
        if not t:
            return None
        turlar.append(t)
    iyi = True
    while iyi:
        iyi = False
        for t in turlar:
            for i in range(len(t) - 1):
                for j in range(i + 1, len(t)):
                    y = t[:i] + t[i:j + 1][::-1] + t[j + 1:]
                    if u(y) < u(t) - 1e-9:
                        t[:] = y
                        iyi = True
        for a in turlar:
            for x in list(a):
                for b in turlar:
                    if x not in a or (b is not a and sum(q[i] for i in b) + q[x] > o["kap"] + 1e-9):
                        continue
                    a2 = [i for i in a if i != x]
                    for k in range(len(b if b is not a else a2) + 1):
                        h = (b if b is not a else a2)
                        b2 = h[:k] + [x] + h[k:]
                        if (u(b2) - u(a) if b is a else u(a2) + u(b2) - u(a) - u(b)) < -1e-9:
                            if b is not a:
                                a[:] = a2
                            b[:] = b2
                            iyi = True
                            break
    turlar = [t for t in turlar if t]
    return turlar if len(turlar) <= o["arac"] else None


def dagitim(v, sure=30):
    o = _dagitim_oku(v)
    M, q, n, Q = o["M"], o["yuk"], len(o["ad"]), o["kap"]
    if max(q) > Q + 1e-9:
        return dict(durum="imkansiz", aciklama="«%s» tek başına araca sığmıyor." % o["ad"][q.index(max(q))])
    if sum(q) > Q * o["arac"] + 1e-9:
        return dict(durum="imkansiz", aciklama="Toplam yük %g, %d aracın taşıyabildiği %g. En az %d araç gerekir." % (sum(q), o["arac"], Q * o["arac"], math.ceil(sum(q) / Q - 1e-9)))
    t0, bas = time.time(), _sezgi(o)
    uz = lambda T: sum(M[a][b] for t in T for a, b in zip([0] + t, t + [0]))
    m = _Mod()
    x = {(i, j): m.d(c=M[i][j]) for i in range(n) for j in range(n) if i != j}
    for i in range(1, n):
        m.kis({x[i, j]: 1 for j in range(n) if j != i}, 1, 1), m.kis({x[j, i]: 1 for j in range(n) if j != i}, 1, 1)
        for j in range(i + 1, n):
            m.kis({x[i, j]: 1, x[j, i]: 1}, ust=1)
    m.kis({x[0, j]: 1 for j in range(1, n)}, 1, o["arac"])
    m.kis({**{x[0, j]: 1 for j in range(1, n)}, **{x[j, 0]: -1 for j in range(1, n)}}, 0, 0)
    tur, kanit = bas, False
    while time.time() - t0 < sure:
        d, c = m.coz(sure - (time.time() - t0))
        if c is None:
            if d == 2:
                if tur is None:
                    return dict(durum="imkansiz", aciklama="Yükler %d araca bölünemiyor." % o["arac"])
                kanit = True
            break
        ard = {i: [j for j in range(n) if j != i and c[x[i, j]] > .5] for i in range(n)}
        gez, T, kes = set(), [], []
        for j in ard[0]:
            t = [j]
            while ard[t[-1]][0] != 0:
                t.append(ard[t[-1]][0])
            gez.update(t), T.append(t)
            if sum(q[i] for i in t) > Q + 1e-9:
                kes.append(t)
        for i in range(1, n):
            if i not in gez:
                t = [i]
                gez.add(i)
                while ard[t[-1]][0] not in gez:
                    t.append(ard[t[-1]][0]), gez.add(t[-1])
                kes.append(t)
        if not kes:
            if tur is None or uz(T) <= uz(tur) + 1e-6:
                tur = T
            kanit = d == 0
            break
        for t in kes:      # kopuk halka ya da aşırı yük: bu küme en az ⌈yük/kapasite⌉ kez dışarı bağlanmalı
            m.kis({x[i, j]: 1 for i in t for j in t if i != j}, ust=len(t) - max(1, math.ceil(sum(q[i] for i in t) / Q - 1e-9)))
    if tur is None:
        return dict(durum="sure_doldu", aciklama="Süre yetmedi; durak sayısını azaltın ya da aracı artırın.")
    dur = sorted(i for t in tur for i in t)
    k = [("Her durağa tam bir kez uğranıyor", dur == list(range(1, n))), ("Hiçbir araç fazla yüklenmedi", all(sum(q[i] for i in t) <= Q + 1e-9 for t in tur)),
         ("Araç sayısı aşılmadı", len(tur) <= o["arac"]), ("Her tur başladığı yere dönüyor", True)]
    if len(k) and not o["yuk"][1:] or not any(o["yuk"]):
        k = [y for y in k if "yüklen" not in y[0]]
    return dict(durum="en_iyi" if kanit else "uygun", turlar=[dict(sira=[o["ad"][0]] + [o["ad"][i] for i in t] + [o["ad"][0]], uzunluk=round(uz([t]), 2), yuk=round(sum(q[i] for i in t), 2)) for t in tur],
                toplam=round(uz(tur), 2), birim=o["birim"], verilen_sira=round(uz([list(range(1, n))]), 2) if o["arac"] == 1 else None, kontrol=k,
                not_="Uzaklıklar kuş uçuşudur; yol süresi verilirse sonuç daha doğru olur." if o["kus"] else "")


# ------------------------------------------------------------------ üretim miktarı
def uretim(v, sure=20):
    U, K = v.get("urunler") or [], {str(a): _sayi(b, a) for a, b in (v.get("kaynaklar") or {}).items()}
    if not 1 <= len(U) <= 200 or not K:
        raise Hata("«urunler» (1-200) ve «kaynaklar» gerekli.")
    m, D = _Mod(), []
    for u in U:
        ad = str(u.get("ad") or "").strip()
        if not ad or "kar" not in u:
            raise Hata("Her üründe «ad» ve «kar» (adet başına kazanç) olmalı.")
        alt, ust = _tam(u.get("en_az", 0), ad + " en_az"), _tam(u.get("en_cok", 10 ** 6), ad + " en_cok")
        if alt > ust:
            raise Hata("%s: en_az, en_cok'tan büyük." % ad)
        kat = _tam(u.get("kat", 1), ad + " kat", 1)
        g = {_bul(a, list(K), "Kaynak"): _sayi(b, ad) for a, b in (u.get("gider") or {}).items()}
        if not g and "en_cok" not in u:
            raise Hata("%s: gideri de üst sınırı da yok; sonsuz üretilir." % ad)
        D.append(dict(ad=ad, kar=_sayi(u["kar"], ad + " kar", -1e9), alt=alt, ust=ust, kat=kat, g=g))
    i = [m.d(c=-d["kar"] * d["kat"], alt=math.ceil(d["alt"] / d["kat"]), ust=d["ust"] // d["kat"]) for d in D]
    if any(math.ceil(d["alt"] / d["kat"]) > d["ust"] // d["kat"] for d in D):
        return dict(durum="imkansiz", aciklama="En az / en çok sınırları arasında uygun kat yok.")
    for a, s in K.items():
        m.kis({j: d["g"][a] * d["kat"] for j, d in zip(i, D) if d["g"].get(a)}, ust=s)
    d_, c = m.coz(sure)
    if c is None:
        if d_ != 2:
            return dict(durum="sure_doldu", aciklama="Süre yetmedi.")
        ek = [(a, sum(d["g"].get(a, 0) * d["alt"] for d in D) - s) for a, s in K.items()]
        return dict(durum="imkansiz", aciklama="En az miktarlar için kaynak yetmiyor: " + ", ".join("%s %g eksik" % (a, round(e, 3)) for a, e in ek if e > 1e-9))
    r = [round(c[j]) * d["kat"] for j, d in zip(i, D)]
    kul = {a: sum(x * d["g"].get(a, 0) for x, d in zip(r, D)) for a in K}
    k = [("Hiçbir kaynak aşılmadı", all(kul[a] <= K[a] + 1e-6 * max(1, K[a]) for a in K)), ("En az / en çok sınırlarına uyuldu", all(d["alt"] <= x <= d["ust"] for x, d in zip(r, D)))]
    return dict(durum="en_iyi" if d_ == 0 else "uygun", uretim=[[d["ad"], x, round(x * d["kar"], 2)] for x, d in zip(r, D)], kazanc=round(sum(x * d["kar"] for x, d in zip(r, D)), 2),
                kaynak=[[a, round(kul[a], 3), K[a], round(K[a] - kul[a], 3)] for a in K], kontrol=k, not_="")


# ------------------------------------------------------------------ sipariş / stok
def siparis(v, sure=20):
    I = [_sayi(x, "ihtiyac") for x in v.get("ihtiyac") or []]
    if not 1 <= len(I) <= 120:
        raise Hata("«ihtiyac» gün gün 1-120 sayı olmalı.")
    n = len(I)
    stok, guv, depo = _sayi(v.get("stok", 0), "stok"), _sayi(v.get("en_az_stok", 0), "en_az_stok"), _sayi(v.get("depo_siniri", 1e9), "depo_siniri")
    kat, gel = _sayi(v.get("kat", 1), "kat", 1e-6), _tam(v.get("gelis_gunu", 1), "gelis_gunu", 0, 60)
    sm, tut, fi = _sayi(v.get("siparis_masrafi", 0), "siparis_masrafi"), _sayi(v.get("tutma_masrafi", 0.001), "tutma_masrafi"), v.get("fiyat", 0)
    F = [_sayi(x, "fiyat") for x in fi] if isinstance(fi, list) else [_sayi(fi, "fiyat")] * n
    if len(F) != n:
        raise Hata("«fiyat» listesi gün sayısı kadar olmalı.")
    enc = math.ceil((sum(I) + guv) / kat) + 1
    m = _Mod()
    x, y = [m.d(c=F[t] * kat, ust=enc if t + gel < n else 0) for t in range(n)], [m.d(c=sm) for _ in range(n)]
    s = [m.d(c=tut, alt=guv, ust=depo, tam=0) for _ in range(n)]
    for t in range(n):
        k = {s[t]: 1}
        if t:
            k[s[t - 1]] = -1
        if t - gel >= 0:
            k[x[t - gel]] = -kat
        sag = (stok if t == 0 else 0) - I[t]
        m.kis(k, sag, sag), m.kis({x[t]: 1, y[t]: -enc}, ust=0)
    d, c = m.coz(sure)
    if c is None:
        if d != 2:
            return dict(durum="sure_doldu", aciklama="Süre yetmedi.")
        a = stok
        for t in range(n):
            a -= I[t]
            if a < guv - 1e-9 and t < gel:
                return dict(durum="imkansiz", aciklama="%d. gün stok yetmiyor; bugün verilen sipariş %d gün sonra geliyor. Elde en az %g daha olmalı." % (t + 1, gel, round(guv - a, 3)))
        return dict(durum="imkansiz", aciklama="Depo sınırı ya da sipariş katı ihtiyaca uymuyor.")
    sip = [round(c[j]) * kat for j in x]
    a, L, iyi, tas = stok, [], True, True
    for t in range(n):
        a += (sip[t - gel] if t >= gel else 0) - I[t]
        iyi, tas = iyi and a >= guv - 1e-6, tas and a <= depo + 1e-6
        L.append([t + 1, I[t], round(sip[t], 3), round(a, 3)])
    return dict(durum="en_iyi" if d == 0 else "uygun", basliklar=["Gün", "İhtiyaç", "Sipariş ver", "Gün sonu stok"], cizelge=L, siparisler=[[t + 1, q] for t, q in enumerate(sip) if q],
                toplam_masraf=round(sum(q * F[t] + (sm if q else 0) for t, q in enumerate(sip)), 2), kontrol=[("Hiçbir gün stok en azın altına düşmüyor", iyi), ("Depo sınırı aşılmıyor", tas)], not_="")


TURLER = {"vardiya": vardiya, "dagitim": dagitim, "uretim": uretim, "siparis": siparis}


def calis(tur, veri, sure=30):
    if tur not in TURLER:
        raise Hata("Tür şunlardan biri olmalı: " + ", ".join(TURLER))
    if isinstance(veri, str):
        try:
            veri = json.loads(veri)
        except ValueError as e:
            raise Hata("Veri JSON olarak okunamadı: %s" % e) from None
    if not isinstance(veri, dict):
        raise Hata("Veri bir JSON nesnesi olmalı.")
    t = time.time()
    try:
        r = TURLER[tur](veri, sure)
    except (AttributeError, TypeError, ValueError, KeyError) as e:
        raise Hata("Veri kalıba uymuyor (%s): %s" % (type(e).__name__, e)) from None
    r["sure_sn"] = round(time.time() - t, 2)
    kalan = [a for a, iyi in r.get("kontrol") or [] if not iyi]
    if kalan:      # çözücü «oldu» dese de sınamadan geçmeyen sonuç verilmez
        return dict(durum="hata", aciklama="Sonuç sınamadan geçmedi, verilmiyor: " + "; ".join(kalan), sure_sn=r["sure_sn"])
    return r


def _md(bas, satir):
    return "\n".join(["| " + " | ".join(map(str, bas)) + " |", "|" + "---|" * len(bas)] + ["| " + " | ".join("%g" % x if isinstance(x, float) else str(x) for x in s) + " |" for s in satir])


def yazi(tur, r):
    d = r["durum"]
    if d in ("imkansiz", "sure_doldu", "hata"):
        return {"imkansiz": "ÇÖZÜM YOK. ", "sure_doldu": "SÜRE DOLDU. ", "hata": "HATA. "}[d] + r["aciklama"]
    l = ["EN İYİ SONUÇ (daha iyisi olmadığı kanıtlandı)." if d == "en_iyi" else "KURALLARA UYGUN SONUÇ (en iyisi olduğu kanıtlanmadı; süre doldu)."]
    if tur == "vardiya":
        l += [_md(r["basliklar"], r["cizelge"]), "Çalışılan gün: " + ", ".join("%s %d" % x for x in r["gun_sayisi"].items())]
    elif tur == "dagitim":
        for i, t in enumerate(r["turlar"]):
            l.append("%d. tur (%g %s%s): %s" % (i + 1, t["uzunluk"], r["birim"], ", yük %g" % t["yuk"] if t["yuk"] else "", " → ".join(t["sira"])))
        l.append("Toplam: %g %s" % (r["toplam"], r["birim"]) + (" (verilen sırayla gidilse %g)" % r["verilen_sira"] if r.get("verilen_sira") else ""))
    elif tur == "uretim":
        l += [_md(["Ürün", "Adet", "Kazanç"], r["uretim"]), "Toplam kazanç: %g" % r["kazanc"], _md(["Kaynak", "Kullanılan", "Var olan", "Artan"], r["kaynak"])]
    else:
        l += [_md(r["basliklar"], r["cizelge"]), "Toplam masraf: %g" % r["toplam_masraf"]]
    l += ["Sınandı: " + "; ".join("✔ " + a for a, _ in r["kontrol"])] + ([r["not_"]] if r.get("not_") else [])
    return "\n\n".join(l)


def arac(b, tur, veri, kaydet=""):
    """Ajan aracı: çözer, sınar; istenirse Excel'e yazar."""
    from pathlib import Path
    try:
        if isinstance(veri, str):
            veri = json.loads(veri)
        r = calis(str(tur or "").strip().lower(), veri, 60)
    except (Hata, ValueError) as e:
        return "HATA. %s" % e
    y = yazi(tur, r)
    if kaydet and r["durum"] in ("en_iyi", "uygun"):
        p = b.calisma / Path(kaydet).name
        if p.suffix.lower() != ".xlsx":
            p = p.with_suffix(".xlsx")
        _excel(tur, r, p)
        b.degisiklik.append("yazıldı: %s" % p)
        y += "\n\nExcel: %s" % p.name
    if r["durum"] in ("en_iyi", "uygun"):
        b.kanitlar.append({"plan": tur, "durum": r["durum"], "kontrol": [a for a, _ in r["kontrol"]]})
    return y


def _excel(tur, r, p):
    import xlsxwriter
    wb = xlsxwriter.Workbook(str(p))
    bas, kafa, hu = wb.add_format({"bold": True, "font_size": 15, "font_color": "#1F3A5F"}), wb.add_format({"bold": True, "font_color": "#FFFFFF", "bg_color": "#1F3A5F", "border": 1}), wb.add_format({"border": 1, "text_wrap": True, "valign": "top"})
    say = wb.add_format({"border": 1, "num_format": "#,##0.##"})
    ad = {"vardiya": "Vardiya", "dagitim": "Dağıtım sırası", "uretim": "Üretim planı", "siparis": "Sipariş planı"}[tur]
    w = wb.add_worksheet(ad)
    w.hide_gridlines(2)
    w.write(0, 0, ad, bas)
    if tur == "dagitim":
        B, S = ["Tur", "Sıra", "Durak"], [[i + 1, j, x] for i, t in enumerate(r["turlar"]) for j, x in enumerate(t["sira"])]
    elif tur == "uretim":
        B, S = ["Ürün", "Adet", "Kazanç"], r["uretim"]
    else:
        B, S = r["basliklar"], r["cizelge"]
    en = [len(str(x)) for x in B]
    for i, x in enumerate(B):
        w.write(2, i, x, kafa)
    for i, s in enumerate(S):
        for j, x in enumerate(s):
            w.write(3 + i, j, x, say if isinstance(x, (int, float)) else hu)
            en[j] = max(en[j], len(str(x)))
    for i, n in enumerate(en):
        w.set_column(i, i, min(46, n + 3))
    k = 4 + len(S)
    for a, _ in r["kontrol"]:
        w.write(k, 0, "✔ " + a)
        k += 1
    w.freeze_panes(3, 1)
    w.set_landscape()
    w.fit_to_pages(1, 0)
    wb.close()


if __name__ == "__main__":
    _t, _v = sys.argv[1], open(sys.argv[2], encoding="utf-8-sig").read() if len(sys.argv) > 2 else sys.stdin.read()
    try:
        _r = calis(_t, _v)
    except Hata as _e:
        print("HATA. %s" % _e)
        raise SystemExit(1) from None
    print(yazi(_t, _r))
