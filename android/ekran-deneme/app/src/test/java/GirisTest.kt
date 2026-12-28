import android.content.Context
import android.content.Intent
import android.os.Looper
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import com.bilgin.defter.Defter
import com.bilgin.egemen.ekran.*
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.robolectric.*
import org.robolectric.Shadows.shadowOf
import org.robolectric.android.controller.ActivityController
import org.robolectric.annotation.Config
import java.io.File
import java.io.RandomAccessFile
import java.time.Duration

/** Ortak kısım: Egemen'de yazı yerine dokununca önce mikrofon, aynı yere bir daha dokununca klavye. */
open class GirisTaban {
    lateinit var a: EvActivity; lateinit var q: ActivityController<EvActivity>
    fun bekle(ms: Long = 200) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))
    fun <T : View> bul(v: View, c: Class<T>, f: (T) -> Boolean = { true }): T? { if (c.isInstance(v) && f(c.cast(v)!!)) return c.cast(v); if (v is ViewGroup) for (i in v.childCount - 1 downTo 0) bul(v.getChildAt(i), c, f)?.let { return it }; return null }
    fun ad(m: String) = bul(a.window.decorView, View::class.java) { it.contentDescription == m && it.isShown }
    fun duzen() { val d = a.window.decorView; d.measure(View.MeasureSpec.makeMeasureSpec(784, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(1720, View.MeasureSpec.EXACTLY)); d.layout(0, 0, 784, 1720) }
    fun dokun(v: View, dy: Float = 20f) { duzen(); val y = IntArray(2); v.getLocationInWindow(y); val t = SystemClock.uptimeMillis(); for (e in listOf(MotionEvent.ACTION_DOWN, MotionEvent.ACTION_UP)) { a.dispatchTouchEvent(MotionEvent.obtain(t, SystemClock.uptimeMillis(), e, y[0] + 30f, y[1] + dy, 0)); bekle(60) }; bekle(400) }
    val klavye get() = shadowOf(a.getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).isSoftInputVisible
    fun dosyalar(c: Context) { val y = SesModeli.yer(c); y.mkdirs(); val l = SesModeli::class.java.getDeclaredField("DOSYA").apply { isAccessible = true }.get(SesModeli) as List<*>; for (d in l) { val n = d!!.javaClass.getDeclaredField("ad").apply { isAccessible = true }.get(d) as String; val b = d.javaClass.getDeclaredField("boy").apply { isAccessible = true }.getLong(d); RandomAccessFile(File(y, n), "rw").use { it.setLength(b) } }; File(y, "tamam").writeText("1") }
    fun ac(giris: Int = 0, model: Boolean = true) { val c = RuntimeEnvironment.getApplication() as Context; Defter.al(c).writableDatabase.delete("notlar", null, null); if (model) dosyalar(c); Ayar(c).giris = giris; shadowOf(RuntimeEnvironment.getApplication()).grantPermissions(android.Manifest.permission.RECORD_AUDIO); q = Robolectric.buildActivity(EvActivity::class.java).setup(); a = q.get(); bekle(); duzen() }
    @After fun sil() { SesModeli.yer(RuntimeEnvironment.getApplication()).deleteRecursively() }

}

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "w392dp-h860dp-xhdpi")
class GirisTest : GirisTaban() {
    @Test fun once_mikrofon_sonra_klavye() { ac(); val k = ad("Her şeyde ara") as EditText; assertNull(ad("Klavye")); dokun(k); assertTrue(k.isFocused); assertFalse("klavye gelmez", klavye); assertNotNull("mikrofon gelir", ad("Konuşarak yaz")); assertNull("alttaki bölümler yer kaplamaz", ad("Hatırlatmalar"))
        dokun(k); assertTrue("aynı yere bir daha", klavye) }
    @Test fun klavye_dugmesi_ve_bitti() { ac(); val k = ad("Her şeyde ara") as EditText; dokun(k); ad("Klavye")!!.performClick(); bekle(); assertTrue(klavye); a.klavyeKapat(); bekle(); dokun(k); assertNotNull("odak ${a.currentFocus} acik ${a.giris.acik}", ad("Bitti")); ad("Bitti")!!.performClick(); bekle(); assertNull(ad("Klavye")); assertNotNull(ad("Hatırlatmalar")) }
    @Test fun kutucuk_isaretlemek_klavye_acmaz() { ac(); q.newIntent(Intent().putExtra("ac", "yeni")); bekle(); val y = bul(a.window.decorView, NotYazi::class.java)!!; y.setText("☐ un al\n☐ maya al"); bekle(); dokun(y, 24f); dokun(y, 24f); assertFalse(klavye); assertTrue(y.text.toString(), y.text.startsWith("☐")) }
    @Test fun ayar_ikisi_birden() { ac(1); val k = ad("Her şeyde ara") as EditText; dokun(k); assertTrue("klavye hemen", klavye); assertNull(ad("Klavye")) }
    @Test fun ses_hazir_degilse_klavye() { ac(0, false); val k = ad("Her şeyde ara") as EditText; dokun(k); assertTrue(klavye); assertNull(ad("Klavye")) }
    @Test fun ses_sonradan_hazir_olunca() { ac(0, false); val k = ad("Her şeyde ara") as EditText; dokun(k); assertTrue(klavye); q.pause(); (a.getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).hideSoftInputFromWindow(k.windowToken, 0); dosyalar(a); q.resume(); bekle(); assertNull("dönünce boş arama şeridi durmaz", ad("Klavye")); dokun(k); assertFalse("artık önce mikrofon", klavye); assertNotNull(ad("Konuşarak yaz")) }
    @Test fun hazir_duzen() { ac(); val d = Defter.al(a); q.newIntent(Intent().putExtra("ac", "yeni")); bekle(); ad("Düzen: Toplantı")!!.performClick(); bekle(1500); val y = bul(a.window.decorView, NotYazi::class.java)!!; assertTrue(y.isFocused); assertNull("düzenler gitti", ad("Düzen: Günlük")); y.text!!.insert(y.selectionStart, "un fiyatı"); bekle(1500); val n = d.liste().single(); assertTrue(n.baslik.startsWith("Toplantı, ")); assertEquals(listOf("h" to "Konuşulanlar", "li" to "un fiyatı", "h" to "Kararlar", "li" to "", "h" to "Yapılacaklar", "todo" to ""), n.satirlar.map { it.bicim to it.metin })
        q.newIntent(Intent().putExtra("ac", "yeni")); bekle(); bul(a.window.decorView, NotYazi::class.java)!!.append("söz"); bekle(1500); assertNull("yazınca kaybolur", ad("Düzen: Günlük")) }
    @Test fun hatirlatma_sayfasinda() { ac(); q.newIntent(Intent().putExtra("ac", "hatirlat_yeni")); bekle(); val k = ad("Ne hatırlatayım") as EditText; assertTrue(k.isFocused); assertFalse(klavye); assertNotNull(ad("Konuşarak yaz")); a.geri(); bekle(600); assertNull("sayfa kapanınca şerit gider", ad("Klavye")) }
    @Test fun tabloda() { ac(); a.tabloYeni("Deneme", com.bilgin.tablo.Kitap()); bekle(); val g = bul(a.window.decorView, Izgara::class.java)!!; g.olay!!.duzenle(); bekle(); assertFalse(klavye); assertNotNull(ad("Konuşarak yaz")); g.olay!!.duzenle(); bekle(); assertTrue("yazılan kutuya bir daha", klavye) }
    @Test fun dikte_tek_adimda_geri_alinir() { ac(); q.newIntent(Intent().putExtra("ac", "yeni")); bekle(); val y = bul(a.window.decorView, NotYazi::class.java)!!; y.append("Önce"); bekle(1200); for (m in listOf("Önce un", "Önce un al", "Önce un alalım")) { y.dikteYaz { y.text!!.replace(0, y.text!!.length, m) }; bekle(300) }; y.geriAl(); assertEquals("Önce", y.text.toString()) }
}

/** Gerçek yazı ölçüsüyle: imleç ve ekran resimleri (GORUNTU=1 iken). */
@RunWith(RobolectricTestRunner::class)
@org.robolectric.annotation.GraphicsMode(org.robolectric.annotation.GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w392dp-h860dp-xhdpi")
class GirisGorunumTest : GirisTaban() {
    @Before fun once() = Assume.assumeTrue(System.getenv("GORUNTU") != null)
    @Test fun imlec_tasimak_klavye_acmaz() { ac(); q.newIntent(Intent().putExtra("ac", "yeni")); bekle(); val y = bul(a.window.decorView, NotYazi::class.java)!!; assertTrue("yeni notta yazı yeri hazır", y.isFocused); assertFalse(klavye); assertNotNull(ad("Konuşarak yaz")); y.setText((1..12).joinToString("\n") { "satır $it" }); bekle(); dokun(y, 200f); assertFalse("ilk yer", klavye); dokun(y, 400f); assertFalse("başka satıra dokunmak yalnız imleci taşır", klavye); dokun(y, 402f); assertTrue(klavye) }
    private fun cek(ad: String) { bekle(); duzen(); val v = a.window.decorView; val b = android.graphics.Bitmap.createBitmap(784, 1720, android.graphics.Bitmap.Config.ARGB_8888); v.draw(android.graphics.Canvas(b)); File("/tmp/gor/$ad.png").apply { parentFile!!.mkdirs() }.outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it) } }
    private fun hepsi(ek: String) { if (ek == "-koyu") Ayar(RuntimeEnvironment.getApplication()).tema = 2; ac(); dokun(ad("Her şeyde ara")!!); cek("g-ara$ek"); q.newIntent(Intent().putExtra("ac", "yeni")); bekle(); val y = bul(a.window.decorView, NotYazi::class.java)!!; y.setText("Şükrü Bey ile konuşulanlar\n☐ Yarın 8'de değirmeni ara"); cek("g-not$ek"); a.giris.konus(y); val cr = ad("Bitir"); cek("g-dinle$ek"); if (ek == "") assertNotNull("dinliyor", cr); a.klavyeKapat(); q.newIntent(Intent().putExtra("ac", "hatirlat_yeni")); bekle(); cek("g-hatirlat$ek"); a.geri(); a.tabloYeni("Deneme", com.bilgin.tablo.Kitap()); bekle(); bul(a.window.decorView, Izgara::class.java)!!.olay!!.duzenle(); cek("g-tablo$ek") }
    @Test fun acik() = hepsi(""); @Test fun koyu() = hepsi("-koyu"); @Test fun buyuk() { RuntimeEnvironment.setFontScale(1.3f); hepsi("-buyuk") }
}
