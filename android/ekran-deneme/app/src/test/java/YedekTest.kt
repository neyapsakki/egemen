import com.bilgin.defter.*
import com.bilgin.egemen.ekran.*
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import java.io.*
import java.util.zip.*
@RunWith(RobolectricTestRunner::class) @Config(sdk = [35])
class YedekTest {
    private val c = RuntimeEnvironment.getApplication(); private val d get() = Defter.al(c)
    private fun bosalt() { d.tumu().forEach { d.sil(it.k) }; d.copBosalt(); d.tablolar().forEach { d.tabloSil(it.k) }; d.tabloCopBosalt(); Hatirlat.gruplar(c).forEach { Hatirlat.sil(c, it) }; File(c.filesDir, "ekler").deleteRecursively(); Kilit.unut() }
    @Before fun once() = bosalt()
    private fun adlar(b: ByteArray) = ZipInputStream(b.inputStream()).use { z -> generateSequence { z.nextEntry }.map { it.name }.toList() }
    private fun doldur(): Not { val n = d.yeni("Fırın / bakım: «ocak»", listOf(Paragraf("Usta gelecek"), Paragraf("Conta al", "todo", true), Paragraf("Hazırlık", "h"))); d.renkle(n.k, 2); d.yeni("", listOf(Paragraf("başlıksız kısa not"))); d.yeni("Aynı ad", listOf(Paragraf("bir"))); d.yeni("Aynı ad", listOf(Paragraf("iki")))
        Ekler.dosya(c, "resim1").apply { parentFile!!.mkdirs(); writeBytes(ByteArray(5000) { it.toByte() }) }; d.ekKoy(n.k, listOf(Satir("resim1", 0, "dosya", dosyaAd = "fis.jpg", boyut = 5000, mime = "image/jpeg")))
        val k = com.bilgin.tablo.Kitap(); com.bilgin.tablo.SatirKoy.ekle(k, com.bilgin.tablo.SatirKoy.coz("450 TL benzin")!!, 46383.0); d.tabloYaz(null, "Masraf", k.json(), TabloEkrani.ozetle(k), TabloEkrani.icerik(k))
        Hatirlat.ekle(c, "Unu al", System.currentTimeMillis() + 86400_000L); Hatirlat.ekle(c, "Haftalık toplantı", System.currentTimeMillis() + 3600_000L, "0,1,2,3,4,5,6"); return n }
    @Test fun yedekle_sil_geri_al() { val n = doldur(); val o = ByteArrayOutputStream(); val y = Yedek.yaz(c, o); val b = o.toByteArray(); assertEquals("4 not, 1 tablo, 2 hatırlatma, 1 resim", y.yazi); assertTrue(Yedek.saglam { b.inputStream() })
        val a = adlar(b); assertEquals("egemen.json", a[0]); assertTrue(a.toString(), "Notlar/Aynı ad.md" in a && "Notlar/Aynı ad 2.md" in a && "Tablolar/Masraf.xlsx" in a && "Ekler/resim1.jpg" in a && a.none { it.contains("..") || it.count { c -> c == '/' } != 1 && it != "egemen.json" })
        val bos = Yedek.geriAl(c, b.inputStream())!!; assertEquals("hepsi duruyorsa bir şey eklenmez", "yeni bir şey yok", bos.yazi); assertEquals(4, d.tumu().size)
        bosalt(); assertEquals(0, d.tumu().size); val g = Yedek.geriAl(c, b.inputStream())!!; assertEquals("4 not, 1 tablo, 2 hatırlatma, 1 resim", g.yazi); val m = d.tumu().first { it.baslik.startsWith("Fırın") }
        assertNotEquals("silinmiş kaydın üstüne yazmaz", n.k, m.k); assertEquals(2, m.renk); assertEquals(listOf("p", "todo", "h"), m.satirlar.filter { it.tur == "yazi" }.map { it.bicim }); assertTrue(m.satirlar[1].tamam); assertEquals(5000L, Ekler.dosya(c, m.satirlar.last()).length()); assertEquals(1, d.tablolar().size)
        assertEquals(setOf("Unu al", "Haftalık toplantı"), Hatirlat.gruplar(c).map { it.metin }.toSet()); assertEquals("ikinci kez bir şey eklemez", "yeni bir şey yok", Yedek.geriAl(c, b.inputStream())!!.yazi) }
    @Test fun degisen_not_ezilmez() { val n = d.yeni("Liste", listOf(Paragraf("eski"))); val o = ByteArrayOutputStream(); Yedek.yaz(c, o); d.kaydet(n.k, "Liste", listOf(Paragraf("yeni hâli"))); Yedek.geriAl(c, o.toByteArray().inputStream()); assertEquals(setOf("eski", "yeni hâli"), d.tumu().map { it.satirlar[0].metin }.toSet()); assertEquals("yeni hâli", d.al(n.k)!!.satirlar[0].metin) }
    @Test fun yanlis_ve_bozuk_dosya() { val o = ByteArrayOutputStream(); ZipOutputStream(o).use { it.putNextEntry(ZipEntry("a.txt")); it.write(1); it.closeEntry() }; assertNull(Yedek.geriAl(c, o.toByteArray().inputStream())); assertNull(Yedek.geriAl(c, "yedek değil".byteInputStream())); assertFalse(Yedek.saglam { "x".byteInputStream() })
        val z = ByteArrayOutputStream(); ZipOutputStream(z).use { it.putNextEntry(ZipEntry("Ekler/../../kotu.jpg")); it.write(1); it.closeEntry(); it.putNextEntry(ZipEntry("egemen.json")); it.write("{\"surum\":1,\"notlar\":[]}".toByteArray()); it.closeEntry() }; assertEquals("klasör dışına yazmaz", "yeni bir şey yok", Yedek.geriAl(c, z.toByteArray().inputStream())!!.yazi)
        doldur(); val t = ByteArrayOutputStream(); Yedek.yaz(c, t); assertFalse("yarım dosya sağlam sayılmaz", Yedek.saglam { t.toByteArray().copyOf(200).inputStream() }) }
    @Test fun haftada_bir() { val g = 86400_000L; assertTrue(Yedek.gunuGeldi(0, 100 * g)); assertFalse(Yedek.gunuGeldi(100 * g, 103 * g)); assertTrue(Yedek.gunuGeldi(100 * g, 107 * g)); assertTrue(Regex("Egemen-yedek_\\d{4}-\\d{2}-\\d{2}_\\d{4}\\.zip").matches(Yedek.ad())) }
}
