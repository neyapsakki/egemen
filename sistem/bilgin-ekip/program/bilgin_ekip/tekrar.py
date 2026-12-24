"""2.3 — Anayasal kabiliyet 3: kendini tekrar edince DURMA.

Üç ayrı yerde bakılır:
1. Yazarken: model aynı cümleyi / satırı dönüp dönüp yazmaya başlarsa üretim o anda kesilir (yoksa süre dolana kadar yazar).
2. Yaparken: aynı araç aynı girdiyle çağrılıp aynı sonucu alıyorsa 3. seferde uyarılır (sonucun altına yazılır), sürerse iş o denemede durur.
3. Düzeltirken: dosya iki hâl arasında gidip geliyorsa (A→B→A→B→A→B) deneme durur; başka yoldan devam edilir.

Yanlış alarm olmasın: yalnız BİREBİR tekrar sayılır, kısa çizgi / boşluk dizileri ve veri dosyaları için eşik çok yüksektir."""
import hashlib
import json
import re

PENCERE = 12000
UYARI = "\n\n⚠ Bu adımı aynen %d kez yaptın ve hep aynı sonucu aldın. Yeniden deneme: ya sonucu kullanıp ilerle ya da FARKLI bir yol seç."


def dongu(s, en_az=600, kez=4):
    """s'nin SONUNDA birebir dönen parça varsa (parça uzunluğu, kaç kez); yoksa None."""
    n = len(s)
    if n < en_az:
        return None
    iz = s[-32:]
    k = s.rfind(iz, 0, n - 1)      # aynı 32 harfin bir önceki yeri → olası dönem
    if k < 0:
        return None
    p = n - 32 - k
    if p <= 0 or p > n // 2:
        return None
    ornek = s[-p:]
    if not ornek.strip() or len(set(ornek.strip())) <= 2:      # ----- , boşluk, 0,0,0,0: ancak çok uzunsa
        tek = set(ornek.strip()) or {" "}
        en_az, kez = (max(en_az, 900), 200) if len(tek) == 1 and not tek & set("-=_ .*#0~│─|") and en_az < 4000 else (max(en_az, 3000), 40)      # 2.5.6: «/////» gibi bozuk üretim daha erken kesilir
    uz = 0
    while uz + p <= n - p and s[n - uz - 2 * p: n - uz - p] == ornek:
        uz += p
    # kalan yarım dönem de sayılsın
    tam = uz // p + 1
    if tam * p >= en_az and tam >= (kez if p < 300 else 3):
        return p, tam
    return None


class Bekci:
    """Akıştan gelen yazıyı izler. besle() döngü bulunca {"yer","parca","kez"} döner."""

    ESIK = {"icerik": (600, 4), "dusunce": (900, 4), "arac": (4000, 12)}

    def __init__(self, adim=200):
        self.t, self.son, self.adim = {}, {}, adim

    def besle(self, yer, m):
        if not m:
            return None
        s = self.t[yer] = (self.t.get(yer, "") + m)[-PENCERE:]
        self.son[yer] = self.son.get(yer, 0) + len(m)
        if self.son[yer] < self.adim:
            return None
        self.son[yer] = 0
        a, k = self.ESIK[yer]
        d = dongu(s, a, k)
        return {"yer": yer, "parca": s[-d[0]:][:200], "kez": d[1]} if d else None


def sadelestir(s, en_az=600):
    """Geçmişteki döngülü yanıt modele geri giderse aynı döngüyü çağırır; tek örneğe indirilir (belirlenimci)."""
    if not isinstance(s, str) or len(s) < en_az:
        return s
    d = dongu(s[-PENCERE:], en_az, 4)
    if not d:
        return s
    p, _ = d
    son = len(s)
    ornek = s[-p:]
    while son - 2 * p >= 0 and s[son - 2 * p: son - p] == ornek:
        son -= p
    return s[:son] + "\n[… aynı parça tekrarlandığı için kesildi …]"


def arac_uyarisi(j, kac=3):
    """Modele giden mesajlarda: aynı araç + aynı girdi + aynı sonuç 3. kez gelmişse o sonucun altına uyarı.
    Yalnız kendinden öncekilere bakar: aynı geçmiş her istekte aynı metni üretir (istem önbelleği bozulmaz). Döner: en büyük tekrar sayısı."""
    cagri, sayi, en = {}, {}, 0
    for m in j.get("messages") or []:
        if not isinstance(m, dict):
            continue
        for tc in m.get("tool_calls") or []:
            f = tc.get("function") or {}
            cagri[tc.get("id")] = (f.get("name"), f.get("arguments"))
        if m.get("role") == "tool" and m.get("tool_call_id") in cagri and isinstance(m.get("content"), str):
            i = hashlib.sha1(json.dumps([cagri[m["tool_call_id"]], m["content"]], ensure_ascii=False).encode("utf-8", "replace")).hexdigest()
            sayi[i] = sayi.get(i, 0) + 1
            en = max(en, sayi[i])
            if sayi[i] >= kac:
                m["content"] += UYARI % sayi[i]
    return en


YAZAN_ARAC = ("write", "edit", "patch", "multiedit", "bilgin_satir_duzenle")
_YAZAN_KOMUT = re.compile(r"(?i)\b(?:Set-Content|Out-File|Add-Content|WriteAllText|-replace|sed -i|python(?:\.exe)? [^|;]*\.py)\b")
BASLA = ("\n\n[⚠ Yerinin yarısı doldu ve henüz hiçbir dosyayı değiştirmedin. Okumayı BIRAK: elindekiler ilk düzenleme için yeter. ŞİMDİ en önemli tek dosyayı yaz ya da düzenle; "
         "başka dosyayı ancak o düzenleme gerçekten gerektirirse oku. Okumayı sürdürürsen yerin biter ve okuduklarının hepsi silinir.]",
         "\n\n[⛔ Yerinin üçte ikisi doldu, hâlâ hiçbir şey yazılmadı. Bundan sonraki adımın MUTLAKA bir dosya yazmak ya da düzenlemek olsun.]")


def yazdi_mi(j):
    """Bu oturumda bir dosya yazıldı / düzenlendi mi?"""
    for m in j.get("messages") or []:
        for t in (m.get("tool_calls") or []) if isinstance(m, dict) else []:
            f = t.get("function") or {}
            if f.get("name") in YAZAN_ARAC or f.get("name") == "bash" and _YAZAN_KOMUT.search(str(f.get("arguments") or "")):
                return True
    return False


def basla_uyarisi(j, yerler, dolu):
    """2.9.7 (iş 206-207): ajan 20 dosyalık projenin hepsini okuyor, yer bitiyor, yeni oturumda yine baştan okuyordu; 14 dakikada tek satır yazmadı.
    Pencerenin yarısı dolup hiçbir şey yazılmadıysa son araç sonucunun altına uyarı konur. yerler: {çağrı no: uyarı sırası}, hep aynı yerde kalır (istem önbelleği bozulmaz)."""
    m = [x for x in j.get("messages") or [] if isinstance(x, dict) and x.get("role") == "tool" and isinstance(x.get("content"), str)]
    if m and len(yerler) < len(BASLA) and dolu >= (.5, .66)[len(yerler)] and m[-1].get("tool_call_id") not in yerler and not yazdi_mi(j):
        yerler[m[-1].get("tool_call_id")] = len(yerler)
    for x in m:
        if x.get("tool_call_id") in yerler:
            x["content"] += BASLA[yerler[x["tool_call_id"]]]
    return len(yerler)


def salinim(l, kez=3):
    """Dosyanın son hâlleri A B A B A B mi (kez = kaç gidiş geliş)."""
    s = l[-2 * kez:]
    return len(s) == 2 * kez and s[0] != s[1] and all(x == s[i % 2] for i, x in enumerate(s))
