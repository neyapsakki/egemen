package com.bilgin.yaz

/**
 * Dinleme oturumunun TÜM akışı burada — Android'e bağımlılık YOK.
 * Dışarıya yalnızca arayüzlerle bağlanır; birim denemeleri sahte
 * arayüzlerle baştan sona yürütür (OturumTest, OturumKabulTest).
 *
 * Kurallar (iş 207 kabul listesi):
 * - Düğmeye basınca mikrofon HEMEN açılır; «hazir» gelene kadar gelen
 *   parçalar Oturum içinde sıraya konur, «hazir» gelince sırayla gönderilir.
 * - Başlangıçta alanın yazısı ve imleci BİR KEZ saklanır (saklananYazi /
 *   saklananImlec); gelen her ileti (canli/son/iyi) alanı hep şu yazıyla
 *   doldurur: öncesi + söz + sonrası. Her ileti öncekinin yerine geçer,
 *   hiçbir söz iki kez geçmez.
 * - Dinlerken ikinci basış BİTİRME'dir: mikrofon kapanır, «bitir» bir kez
 *   gönderilir, bağlantı açık kalır; «son» ve «iyi» beklenir (en çok 15 sn).
 *   Yalnız bağlanırken ikinci basış vazgeçirir.
 * - «iyi» gelince, kullanıcı araya yazmışsa (alan.oku() ile son yazdığımız
 *   metin karşılaştırılır) yazılmaz; olay sayma (alanElleDegisti) YOKTUR.
 * - Hata gelince yazılan SİLİNMEZ, yalnız kısa uyarı ve oturum sonu.
 */
class Oturum(
    private val alan: Alan,
    private val mikrofon: Mikrofon,
    private val baglanti: Baglanti,
    private val zaman: Zaman,
    private val geri: GeriBildirim,
) {

    /** Alan: yazıyı okur ve yazar (erişilebilirlik düğümü ya da deneme kopyası). */
    interface Alan {
        /** Anlık yazı ve imleç konumu; imleç -1 ise yazının sonu kabul edilir. */
        fun oku(): Pair<String, Int>

        /** Kutu şu an okunabiliyor mu; okunamıyorsa «boş» sanılmasın. */
        fun okunuyor(): Boolean = true

        /** Kutuda bizim yazımız gidince görünen kısa yazı: kutunun soluk ipucusudur. */
        fun soluk(yazi: String) {}

        /** Yalnız deneme kabuğunda günlüğe yazılır. */
        fun iz(ne: () -> String) {}

        /** Yazıyı ve imleç konumunu birlikte ayarlar. */
        fun yaz(yazi: String, imlec: Int)
    }

    /** Mikrofon: aç ve kapat; her 100 ms'lik parça [parca] ile gelir. */
    interface Mikrofon {
        fun basla(parca: (ByteArray) -> Unit)
        fun kapat()
    }

    /** Depo bağlantısı: bağlan, ses gönder, bitir, kapat. */
    interface Baglanti {
        fun baglan()
        fun ses(pcm: ByteArray)
        fun bitir()
        fun kapat()
    }

    /** Zamanlayıcı: [isim] etiketiyle [ms] sonra çalıştır; iptal edilebilir. */
    interface Zaman {
        fun sonra(isim: String, ms: Long, calis: () -> Unit)
        fun iptal(isim: String)
    }

    /** Servise/Toast'a kısa Türkçe uyarı. */
    interface GeriBildirim {
        fun uyari(mesaj: String) {}
        fun durum(asama: Durum) {}
    }

    /** DepoBaglansi.GeriCagri'nin Oturum'a bağlanan çekirdeği. */
    interface BaglantiGeri {
        fun hazir() {}
        fun canli(kesin: String, gecici: String)
        fun son(metin: String)
        fun iyi(metin: String)
        fun ara(metin: String) {}
        fun hata(mesaj: String)
        fun kapandi() {}
    }

    enum class Durum { BOS, BAGLANIYOR, DINLIYOR }

    companion object {
        /** Son dinlemede üstüne söz eklenen kısa yazı. Aynı kutu yeniden tam bu yazıyla başlıyorsa o yazı büyük olasılıkla kutunun soluk ipucusudur (söz gönderilince geri gelmiştir). */
        private var ustuneYazildi = ""
        private fun soluguAndirir(m: String) = m.length in 6..60 && ' ' in m.trim() && '\n' !in m && m.trim().last() !in ".,:;!"
        /** «son»dan sonra «iyi» beklenen süre (kabul: 15 saniye). */
        const val IYI_BEKLEME_MS = 15_000L
        private const val IYI_ZAMANLAYICI = "iyi"
        private const val SESSIZ_ZAMANLAYICI = "sessiz"
        private const val SESSIZ_MS = 20_000L
        private const val IYI_YINE = 3
        private const val IYI_YINE_MS = 250L

        /**
         * Bir ileti alanı nasıl doldurulur: saklanan yazının imleçten
         * öncesine söz yerleşir; sonrası imlecin sağından KALKAR ve sözün
         * SAĞINDAN devam eder. Öncesi boşsa başa boşluk konmaz; önceki yazı
         * boşlukla bitmiyorsa (ya da söz boşlukla başlıyorsa) araya tek
         * boşluk girer; sonrası boş değil ve boşlukla başlamıyorsa söz ile
         * sonrası arasına da tek boşluk girer. İmleç sınırlar dışındaysa
         * kırpılır.
         */
        fun birlestir(saklananYazi: String, saklananImlec: Int, ham: String): String {
            val i = saklananImlec.coerceIn(0, saklananYazi.length)
            val once = saklananYazi.substring(0, i)
            val sonra = saklananYazi.substring(i); val soz = uydur(once, ham, sonra)
            return once + solBosluk(once, soz) + soz + sagBosluk(soz, sonra) + sonra
        }

        /** 1.0.51 — Söz, başlanmış bir cümlenin içine giriyorsa cümleye uyar: «Merhaba» + «Dün geldi.» → «Merhaba dün geldi.»; ardından küçük harfle yazı sürüyorsa sondaki nokta kalkar. Ad olabilecek söze dokunulmaz, yalnız ad olamayacak sözler küçülür. */
        internal fun uydur(once: String, soz: String, sonra: String): String {
            var s = soz; val o = once.trimEnd(' ', '\u00A0').lastOrNull()
            if (o != null && (o.isLetterOrDigit() || o == ',')) { val w = s.takeWhile { it.isLetter() }; val k = w.lowercase(java.util.Locale("tr")); if (w.isNotEmpty() && w != k && w.drop(1) == k.drop(1) && k in Noktala.KUCUK && s.getOrNull(w.length) != '\'') s = k + s.substring(w.length) }
            if (s.endsWith(".") && !s.endsWith("..") && sonra.trimStart(' ', '\u00A0').firstOrNull()?.isLowerCase() == true) s = s.dropLast(1)
            return s
        }

        /** Öncesi ile söz arasına konacak boşluk: öncesi boşsa başa boşluk YOK. */
        private fun solBosluk(once: String, soz: String): String = when {
            soz.isEmpty() -> ""
            once.isEmpty() -> ""                          // öncesi boşsa başa boşluk YOK
            once.last().isWhitespace() -> ""             // zaten boşluk var
            soz.first().isWhitespace() -> ""             // sözün başı zaten boşluk
            else -> " "
        }

        /** Söz ile sonrası arasına konacak boşluk: sonrası boş değil ve boşlukla başlamıyorsa. */
        private fun sagBosluk(soz: String, sonra: String): String = when {
            soz.isEmpty() -> ""
            sonra.isEmpty() -> ""
            sonra.first().isWhitespace() -> ""           // sonrası zaten boşluk başlıyor
            soz.last().isWhitespace() -> ""              // sözün sonu zaten boşluk
            else -> " "
        }

        /** Yeni imleç: eklenen sözün sonu (imleç sınırlar dışındaysa kırpılır). */
        fun yeniImlec(saklananYazi: String, saklananImlec: Int, ham: String): Int {
            val i = saklananImlec.coerceIn(0, saklananYazi.length); val soz = uydur(saklananYazi.substring(0, i), ham, saklananYazi.substring(i))
            if (soz.isEmpty()) return i
            // söz yeni metinde once + solBosluk kadar kayar; imleç sözün sonuna
            val sol = solBosluk(saklananYazi.substring(0, i), soz)
            return i + sol.length + soz.length
        }
    }

    private enum class Faz { BOS, BAGLANIYOR, DINLIYOR, SONBEKIYOR }

    var durum: Durum = Durum.BOS
        private set

    /** Düğmeye basıldığı andan itibaren saklanan yazı ve imleç (bir kez). */
    private var saklananYazi = ""
    private var saklananImlec = 0

    private var faz = Faz.BOS
    private var soz = ""                      // şu ana kadar yerleşen söz
    private var sonYazilan: String? = null    // son alan yazmamızın TAMAMI
    private var bitirGonderildi = false       // «bitir» bir kez gönderildi mi
    private var iyiBekliyor = false           // «iyi» geldi, kutunun yazıyı bildirmesi bekleniyor
    private var goruldu = false               // yazdığımız kutuda bir kez görüldü mü
    private var aktif = false                 // oturum sürüyor mu
    private var baglantiKapandiUyarildi = false // M2: «Bağlantı kapandı» uyarısı verildi mi

    /** «hazir»den önce gelen sesler sıraya konur, «hazir» gelince gönderilir. */
    private val tampon = ArrayDeque<ByteArray>()

    /** Depo bağlantısı geri çağrılarını Oturum'a bağlayan çekirdek. */
    private val baglantiGeri = object : BaglantiGeri {
        override fun hazir() = this@Oturum.hazir()
        override fun canli(kesin: String, gecici: String) = this@Oturum.canli(kesin, gecici)
        override fun son(metin: String) = this@Oturum.son(metin)
        override fun iyi(metin: String) = this@Oturum.iyi(metin)
        override fun ara(metin: String) = this@Oturum.ara(metin)
        override fun hata(mesaj: String) = this@Oturum.hata(mesaj)
        override fun kapandi() = this@Oturum.kapandi()
    }

    /** Depo bağlantısı bu nesneyi kendi geri çağrısıyla sarmalar. */
    fun baglantiGeriCagrisi(): BaglantiGeri = baglantiGeri

    /**
     * Düğme basışı.
     * BOS ise: yeni oturum başlat — mikrofon hemen açılır, bağlantı yapılır.
     * BAGLANIYOR ise: VAZGEÇ (mikrofon kapanır, bağlantı kapatılır).
     * DINLIYOR ise: BİTİR (mikrofon kapanır, «bitir» bir kez gönderilir,
     *   bağlantı AÇIK kalır; «son» ve «iyi» beklenir).
     */
    fun dugme() {
        when (faz) {
            Faz.BAGLANIYOR -> vazgec()
            Faz.DINLIYOR -> bitir()
            else -> basla()
        }
    }

    private fun basla() {
        if (aktif && faz != Faz.SONBEKIYOR) return
        zaman.iptal(IYI_ZAMANLAYICI)
        tampon.clear()
        bitirGonderildi = false
        baglantiKapandiUyarildi = false
        iyiBekliyor = false
        soz = ""
        sonYazilan = null
        yazilanlar.clear(); kutudaGoruldu = false; ardil = null; bitenYazi = null; bitenSoz = ""

        val (yazi, imlec) = ilkYazi()
        saklananYazi = yazi
        goruldu = yazi.isNotBlank(); if (goruldu) yazilanlar.add(sade(yazi))
        saklananImlec = if (imlec < 0) yazi.length else imlec

        aktif = true
        faz = Faz.BAGLANIYOR
        durum = Durum.BAGLANIYOR
        geri.durum(durum)

        // Mikrofon HEMEN açılır; «hazir»e kadar gelen parçalar Oturum içinde
        // sıraya konur, «hazir» gelince sırayla gönderilir (M3/M4).
        mikrofon.basla { parca ->
            if (faz == Faz.BAGLANIYOR) tampon.addLast(parca) else baglanti.ses(parca)
        }
        baglanti.baglan()
        // Yanlışlıkla dokunulmuşsa mikrofon açık kalmasın: hiç söz gelmezse kendiliğinden kapanır.
        zaman.sonra(SESSIZ_ZAMANLAYICI, SESSIZ_MS) { if (aktif && faz != Faz.SONBEKIYOR && soz.isBlank()) vazgec() }
    }

    /** Depo bağlantısı sunucuya ulaştı: tampondakiler sırayla gönderilir. */
    fun hazir() {
        if (!aktif || faz != Faz.BAGLANIYOR) return
        faz = Faz.DINLIYOR
        durum = Durum.DINLIYOR
        geri.durum(durum)
        while (tampon.isNotEmpty()) baglanti.ses(tampon.removeFirst())
    }

    /**
     * Mesaj gönderildi mi: kutuda gördüğümüz yazı (söylenen söz ya da dinleme başlarken zaten duran yazı) artık yoksa gönderilmiştir (ya da silinmiştir):
     * dinleme biter, o yazı bir daha YAZILMAZ. Kutu yazıyı bildirmekte gecikebildiği için görülmeden «boş» sayılmaz.
     * 1.0.30: elle yazılmış mesaj dururken mikrofona yanlışlıkla dokunulup mesaj gönderilince eski yazı kutuya geri geliyordu; yalnız söylenen söze bakılıyordu.
     * Boş kutunun soluk yazısını gerçek yazı gibi bildiren uygulamalar için: kutudaki yazının bizimkilerle ilgisi yoksa da gönderilmiştir.
     */
    private fun gonderildi(): Boolean {
        if (!aktif || !alan.okunuyor()) return false
        val o = alan.oku().first; val y = sonYazilan
        if (o.isNotBlank()) {
            // Kimi sayfa, yazı gelince de soluk yazısını kaldırmaz; o zaman kutu «soluk + yazılan» bildirir.
            if (y != null && soz.isNotBlank() && (sade(o) == sade(y) || saklananYazi.isNotBlank() && sade(o).replace(" ", "") == sade("$saklananYazi $y").replace(" ", ""))) { goruldu = true; kutudaGoruldu = true }
            // Söylenen söz görüldükten sonra kutu ilk hâline döndüyse de gönderilmiştir; o ilk yazı kutunun soluk ipucusudur.
            val basaDondu = kutudaGoruldu && y != null && sade(o) == sade(saklananYazi) && sade(o) != sade(y)
            if (!basaDondu) if (!goruldu || sade(o) in yazilanlar || yazilanlar.any { ilgili(sade(o), it) }) return false
            if (o.length <= 60 && '\n' !in o.trim()) { alan.soluk(o); saklananYazi = "" }
        } else if (!goruldu) return false
        zaman.iptal(IYI_ZAMANLAYICI); mikrofon.kapat(); baglanti.kapat(); tampon.clear(); oturumuSifirla(); return true
    }
    private val yazilanlar = HashSet<String>()      // bu dinlemede kutuda bizim olduğunu bildiğimiz yazılar
    /** Söylenen söz kutuda görüldü mü (görüldüyse panoya kopyalamaya gerek yoktur). */
    var kutudaGoruldu = false; private set
    private fun sade(s: String) = s.lowercase(java.util.Locale("tr")).split(Regex("[^\\p{L}\\p{N}]+")).filter { it.isNotEmpty() }.joinToString(" ").ifEmpty { s.trim() }
    private fun ilgili(a: String, b: String): Boolean { val x = a.split(" ").toSet(); val y = b.split(" ").toSet(); return a.isNotEmpty() && b.isNotEmpty() && x.count { it in y } * 2 >= minOf(x.size, y.size) }

    /** Arada bir çağrılır: söz gelmeden de gönderildiği anlaşılsın. */
    fun bak() { gonderildi() }

    /** Canlı yazı: her ileti saklanan yazının içine söz olarak yerleşir. */
    fun canli(kesin: String, gecici: String) {
        if (!aktif || faz == Faz.SONBEKIYOR || gonderildi()) return
        val g = Yerlestirme.canliGorunum(kesin, gecici)
        if (g.isNotBlank()) zaman.iptal(SESSIZ_ZAMANLAYICI)
        yerlestir(g)
    }

    /**
     * «son» geldi: metni yaz, AMA bağlantıyı hemen kapatma — «iyi» beklenir.
     * 15 saniyelik zamanlayıcı çalışır; kullanıcı bu arada alanı elle
     * değiştirdiyse (alan.oku() son yazdığımızdan farklıysa) «iyi» yazılmaz.
     */
    fun son(metin: String) {
        if (!aktif || faz == Faz.SONBEKIYOR || gonderildi()) return
        faz = Faz.SONBEKIYOR
        yerlestir(metin)
        // M1: «bitir» gönderilince başlayan aynı sayaç (aynı isim, TEK sayaç)
        // buradan itibaren yeniden 15 saniye sayar.
        zaman.iptal(IYI_ZAMANLAYICI)
        zaman.sonra(IYI_ZAMANLAYICI, iyiBekleme) { iyiSureDoldu() }
    }

    /**
     * 15 sn'lik sayaç doldu (M1): «bitir» gönderilmiş ama «son» hiç gelmemiş
     * ya da «son» geldikten sonra «iyi» gelmemiş olabilir — iki durumda da
     * oturum TAKILMAZ: hiçbir şey yeniden YAZILMAZ (kullanıcı araya yazmışsa
     * da yazmaz); mikrofon kapanır, bağlantı kapatılır, oturum biter.
     */
    private fun iyiSureDoldu() {
        if (!aktif) return
        zaman.iptal(IYI_ZAMANLAYICI)
        mikrofon.kapat()
        baglanti.kapat()
        tampon.clear()
        oturumuSifirla()
    }

    /** Söz bitti, yalnız daha doğru hâli bekleniyor. */
    val sonBekliyor get() = aktif && faz == Faz.SONBEKIYOR
    /** Daha doğru yazı en çok bu kadar beklenir. */
    var iyiBekleme = IYI_BEKLEME_MS
    /** 1.0.51 — Bu sözün düzeltmesi beklenirken aynı kutuda başlayan yeni dinleme. Düzeltme gelince kutuya buradan yazılmaz, ona verilir: arkasına eklenen söz yerinde kalır. */
    var ardil: Oturum? = null
    private var bitenYazi: String? = null; private var bitenSoz = ""
    private fun devret(metin: String) { val e = sonYazilan ?: return; if (metin.isBlank()) return; val y = birlestir(saklananYazi, saklananImlec, metin); if (y == e) return; soz = metin; sonYazilan = y; ardil?.oncekiDuzeldi(e, y) }
    /** Önceki söz düzeldi: bu dinlemenin başındaki [eski] yerine [yeni] konur. Dinleme bitmiş olsa da olur; kullanıcı kutuyu değiştirdiyse ya da mesajı gönderdiyse dokunulmaz. */
    fun oncekiDuzeldi(eski: String, yeni: String) {
        val on = if (saklananYazi.startsWith(eski)) eski.length else if (bosluksuz(saklananYazi) == bosluksuz(eski)) saklananYazi.length else return
        val s = if (aktif) soz else bitenSoz; val e = (if (aktif) sonYazilan else bitenYazi) ?: saklananYazi
        saklananImlec = if (saklananImlec >= on) saklananImlec + yeni.length - on else minOf(saklananImlec, yeni.length); saklananYazi = yeni + saklananYazi.substring(on); yazilanlar.add(sade(saklananYazi))
        val y = birlestir(saklananYazi, saklananImlec, s); if (s.isNotBlank()) { yazilanlar.add(sade(y)); if (aktif) sonYazilan = y else bitenYazi = y }
        ardil?.let { it.oncekiDuzeldi(e, y); return }
        if (alan.okunuyor() && bosluksuz(alan.oku().first) == bosluksuz(e)) alan.yaz(y, yeniImlec(saklananYazi, saklananImlec, s))
    }

    /** Son hâl beklenirken gelen daha doğru yazı: yerine konur, beklemek sürer. Kullanıcı araya yazdıysa dokunulmaz. */
    fun ara(metin: String) { if (!aktif || faz != Faz.SONBEKIYOR || iyiBekliyor || metin.isBlank()) return; if (ardil != null) { devret(metin); return }; if (gonderildi()) return; if (duruyor()) yerlestir(metin) }
    /** Son yazdığımız kutuda olduğu gibi duruyor mu. Kimi uygulama sona boşluk ya da görünmeyen harf ekleyerek bildirir; eskiden bu yüzden dikkatli okunmuş son hâl sessizce atılıyor, kaba yazı kalıyordu. */
    private fun duruyor() = alan.oku().first.let { it == sonYazilan || sonYazilan?.let { y -> bosluksuz(y) == bosluksuz(it) } == true }
    private fun bosluksuz(s: String) = s.filter { !it.isWhitespace() && it != '\u00A0' && it !in "\u200B\u200C\u200D\u2060\uFEFF" }

    /** «iyi» geldi: daha doğru hâli yaz (kullanıcı araya yazmışsa YAZILMAZ). */
    fun iyi(metin: String) {
        zaman.iptal(IYI_ZAMANLAYICI)
        if (!aktif || faz != Faz.SONBEKIYOR) return
        // kullanıcı araya yazmışsa (alan.oku() ile karşılaştırma) iyi yazılmaz
        iyiBekliyor = true
        mikrofon.kapat()
        baglanti.kapat()
        iyiYaz(metin, IYI_YINE)
    }

    /**
     * Kutu az önce yazdığımızı bildirmekte gecikebilir; eskiden o an okunan yazı tutmayınca
     * daha doğru yazı sessizce atılıyordu. Kısa aralıklarla yeniden bakılır; hâlâ tutmuyorsa
     * kullanıcı araya yazmıştır, dokunulmaz.
     */
    private fun iyiYaz(metin: String, kalan: Int) {
        if (!aktif || faz != Faz.SONBEKIYOR) return
        if (ardil != null) { devret(metin); iyiBekliyor = false; oturumuSifirla(); return }
        if (!duruyor() && kalan > 0) { zaman.sonra(IYI_ZAMANLAYICI, IYI_YINE_MS) { iyiYaz(metin, kalan - 1) }; return }
        if (duruyor()) { if (soz.isNotBlank()) kutudaGoruldu = true; yerlestir(metin) }
        iyiBekliyor = false
        oturumuSifirla()
    }

    /** Hata: yazılan SİLİNMEZ; yalnız kısa uyarı ve oturum sonu. */
    fun hata(mesaj: String) {
        if (!aktif) return
        zaman.iptal(IYI_ZAMANLAYICI)
        mikrofon.kapat()
        baglanti.kapat()
        tampon.clear()
        geri.uyari("Ses tanıma hatası: $mesaj")
        oturumuSifirla()
    }

    /**
     * Bağlantı sunucu tarafından kapatıldı / düştü.
     * M2: bağlantı KENDİLİĞİNDEN kapandıysa ve henüz «son» gelmemişse
     * kullanıcıya kısa bir uyarı ver; uyarı zaten verildiyse (ya da hata
     * oturumu bitirdiyse) ikinci kez uyarma.
     */
    fun kapandi() {
        if (!aktif || iyiBekliyor) return
        val sonGelmedi = faz != Faz.SONBEKIYOR
        zaman.iptal(IYI_ZAMANLAYICI)
        mikrofon.kapat()
        if (sonGelmedi && !baglantiKapandiUyarildi) {
            baglantiKapandiUyarildi = true
            geri.uyari("Bağlantı kapandı")
        }
        oturumuSifirla()
    }

    /**
     * Dinlerken ikinci basış = BİTİRME (M3): mikrofon kapanır, «bitir»
     * BİR KEZ gönderilir, bağlantı AÇIK kalır; «son» ve «iyi» beklenir.
     * M1: «bitir» gönderilince de 15 saniyelik sayaç (aynı isim, «iyi»)
     * başlar; «son» hiç gelmezse oturum takılmadan kendiliğinden kapanır.
     */
    private fun bitir() {
        if (faz != Faz.DINLIYOR) return
        mikrofon.kapat()
        zaman.iptal(SESSIZ_ZAMANLAYICI)
        if (!bitirGonderildi) {
            bitirGonderildi = true
            baglanti.bitir()
        }
        // «son» gelmese bile 15 sn sonra oturum kapansın diye sayaç başlar
        zaman.sonra(IYI_ZAMANLAYICI, iyiBekleme) { iyiSureDoldu() }
        // faz DINLIYOR kalır; «son» gelince SONBEKIYOR'a geçilir
    }

    /**
     * Klavye kapandı (iş 207 kural 7): dinleme sürüyorsa BİTİRME —
     * «bitir» gönderilir, bağlantı açık kalır; bağlanıyorsa vazgeçilir.
     */
    fun klavyeKapti() {
        when (faz) {
            Faz.DINLIYOR -> bitir()
            Faz.BAGLANIYOR -> vazgec()
            else -> {}
        }
    }

    /** 1.0.52 — Söylenenden vazgeçildi (✕): mikrofon kapanır, kutu konuşmadan önceki hâline döner. Döner: silinen yazıyla kutunun tamamı (geri almak için); kutuda bir şey yoksa ya da kullanıcı elle değiştirdiyse null, o zaman kutuya dokunulmaz. */
    var silinenImlec = 0; private set
    fun sil(): String? { if (!aktif) return null; val y = sonYazilan; val olur = y != null && soz.isNotBlank() && alan.okunuyor() && duruyor(); if (olur) { silinenImlec = yeniImlec(saklananYazi, saklananImlec, soz); alan.yaz(saklananYazi, saklananImlec); sonYazilan = saklananYazi; soz = "" }; vazgec(); return if (olur) y else null }

    /** Kutu bırakıldı: ne aşamada olursa olsun mikrofon ve bağlantı hemen kapanır, bir şey yazılmaz. */
    fun birak() { if (aktif) vazgec() }

    /** Bağlanırken vazgeçme (ikinci basış yalnız bu durumda vazgeçirir). */
    internal fun vazgec() {
        zaman.iptal(IYI_ZAMANLAYICI)
        mikrofon.kapat()
        baglanti.kapat()
        tampon.clear()
        oturumuSifirla()
    }

    /** Dinleme başında kutudaki yazı. Kutu bunu bildirmekte gecikebildiği için ilk söz yerleşirken bir daha bakılır; son kez üstüne yazdığımız kısa yazıysa soluk olduğu öğrenilir. */
    private fun ilkYazi(): Pair<String, Int> { val o = alan.oku(); alan.iz { "ilk=[${o.first}] imlec=${o.second} once=[$ustuneYazildi]" }; if (o.first.isBlank()) return o; val ayni = o.first == ustuneYazildi; ustuneYazildi = ""; if (!ayni) return o; alan.soluk(o.first); return alan.oku() }

    private fun oturumuSifirla() {
        alan.iz { "bitti aktif=$aktif goruldu=$kutudaGoruldu soz=${soz.length} bas=[$saklananYazi]" }
        if (aktif && kutudaGoruldu && soz.isNotBlank() && soluguAndirir(saklananYazi)) ustuneYazildi = saklananYazi
        zaman.iptal(SESSIZ_ZAMANLAYICI)
        aktif = false
        faz = Faz.BOS
        durum = Durum.BOS
        bitenYazi = sonYazilan; bitenSoz = soz
        geri.durum(durum)
        soz = ""
        sonYazilan = null
        baglantiKapandiUyarildi = false
    }

    // ---------------- içeride ----------------

    /** Söz alanı doldurur: hep SAKLANAN yazıyla birleştirilir (M1). */
    private fun yerlestir(yeniSoz: String) {
        // Söz yokken kutuya dokunulmaz; ilk sözden önce elle eklenen yazı da korunur.
        if (yeniSoz.isBlank() && sonYazilan == null) return
        if (sonYazilan == null && alan.okunuyor()) { val (o, i) = ilkYazi(); if (o != saklananYazi && o.isNotBlank()) { saklananYazi = o; saklananImlec = if (i < 0) o.length else i; yazilanlar.add(sade(o)) } }
        val yeniYazi = birlestir(saklananYazi, saklananImlec, yeniSoz)
        val yeniImlec = if (yeniSoz.isEmpty()) {
            saklananImlec
        } else {
            yeniImlec(saklananYazi, saklananImlec, yeniSoz)
        }
        soz = yeniSoz
        sonYazilan = yeniYazi
        yazilanlar.add(sade(yeniYazi))
        if (alan.okunuyor() && alan.oku().first == yeniYazi) return      // zaten orada: boş yere yazılmaz, tam o an gönderilen mesaj da geri gelmez
        alan.yaz(yeniYazi, yeniImlec)
    }
}