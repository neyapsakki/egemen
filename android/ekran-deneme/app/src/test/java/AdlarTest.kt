import com.bilgin.yaz.Adlar
import org.junit.Assert.*
import org.junit.Test
import java.io.File

/** Yabancı adlar okunuşundan tanınır; Türkçe sözler bozulmaz. */
class AdlarTest {
    private val v = File("../../egemen-ekran/src/main/assets"); private val d = Adlar(File(v, "egemen-adlar.txt").inputStream(), File(v, "egemen-sozluk.bin").inputStream())
    private fun k(vararg l: Pair<String, String>) = assertEquals("", l.filter { d.duzelt(it.first) != it.second }.joinToString("\n") { "${it.first} → ${d.duzelt(it.first)} (beklenen ${it.second})" })
    @Test fun okunustan() = k("ben şaomi telefonunu koyuyorum, Shao mi telefonumu koyuyorum mesela." to "ben Xiaomi telefonunu koyuyorum, Xiaomi telefonumu koyuyorum mesela.", "Şaominin yanına yugrin kablosu al" to "Xiaomi'nin yanına Ugreen kablosu al", "ugreen şarj aleti" to "Ugreen şarj aleti", "Vatsaptan yaz." to "WhatsApp'tan yaz.", "ayfonum bozuldu" to "iPhone'um bozuldu", "çet cipitiye sor" to "ChatGPT'ye sor", "Klod'a sor" to "Claude'a sor", "blutut'u aç" to "Bluetooth'u aç", "enkır mı beysus mu" to "Anker mı Baseus mu", "vay fay yok" to "Wi-Fi yok", "Leptop aldım" to "Laptop aldım")
    @Test fun turkceye_dokunmaz() = listOf("Fiyat düştü, fiyatlarını yaz.", "Nisan'da gel, nisan ayında", "Hapı yuttu, hepsi burada mı?", "Belki ali baba gelir.", "Kemikler ve hamur", "Boş ver, on ekmek al", "Kilo 45 lira, kiloda 20", "Onur Bey aradı", "Temiz bez getir", "Paylaş dedim", "imajı bozuldu", "LAPTOP").forEach { assertEquals(it, d.duzelt(it)) }
    @Test fun ekranda_yazan_ad() { val l = d.sec(listOf("UGREEN Nexode Pro 100W", "Airpyra kompakt tasarım, çok düşük ısınma", "Google Arama Sonuçları", "Satın Al", "Şükrü Bey")); assertEquals(listOf("Ugreen", "Nexode", "Airpyra"), l); d.ekran(l); k("neksod güzelmiş, neksodu al" to "Nexode güzelmiş, Nexode'u al", "ekmek al" to "ekmek al") }
}
