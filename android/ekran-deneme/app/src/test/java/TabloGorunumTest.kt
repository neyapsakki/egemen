import android.content.Context
import android.content.Intent
import android.graphics.*
import android.os.Looper
import android.view.View
import android.view.ViewGroup
import com.bilgin.defter.*
import com.bilgin.egemen.ekran.*
import com.bilgin.tablo.*
import org.junit.*
import org.junit.runner.RunWith
import org.robolectric.*
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.*
import java.io.File
import java.time.Duration

/** Tablo ekranlarının resmi (GORUNTU=1 iken; göz denetimi için). */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w392dp-h860dp-xhdpi")
class TabloGorunumTest {
    private val K = File("/tmp/gor").apply { mkdirs() }; private var W = 784; private var H = 1720
    @Before fun once() = Assume.assumeTrue(System.getenv("GORUNTU") != null)
    private fun bekle(ms: Long = 700) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))
    private fun yerles(a: android.app.Activity) { bekle(); val v = a.window.decorView; repeat(2) { v.measure(View.MeasureSpec.makeMeasureSpec(W, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(H, View.MeasureSpec.EXACTLY)); v.layout(0, 0, W, H); bekle(50) } }
    private fun cek(a: android.app.Activity, ad: String) { yerles(a); val b = Bitmap.createBitmap(W, H, Bitmap.Config.ARGB_8888); a.window.decorView.draw(Canvas(b)); File(K, "$ad.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) } }
    private fun bas(a: android.app.Activity, m: String) { yerles(a); val l = ArrayList<View>(); a.window.decorView.findViewsWithText(l, m, View.FIND_VIEWS_WITH_CONTENT_DESCRIPTION or View.FIND_VIEWS_WITH_TEXT); var v: View? = l.lastOrNull { it.contentDescription == m || (it as? android.widget.TextView)?.text?.toString() == m } ?: error("yok: $m"); while (v != null && !v.isClickable) v = v.parent as? View; v!!.performClick(); bekle(100) }
    private fun <T : View> bul(v: View, c: Class<T>): T? { if (c.isInstance(v)) return c.cast(v); if (v is ViewGroup) for (i in 0 until v.childCount) bul(v.getChildAt(i), c)?.let { return it }; return null }
    private fun ornek(): Kitap { val k = Kitap(); val s = k.sayfalar[0]; val B = Stil(kalin = true, zemin = 0xDAEAFB, kenar = true, hiza = 2); listOf("Ürün", "Adet", "Fiyat", "Tutar", "Not").forEachIndexed { c, m -> s.koy(0, c, Hucre(null, Deger.Yazi(m), B)) }
        listOf(listOf("Un (50 kg çuval)", "12", "1450,00 ₺"), listOf("Maya", "20", "85,50 ₺"), listOf("Tuz", "6", "120,00 ₺"), listOf("Susam", "4", "640,00 ₺"), listOf("İade edilen çuval", "-2", "1450,00 ₺")).forEachIndexed { i, r -> r.forEachIndexed { c, m -> k.yaz(s, i + 1, c, m) }; k.yaz(s, i + 1, 3, "=B${i + 2}*C${i + 2}"); k.stille(s, Alan4(i + 1, 3, i + 1, 3)) { it.copy(bicim = Bicim.PARA) } }
        k.yaz(s, 1, 4, "Salı günü gelecek, parası peşin ödendi"); k.yaz(s, 6, 2, "Toplam"); k.yaz(s, 6, 3, "=TOPLA(D2:D6)"); k.stille(s, Alan4(6, 2, 6, 3)) { it.copy(kalin = true, zemin = 0xFFF2C2, bicim = Bicim.PARA) }; k.yaz(s, 7, 2, "Ortalama"); k.yaz(s, 7, 3, "=ORTALAMA(D2:D6)"); s.en[0] = 18f; s.en[1] = 7f; s.en[2] = 13f; s.en[3] = 14f; s.donukS = 1; k.hepsiniHesapla(); return k }
    private fun hepsi(ek: String) { val c = RuntimeEnvironment.getApplication() as Context; val d = Defter.al(c); d.writableDatabase.delete("tablolar", null, null); Ayar(c).tema = if (ek == "-koyu") 2 else 1; val kt = ornek(); val ky = d.tabloYaz(null, "Malzeme alımı", kt.json(), "8 satır, 5 sütun", ""); d.tabloYaz(null, "Kasım gelir gider", Kitap().json(), "32 satır, 5 sütun", ""); d.tabloSabit(ky, true)
        val q = Robolectric.buildActivity(EvActivity::class.java).setup(); val a = q.get(); q.newIntent(Intent().putExtra("ac", "tablolar")); cek(a, "t1-liste$ek"); bas(a, "Yeni tablo"); cek(a, "t2-yeni$ek"); a.sayfaKapat(); q.newIntent(Intent().putExtra("ac", "tablo").putExtra("k", ky)); yerles(a); val g = bul(a.window.decorView, Izgara::class.java)!!; cek(a, "t3-tablo$ek"); g.sec(1, 1); g.uzat(5, 3); cek(a, "t4-secim$ek")
        g.sec(8, 3); g.olay!!.duzenle(); val e = bul(a.window.decorView.findFocus() ?: a.window.decorView, android.widget.EditText::class.java)!!; e.setText("=TOPLA(D2:D6)*%20+or"); e.setSelection(e.text.length); cek(a, "t5-formul$ek"); e.setText("=EĞER(D7>100;"); e.setSelection(e.text.length); g.olay!!.bas(6, 3); cek(a, "t6-dokun$ek"); a.geri(); a.geri(); bekle()
        if (bul(a.window.decorView, Izgara::class.java) == null) { q.newIntent(Intent().putExtra("ac", "tablo").putExtra("k", ky)); yerles(a) }; val h = bul(a.window.decorView, Izgara::class.java)!!; h.sec(2, 0); h.olay!!.menu(0f, 0f); cek(a, "t7-menu$ek"); a.sayfaKapat(); bas(a, "Renk ve görünüş"); cek(a, "t8-gorunus$ek"); a.sayfaKapat(); bas(a, "Sayı biçimi"); cek(a, "t9-bicim$ek"); a.sayfaKapat(); bas(a, "Form ile doldur"); cek(a, "ta-form$ek"); a.sayfaKapat()
        c.getSharedPreferences("cikti", 0).edit().putInt("ttur", 1).commit(); bas(a, "Çıktı al"); Thread.sleep(1800); cek(a, "tb-cikti$ek"); a.sayfaKapat(); bas(a, "Tablo menüsü"); cek(a, "tc-tabmenu$ek"); bas(a, "Kart gibi göster"); cek(a, "td-kart$ek"); a.sayfaKapat() }
    @Test fun acik() = hepsi("")
    @Test @Config(qualifiers = "+night") fun koyu() = hepsi("-koyu")
    @Test fun buyuk() { RuntimeEnvironment.setFontScale(1.3f); hepsi("-buyuk") }
    @Test @Config(qualifiers = "w960dp-h600dp-land-xhdpi") fun tablet() { W = 1920; H = 1200; hepsi("-tablet") }
}
