import android.os.Looper
import android.view.View
import android.view.ViewGroup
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
    @Before fun kur() { val c = RuntimeEnvironment.getApplication(); y = YazMikrofonu(c, Cizer(c), { alan }, { ekran = it }, { ekran = null }, { g -> Depo(g).also { depo.add(it) } }, { p -> mik = p; { mik = null } }, { hazir }, { pano = it }) }
    private fun isle() = shadowOf(Looper.getMainLooper()).idle(); private fun bas() { (ekran as ViewGroup).getChildAt(1).performClick(); isle() }
    @Test fun klavyeyle_cikar_kapaninca_gider() { y.denetle(false); assertNull(ekran); y.denetle(true); assertNotNull(ekran); y.denetle(false); assertNull(ekran); alan = null; y.denetle(true); assertNull("yazı alanı yoksa çıkmaz", ekran) }
    @Test fun konusunca_anlik_yazar_sonra_duzeltir() {
        alan = Kutu("Selam ", 6); y.denetle(true); bas(); assertNotNull("mikrofon hemen açık", mik); val d = depo.single(); mik!!(ByteArray(3200)); isle(); d.g.hazir(); isle(); assertEquals("Dinliyorum…", y.durum); assertTrue(d.ses > 0)
        d.g.canli("yarın", "gel"); isle(); assertTrue(alan!!.m, alan!!.m.startsWith("Selam yarın")); y.denetle(true); assertNotNull("dinlerken düğme durur", ekran); bas(); assertNull(mik); assertEquals(1, d.bitti); d.g.son("yarın geliyorum"); isle(); d.g.iyi("Yarın geliyorum."); isle(); assertEquals("Selam Yarın geliyorum.", alan!!.m)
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
    @Test fun yazilamayan_yerde_kopyalar() { alan!!.yazilir = false; y.denetle(true); bas(); val d = depo[0]; d.g.hazir(); isle(); d.g.canli("ekmek", ""); isle(); bas(); d.g.son("ekmek hazır"); isle(); d.g.iyi("Ekmek hazır."); isle(); d.g.kapandi(); isle(); assertEquals("Ekmek hazır.", pano) }
    @Test fun baglanti_yoksa_soyler_mikrofon_kapanir() { y.denetle(true); bas(); depo[0].g.hata("Bağlantı kurulamadı"); isle(); assertNull(mik); assertTrue(y.durum, y.durum.contains("Bağlantı")); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(6)); assertEquals("", y.durum) }
    @Test fun sifre() { assertTrue(YazMikrofonu.sifreMi(true, 1)); assertTrue(YazMikrofonu.sifreMi(false, 0x81)); assertTrue(YazMikrofonu.sifreMi(false, 0x12)); assertFalse(YazMikrofonu.sifreMi(false, 1)) }
}
