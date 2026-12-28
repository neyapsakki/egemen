package com.bilgin.egemen.ekran

import android.content.Context
import android.os.Handler

/** Sesin yazıya giden yolu: klavye mikrofonu ile Egemen'in kendi ekranındaki mikrofon aynı yolu kullanır. */
object SesKaynagi {
    @Volatile private var adlar: com.bilgin.yaz.Adlar? = null; private var hazirlaniyor = false; @Volatile private var ekranda: List<String> = emptyList()
    /** Sık geçen adlar: ses tanımaya her zaman söylenir; ekrandakiler sığmazsa baştakiler çıkarılır. */
    private const val SIK = "Trendyol, Type-C, powerbank, Bluetooth, Wi-Fi, Excel, Gmail, Instagram, TikTok, Huawei, Oppo, Redmi, Baseus, Spigen, Gemini, ChatGPT, Claude, YouTube, WhatsApp, iPhone, Samsung, Anker, Ugreen, Xiaomi"
    private fun <T> guvenli(y: T, f: () -> T): T = try { f() } catch (e: Throwable) { android.util.Log.w("Egemen", "adlar", e); y }
    /** Ad listesi bir kez, arkada okunur; hazır olana kadar yazı olduğu gibi geçer. */
    fun hazirla(c: Context) { if (adlar != null || hazirlaniyor) return; hazirlaniyor = true; val u = c.applicationContext; Thread { guvenli(Unit) { adlar = com.bilgin.yaz.Adlar(u.assets.open("egemen-adlar.txt"), u.assets.open("egemen-sozluk.bin")).apply { kisisel(Ogrenme.sozluk(u).map { it.ad to it.duyulan }) } }; hazirlaniyor = false }.start() }
    /** Kişisel sözlük değişti: liste yeniden kurulur. */
    fun yenile(c: Context) { adlar = null; hazirla(c) }
    fun turkceMi(s: String) = adlar?.turkce(s) ?: true
    private fun duz(m0: String): String { val m = com.bilgin.yaz.Duru.yaz(com.bilgin.soz.Plan.harf(m0)); val x = adlar ?: return m; return guvenli(m) { synchronized(x) { x.duzelt(m) } } }
    private fun ipucu(): com.bilgin.yaz.Ipucu? { val x = adlar ?: return null; bakan?.join(150); return com.bilgin.yaz.Ipucu(ekranda.map { it.lowercase(java.util.Locale.ROOT) + "*" }, x.ipuclari, IPUCU)      // 1.0.49: geniş ad listesi yarım ağırlıkla: 68 gerçek kayıtta düz Türkçe 1.0.44 ile aynı, 400 adda 219 → 249
         }
    fun ipucular() = adlar?.let { com.bilgin.yaz.Ipucu(emptyList(), it.ipuclari, IPUCU) }
    /** İkinci kulağın duyduğu yabancı adlar yazıya konur. */
    fun birles(m: String, ikinci: String?, titiz: Boolean = false): String { val x = adlar ?: return m; if (ikinci.isNullOrBlank()) return m; return guvenli(m) { synchronized(x) { com.bilgin.yaz.IkiKulak.birles(m, ikinci, x, titiz) } } }
    /** [m]: küçük tanımanın yazısı. Büyük tanıma indiyse Türkçesi ondan, listedeki yabancı adlar [m]'den alınır. Arka iplikte. */
    fun buyukle(c: Context, pcm: ByteArray, m: String, dosya: Boolean = false) = if (Buyuk.acik(c)) birlestir(if (dosya) Buyuk.yaz(c, pcm, 60_000L + pcm.size / 32, 660) else Buyuk.yaz(c, pcm), m) else m
    private fun birlestir(b: String?, m: String) = if (b != null && com.bilgin.yaz.IkiKulak.olur(m, com.bilgin.yaz.IkiKulak.arkaSes(b, m))) birles(com.bilgin.yaz.IkiKulak.cerceve(com.bilgin.yaz.IkiKulak.arkaSes(duz(com.bilgin.yaz.SayiYaz.isle(b)), m), m), m, true) else m
    fun adDuzelt(m: String) = duz(m); fun adIpucu(): List<String> = adlar?.ipuclari?.toList() ?: emptyList()
    @Volatile private var bakan: Thread? = null
    private const val IPUCU = 1.0f
    /** İnternet varsa Sunucu, yoksa ya da koparsa telefonun içi (SesYolu). */
    fun yol(c: Context, a: Ayar, ana: Handler, g: com.bilgin.yaz.DepoBaglansi.GeriCagri, yerel: () -> Unit): com.bilgin.yaz.Oturum.Baglanti {
        hazirla(c); val x0 = adlar; ekranda = emptyList(); if (x0 != null) bakan = Thread { guvenli(Unit) { val l = x0.sec(EkranServisi.BU?.ekranYazilari() ?: emptyList()); synchronized(x0) { x0.ekran(l) }; ekranda = l } }.also { it.start() }      // ayrı iplikte: mikrofon beklemeden açılsın
        val iki = Iki(c, ana, g); val geri = object : com.bilgin.yaz.SesYolu.DepoGeri { override fun hazir() = g.hazir(); override fun canli(kesin: String, gecici: String) = g.canli(duz(kesin), duz(gecici)); override fun son(metin: String) = iki.son(duz(metin)); override fun iyi(metin: String) = iki.iyi(duz(metin)); override fun ara(metin: String) = g.ara(duz(metin)); override fun hata(mesaj: String) = g.hata(mesaj); override fun kapandi() = iki.kapandi() }
        val sunucu: ((com.bilgin.yaz.SesYolu.DepoGeri) -> com.bilgin.yaz.Oturum.Baglanti)? = if (!a.bagli || ((a.mikTelefonda || Buyuk.acik(c)) && SesModeli.hazirMi(c))) null else { x ->
            val k = object : com.bilgin.yaz.DepoBaglansi.GeriCagri { override fun hazir() = x.hazir(); override fun canli(kesin: String, gecici: String) = x.canli(kesin, gecici); override fun son(metin: String) = x.son(metin); override fun iyi(metin: String) = x.iyi(metin); override fun hata(mesaj: String) = x.hata(mesaj); override fun kapandi() = x.kapandi(); override fun sesGonderildi(baytSayisi: Int) {} }
            val d = com.bilgin.yaz.DepoBaglansi("ws" + a.adres.removePrefix("http"), a.anahtar, k, ana); d.baglam = { bakan?.join(150); val l = (SIK.split(", ") + ekranda).toMutableList(); while (l.size > 1 && l.sumOf { it.length + 2 } > 270) l.removeAt(0); "Geçebilecek adlar: " + l.joinToString(", ") + "." }
            object : com.bilgin.yaz.Oturum.Baglanti { override fun baglan() = d.baglan(); override fun ses(pcm: ByteArray) = d.ses(pcm); override fun bitir() = d.bitir(); override fun kapat() = d.kapat() } }
        return iki.sar(com.bilgin.yaz.SesYolu({ SesModeli.internetVar(c) }, sunucu, if (SesModeli.hazirMi(c)) ({ SesModeli.ac(c, ipucu()) }) else null, geri,
            com.bilgin.yaz.AdliZaman({ r, ms -> ana.postDelayed(r, ms) }, { r -> ana.removeCallbacks(r) }), { SesModeli.arka(it) }, { ana.post(it) }, yerel))
    }
    /** Yazarken ikinci kulak: ilk yazı hemen çıkar, daha doğrusu («iyi») yabancı adlarıyla birlikte gelir. En çok dört saniye beklenir. */
    private class Iki(private val c: Context, private val ana: Handler, private val g: com.bilgin.yaz.DepoBaglansi.GeriCagri) {
        private var ses = Buyuk.Tampon(); private var akis: com.bilgin.yaz.BuyukTanima.Akis? = null; private var n = 0; private var soruldu = false; private var geldi = false; private var ikinci: String? = null; private var sonYazi = ""; private var bekleyen: String? = null; private var kapanacak = false; private var verildi = false; private var buyuk = false
        private fun sifirla() { n++; akis?.iptal = true; akis = if (Buyuk.acik(c)) com.bilgin.yaz.BuyukTanima.Akis() else null; ses = Buyuk.Tampon(); soruldu = false; geldi = false; ikinci = null; sonYazi = ""; bekleyen = null; kapanacak = false; verildi = false; buyuk = false }
        fun sar(b: com.bilgin.yaz.Oturum.Baglanti) = object : com.bilgin.yaz.Oturum.Baglanti { override fun baglan() { sifirla(); Buyuk.hazirla(c); b.baglan() }; override fun ses(pcm: ByteArray) { val s = ses; if (s.size() <= Buyuk.EN_UZUN * 32000) s.write(pcm); akis?.let { Buyuk.ilerle(c, s, it) }; b.ses(pcm) }; override fun bitir() = b.bitir(); override fun kapat() { n++; akis?.iptal = true; akis = null; bekleyen = null; ses = Buyuk.Tampon(); b.kapat() } }
        fun son(m: String) { sonYazi = m; g.son(m); if (soruldu || m.isBlank()) return; val p = ses.toByteArray()
            if (Buyuk.acik(c) && p.size <= Buyuk.EN_UZUN * 32000) { soruldu = true; buyuk = true; val k = n; Buyuk.dinle(c, p, akis = akis) { r -> ana.post { if (k == n) { geldi = true; ikinci = r; bekleyen?.let { ver(it) } } } }; return }
            if (!Kulak.acik(c) || p.size > Kulak.EN_UZUN * 32000) return; soruldu = true; val k = n; Kulak.dinle(c, p, ipucular()) { r -> ana.post { if (k == n) { geldi = true; ikinci = r; bekleyen?.let { ver(it) } } } } }
        fun iyi(m: String) { if (soruldu && !geldi) { bekleyen = m; if (buyuk && m != sonYazi) g.ara(m); val k = n; ana.postDelayed({ if (k == n) bekleyen?.let { ver(it) } }, if (buyuk) Buyuk.EN_COK_BEKLE else 4000) } else ver(m) }
        private fun ver(m: String) { bekleyen = null; verildi = true; val kap = kapanacak; g.iyi(if (buyuk) birlestir(ikinci, m) else birles(m, ikinci)); if (kap) g.kapandi() }
        fun kapandi() { if (bekleyen != null) kapanacak = true else if (soruldu && !verildi && sonYazi.isNotBlank()) { kapanacak = true; iyi(sonYazi) } else g.kapandi() } }
    fun mikrofon(c: Context, p: (ByteArray) -> Unit): () -> Unit {
        val d = java.io.File(c.filesDir, "mik.pcm")      // yalnız deneme uygulamasında: mikrofon yerine kayıtlı ses
        if (c.packageName.endsWith(".deneme") && d.exists()) { var dur = false; Thread { val b = d.readBytes(); var i = 0; while (!dur) { p(if (i + 3200 <= b.size) b.copyOfRange(i, i + 3200) else ByteArray(3200)); i += 3200; Thread.sleep(100) } }.start(); return { dur = true } }
        val k = com.bilgin.yaz.MikrofonYakalayici(p); k.basla(); return { k.durdur() }
    }
}
