"""Fırın hesapları (yalnız standart Python). Bütün oranlar FIRINCI YÜZDESİ: un = %100. Eşikler genel uygulamadır; reçetenin kendisi esastır, kendi ölçülerinizi «sinir» ile verin."""
import csv
import math

SINIR = {"su": (50, 85), "tuz": (1.0, 2.2), "maya": (.1, 5), "seker": (0, 12), "yag": (0, 15)}
KURU_MAYA = {"yas": 1.0, "aktif_kuru": .4, "instant": .33}      # yaş mayaya göre ağırlık çarpanı


def sayi(x):
    """«1.250,5» · «3,5» · «%62» → sayı"""
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).strip().strip("%").replace(" ", "")
    return float(s.replace(".", "").replace(",", ".") if "," in s else s)


def yuzde(gram):
    """{"un": 50000, "su": 31000, "tuz": 900} (g) → fırıncı yüzdeleri. Birden çok un «un…» diye başlar, toplamı %100'dür."""
    g = {k: sayi(v) for k, v in gram.items()}
    un = sum(v for k, v in g.items() if k.startswith("un"))
    if un <= 0 or any(v < 0 or not math.isfinite(v) for v in g.values()):
        raise ValueError("Reçetede un yok ya da eksi miktar var.")
    return {k: round(100 * v / un, 3) for k, v in g.items()}


def denetle(gram, sinir=None):
    """Oranlar olağan mı? Döner: (geçti, sorunlar, yüzdeler)"""
    y, s = yuzde(gram), []
    for k, (a, b) in {**SINIR, **(sinir or {})}.items():
        if k in y and not a <= y[k] <= b:
            s.append("%s %%%.2f; beklenen %%%g–%g" % (k, y[k], a, b))
    if "tuz" not in y:
        s.append("tuz yazılmamış")
    return not s, s, y


def olcekle(gram, adet, parca_gram, fire_yuzde=0, pisme_kaybi_yuzde=0):
    """İstenen adet ve SATIŞ ağırlığı için malzeme (g). Toplam hamur = adet·ağırlık / (1-pişme kaybı) / (1-fire). Sonuç geri hesapla denetlenir."""
    adet, parca_gram, f, p = sayi(adet), sayi(parca_gram), sayi(fire_yuzde) / 100, sayi(pisme_kaybi_yuzde) / 100
    if adet <= 0 or parca_gram <= 0 or not 0 <= f < .5 or not 0 <= p < .5:
        raise ValueError("Adet, ağırlık ya da kayıp oranı olmaz.")
    y = yuzde(gram)
    hamur = adet * parca_gram / (1 - p) / (1 - f)
    un = hamur / (sum(y.values()) / 100)
    m = {k: round(un * v / 100, 1) for k, v in y.items()}
    assert abs(sum(m.values()) * (1 - f) * (1 - p) - adet * parca_gram) <= max(1, len(m)), "ölçekleme tutmadı"
    assert all(abs(a - b) < .05 for a, b in zip(yuzde(m).values(), y.values())), "oranlar bozuldu"
    return {"malzeme_g": m, "hamur_g": round(hamur, 1), "hamur_parca_g": round(parca_gram / (1 - p), 1)}


def maliyet(malzeme_g, fiyat_kg, adet, ek=0):
    """fiyat_kg: {"un": 18.5, …} TL/kg. ek: elektrik, işçilik gibi toplam TL. Fiyatı eksik malzeme hata verir (sessizce 0 sayılmaz)."""
    eksik = [k for k in malzeme_g if k not in fiyat_kg]
    if eksik:
        raise ValueError("Fiyatı yazılmamış: %s" % ", ".join(eksik))
    k = {a: round(sayi(g) / 1000 * sayi(fiyat_kg[a]), 2) for a, g in malzeme_g.items()}
    t = sum(k.values()) + sayi(ek)
    return {"kalem_TL": k, "toplam_TL": round(t, 2), "adet_TL": round(t / sayi(adet), 4)}


def su_sicakligi(hamur_c, un_c, ortam_c, surtunme_c=4, on_hamur_c=None):
    """İstenen hamur sıcaklığı için suyun sıcaklığı (°C): 3 ya da 4 etkenli klasik kural."""
    l = [un_c, ortam_c, surtunme_c] + ([on_hamur_c] if on_hamur_c is not None else [])
    return round(sayi(hamur_c) * len(l) - sum(map(sayi, l)), 1)


def maya_cevir(gram, kaynak="yas", hedef="instant"):
    return round(sayi(gram) / KURU_MAYA[kaynak] * KURU_MAYA[hedef], 2)


def kontrol_grafigi(olcum, hedef=None, tolerans=None):
    """Tek tek ölçümler (somun ağırlığı, günlük fire…) için bireysel kontrol grafiği (I-MR). Olağan dışı günü bulur: 3 sigma dışı, ya da ortalamanın aynı yanında art arda 8 ölçüm."""
    x = [sayi(v) for v in olcum]
    if len(x) < 8:
        raise ValueError("En az 8 ölçüm gerekli (%d var)." % len(x))
    o = sum(x) / len(x)
    sg = sum(abs(b - a) for a, b in zip(x, x[1:])) / (len(x) - 1) / 1.128
    u, a = o + 3 * sg, o - 3 * sg
    dis = [i for i, v in enumerate(x) if v > u + 1e-9 or v < a - 1e-9]
    kayma, n, yon = [], 0, 0
    for i, v in enumerate(x):
        y = (v > o) - (v < o)
        n = n + 1 if y and y == yon else 1 if y else 0
        yon = y
        if n >= 8:
            kayma.append(i)
    s = {"ortalama": round(o, 3), "alt": round(a, 3), "ust": round(u, 3), "sigma": round(sg, 3), "disarida": dis, "kayma": kayma, "kararli": not dis and not kayma}
    if hedef is not None and tolerans and sg > 0:
        s["cpk"] = round(min(hedef + tolerans - o, o - hedef + tolerans) / (3 * sg), 2)
    return s


def oku(yol, sutun):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        b = f.read()
    r = csv.DictReader(b.splitlines(), delimiter=";" if b.splitlines()[0].count(";") > b.splitlines()[0].count(",") else ",")
    return [sayi(x[sutun]) for x in r if (x.get(sutun) or "").strip()]
