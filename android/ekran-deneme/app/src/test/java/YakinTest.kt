import com.bilgin.soz.Yakin
import org.junit.Assert.*
import org.junit.Test
class YakinTest {
    @Test fun bulur() { for ((s, y) in listOf("kardeşimi" to "kardeşim", "Kardeşim" to "kardeşim", "annemin" to "annem", "babama" to "babam", "patronu" to "patron", "ortağımı" to "ortağım", "benim kızımı" to "kızım", "Ahmet" to null, "fırın" to null, "Karaca" to null, "ustayı" to "usta", "babaannemi" to "babaannem")) assertEquals(s, y, Yakin.bul(s)) }
    @Test fun sorar() { for ((y, s) in listOf("kardeşim" to "Kardeşiniz", "annem" to "Anneniz", "babam" to "Babanız", "ortağım" to "Ortağınız", "oğlum" to "Oğlunuz", "patron" to "Patron", "ninem" to "Nineniz")) assertEquals("$s rehberde hangi adla kayıtlı?", Yakin.soru(y)) }
    @Test fun degistirir() { assertEquals("kardeşim", Yakin.degis("Kardeşimi değiştir.")); assertNull(Yakin.degis("Sesi değiştir")); assertNull(Yakin.degis("bunu unut")) }
}
