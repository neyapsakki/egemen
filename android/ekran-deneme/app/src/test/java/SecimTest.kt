import com.bilgin.soz.Secim
import org.junit.Assert.assertEquals
import org.junit.Test

class SecimTest {
    @Test fun hatirlar() { val s = Secim(); s.ekle("çayın altını kıstım, yedi dakikaya haber et", "sayac"); val y = Secim(s.yaz()); assertEquals("sayac", y.bul("Çayın altını kıstım yedi dakikaya haber et.")); assertEquals("sayı değişse de", "sayac", y.bul("çayın altını kıstım on dakikaya haber et")); assertEquals(null, y.bul("fırının altını kapat dedim haber et")); assertEquals(null, y.bul("haber et")) }
    @Test fun yenisi_gecer() { val s = Secim(); s.ekle("şunu bir hallet", "not_al"); s.ekle("şunu bir hallet", "hatirlat"); assertEquals("hatirlat", s.bul("şunu bir hallet")); assertEquals(1, s.sayi); for (i in 1..400) s.ekle("deneme sözü a$i", "hava"); assertEquals(300, s.sayi) }
}
