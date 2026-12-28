import android.os.Looper
import android.view.View
import android.os.SystemClock
import android.view.MotionEvent
import com.bilgin.egemen.ekran.Cizer
import com.bilgin.egemen.ekran.YazMikrofonu
import com.bilgin.yaz.DepoBaglansi
import com.bilgin.yaz.Oturum
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import java.time.Duration

@RunWith(RobolectricTestRunner::class) @Config(sdk = [35])
class YazMikrofonuTest {
    class Kutu(var m: String = "", var i: Int = 0) : YazMikrofonu.Alan { var var_ = true; var yazilir = true; var n = 0
        override fun tazele() = var_; override val metin get() = m; override val imlec get() = i; override fun ayniMi(o: YazMikrofonu.Alan) = o === this
        override fun yaz(metin: String, imlec: Int): Boolean { n++; if (!yazilir) return false; m = metin; i = imlec; return true } }
    class Depo(val g: DepoBaglansi.GeriCagri) : Oturum.Baglanti { var bitti = 0; var kapandi = 0; var ses = 0; override fun baglan() {}; override fun ses(pcm: ByteArray) { ses++ }; override fun bitir() { bitti++ }; override fun kapat() { kapandi++ } }
    private var alan: Kutu? = Kutu(); private val depo = ArrayList<Depo>(); private var mik: ((ByteArray) -> Unit)? = null; private var ekran: View? = null; private var pano = ""; private var hazir = true; private lateinit var y: YazMikrofonu
    private val yazilar = ArrayList<String>(); private var yaziSon = ""; private var tasi: Pair<Int, Int>? = null; private var birakti = 0; private var menu = 0
    private val cer = object : YazMikrofonu.Cerceve { override fun ac(dugme: View) { ekran = dugme }; override fun kapat(dugme: View) { ekran = null }; override fun yazi(m: String) { yaziSon = m; yazilar.add(m) }; override fun surukle(dx: Int, dy: Int) { tasi = dx to dy }; override fun birak() { birakti++ }; override fun menu() { menu++ }; override fun asistan() { asistan++ }; override fun eylem(ad: String) { eylem += ad }; override fun asistanBirak() { asistan-- }; override fun asistanBas() = asistanDinliyor.also { if (it) asistanBitti++ } }; private var asistan = 0; private var asistanDinliyor = false; private var asistanBitti = 0
    @Before fun kur() { val c = RuntimeEnvironment.getApplication(); y = YazMikrofonu(c, Cizer(c), { alan }, cer, { g -> Depo(g).also { depo.add(it) } }, { p -> mik = p; { mik = null } }, { hazir }, { pano = it }, hareket = { n -> har[n] }) }
    private val har = arrayOf("asistan", "yaz", "yok", "menu"); private var eylem = ""
    private fun isle() = shadowOf(Looper.getMainLooper()).idle(); private fun bas() { ekran!!.performClick(); isle() }
    @Test fun klavyeyle_cikar_kapaninca_gider() { y.denetle(false); assertNull(ekran); y.denetle(true); assertNotNull(ekran); y.denetle(false); assertNull(ekran); alan = null; y.denetle(true); assertNull("yazı alanı yoksa çıkmaz", ekran) }
    @Test fun konusunca_anlik_yazar_sonra_duzeltir() {
        alan = Kutu("Selam ", 6); y.denetle(true); bas(); assertNotNull("mikrofon hemen açık", mik); val d = depo.single(); mik!!(ByteArray(3200)); isle(); d.g.hazir(); isle(); assertEquals("Dinliyorum…", y.durum); assertTrue(d.ses > 0)
        d.g.canli("yarın", "gel"); isle(); assertTrue(alan!!.m, alan!!.m.startsWith("Selam yarın")); y.denetle(true); assertNotNull("dinlerken düğme durur", ekran); bas(); assertNull(mik); assertEquals(1, d.bitti); d.g.son("yarın geliyorum"); isle(); d.g.iyi("Yarın geliyorum."); isle(); assertEquals("Selam yarın geliyorum.", alan!!.m)
    }
    @Test fun klavye_kapaninca_mikrofon_kapanir_baska_alana_yazmaz() { val k = alan!!; y.denetle(true); bas(); depo[0].g.hazir(); isle(); depo[0].g.canli("bir", ""); isle(); y.denetle(false); isle(); assertNull(mik); assertNull(ekran); val n = k.n; depo[0].g.son("bir iki"); isle(); assertEquals("alan bırakıldıktan sonra yazılmaz", n, k.n) }
    @Test fun alan_degisince_birakir() { val k = alan!!; y.denetle(true); bas(); depo[0].g.hazir(); isle(); k.var_ = false; y.denetle(true); isle(); assertNull(mik) }
    @Test fun bir_an_gorunmeyince_dugme_durur_basis_bosa_gitmez() {
        y.denetle(true); val ilk = ekran; val k = alan; alan = null; y.denetle(true, false); assertSame("aynı düğme durur", ilk, ekran); assertTrue(y.bekliyor); y.denetle(false, false); assertSame(ilk, ekran); alan = k; y.denetle(true, false); assertSame(ilk, ekran); assertFalse(y.bekliyor)
        bas(); depo[0].g.hazir(); isle(); k!!.var_ = false; y.denetle(true, false); isle(); assertNotNull("dinleme sürer", mik); k.var_ = true; y.denetle(true, false); depo[0].g.canli("un", ""); isle(); assertEquals("un", k.m)
    }
    @Test fun basildigi_an_kutu_gorunmezse_az_sonra_baslar() { y.denetle(true); val k = alan; alan = null; bas(); assertNull(mik); alan = k; shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(200)); assertNotNull(mik); assertEquals(1, depo.size) }
    @Test fun gercekten_gidince_kapanir() { y.denetle(true); repeat(3) { y.denetle(false, false) }; assertNull(ekran); y.denetle(true); alan = null; y.denetle(true, true); assertNull("şifre kutusunda hemen", ekran) }
    @Test fun izin_yoksa_dinlemez() { hazir = false; y.denetle(true); bas(); assertNull(mik); assertEquals(0, depo.size) }
    @Test fun yazilamayan_yerde_kopyalar() { alan!!.yazilir = false; y.denetle(true); bas(); val d = depo[0]; d.g.hazir(); isle(); d.g.canli("ekmek", ""); isle(); bas(); d.g.son("ekmek hazır"); isle(); d.g.iyi("Ekmek hazır."); isle(); d.g.kapandi(); isle(); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(1)); assertEquals("Ekmek hazır.", pano) }
    /** Klavye kapandıktan sonra gelen hiçbir haber ekrana yazı koymaz; mikrofon ve bağlantı o an kapanır. */
    @Test fun kapaninca_dinliyorum_yazisi_kalmaz() { for (kac in 0..3) { alan = Kutu(); y.denetle(true); bas(); val d = depo.last(); if (kac > 0) { y.yerel = true; d.g.hazir(); isle(); d.g.canli("un", ""); isle() }; if (kac == 2) bas(); y.denetle(false); assertEquals("", yaziSon); assertNull("mikrofon o an kapandı", mik); assertTrue(d.kapandi > 0); val n = alan!!.n
        d.g.hazir(); d.g.canli("un geldi", ""); isle(); y.yerel = false; y.yerel = true; assertEquals("$kac", "", yaziSon); d.g.son("un geldi"); isle(); assertEquals("", yaziSon); d.g.iyi("Un geldi."); isle(); d.g.kapandi(); isle(); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(30)); assertEquals("", yaziSon); assertEquals("", y.durum); assertEquals(n, alan!!.n); assertEquals("", pano) } }
    /** Ekranda yalnız renk konuşur; «Dinliyorum», «internetsiz», «Düzeltiyorum» hiç yazılmaz, uyarı yazılır. */
    @Test fun dinlerken_ekrana_yazi_cikmaz() { yazilar.clear(); y.denetle(true); bas(); y.yerel = true; depo[0].g.hazir(); isle(); assertEquals("Bitir", ekran!!.contentDescription); depo[0].g.canli("un", ""); isle(); bas(); depo[0].g.son("un geldi"); isle(); depo[0].g.iyi("Un geldi."); isle(); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(6)); assertEquals(listOf<String>(), yazilar.filter { it.isNotEmpty() }); assertEquals("Konuşarak yaz", ekran!!.contentDescription)
        bas(); depo[1].g.hata("Bağlantı kurulamadı"); isle(); assertTrue(yazilar.any { "Bağlantı" in it }) }
    @Test fun gonderilince_panoya_kopyalamaz() { val k = alan!!; y.denetle(true); bas(); val d = depo[0]; d.g.hazir(); isle(); d.g.canli("ekmek hazır", ""); isle(); y.denetle(true); k.yazilir = false; d.g.canli("ekmek hazır mı", ""); isle(); d.g.son("ekmek hazır mı"); isle(); k.m = ""; d.g.iyi("Ekmek hazır mı?"); isle(); d.g.kapandi(); isle(); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(2)); assertEquals("", pano); assertEquals("", k.m) }
    @Test fun baglanti_yoksa_soyler_mikrofon_kapanir() { y.denetle(true); bas(); depo[0].g.hata("Bağlantı kurulamadı"); isle(); assertNull(mik); assertTrue(y.durum, y.durum.contains("Bağlantı")); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(6)); assertEquals("", y.durum) }
    @Test fun sifre() { assertTrue(YazMikrofonu.sifreMi(true, 1)); assertTrue(YazMikrofonu.sifreMi(false, 0x81)); assertTrue(YazMikrofonu.sifreMi(false, 0x12)); assertFalse(YazMikrofonu.sifreMi(false, 1)) }
    private fun dokun(a: Int, x: Float, y: Float) { val t = SystemClock.uptimeMillis(); ekran!!.dispatchTouchEvent(MotionEvent.obtain(t, t, a, x, y, 0)); isle() }
    @Test fun suruklenince_tasinir_dinlemeye_baslamaz() { y.denetle(true); dokun(MotionEvent.ACTION_DOWN, 10f, 10f); dokun(MotionEvent.ACTION_MOVE, 13f, 12f); assertNull("küçük titreme taşımaz", tasi); dokun(MotionEvent.ACTION_MOVE, -90f, -190f); assertEquals(-100 to -200, tasi); dokun(MotionEvent.ACTION_UP, -90f, -190f); assertEquals(1, birakti); assertNull("sürüklemek dinlemeyi başlatmaz", mik); assertEquals(0, menu) }
    @Test fun dokununca_dinler_basili_tutunca_asistan() { y.denetle(true); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); dokun(MotionEvent.ACTION_UP, 5f, 5f); assertNotNull(mik); bas(); y.kapat(); y.denetle(true); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(700)); assertEquals(1, asistan); assertEquals(0, menu); dokun(MotionEvent.ACTION_UP, 5f, 5f); assertNull("menüden sonra dinlemez", mik) }
    private fun tik() { dokun(MotionEvent.ACTION_DOWN, 5f, 5f); dokun(MotionEvent.ACTION_UP, 5f, 5f) }
    private fun gec(ms: Long) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))
    @Test fun uc_kez_basinca_menu_dinleme_birakilir() { y.denetle(true); gec(1000); tik(); assertNotNull("ilk basış beklemeden dinler", mik); gec(150); tik(); assertNotNull("çift basış dinlemeyi kesmez", mik); gec(150); tik(); assertEquals(1, menu); assertNull("menü açılınca dinleme bırakılır", mik); assertEquals(0, asistan); gec(1000); tik(); assertNotNull("sonra yine dinler", mik); assertEquals(1, menu) }
    @Test fun yazarken_uc_kez_basinca_yazi_atilmaz() { y.denetle(true); gec(1000); tik(); depo[0].g.hazir(); gec(1000); tik(); assertEquals("ilk basış yazmayı bitirir", 1, depo[0].bitti); val k = depo[0].kapandi; gec(100); tik(); gec(100); tik(); assertEquals(1, menu); assertEquals("bitmekte olan yazı atılmaz", k, depo[0].kapandi) }
    @Test fun asistan_dinlerken_basis_onu_bitirir() { y.denetle(true); gec(1000); asistanDinliyor = true; tik(); assertEquals(1, asistanBitti); assertNull(mik); asistanDinliyor = false; gec(1000); tik(); assertNotNull(mik) }
    @Test fun basili_tutup_surukleyince_tasinir() { y.denetle(true); gec(1000); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); gec(500); assertEquals(1, asistan); dokun(MotionEvent.ACTION_MOVE, 15f, 5f); assertNull("el titremesi taşımaz", tasi); dokun(MotionEvent.ACTION_MOVE, 205f, 5f); assertEquals(0, asistan); assertEquals(200 to 0, tasi); dokun(MotionEvent.ACTION_UP, 205f, 5f); assertEquals(1, birakti); assertNull(mik) }
    @Test fun yazarken_basili_tutmak_yazmayi_bitirir() { y.denetle(true); gec(1000); tik(); depo[0].g.hazir(); gec(1000); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); gec(500); dokun(MotionEvent.ACTION_UP, 5f, 5f); assertEquals(1, depo[0].bitti); assertEquals(0, asistan) }
    @Test fun dinlerken_de_tasinir() { y.denetle(true); bas(); depo[0].g.hazir(); isle(); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); dokun(MotionEvent.ACTION_MOVE, 200f, 5f); dokun(MotionEvent.ACTION_UP, 200f, 5f); assertNotNull("dinleme sürer", mik); assertEquals("Dinliyorum…", y.durum) }
    private fun soyle(d: Depo, m: String) { d.g.hazir(); isle(); d.g.canli(m, ""); isle(); bas(); d.g.son(m); isle() }
    /** 1.0.51: düzeltme beklenirken yeniden basmak yeni sözü başlatır; önceki sözün düzeltmesi yine yerine konur. */
    @Test fun duzeltilirken_yeniden_konusulur_ikisi_de_duzelir() { val k = alan!!; y.denetle(true); bas(); soyle(depo[0], "tek geldim"); assertEquals("Konuşarak yaz", ekran!!.contentDescription); gec(1000); bas(); assertNotNull("hemen dinler", mik); assertEquals(2, depo.size); assertEquals("dinleyen düğme böyle görünür", "Bitir", ekran!!.contentDescription)
        depo[1].g.hazir(); isle(); assertEquals("Bitir", ekran!!.contentDescription); depo[1].g.canli("kaş kişi", ""); isle(); assertEquals("tek geldim kaş kişi", k.m); depo[0].g.iyi("Denk geldim."); isle(); assertEquals("Denk geldim. kaş kişi", k.m); assertEquals("Bitir", ekran!!.contentDescription)
        depo[1].g.canli("kaş kişi geldi", ""); isle(); assertEquals("Denk geldim. kaş kişi geldi", k.m); bas(); depo[1].g.son("kaş kişi geldi"); isle(); depo[1].g.iyi("Kaç kişi geldi?"); isle(); assertEquals("Denk geldim. Kaç kişi geldi?", k.m); assertEquals(1, depo[0].bitti) }
    @Test fun once_ikinci_sonra_birinci_duzelir() { val k = alan!!; y.denetle(true); bas(); soyle(depo[0], "bir"); gec(1000); bas(); soyle(depo[1], "iki"); assertEquals("bir iki", k.m); depo[1].g.iyi("İki."); isle(); assertEquals("bir iki.", k.m); depo[0].g.iyi("Bir,"); isle(); assertEquals("Bir, iki.", k.m) }
    @Test fun uc_soz_art_arda() { val k = alan!!; y.denetle(true); for ((n, m) in listOf("bir", "iki", "üç").withIndex()) { bas(); soyle(depo[n], m); gec(1000) }; assertEquals("bir iki üç", k.m); depo[0].g.iyi("Biri."); isle(); assertEquals("Biri. iki üç", k.m); depo[2].g.iyi("Üçü."); isle(); depo[1].g.iyi("İkisi."); isle(); assertEquals("Biri. İkisi. Üçü.", k.m) }
    @Test fun duzelme_gelmeden_soz_soylenmediyse_de_duzelir() { val k = alan!!; y.denetle(true); bas(); soyle(depo[0], "tek geldim"); gec(1000); bas(); depo[1].g.hazir(); isle(); depo[0].g.iyi("Denk geldim."); isle(); assertEquals("Denk geldim.", k.m); depo[1].g.canli("evet", ""); isle(); assertEquals("Denk geldim. evet", k.m) }
    @Test fun gonderildiyse_eski_soz_geri_gelmez() { val k = alan!!; y.denetle(true); bas(); soyle(depo[0], "tek geldim"); gec(1000); bas(); depo[1].g.hazir(); isle(); y.denetle(true); k.m = ""; y.denetle(true); isle(); depo[0].g.iyi("Denk geldim."); isle(); gec(2000); assertEquals("", k.m) }
    @Test fun duzeltilirken_basili_tutmak_asistani_acar() { y.denetle(true); gec(1000); tik(); soyle(depo[0], "un"); gec(1000); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); gec(700); assertEquals(1, asistan); assertEquals("yeni dinleme başlamaz", 1, depo.size); dokun(MotionEvent.ACTION_UP, 5f, 5f); depo[0].g.iyi("Un geldi."); isle(); assertEquals("Un geldi.", alan!!.m) }
    @Test fun internetsizken_soyler() { y.denetle(true); bas(); y.yerel = true; depo[0].g.hazir(); isle(); assertEquals("Dinliyorum · internetsiz", y.durum) }
    private fun yeni() { har[0] = "ayar"; har[2] = "asistan" }
    @Test fun cift_dokunus_asistani_acar_yazma_birakilir() { yeni(); y.denetle(true); gec(1000); tik(); assertNotNull("ilk dokunuş beklemeden yazar", mik); gec(150); tik(); assertNull("yazma bırakılır", mik); assertEquals(0, asistan); gec(400); assertEquals(1, asistan); assertEquals(0, menu); gec(1000); tik(); gec(900); assertNotNull("tek dokunuş yalnız yazar", mik); assertEquals(1, asistan) }
    @Test fun uc_dokunus_menu_asistan_acilmaz() { yeni(); y.denetle(true); gec(1000); tik(); gec(120); tik(); gec(120); tik(); gec(900); assertEquals(1, menu); assertEquals(0, asistan); assertNull(mik) }
    @Test fun uc_dokunus_kapaliysa_cift_beklemez() { yeni(); har[3] = "yok"; y.denetle(true); gec(1000); tik(); gec(120); tik(); assertEquals(1, asistan) }
    @Test fun basili_tutunca_ayarlar_surukleyince_tasinir() { yeni(); y.denetle(true); gec(1000); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); gec(500); assertEquals("", eylem); gec(300); assertEquals("ayar", eylem); dokun(MotionEvent.ACTION_UP, 5f, 5f); assertEquals("ayar", eylem); assertNull(mik); assertEquals(0, asistan)
        gec(1000); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); gec(500); dokun(MotionEvent.ACTION_MOVE, 205f, 5f); assertEquals(200 to 0, tasi); gec(500); dokun(MotionEvent.ACTION_UP, 205f, 5f); assertEquals("taşırken açılmaz", "ayar", eylem); assertEquals(1, birakti)
        gec(1000); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); gec(470); dokun(MotionEvent.ACTION_UP, 5f, 5f); assertEquals("bırakınca hemen", "ayarayar", eylem) }
    @Test fun yazarken_cift_dokunus_yaziyi_atmaz() { yeni(); y.denetle(true); gec(1000); tik(); depo[0].g.hazir(); gec(1000); tik(); assertEquals(1, depo[0].bitti); val k = depo[0].kapandi; gec(120); tik(); gec(500); assertEquals(k, depo[0].kapandi); assertEquals(1, asistan) }
    @Test fun asistan_dinlerken_cift_dokunus_yalniz_bitirir() { yeni(); y.denetle(true); gec(1000); asistanDinliyor = true; tik(); gec(120); tik(); gec(500); assertEquals(0, asistan); assertTrue(asistanBitti >= 1); assertNull(mik) }
    @Test fun hareketler_degisir() { har[1] = "asistan"; har[2] = "yaz"; har[0] = "menu"; har[3] = "yok"; y.denetle(true); gec(1000); tik(); assertNull("ikinci dokunuş beklenir", mik); gec(600); assertEquals(1, asistan); assertNull(mik); gec(1000); tik(); gec(120); tik(); gec(700); assertNotNull(mik); assertEquals(1, asistan); bas(); y.kapat(); y.denetle(true); gec(1000); dokun(MotionEvent.ACTION_DOWN, 5f, 5f); gec(800); dokun(MotionEvent.ACTION_UP, 5f, 5f); assertEquals(1, menu) }
}
