import com.bilgin.soz.*
import org.junit.Assert.assertEquals
import org.junit.Test

class BolTest {
    private fun b(m: String) = Bol.coz(Zincir.temizle(m))?.let { (if (it.acik) "+ " else "") + it.l.joinToString(" | ") { x -> Bol.yalin(x) } } ?: "tek"
    @Test fun boler() { assertEquals("+ yarın sekizde dişçiyi hatırlat | listeye süt ekle", b("yarın sekizde dişçiyi hatırlat, bir de listeye süt ekle")); assertEquals("+ süt bitti listeye yaz | yarın dokuzda bankaya gideceğim unutturma", b("süt bitti listeye yaz, bir de yarın dokuzda bankaya gideceğim unutturma"))
        assertEquals("yumurta kaynıyor yedi dakika tut | ekmek bitmiş yaz onu", b("yumurta kaynıyor yedi dakika tut, ekmek de bitmiş yaz onu")); assertEquals("elektrikçiye altı yüz verdim gidere işle | yarın gelecek saat onda hatırlat", b("elektrikçiye altı yüz verdim gidere işle, yarın da gelecek saat onda hatırlat")); assertEquals("müziği durdur | yarınki işlerimi söyle", b("müziği durdur ve yarınki işlerimi söyle")) }
    @Test fun bolmez() { for (m in listOf("diş macununu buldum evde, sil onu", "limon tamam, düşebilirsin", "yarın sekizde Orhan ve Selim gelecek hatırlat", "listeye un ve şeker ekle", "süt, ekmek, yumurta al", "not al")) assertEquals(m, "tek", b(m)) }
    @Test fun ad() { val s = An.coz("2026-12-27 10:00"); val k = { m: String -> Gundelik.adla((Isler.coz(m, s) as Is.Kur).l).joinToString { it.metin } }
        assertEquals("Dişçi", k("yarın sekizde dişçiyi hatırlat")); assertEquals("İlacım", k("akşam sekizde de ilacımı hatırlat")); assertEquals("Kombiyi kapat", k("akşam dokuzda da kombiyi kapat de")) }
}
