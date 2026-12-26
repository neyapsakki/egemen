import android.graphics.Bitmap
import android.graphics.Canvas
import com.bilgin.cikti.*
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File

/** Çıktılar /tmp/cikti'ya yazılır; Word ve sunum dosyalarını sistem/testler/telefon/cikti_bak.py ayrıca gerçek programla açar. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], manifest = Config.NONE)
class CiktiTest {
    private val K = File("/tmp/cikti").apply { mkdirs() }
    private fun ornek(): Belge { val r = File(K, "r.jpg"); val b = Bitmap.createBitmap(900, 500, Bitmap.Config.ARGB_8888); Canvas(b).drawColor(0xFF88AACC.toInt()); r.outputStream().use { b.compress(Bitmap.CompressFormat.JPEG, 80, it) }
        return Belge("Fırın bakımı için aldığım notlar & <öneriler>", "26 Aralık 2026, Cumartesi", listOf(Blok("p", "Usta perşembe sabahı gelecek. Gelmeden önce yapılacaklar aşağıda; malzemeyi biz alıyoruz, işçilik ondan. ĞÜŞİÖÇ ğüşıöç"), Blok("h", "Hazırlık"), Blok("todo", "Fırını akşamdan soğut", true), Blok("todo", "Kül çekmecesini boşalt ve arkadaki kapağın vidalarını gevşet, sonra hepsini sırayla temizleyip kurula"), Blok("p"), Blok("h", "Alınacaklar"), Blok("li", "Isıya dayanıklı silikon"), Blok("li", "İki metre conta")) + (1..14).map { Blok("p", "$it. paragraf: " + "Geçen sefer taktığımız parça bir yıl dayandı, aynısından iki tane alalım, biri yedek dursun. ".repeat(3)) } + listOf(Blok("resim", "ocak.jpg", resim = r, en = 900, boy = 500), Blok("kaynak", "Kaynak: örnek"))) }
    @Test fun dosyalar() { val b = ornek(); File(K, "o.docx").outputStream().use { Word.yaz(b, it) }; File(K, "o.pptx").outputStream().use { Sunum.yaz(b, it) }; File(K, "o.md").writeText(Markdown.yaz(b)); val g = Kagit(b, android.graphics.Typeface.create("serif", 1)); assertTrue(g.sayfaSayisi in 2..4)
        for (i in 0 until g.sayfaSayisi) { val m = Bitmap.createBitmap(Kagit.EN * 2, Kagit.BOY * 2, Bitmap.Config.ARGB_8888); val k = Canvas(m); k.drawColor(-1); k.scale(2f, 2f); g.ciz(k, i); File(K, "s${i + 1}.png").outputStream().use { m.compress(Bitmap.CompressFormat.PNG, 100, it) } } }
    @Test fun markdown() { val m = Markdown.yaz(Belge("A*b", "", listOf(Blok("todo", "x", true), Blok("todo", "y"), Blok("p", "# değil"), Blok("li", "z"))), false); assertEquals("# A\\*b\n\n- [x] x\n- [ ] y\n\n\\# değil\n\n- z\n", m) }
    @Test fun uzun_yazi_sayfalara_bolunur_kaybolmaz() { val m = (1..4000).joinToString(" ") { "kelime$it" }; val g = Kagit(Belge("Uzun", "", listOf(Blok("p", m))), android.graphics.Typeface.create("serif", 1)); assertTrue("" + g.sayfaSayisi, g.sayfaSayisi in 8..25); val s = Sunum.bol(Belge("Uzun", "", listOf(Blok("p", m)))); assertEquals(m, s.joinToString(" ") { x -> x.satirlar.joinToString(" ") { it.metin } }) }
    @Test fun tek_sayfaya_sigar() { val f = android.graphics.Typeface.create("serif", 1); val b = { n: Int -> Belge("Liste", "x", (1..n).map { Blok("p", "Satır $it") }) }; var n = 20; while (Kagit(b(n), f).sayfaSayisi == 1) n++; assertEquals(2, Kagit(b(n + 2), f).sayfaSayisi); assertEquals(1, Kagit.sigdir(b(n + 2), f, 11.5f, true)!!.sayfaSayisi); assertNull(Kagit.sigdir(b(n * 3), f, 11.5f, true)); val k = Kagit(b(n + 2), f).sayfaBasi.single(); assertTrue("$k $n", k.first in n - 2..n && k.second == 0) }
    @Test fun bos_not() { val b = Belge("Boş", "", emptyList()); assertEquals(1, Kagit(b, android.graphics.Typeface.create("serif", 1)).sayfaSayisi); Word.yaz(b, java.io.ByteArrayOutputStream()); Sunum.yaz(b, java.io.ByteArrayOutputStream()) }
    @Test fun ad() { assertEquals("Un fiyatı 2 3", Belge.dosyaAdi("Un fiyatı: 2/3?")); assertEquals("Not", Belge.dosyaAdi("???")) }
}
