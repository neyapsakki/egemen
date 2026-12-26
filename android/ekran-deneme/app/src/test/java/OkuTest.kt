import com.bilgin.cikti.*
import com.bilgin.defter.*
import com.bilgin.tablo.*
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.io.*
import java.util.zip.*

/** Dışarıdan gelen yazı, Word, sunum. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], manifest = Config.NONE)
class OkuTest {
    private val AI = "# Ekmek maliyeti\n\nİşte **özet** hesap:\n\n| Kalem | Miktar | Tutar |\n|---|---:|---:|\n| Un | 50 kg | 1.450,00 TL |\n| Maya | 2 | 85,50 |\n\n## Yapılacaklar\n\n- [ ] Değirmeni ara\n- [x] Tuz al\n\n1. Önce **un** fiyatını sor\n2. Sonra `=TOPLA(A1:A3)` yaz\n\n- *İlk* madde\n- [Kaynak](https://ornek.com/a_b_c) burada\n\n---\n\nSnake_case_ad ve 5 * 3 * 2 bozulmaz."
    @Test fun yapay_zeka_cevabi() { assertTrue(Oku.markdownMu(AI)); val g = Oku.markdown(AI); assertEquals("Ekmek maliyeti", g.baslik); assertFalse(g.yalnizTablo); assertEquals(listOf(listOf("Kalem", "Miktar", "Tutar"), listOf("Un", "50 kg", "1.450,00 TL"), listOf("Maya", "2", "85,50")), g.tablolar.single())
        assertEquals(listOf(Paragraf("İşte özet hesap:"), Paragraf(""), Paragraf("Kalem · Miktar · Tutar", "li"), Paragraf("Un · 50 kg · 1.450,00 TL", "li"), Paragraf("Maya · 2 · 85,50", "li"), Paragraf("Yapılacaklar", "h"), Paragraf("Değirmeni ara", "todo"), Paragraf("Tuz al", "todo", true), Paragraf(""), Paragraf("1. Önce un fiyatını sor"), Paragraf("2. Sonra =TOPLA(A1:A3) yaz"), Paragraf(""), Paragraf("İlk madde", "li"), Paragraf("Kaynak (https://ornek.com/a_b_c) burada", "li"), Paragraf(""), Paragraf("Snake_case_ad ve 5 * 3 * 2 bozulmaz.")), g.not) }
    @Test fun duz_yazi_bozulmaz() { for (m in listOf("Mehmet Bey 30 ekmek istedi.", "Un - 50 kg\nMaya - 2 kg", "Fiyat 5*3 ve 2_3", "- tek madde")) assertFalse(m, Oku.markdownMu(m)) }
    @Test fun tablo_sayilari_sayi_olur() { val k = Oku.kitap(Oku.markdown(AI).tablolar); k.hepsiniHesapla(); val s = k.sayfalar[0]; assertEquals("Kalem", k.goster(s, 0, 0)); assertTrue(k.deger(s, 1, 2) is Deger.Sayi); assertEquals(1450.0, (k.deger(s, 1, 2) as Deger.Sayi).v, 0.0); assertEquals(85.5, (k.deger(s, 2, 2) as Deger.Sayi).v, 0.0); assertTrue(k.deger(s, 1, 1) is Deger.Yazi); assertEquals(1, s.donukS)
        val t = Oku.markdown("| a | b |\n|--|--|\n| 1 | 2 \\| 3 |"); assertTrue(t.yalnizTablo); assertEquals("2 | 3", t.tablolar[0][1][1]); assertNotNull(Oku.panodan("Un\t5\nMaya\t6")); assertNull(Oku.panodan("düz yazı")) }
    @Test fun kendi_wordumuz_geri_okunur() { val p = listOf(Paragraf("Giriş yazısı, «tırnak» & <işaret>"), Paragraf("Alınacaklar", "h"), Paragraf("Un", "li"), Paragraf("Maya", "li"), Paragraf("Fırını sil", "todo", true), Paragraf("Külü boşalt", "todo"), Paragraf("Son söz.")); val n = Not("k", 0, "Fırın bakımı", false, false, "", "", "", "", 1, p.map { Satir("s" + it.metin, 0, "yazi", it.metin, it.bicim, it.tamam) }, emptyList(), false); val b = Belge.nottan(n, "26 Aralık 2026")
        val o = ByteArrayOutputStream(); Word.yaz(b, o, false, true, 11.5f); val g = Oku.docx(ByteArrayInputStream(o.toByteArray()), "x"); assertEquals("Fırın bakımı", g.baslik); assertEquals(p.map { it.metin }, g.not.filter { it.metin.isNotBlank() }.map { it.metin }); assertEquals(listOf("h", "li", "todo"), listOf("Alınacaklar", "Un", "Külü boşalt").map { m -> g.not.first { it.metin == m }.bicim }); assertTrue(g.not.first { it.metin == "Fırını sil" }.tamam)
        val q = ByteArrayOutputStream(); Sunum.yaz(b, q, false); val h = Oku.pptx(ByteArrayInputStream(q.toByteArray()), "x"); assertEquals("Fırın bakımı", h.baslik); assertTrue(h.not.any { it.metin == "Alınacaklar" && it.bicim == "h" }); assertTrue(h.not.any { "Son söz." in it.metin }) }
    @Test fun word_tablosu_ve_bozuk_dosya() { val x = """<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Önce</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>Ad</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Borç</w:t></w:r></w:p></w:tc></w:tr><w:tr><w:tc><w:p><w:r><w:t>Ali</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>5</w:t></w:r></w:p></w:tc></w:tr></w:tbl><w:p><w:del><w:r><w:t>silinmiş</w:t></w:r></w:del><w:r><w:t xml:space="preserve">Son </w:t></w:r><w:r><w:t>ra</w:t></w:r></w:p></w:body></w:document>"""
        val o = ByteArrayOutputStream(); ZipOutputStream(o).use { it.putNextEntry(ZipEntry("word/document.xml")); it.write(x.toByteArray()); it.closeEntry() }; val g = Oku.docx(ByteArrayInputStream(o.toByteArray()), "Cari"); assertEquals("Cari", g.baslik); assertEquals(listOf("Önce", "Ad · Borç", "Ali · 5", "Son ra"), g.not.map { it.metin }); assertEquals("5", g.tablolar[0][1][1])
        for (b in listOf("PK bozuk".toByteArray(), ByteArray(0))) try { Oku.docx(ByteArrayInputStream(b), "x"); fail() } catch (_: IOException) {} }
}
