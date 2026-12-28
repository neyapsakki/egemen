# 9 · Bilgisayarlar ve ağ

**Durum anı:** 22.12.2026
**Gizlilik:** Ağ adresleri, oturum ve kilit düzeni, güncelleme durumu ve parolalar burada yazmaz. Ayrıntılar yalnız Asıl bilgisayarda: `kaynak/yerel-ozel/guvenlik-ayrintilari/`.

---

## Ağ

- Ev ve dükkân aynı yer sayılır: aynı internet hattı ve aynı ağ.
- Modem / yönlendirici: **Keenetic Titan**, bir switch'e bağlı. Modem UPS'e bağlı.
- Asıl bilgisayar ağa uzun bir Cat 7 kabloyla, yalnız kabloyla bağlı. Sunucu da kablolu.
- Furkan Bey 09.12'de evdeki internetin 24 Mbit olduğunu, yakında fibere geçeceğini söyledi. 22.12'de indirme hızı saniyede yaklaşık 1 MB ölçüldü.
- Alan adları ve dışarıdan bağlantı yolları: yalnız Asıl bilgisayarda: `kaynak/yerel-ozel/guvenlik-ayrintilari/`.

---

## Sunucu — dükkândaki laptop (bilgisayar adı: frkn)

**Donanım ve durum:**
- Windows 11.
- 16 GB RAM.
- NVIDIA GTX 1650 ekran kartı.
- Pili çıkarıldı; prize bağlı, 7/24 açık.
- Kapak ve güç düğmesi hiçbir şey yapmaz; uykuya geçmez.
- 10 TB harici HDD USB ile takılı: Depo dosyaları ve yedekler.

**Oturumlar:** ayrıntı yalnız Asıl bilgisayarda: `kaynak/yerel-ozel/guvenlik-ayrintilari/`.
- **Korgun programı ve Depo** bilgisayar açılınca arka planda kendiliğinden başlar.

**Çalışan hizmetler:**
- Korgun Ekmek programı (`C:\guncel-firin-app`).
- Bilgin Depo (`C:\BilginDepo`); canlı sürüm 1.8.4, 2.0.2 kurulmayı bekliyor.
- Korgun'un PostgreSQL'i; Depo 2.0 kurulunca Depo'nun ayrı PostgreSQL'i de olacak.
- Cloudflare tünel hizmeti (Korgun ve Depo için).
- Apollo (uzak ekran).
- «Moonlight tam güç» görevi: Moonlight bağlıyken işlemci ve ekran kartı tam güç, değilken normal.

**Apollo ayarları (21.12):**
- Bağlanan cihazın boyunda sanal ekran açılır, bağlıyken laptop ekranı kapanır, bağlantı kesilince geri gelir.
- Furkan Bey Sunucu'ya telefondan genelde 720p ve düşük bit hızıyla bağlanmayı seviyor.

**Tek tıklık dosyalar:** `C:\BilginDepo\sunucu-denetim\` (`OKU-BENI.txt` her birinin ne işe yaradığını anlatır). Her değişiklik dosyası bir `GERI-AL` dosyasıyla gelir.

**Geçmişte denenip bırakılanlar:** OfisPC (Hyper-V içinde sanal Windows) kuruldu, sonra kaldırıldı.

---

## Asıl bilgisayar — evdeki masaüstü (bilgisayar adı: frknb)

**Donanım:**
- Intel i9-13900K, 64 GB DDR5 RAM.
- NVIDIA RTX 4090 (24 GB).
- Samsung 980 PRO 2 TB + Crucial P5 Plus 2 TB NVMe.
- Anakart ASUS ROG Maximus Z790 Hero (BIOS 1501).
- Monitör 2K 165 Hz, doğrudan RTX 4090'a bağlı.
- Windows 10 Pro.

**Diskler:**
- `C:` Windows.
- `E:` çalışma diski:
  - `E:\BilginEkip` — Bilgin Ekip
  - `E:\Model-yedek` — Qwen3.8-27B, Bilgin Ekip kullanmaz
  - `E:\EgemenAI-kaynak` — bu klasör

**BIOS notu:**
- Intel RST (VMD) açık. Onarım ortamında NVMe görünmezse geçici olarak kapatılır.
- 10 TB disk yeniden takılırsa ilk açılış diski «Windows Boot Manager (Samsung SSD 980 PRO)» olmalı.

**Üzerinde:**
- **Apollo:** Bağlanınca monitör kararır, sanal ekran açılır; Furkan Bey bundan çok memnun.
- **Bilgin Ekip:** kuruluyor.
- **Moonlight istemcisi:** 21.12'de Sunucu'ya bağlanmak için kuruldu.

**7/24 açık değildir.** İş gelince Wake-on-LAN ile uyandırılır.
- BIOS'ta yapılacak tek elle ayar: Advanced → APM Configuration → «Power On By PCI-E» = Enabled, «ErP Ready» = Disabled.
- Bu ayarın yapılıp yapılmadığı doğrulanmadı.

---

## Telefonlar ve tablet

- Furkan Bey'in telefonu Android. Dükkânda 2 Android ve 3 iPhone var.
- Tablet: uzaktan ekran için kullanılıyor.
- Telefondan Sunucu'yu klavyeyle kullanıyor; Esc gibi tuşlar yok. Bu yüzden pencereler Esc gerektirmemeli.
