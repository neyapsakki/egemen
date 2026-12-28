import android.content.Context
import android.content.Intent
import android.os.Looper
import android.view.KeyEvent
import android.view.View
import android.view.ViewGroup
import android.widget.EditText
import android.widget.TextView
import com.bilgin.defter.Defter
import com.bilgin.egemen.ekran.*
import com.bilgin.tablo.*
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.robolectric.*
import org.robolectric.Shadows.shadowOf
import org.robolectric.android.controller.ActivityController
import org.robolectric.annotation.Config
import java.time.Duration

/** Tablo sayfası kullanıcı gibi: tuşlar, dokunma, menüler, form, geri alma, saklama. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "w392dp-h860dp-xhdpi")
class TabloSayfaTest {
    private lateinit var a: EvActivity; private lateinit var q: ActivityController<EvActivity>; private lateinit var k: String; private lateinit var d: Defter
    private fun bekle(ms: Long = 60) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))
    private fun <T : View> bul(v: View, c: Class<T>, f: (T) -> Boolean = { true }): T? { if (c.isInstance(v) && f(c.cast(v)!!)) return c.cast(v); if (v is ViewGroup) for (i in v.childCount - 1 downTo 0) bul(v.getChildAt(i), c, f)?.let { return it }; return null }
    private val g get() = bul(a.window.decorView, Izgara::class.java)!!; private val kutu get() = bul(a.window.decorView, EditText::class.java) { it.contentDescription == "Kutu içeriği" }!!
    private fun bas(m: String) { bekle(); var v: View? = bul(a.window.decorView, View::class.java) { (it.contentDescription == m || (it as? TextView)?.text?.toString() == m) && it.isShown } ?: error("yok: $m"); while (v != null && !v.isClickable) v = v.parent as? View; v!!.performClick(); bekle() }
    private fun tus(kod: Int, meta: Int = 0) { for (e in listOf(KeyEvent.ACTION_DOWN, KeyEvent.ACTION_UP)) a.dispatchKeyEvent(KeyEvent(0, 0, e, kod, 0, meta, 7, 0)); bekle() }
    private val CT = KeyEvent.META_CTRL_ON or KeyEvent.META_CTRL_LEFT_ON; private val SH = KeyEvent.META_SHIFT_ON or KeyEvent.META_SHIFT_LEFT_ON
    /** Kutuya dokunur (yazı sürüyorsa önce o biter). */
    private fun dok(s: Int, c: Int) { g.olay!!.bas(s, c); g.sec(s, c); bekle() }
    /** Hücreye yazar, Enter der. */
    private fun yaz(s: Int, c: Int, m: String) { dok(s, c); g.olay!!.duzenle(); bekle(); kutu.setText(m); kutu.setSelection(m.length); kutu.onEditorAction(android.view.inputmethod.EditorInfo.IME_ACTION_NEXT); bekle() }
    private fun kt(): Kitap { bekle(1500); return Kitap.coz(d.tabloAl(k)!!.second).also { it.hepsiniHesapla() } }
    private fun h(m: String): String { val y = Regex("([A-Z]+)(\\d+)").matchEntire(m)!!; val x = kt(); return x.goster(x.sayfalar[0], y.groupValues[2].toInt() - 1, y.groupValues[1][0] - 'A') }
    private fun f(m: String): String { val y = Regex("([A-Z]+)(\\d+)").matchEntire(m)!!; val x = kt(); return x.girdi(x.sayfalar[0], y.groupValues[2].toInt() - 1, y.groupValues[1][0] - 'A') }
    @Before fun ac() { val c = RuntimeEnvironment.getApplication() as Context; d = Defter.al(c); d.writableDatabase.delete("tablolar", null, null); d.writableDatabase.delete("tablo_eski", null, null); k = d.tabloYaz(null, "Deneme", Kitap().json(), "", ""); q = Robolectric.buildActivity(EvActivity::class.java).setup(); a = q.get(); q.newIntent(Intent().putExtra("ac", "tablo").putExtra("k", k)); bekle(); a.window.decorView.let { it.measure(View.MeasureSpec.makeMeasureSpec(784, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(1720, View.MeasureSpec.EXACTLY)); it.layout(0, 0, 784, 1720) } }
    private fun ornek() { listOf(listOf("Un", "12", "1450"), listOf("Maya", "20", "85"), listOf("Tuz", "6", "120")).forEachIndexed { i, r -> r.forEachIndexed { c, m -> yaz(i, c, m) }; yaz(i, 3, "=B${i + 1}*C${i + 1}") } }

    @Test fun yazar_hesaplar_topla() { ornek(); assertEquals("17400", h("D1")); dok(3, 3); bas("Topla"); assertEquals("=TOPLA(D1:D3)", f("D4")); assertEquals("19820", h("D4")); yaz(1, 1, "30"); assertEquals("20670", h("D4")); dok(6, 0); tus(KeyEvent.KEYCODE_Z, CT); assertEquals("19820", h("D4")); bas("Yinele"); assertEquals("20670", h("D4")) }
    @Test fun satir_ekle_sirala_form() { ornek(); dok(3, 3); bas("Topla"); dok(0, 0); bas("Satır ve sütun"); bas("Üste satır ekle"); assertEquals("=TOPLA(D2:D4)", f("D5")); listOf("Ürün", "Adet", "Fiyat", "Tutar").forEachIndexed { c, m -> yaz(0, c, m) }
        dok(1, 1); bas("Satır ve sütun"); bas("Küçükten büyüğe sırala"); assertEquals(listOf("Ürün", "Tuz", "Un", "Maya"), listOf("A1", "A2", "A3", "A4").map { h(it) }); assertEquals("19820", h("D5")); assertEquals("720", h("D2"))
        dok(2, 0); bas("Form ile doldur"); val e = bul(a.window.decorView, EditText::class.java) { it.contentDescription == "Adet" }!!; assertEquals("12", e.text.toString()); e.setText("15"); bas("Bitti"); assertEquals("15", h("B3")); assertEquals("21750", h("D3")); assertEquals("24170", h("D5")) }
    @Test fun klavye() { ornek(); dok(0, 3); tus(KeyEvent.KEYCODE_B, CT); assertTrue(kt().sayfalar[0].al(0, 3)!!.stil.kalin); dok(1, 3); tus(KeyEvent.KEYCODE_DEL); assertEquals("", h("D2")); dok(0, 3); tus(KeyEvent.KEYCODE_DPAD_DOWN, SH); assertEquals("D1:D2", g.secim.toString()); tus(KeyEvent.KEYCODE_D, CT); assertEquals("=B2*C2", f("D2"))
        dok(0, 0); tus(KeyEvent.KEYCODE_DPAD_DOWN, CT); assertEquals(2, g.as_); tus(KeyEvent.KEYCODE_DPAD_RIGHT, CT); assertEquals(3, g.ac); tus(KeyEvent.KEYCODE_MOVE_HOME, CT); assertEquals(0 to 0, g.as_ to g.ac); tus(KeyEvent.KEYCODE_TAB); assertEquals(1, g.ac); tus(KeyEvent.KEYCODE_TAB, SH); assertEquals(0, g.ac); tus(KeyEvent.KEYCODE_ENTER); assertEquals(1, g.as_)
        dok(0, 1); tus(KeyEvent.KEYCODE_C, CT); dok(5, 1); tus(KeyEvent.KEYCODE_V, CT); assertEquals("12", h("B6")); dok(0, 3); tus(KeyEvent.KEYCODE_C, CT); dok(5, 3); tus(KeyEvent.KEYCODE_V, CT); assertEquals("yapıştırınca adres kayar", "=B6*C6", f("D6")) }
    @Test fun dokunarak_formul_ve_hatali() { ornek(); dok(4, 0); g.olay!!.duzenle(); bekle(); bas("Tuş ="); assertTrue(g.olay!!.bas(0, 1)); bas("Tuş +"); assertTrue(g.olay!!.surukle(Alan4(0, 2, 0, 2))); assertEquals("=B1+C1", kutu.text.toString()); assertTrue(g.olay!!.surukle(Alan4(1, 2, 1, 2))); assertEquals("sürükleyince adres yenilenir", "=B1+C2", kutu.text.toString()); bas("Tamam"); assertEquals("97", h("A5"))
        dok(5, 0); g.olay!!.duzenle(); bekle(); kutu.setText("=TOPLAA(1)"); kutu.setSelection(kutu.text.length); bas("Tamam"); assertEquals("yazı durur", "=TOPLAA(1)", kutu.text.toString()); assertEquals("", h("A6")); kutu.setText("=TOPLA(B1:B3"); bas("Tamam"); assertEquals("parantez tamamlanır", "38", h("A6")) }
    @Test fun saklar_eski_hali_ve_yenidenKurma() { ornek(); a.yenidenKur(); bekle(); assertNotNull("tablo açık kalır", bul(a.window.decorView, Izgara::class.java)); a.geri(); bekle(); assertNull(bul(a.window.decorView, Izgara::class.java)); assertEquals("3 satır, 4 sütun", d.tablolar()[0].ozet); assertEquals(1, d.tablolar("maya").size); assertEquals(1, d.tabloGidecek().size)
        q.newIntent(Intent().putExtra("ac", "tablo").putExtra("k", k)); bekle(); d.writableDatabase.execSQL("UPDATE tablo_eski SET an = an - 700000"); yaz(0, 0, "Kepek"); kt(); a.geri(); assertTrue(d.tabloEskiler(k).size >= 2); assertEquals("Un", Kitap.coz(d.tabloEski(d.tabloEskiler(k)[0].first)!!).let { (it.sayfalar[0].al(0, 0)!!.deger as Deger.Yazi).v }) }
    @Test fun sayfalar_ve_sablon() { ornek(); bas("Tablo menüsü"); bas("Yeni sayfa ekle"); yaz(0, 0, "=Sayfa1!D1*2"); val x = kt(); assertEquals(2, x.sayfalar.size); assertEquals("34800", x.goster(x.sayfalar[1], 0, 0)); bas("Geri al"); bas("Geri al"); assertEquals(1, kt().sayfalar.size)
        for ((ad, _, f) in Sablon.HEPSI) { val y = f(); y.hepsiniHesapla(); assertTrue(ad, y.sayfalar[0].h.isNotEmpty()); for ((_, z) in y.sayfalar[0].h) assertFalse(ad, z.dis); assertTrue(ad, y.sayfalar[0].h.none { (kk, _) -> y.deger(y.sayfalar[0], Sayfa.s(kk), Sayfa.c(kk)) is Deger.Hata }) }
        val y = Sablon.HEPSI[0].third(); val s = y.sayfalar[0]; y.yaz(s, 1, 2, "1000"); y.yaz(s, 2, 3, "250"); y.hepsiniHesapla(); assertEquals("1.000,00 ₺", y.goster(s, 1, 4)); assertEquals("750,00 ₺", y.goster(s, 2, 4)); assertEquals("", y.goster(s, 3, 4)); assertEquals("750,00 ₺", y.goster(s, 31, 4)) }
    // ---- dışarıdan gelenler
    private val AI = "# Haftalık plan\n\nÖzet **kısa**.\n\n| Gün | Un |\n|---|---|\n| Pazartesi | 12 |\n\n- [ ] Değirmeni ara\n- [x] Tuz al"
    private fun pano(m: String) = (a.getSystemService(Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager).setPrimaryClip(android.content.ClipData.newPlainText("", m))
    @Test fun yapay_zekadan_yapistirma() { d.writableDatabase.delete("notlar", null, null); pano(AI); q.newIntent(Intent().putExtra("ac", "yeni")); bekle(); val y = bul(a.window.decorView, NotYazi::class.java)!!; y.onTextContextMenuItem(android.R.id.paste); bekle(1500); val n = d.liste().single(); assertEquals("Haftalık plan", n.baslik); assertEquals(listOf("p" to "Özet kısa.", "p" to "", "li" to "Gün · Un", "li" to "Pazartesi · 12", "p" to "", "todo" to "Değirmeni ara", "todo" to "Tuz al"), n.satirlar.map { it.bicim to it.metin }); assertTrue(n.satirlar.last().tamam)
        y.geriAl(); bekle(1500); assertTrue(d.al(n.k)!!.satirlar.none { it.metin.isNotBlank() }); y.setText("Önce sonra"); y.setSelection(5); y.yapistir("**kalın** söz\n\n## Ara"); bekle(1500); assertEquals(listOf("Önce", "kalın söz", "Ara", "sonra"), d.al(n.k)!!.satirlar.map { it.metin.trim() }.filter { it.isNotEmpty() }); assertEquals("h", d.al(n.k)!!.satirlar.first { it.metin == "Ara" }.bicim) }
    @Test fun kopyalanan_tablo() { a.geri(); bekle(); pano(AI); bas("Yeni tablo"); bas("Kopyaladığım tabloyu yapıştır"); val x = Kitap.coz(d.tabloAl(d.tablolar().first { it.ad == "Tablo" }.k)!!.second); assertEquals("Pazartesi", (x.sayfalar[0].al(1, 0)!!.deger as Deger.Yazi).v); assertEquals(12.0, (x.sayfalar[0].al(1, 1)!!.deger as Deger.Sayi).v, 0.0) }
    @Test fun gelen_not_ve_tablo() { d.writableDatabase.delete("notlar", null, null); Paylasim.koy(a, com.bilgin.cikti.Oku.markdown(AI)); bekle(); assertEquals("Haftalık plan", d.liste().single().baslik); assertTrue(d.tablolar().any { it.ad == "Haftalık plan" && it.ozet == "2 satır, 2 sütun" }); Paylasim.koy(a, com.bilgin.cikti.Oku.markdown("| a | b |\n|---|---|\n| 1 | 2 |", "Fiyat")); bekle(); assertEquals(1, d.liste().size); assertTrue(d.tablolar().any { it.ad == "Fiyat" }) }
    @Test fun renk_kurali_saklanir() { val k = com.bilgin.tablo.Kitap(); val f = k.sayfalar[0]; k.yaz(f, 1, 1, "700"); k.kuralKoy(f, listOf(com.bilgin.tablo.RenkKural(com.bilgin.tablo.Alan4(1, 1, 199, 1), "aralik", "500", "800", 0xFFC7CE))); val y = com.bilgin.tablo.Kitap.coz(k.json()); org.junit.Assert.assertEquals(f.kurallar, y.sayfalar[0].kurallar); org.junit.Assert.assertEquals(0xFFC7CE, y.zemin(y.sayfalar[0], 1, 1)); org.junit.Assert.assertEquals(-1, y.zemin(y.sayfalar[0], 2, 1)) }
}
