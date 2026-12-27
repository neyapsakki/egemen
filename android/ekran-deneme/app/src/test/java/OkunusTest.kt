import com.bilgin.yaz.Okunus as O
import org.junit.Assert.assertEquals
import org.junit.Test

class OkunusTest {
    private fun d(a: String, b: String) = assertEquals(b, O.yaz(a))
    @Test fun sayilar() { d("23 kez", "yirmi üç kez"); d("1.245,50 TL", "bin iki yüz kırk beş lira elli kuruş"); d("Toplam 100,00 TL.", "Toplam yüz lira."); d("1000 kişi", "bin kişi"); d("2.000.000 lira", "iki milyon lira"); d("3,5 kilo", "üç virgül beş kilo"); d("0,05", "sıfır virgül sıfır beş"); d("0", "sıfır"); d("₺ simge", "lira simge") }
    @Test fun saat_tarih() { d("Saat 07:45'te kalk", "Saat yedi kırk beşte kalk"); d("09:00", "dokuz"); d("11:05", "on bir sıfır beş"); d("29.10.2027 günü", "yirmi dokuz Ekim iki bin yirmi yedi günü"); d("3. sırada", "üçüncü sırada"); d("Listede 3. Sonra", "Listede üç. Sonra") }
    @Test fun birimler() { d("5 kg un", "beş kilo un"); d("%40 yağmur", "yüzde kırk yağmur"); d("yüzde 18'i", "yüzde on sekizi"); d("11°C", "on bir derece"); d("10-15 dakika", "on ile on beş dakika"); d("-3 derece", "eksi üç derece"); d("120 m² yer", "yüz yirmi metrekare yer"); d("50$", "elli dolar") }
    @Test fun temizlik() { d("**Önemli** _not_ 😀", "Önemli not"); d("Bak: https://a.com/b?c=1 burada", "Bak: bağlantı burada"); d("Ahmet'e söyle", "Ahmete söyle"); d("ekmek vb. şeyler", "ekmek ve benzeri şeyler"); d("0532 123 45 67", "sıfır beş yüz otuz iki, yüz yirmi üç, kırk beş, altmış yedi") }
    @Test fun parcalar() { val l = O.parcala("Günaydın. Bugün hava güzel. Akşama doğru, sıcaklık düşecek, o yüzden yanınıza ince bir hırka almanızda, bence, fayda var."); assertEquals("Günaydın.", l[0]); assert(l.all { it.length <= 180 }); assertEquals(0, O.parcala("  \n ").size); assertEquals(9, O.cumleSonu("Bir oldu. İki o", 0)); assertEquals(0, O.cumleSonu("Tam 3. sırada", 0)) }
}
