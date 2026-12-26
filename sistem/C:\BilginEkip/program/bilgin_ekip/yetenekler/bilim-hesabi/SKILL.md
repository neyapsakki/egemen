---
name: bilim-hesabi
description: Matematik, fizik, kimya, biyoloji sorusunda kesin hesap: türev, integral, denklem, birim, molekül, DNA/protein, kimyasal denklem; bilimsel makale arama ve kaynak doğrulama. Sayı ya da formül içeren her bilim sorusunda kullan.
tetik: \b(türev|integral|diferansiyel|denklem|matris|limit|olasılık|istatistik|ispat|vektör|trigonometri)\w*|\b(molekül|mol\b|kimyasal|tepkime|asit|bileşik|element)\w*|\b(dna|rna|protein|gen\b|hücre|enzim)\w*|\b(kuvvet|ivme|hız|enerji|momentum|basınç|elektrik alan|dalga boyu)\w*.{0,60}\b(hesap|kaç|bul)\w*|\b(bilimsel|akademik)\s+(makale|yayın|çalışma)\w*|\bpubmed\b|\bmakale\s+(ara|bul)\w*
oncelik: 40
---
# Bilim hesabı (bilgin_studyo · paket: bilim)

**Kural: hiçbir sayıyı ve formülü kafadan yazma; hesaplat, sonra anlat.** Hesap: `hesap.py` yaz → `bilgin_studyo(islem="calistir", paket="bilim", dosya="hesap.py")`.

Hazır işlevler (`from bilim_kit import *`):
- `kesin_ayni("integrate(sin(x)**2,x)", "x/2-sin(2*x)/4")` → iki formül aynı mı (integral sabiti sayılmaz). Kendi bulduğun sonucu bununla sına.
- `molekul("CCO")` → formül, kütle, logP; geçersiz yazımda hata verir. `molekul_ciz("CCO", "etanol.svg")`
- `tepkime_denk_mi([(1,"C"),(2,"O=O")], [(1,"O=C=O"),(2,"O")])` → denk mi, hangi atom fazla
- `protein("ATGGCC")` · `birim("72 km/hour", "m/s")` (birim adları İngilizce)
- `makale_ara("sourdough fermentation", 8)` → Europe PMC: başlık, dergi, yıl, atıf, açık mı, adres, özet
- `kaynak_var_mi("12345678")` → o PMID gerçekten var mı
- `arxiv_ara("speculative decoding", 5)` → fizik / matematik / bilgisayar ön baskıları · `arxiv_tex("2401.01234")` makalenin asıl metni, `formuller(metin)` içindeki formüller (PDF'ten formül okuma, buradan al)

SymPy, SciPy, matplotlib de kuruludur (grafik: `plt.savefig("grafik.png")`).

**Sağlık konusunda:** teşhis, doz, tedavi önerme. Her bilimsel iddiaya `makale_ara` ile bulduğun PMID'yi yaz, bitirmeden hepsini `kaynak_var_mi` ile sına; bulunmayanı çıkar. Özeti okumadığın makaleyi kaynak gösterme. İş bitince yazıdaki her PMID / DOI kendiliğinden denetlenir: olmayan, başka makaleye ait ya da GERİ ÇEKİLMİŞ kaynak işi geri çevirir.

Cevapta: sonuç, adımlar, nasıl sınandığı. Hesaplayamadıysan «hesaplayamadım» yaz.
