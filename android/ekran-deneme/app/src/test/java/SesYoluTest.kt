import com.bilgin.yaz.*
import org.junit.Assert.*
import org.junit.Test

class SesYoluTest {
    class Z : Oturum.Zaman { val l = HashMap<String, Pair<Long, () -> Unit>>(); override fun sonra(isim: String, ms: Long, calis: () -> Unit) { l[isim] = ms to calis }; override fun iptal(isim: String) { l.remove(isim) }; fun dol() { val k = l.values.toList(); l.clear(); k.forEach { it.second() } } }
    class S(val g: SesYolu.DepoGeri) : Oturum.Baglanti { var ses = 0; var bitti = 0; var kapandi = 0; override fun baglan() {}; override fun ses(pcm: ByteArray) { ses++ }; override fun bitir() { bitti++ }; override fun kapat() { kapandi++ } }
    class T : SesYolu.Tanima { var n = 0; var kapandi = 0; var iyi: String? = "Söz tamam."; override fun ses(pcm: ByteArray): String { n++; return "söz $n" }; override fun bitir() = "söz son"; override fun iyilestir(dur: () -> Boolean) = iyi; override fun kapat() { kapandi++ } }
    private val z = Z(); private var s: S? = null; private var t: T? = null; private val o = ArrayList<String>(); private var yerel = 0
    private val g = object : SesYolu.DepoGeri { override fun hazir() { o.add("hazir") }; override fun canli(kesin: String, gecici: String) { o.add("canli:$kesin") }; override fun son(metin: String) { o.add("son:$metin") }; override fun iyi(metin: String) { o.add("iyi:$metin") }; override fun hata(mesaj: String) { o.add("hata:$mesaj") }; override fun kapandi() { o.add("kapandi") } }
    private fun yol(net: Boolean, sunucu: Boolean = true, tel: Boolean = true) = SesYolu({ net }, if (sunucu) ({ x -> S(x).also { s = it } }) else null, if (tel) ({ T().also { t = it } }) else null, g, z, { it() }, { it() }, { yerel++ })
    private val p = ByteArray(3200)

    @Test fun internet_varken_sunucu_aynen() { val y = yol(true); y.baglan(); s!!.g.hazir(); y.ses(p); s!!.g.canli("a", "b"); y.bitir(); s!!.g.son("A b"); s!!.g.iyi("A b."); assertNull("telefon hiç çalışmaz", t); assertEquals(listOf("hazir", "canli:a", "son:A b", "iyi:A b."), o); assertEquals(1, s!!.bitti); assertEquals(0, yerel); assertTrue(z.l.isEmpty()) }
    @Test fun internet_yokken_hemen_telefon() { val y = yol(false); y.baglan(); assertNull(s); y.ses(p); y.ses(p); y.bitir(); y.kapat(); assertEquals(listOf("hazir", "canli:söz 1", "canli:söz 2", "son:söz son", "iyi:Söz tamam."), o); assertEquals(1, yerel); assertEquals(1, t!!.kapandi) }
    @Test fun konusurken_koparsa_bastan_telefonda_okunur() { val y = yol(true); y.baglan(); s!!.g.hazir(); repeat(5) { y.ses(p) }; val e = s!!; e.g.hata("Bağlantı kurulamadı"); e.g.kapandi(); assertEquals("önceki ses kaybolmaz", 5, t!!.n); y.ses(p); assertEquals(6, t!!.n); assertEquals(1, e.kapandi); assertEquals("hazir bir kez", 1, o.count { it == "hazir" }); assertFalse(o.any { it.startsWith("hata") || it == "kapandi" }); y.bitir(); assertEquals("iyi:Söz tamam.", o.last()) }
    @Test fun sunucu_cevap_vermezse_telefon() { val y = yol(true); y.baglan(); y.ses(p); assertEquals(SesYolu.HAZIR_MS, z.l.values.single().first); z.dol(); assertEquals(1, t!!.n); assertTrue("hazir" in o); s!!.g.hazir(); s!!.g.canli("geç", ""); assertFalse("geç gelen karışmaz", o.any { "geç" in it }) }
    @Test fun bitirince_son_gelmezse_telefon_tamamlar() { val y = yol(true); y.baglan(); s!!.g.hazir(); y.ses(p); y.bitir(); y.bitir(); assertEquals(1, s!!.bitti); z.dol(); assertEquals(listOf("hazir", "canli:söz 1", "son:söz son", "iyi:Söz tamam."), o) }
    @Test fun bitirdikten_sonra_koparsa_telefon_bitirir() { val y = yol(true); y.baglan(); s!!.g.hazir(); y.ses(p); y.bitir(); s!!.g.kapandi(); assertEquals("iyi:Söz tamam.", o.last()) }
    @Test fun son_geldikten_sonra_kapanma_telefona_gecmez() { val y = yol(true); y.baglan(); s!!.g.hazir(); y.ses(p); y.bitir(); s!!.g.son("A"); s!!.g.kapandi(); assertNull(t); assertEquals("kapandi", o.last()) }
    @Test fun model_yoksa_eskisi_gibi() { val y = yol(true, tel = false); y.baglan(); assertTrue(z.l.isEmpty()); s!!.g.hata("Bağlantı kurulamadı"); assertEquals("hata:Bağlantı kurulamadı", o.last()); o.clear(); val k = yol(false, sunucu = false, tel = false); k.baglan(); assertTrue(o.last(), o.last().startsWith("hata:İnternet yok")) }
    @Test fun depo_bagli_degilse_de_calisir() { val y = yol(true, sunucu = false); y.baglan(); y.ses(p); assertEquals("canli:söz 1", o.last()) }
    @Test fun kapatinca_hicbir_sey_gelmez() { val l = ArrayList<() -> Unit>(); val y = SesYolu({ false }, null, { T().also { t = it } }, g, z, { l.add(it) }, { it() }); y.baglan(); y.ses(p); y.bitir(); y.kapat(); o.clear(); l.forEach { it() }; assertTrue(o.toString(), o.isEmpty()) }
    @Test fun iyilestirme_olmazsa_son_kalir() { val y = SesYolu({ false }, null, { T().also { it.iyi = null; t = it } }, g, z, { it() }, { it() }); y.baglan(); y.ses(p); y.bitir(); assertEquals("iyi:söz son", o.last()) }
    @Test fun duzeltirken_yeniden_basilinca_bastan_baslar() { val l = ArrayList<() -> Unit>(); val hep = ArrayList<T>(); val y = SesYolu({ false }, null, { T().also { hep.add(it) } }, g, z, { l.add(it) }, { it() }); fun kos() { while (l.isNotEmpty()) l.removeAt(0)() }
        y.baglan(); y.ses(p); y.bitir(); repeat(3) { l.removeAt(0)() }; y.baglan(); y.ses(p); y.ses(p); kos(); assertEquals("eskisi kapandı", 1, hep[0].kapandi); assertEquals(2, hep[1].n); y.bitir(); kos(); assertEquals("iyi:Söz tamam.", o.last()); assertEquals(1, o.count { it.startsWith("iyi") }) }
    @Test fun sunucuyla_yeniden_baglaninca_eskisi_karismaz() { val y = yol(true); y.baglan(); val e = s!!; e.g.hazir(); y.ses(p); y.bitir(); e.g.son("A"); y.baglan(); e.g.iyi("eski"); e.g.kapandi(); s!!.g.hazir(); y.ses(p); s!!.g.canli("yeni", ""); assertFalse(o.toString(), "iyi:eski" in o || "kapandi" in o); assertEquals("canli:yeni", o.last()); assertNull(t) }
}

class MikrofonYeriTest {
    private val M = MikrofonYeri; private val en = 1080; private val boy = 2400; private val d = 138; private val k = 1500; private val yg = 3f
    @Test fun ilk_yer_gonder_dugmesinin_ustunde() { val (x, y) = M.koy(M.ILK, en, boy, k, d, yg, 90); assertTrue("yazı kutusu sırası (56 dp) boş kalır", y + d <= k - 56 * yg); assertTrue(x > en / 2 && x + d <= en) }
    @Test fun birakilan_yerde_kalir() { for ((x, y) in listOf(0 to 200, 500 to 1200, 942 to 1700, 300 to 2262)) assertEquals(x to y, M.koy(M.coz(M.yaz(M.oku(x, y, en, k, d, yg))), en, boy, k, d, yg, 90).let { a -> a.copy(if (kotlin.math.abs(a.first - x) <= 1) x else a.first, if (kotlin.math.abs(a.second - y) <= 1) y else a.second) }) }
    @Test fun klavye_buyuyunce_birlikte_cikar() { val y = M.oku(900, 1200, en, k, d, yg); assertEquals(1000, M.koy(y, en, boy, k - 200, d, yg, 90).second, 1) }
    private fun assertEquals(a: Int, b: Int, f: Int) = assertTrue("$a $b", kotlin.math.abs(a - b) <= f)
    @Test fun ekrandan_tasmaz_bozuk_kayit_ilk_yere() { for (y in listOf(MikrofonYeri.Yer(0f, 1200f), MikrofonYeri.Yer(1f, -600f))) { val (a, b) = M.koy(y, en, boy, k, d, yg, 90); assertTrue(a in 0..en - d && b in 90..boy - d) }; assertEquals(M.ILK, M.coz(null)); assertEquals(M.ILK, M.coz("bozuk")); assertEquals(M.ILK, M.coz("a;b")) }
}

class SayiYazTest {
    private fun d(a: String, b: String) = assertEquals(b, SayiYaz.isle(a))
    @Test fun sayilar() { d("yüz elli ekmek", "150 ekmek"); d("iki bin yirmi altıda geldi", "2026'da geldi"); d("bin beş yüz lira", "1500 lira"); d("yüz elli bin lira", "150.000 lira"); d("otuz beşe böl", "35'e böl"); d("Dört yüz dördü.", "404'ü."); d("yüzde yirmi beş", "yüzde 25"); d("iki milyon üç yüz bin", "2.300.000"); d("on sekiz, on dokuz", "18, 19") }
    @Test fun dokunulmayanlar() { for (x in listOf("bir ekmek al", "beş altı kişi", "iki üç gün sonra", "elli altmış ekmek", "sabah sekizde gel", "bin kere söyledim", "yüzüme bak", "onlar geldi", "altın aldım", "üçüncü kat", "Merhaba nasılsın?", "")) d(x, x) }
    @Test fun saat_ve_telefon() { d("saat on dokuz otuzda ara", "saat 19.30'da ara"); d("sıfır beş yüz otuz iki yüz yirmi üç kırk beş altmış yedi", "0530 223 45 67"); assertEquals("yüz elli ekmek saat 9.15'te", SayiYaz.ozel("yüz elli ekmek saat dokuz on beşte")) }
}
