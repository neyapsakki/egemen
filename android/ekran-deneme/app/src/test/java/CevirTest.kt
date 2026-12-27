import com.bilgin.soz.An
import com.bilgin.soz.Cevir as C
import com.bilgin.soz.Is
import com.bilgin.soz.Isler
import org.junit.Assert.*
import org.junit.Test

class CevirTest {
    private fun d(m: String, dil: String, y: String) = assertEquals(m, C.Sey(dil, y), C.coz(m))
    @Test fun bunu() { d("Bunu İngilizceye çevir", "en", ""); d("ekranı türkçeye çevir", "tr", ""); d("Şu yazıyı Almanca'ya çevirir misin?", "de", ""); d("ekrandaki yazıyı türkçeye çevir", "tr", ""); d("bu mesajı arapçaya çevir", "ar", ""); d("Türkçeye çevir", "tr", "") }
    @Test fun metinle() { d("Şunu İngilizceye çevir: siparişiniz yarın gelecek", "en", "Siparişiniz yarın gelecek"); d("yarın kapalıyız cümlesini Rusçaya çevir", "ru", "Yarın kapalıyız"); d("Almancada teşekkür ederim nasıl denir", "de", "Teşekkür ederim"); d("fatura İngilizcede ne demek?", "en", "Fatura"); d("ingilizce günaydın nasıl söylenir", "en", "Günaydın") }
    @Test fun karismaz() { for (m in listOf("İngilizce kursunu hatırlat", "yarın İngilizce dersim var", "not al ingilizce kitap alınacak", "sesi kıs", "lityum ne demek", "sayfayı aşağı çevir", "yarın dokuzda çeviriyi hatırlat")) assertNull(m, C.coz(m)) }
    @Test fun islerde() { val s = An.simdi(); assertEquals(Is.Cevir("en", ""), Isler.coz("Bunu İngilizceye çevir", s)); assertEquals(Is.Tara, Isler.coz("Kâğıt tara", s)); assertEquals(Is.Tara, Isler.coz("şu belgeyi tarar mısın", s)); assertEquals(Is.Tara, Isler.coz("bir fatura taramak istiyorum", s)); assertNotEquals(Is.Tara, Isler.coz("yarın belge taramayı hatırlat", s)) }
    @Test fun komutKorumasi() { val y = com.bilgin.egemen.ekran.KomutActivity.Companion; assertTrue(y.yasak("rm -rf /data/data/com.bilgin.egemen/files")); assertTrue(y.yasak("ls /data/user/0")); assertFalse(y.yasak("df -h /data")); assertFalse(y.yasak("ls -la")) }
}
