"""Depo 2.6.6 — iş sürerken söylenen söz nereye ait (kullanıcının konuşma biçimiyle)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depo import soz_yonu as S
C = str.maketrans("çğıöşüâîûİI", "cgiosuaiuii"); duz = lambda s: s.translate(C).lower()
h = n = 0
def k(s, surer, biten, bek):
    global h, n
    n += 1; r = S.yon(duz(s), surer, biten); ok = r == bek; h += not ok
    if not ok: print("✘", s, "→", r, "beklenen", bek)
for s in ("Başladın mı? Bir şeyler yapıyor musun? Boşa mı zaman harcıyorsun şu an? Ben anlamıyorum ya. Başladın mı? Bir şey yapıyor musun kardeşim? Doğruyu söyle.", "ne yapıyosun şu an", "nerede kaldın", "bitti mi", "ne oldu", "hâlâ çalışıyor musun ya", "ne kadar kaldı", "bitmedi mi daha"):
    for a in (0, 1): k(s, a, 0, "durum")
for s in ("Onu demiyorum sen bilgisayardan yap bilgisayardan.", "yok öyle değil simit değil açma olacak", "ya kardeşim ben onu mu dedim, haftalık olacak", "yanlış anlamışsın günlük istiyorum", "olmadı bu, toplamı yanlış", "hayır sadece ekmek olsun", "Beğenmedim, renkler çok karışık"):
    k(s, 1, 0, "duzelt"); k(s, 0, 1, "duzelt"); k(s, 0, 0, None)
for s in ("altında toplamı da olsun", "bir de tarih olsun", "içine müşteri adını da ekle", "ayrıca fiyatlar görünsün", "şu anki işe tarihi de ekle"): k(s, 1, 0, "ekle")
k("bir de tarih olsun", 0, 1, "ekle")
for s in ("bir de yarınki ekmek siparişini yaz", "bi de bana un fiyatlarını araştır", "ayrıca bir etiket hazırla"): k(s, 1, 0, "sor")
for s in ("bir de yarınki ekmek siparişini yaz", "bana kasa tablosu hazırla", "Tabloda toplam olsun, tarih olsun, bana bir satış takibi yap"): k(s, 0, 0, None); k(s, 0, 1, None)
for s in ("bana kasa tablosu hazırla", "hava nasıl yarın", "teşekkür ederim", "yok sağ ol", "hayır gerek yok", "yok", "ekmek nasıl yapılır", "Ahmet'e mesaj at", "yarın 8'de ilacı hatırlat", "dolar ne kadar", "ekmeğin fiyatı ne oldu biliyor musun", "peynir hazır mı diye Ali'ye sor"): k(s, 1, 0, None)
for s, b in (("ayrı olsun", "yeni"), ("ona ekle", "ekle"), ("aynı işe", "ekle"), ("yeni iş", "yeni"), ("evet", "ekle"), ("hayır", "yeni"), ("bilmem", None)):
    n += 1; r = S.cevap_yonu(duz(s)); h += r != b; r != b and print("✘", s, r)
a = S.birlestir("Bana un takibi yap", "günlük olsun", 5, False); b = S.birlestir(a, "bir de toplam", 6, True); n += 1
if not (a.startswith("Bana un takibi yap") and b.count("Sonradan söylediğim") == 2 and "isler\\5" not in b and "isler\\6" in b): h += 1; print("✘ birleştir", b)
print(n, "söz", "HATASIZ" if not h else "HATA %d" % h); os._exit(h > 0)
