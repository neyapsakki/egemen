# Egemen · kaynak klasörü — buradan başlayın

**Son güncelleme:** 22.12.2026 · 13:40
**Sahibi:** Furkan Bilgin
**Proje:** Egemen — kendi bilgisayarlarında çalışan, hiçbir şirkete bağımlı olmayan kişisel yapay zekâ ve otomasyon sistemi.

---

## Bu klasör ne?

Egemen projesinin bütün hafızası burada:
- neyi, neden yaptığımız,
- sistemin nasıl kurulduğu,
- başka yapay zekâların (Gemini, ChatGPT, Claude Fable, Claude Opus) incelemeleri,
- araştırmalar,
- her sürümün raporu ve işlem logu,
- bütün program kodları.

Amaç şu: Yeni bir sohbet açıldığında ya da başka biri (insan ya da yapay zekâ) işe katıldığında, eski sohbetleri okumadan her şeyi buradan anlayabilsin.

---

## İki yerde aynı kopya

Bu klasörün aynısı iki yerde durur:

1. **Asıl bilgisayar:** `E:\EgemenAI-kaynak`
2. **GitHub:** https://github.com/neyapsakki/egemen (herkese açık)

**Kural: İkisi birlikte güncellenir.**
- GitHub'a eklenen her şey bu klasöre de gelir.
- Bu klasöre eklenen her şey GitHub'a da gider.
- Eşitlemek için: bu klasördeki `kaynak\ESITLE.cmd` dosyasına çift tıklayın.
  - Önce GitHub'daki yenilikleri alır, sonra buradakileri GitHub'a gönderir.
  - İlk seferde GitHub hesabınızla bir kez giriş ister.

**Boyut kuralı:**
- GitHub deposu 500 MB'ın altında tutulur.
- 600–700 MB'a yaklaşırsa büyük dosyalar (video, model, paket) GitHub'a konmaz; yalnız `E:\EgemenAI-kaynak`'ta kalır.
- Bugünkü boyut: yaklaşık 50 MB.

**Gizlilik kuralı (değişmez):**
- Parola, anahtar, jeton, IBAN, TC kimlik no, kart numarası ve müşteri bilgisi **hiçbir zaman** buraya konmaz.
- Bunlar yalnız bilgisayarların kendi gizli dosyalarında durur.
- GitHub herkese açıktır; buraya konan her şeyi herkes görebilir.

---

## Önce bunu bilin: Anayasa

`ANAYASA.md` — sistemin **her zaman** sahip olacağı dokuz kabiliyet. Hiçbir sürüm bunları çıkaramaz ya da gevşetemez; yalnız Furkan Bey değiştirir.

## Okuma sırası

1. `01-AMAC-VE-HEDEFLER.md` — Ne istiyoruz, neden
2. `02-MIMARI.md` — Sistem nasıl kurulu, hangi parça ne yapar
3. `03-KARAR-KAYDI.md` — Her karar: ne zaman, neden, hangi kaynağa dayanarak
4. `04-KAYNAKLAR.md` — Bütün inceleme ve araştırmaların dizini, her birinden ne aldık
5. `05-DURUM-VE-YAPILACAKLAR.md` — Şu an ne durumda, sırada ne var
6. `06-CALISMA-KURALLARI.md` — Yapay zekâların Furkan Bey'le nasıl çalışacağı
7. `07-SOZLUK.md` — Teknik kelimelerin sade anlamı
8. `08-KORGUN-EKMEK.md` — Furkan Bey'in ayrı projesi: fırın programı (nasıl çalışır, nasıl güncellenir)
9. `09-BILGISAYARLAR-VE-AG.md` — Sunucu, Asıl bilgisayar, telefonlar, ağ

**Klasörler:**
- `talimatlar/` — Furkan Bey'in Gemini ile hazırlayıp Claude'a verdiği talimat belgeleri
- `arastirmalar/` — Gemini ve ChatGPT derin araştırmaları ve araştırma komutları
- `incelemeler/` — Claude'un (Fable ve Opus) değerlendirmeleri, tasarımlar, kodlama talimatı
- `raporlar-ve-loglar/` — Her işin raporu ve işlem logu (tarih ve saat dosya adında)

- `yerel-ozel/` — **yalnız Asıl bilgisayarda** (GitHub'a gitmez): Korgun raporları ve kodu, istek notları, müşteri ya da kişi bilgisi geçen dosyalar
- `ESITLE.cmd` — GitHub ile eşitleme

**Program kodları** bu klasörün üst düzeyindedir (bkz. `02-MIMARI.md` → «Kod nerede»).

---

## Bu belgeler nasıl hazırlandı (dürüst not)

- Furkan Bey ile Claude arasındaki sohbet Kasım 2026 başından 22 Aralık 2026'ya kadar sürdü; 8.000'den fazla mesaj.
- Sohbetin eski kısımları sistem tarafından özetlendi; Claude hepsini kelimesi kelimesine göremez.
- Bu belgeler şunlardan derlendi:
  - o dönemde yazılmış raporlar ve işlem logları (hepsi bu klasörde),
  - Furkan Bey'in Claude hesabındaki hafıza notları,
  - sohbetin son günlerinin ayrıntılı özeti,
  - kodun kendisi.
- Bir yerde çelişki görülürse: **kod ve tarihi daha yeni olan rapor esastır.** Emin olunamayan yer Furkan Bey'e sorulmalı.
- Gerekçeler kesin hüküm değildir; o günkü bilgiye dayanır. Daha iyi bir yol bilen, kaynak göstererek önerebilir.

---

## Yeni bir Claude sohbetinde devam etmek için

Yeni sohbete şunu yazmanız yeterli:

> «github.com/neyapsakki/egemen deposundaki `kaynak/00-BURADAN-BASLA.md` dosyasını ve okuma sırasındaki belgeleri oku. Egemen projesine oradan devam edeceğiz. `06-CALISMA-KURALLARI.md`'deki kurallara uy.»

Asıl bilgisayar sohbete bağlıysa: «E:\EgemenAI-kaynak klasörünü oku» da diyebilirsiniz.
