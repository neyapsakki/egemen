# «Yerel Süper-Asistan Mimarisi» raporunun incelemesi (20.12.2026 · 21:25)

HTML dosyasını ve ZIP'i baştan sona okudum. ZIP'in içinde aynı HTML var; ikisi birebir aynı.

## Kısa hüküm
- Rapor **ciddi ve büyük ölçüde doğru**: gerçek, yaşayan projeler ve somut ayarlar var.
- Ama **çok fazla parça** öneriyor ve bilgisayarın **7/24 açık** kalacağını varsayıyor. Siz bunu istemiyorsunuz.
- Sizin için değerli olan kısım raporun yaklaşık **üçte biri**. Aşağıda onları ayırdım.

---

## 1. Size gerçekten faydası olacaklar

### a) Ekran kartını hızlandıran tek seferlik ayarlar (en değerli kısım)
- **«Ekran kartı belleği dolunca yavaşlama» ayarı kapatılır.** Kapatılmazsa model saniyede 45 kelimeden 1 kelimeye kadar düşebiliyor. NVIDIA ayarındaki adı: «CUDA – Sysmem Fallback Policy → Prefer No Sysmem Fallback».
- **Ekran kartının «takıldı» sanılıp sıfırlanması engellenir:** Windows'ta bir bekleme süresi uzatılır.
- **Belleğin tam hızda çalışması:** BIOS'ta XMP açık olmalı.
- **Uzaktan açma (Wake-on-LAN):** «Hızlı başlatma» kapatılır, ağ kartı ayarları yapılır. Önceki araştırmayla aynı.
- Hepsi **bir kez** yapılır, **tek .cmd** ile toplanabilir.

### b) «Her işe en iyi model» kapısı: sizin «skill» fikrinizin aynısı
- Rapor tek bir kapı öneriyor (adı **llama-swap**). Depo hangi işi isterse o kapı o işe uygun modeli kendisi açıp öbürünü kapatıyor.
- Sizin «kod için kod modeli, PDF için belge modeli» dediğiniz düzen **tam olarak bu.**
- EgemenAI'de zaten kurulu olan model sunucusuyla (llama-server) uyumlu. Sıfırdan kurulum gerekmez.

### c) İki model: biri hızlı, biri derin düşünen
- **Hızlı model:** günlük sorular, özet, küçük işler. Ekran kartında saniyede yaklaşık 150 kelime; neredeyse anında cevap.
- **Derin model:** zor sorular, kod. Daha yavaş (saniyede 45–80) ama daha akıllı.
- Depo'da «Hızlı / Derin» diye iki seçenek olur.

### d) Ses işleri ekran kartını meşgul etmez
- İşlemcinin kendi küçük grafik birimi ses→yazı ve arama gibi hafif işleri yapabiliyor.
- Böylece büyük ekran kartı tamamen düşünen modele kalıyor.
- **Dürüst not:** Raporun kendisi de bunun bağımsız bir ölçümü olmadığını söylüyor. Denenip görülmeli.

### e) Türkçe seslendirme için yeni bir aday
- **Qwen3-TTS:** 3 saniyelik sesinizden sizin sesinizi taklit edebiliyor; lisansı serbest.
- Türkçe desteği kurulumdan önce kontrol edilmeli.
- Önceki araştırmadaki VoxCPM2 ve XTTS-v2 ile **yan yana denenir**; hangisi kulağınıza daha iyi gelirse o seçilir.

### f) Belge okuma
- **Docling:** PDF, Word ve Excel'i temiz yazıya çevirir.
- **Marker:** daha doğru ama yavaş. Sizin kullanımınız kişisel olduğu için ikisi de serbest.

### g) Bilgisayarı yapay zekâyla yönetmek (daha sonra)
- **Windows-MCP** gibi araçlar, yapay zekânın programları ekran resmine bakmadan, Windows'un kendi düğme listesinden okuyup kullanmasını sağlar. Hızlı ve isabetli.
- «Depo'dan bilgisayarıma iş yaptırayım» hedefinizin aracı bu. Ama ilk aşamaya değil, sonraya.

### h) Raporun özgün fikirlerinden size uyanlar
1. **Gece laboratuvarı:** Siz uyurken bilgisayar deneme yapar, sabah sonucu telefona gelir. EgemenAI'deki «deney beyni» fikrinizin hazır, denenmiş hâli.
   - Şartı: bilgisayarın gece açık kalması (sizin kararınız).
2. **Belgeden video:** Bir yazıyı ya da notu seslendirmeli, altyazılı, açıklamalı videoya çevirir. «Söylediğimi videoya geçirsin» isteğinize en yakın yol.
3. **Tek kullanımlık mini program:** «Şu dosyaları karşılaştır, grafik çiz» dersiniz; o iş için küçük bir ekran hazırlanır, iş bitince silinir.
4. **Kod sağlık taraması:** Gece Depo'nun kodunu tarar, sorun bulursa sabah «şu var» diye haber verir. Kendisi bir şey değiştirmez, yalnız rapor verir.
5. **İlgi radarı:** Takip ettiğiniz konularda (yapay zekâ, güneş enerjisi...) yeni bir gelişme olunca telefona haber verir.

---

## 2. Size gerekmeyenler (rapor öneriyor ama ben önermiyorum)
- **İkinci bir uzaktan erişim sistemi** (WireGuard, Headscale, Matrix, Termux...): Sizde Cloudflare tüneli, Depo ve Moonlight zaten çalışıyor. İkinci bir yol bakım yükü getirir.
- **Ayrı bildirim sunucusu (ntfy):** Depo zaten bildirim gönderebiliyor. «Onayla / Reddet» düğmeleri Depo'ya eklenir.
- **Ağır mühendislik araçları:** teorem kanıtlayıcılar (Lean, Z3), sistem çekirdeği izleme (ETW/eBPF), çoklu kullanıcı sunucuları (vLLM, SGLang, TensorRT), Blender 3B. Size fayda getirmez, yük getirir.
- **7/24 ekran kaydı (Screenpipe):** Ağır, çok yer kaplıyor ve gizlilik ayarı ister. Depo notları ve Bilgin Kaydet aynı işi daha sade görür.
- **WSL2 (Windows içinde Linux):** Gerekmiyor; her şey doğrudan Windows'ta çalışabilir.

---

## 3. Dikkat edilmesi gereken iki çakışma
1. **«Monitörü anakarta tak» önerisi.** Ekran kartında yaklaşık 2 GB yer açıyor. Ama siz Asıl bilgisayara **Moonlight** ile bağlanıyorsunuz. Moonlight görüntüyü ekran kartından alıyor; bu ayar görüntüyü bozabilir. **Önce denenmeli**, bozarsa yapılmaz.
2. **«7/24 açık» varsayımı.** Rapor her şeyi bilgisayar hep açıkmış gibi kuruyor. Sizin düzeninizde bilgisayar gerektiğinde açılıyor. Gece laboratuvarı istenirse, gece belli saatlerde açılıp kapanacak şekilde ayarlanır.

## 4. Abartılı ya da doğrulanamayan yerler
- «Yerel ile bulut arasındaki kod yazma farkı en dar noktada» deniyor.
  - Bu doğru, ama fark hâlâ büyük: yerel modeller yaklaşık %70–77, öncü bulut modelleri bağımsız ölçümlerde %90'ın üstünde.
  - Rapor da bunu kabul ediyor: büyük, çok adımlı işlerde bulut önde.
- Bazı GitHub yıldız sayıları (yüz binlerce) ve hız rakamları doğrulanamadı. Kurulumda kendi ölçümümüz esas alınır.
- **Kokoro** seslendirme «8 dil» diye geçiyor ama **Türkçe yok**; size uymaz.

## 5. Önceki araştırmayla karşılaştırma
- **İkisinin ortak noktaları:**
  - model kadar çevresindeki düzen de önemli;
  - kod işinde testle doğrulama şart;
  - uzun yazılım işlerinde bulut hâlâ önde.
- **Fark:** Bu rapor model sunucusu olarak Ollama yerine **llama.cpp + llama-swap** öneriyor. Sizde llama-server zaten kurulu olduğu için **bu raporun önerisi daha uygun.**

---

## 6. Önerdiğim sıra (her biri ayrı «başla» ile)
1. **Faz 0:**
   - Asıl bilgisayarın açılışı;
   - tek .cmd ile hızlandırma ayarları;
   - telefondan açma (Wake-on-LAN).
2. **«Her işe en iyi model» kapısı**, hızlı ve derin iki modelle. Depo'da «Sor» düğmesi.
3. **Ses ve seslendirme:** Türkçe ses modelleri yan yana denenir, en iyisi seçilir.
4. **Belge okuma** ve **belgeden video**.
5. İsterseniz **gece laboratuvarı** ve **kod sağlık taraması**.

## Sorularım
1. Asıl bilgisayar şu an açılıyor mu?
2. Bilgisayarın gece belli saatlerde açık kalmasına (gece laboratuvarı için) razı mısınız?
3. Yukarıdaki sıra uygun mu?

## Açık kalanlar
- **Bilgin Kaydet** (Firefox eklentisi) yapılacaklar listesinde bekliyor.
