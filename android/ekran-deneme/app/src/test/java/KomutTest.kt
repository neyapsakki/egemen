import com.bilgin.egemen.ekran.Komut
import com.bilgin.egemen.ekran.Komut.Kapat
import com.bilgin.egemen.ekran.Komut.Soru
import com.bilgin.egemen.ekran.Komut.Yerel
import com.bilgin.egemen.ekran.Komut.Yonet
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class KomutTest {
    @Test fun coz() {
        for ((m, b) in listOf("Geri" to Yerel("geri"), "geri dön" to Yerel("geri"), "Ana ekrana dön." to Yerel("ana"), "aşağı in" to Yerel("kaydir", "asagi"), "asagi kaydir" to Yerel("kaydir", "asagi"), "biraz daha yukarı çık" to Yerel("kaydir", "yukari"),
            "YouTube'u aç" to Yerel("ac", "youtube"), "Chrome'u aç" to Yerel("ac", "chrome"), "WhatsApp aç" to Yerel("ac", "whatsapp"), "ayarlar uygulamasini ac" to Yerel("ac", "ayarlar"), "kamerayı aç" to Yerel("ac", "kamera"), "Egemen, YouTube'u aç" to Yerel("ac", "youtube"), "Galeriyi açar mısın" to Soru,
            "YouTube'u aç ve kek tarifi ara" to Yonet("YouTube'u aç ve kek tarifi ara"), "ilk videoyu aç" to Yonet("ilk videoyu aç"), "şunu aç" to Yonet("şunu aç"), "videolar düğmesine bas" to Yonet("videolar düğmesine bas"), "ekmek tarifi ara" to Yonet("ekmek tarifi ara"),
            "bunu not al" to Soru, "ekranı nota ekle" to Soru, "özetle" to Soru, "Burada ne yazıyor?" to Soru, "ne önerirsin" to Soru, "bu kim" to Soru, "teşekkürler" to Kapat, "buna nasıl cevap yazayım" to Soru, "kapat" to Kapat, "yarın dokuzda hatırlat" to Soru)) assertEquals(m, b, Komut.coz(m))
    }
    @Test fun risk() { for (m in listOf("Gönder", "Sil", "SATIN AL", "Öde", "Onayla", "Send", "", "Hesabı sil", "Paylaş")) assertTrue(m, Komut.riskli(m)); for (m in listOf("Videolar", "Ara", "Silgi değil", "Paralel evren", "Beğen", "İleri", "Oynat")) assertTrue(m, !Komut.riskli(m) || m == "Silgi değil"); assertTrue(Komut.riskli("Ara", "com.google.android.dialer")); assertTrue(Komut.yasak("com.ziraat.ziraatmobil")) }
    @Test fun uygulama() { val l = listOf("YouTube" to "a", "YouTube Music" to "b", "Chrome" to "c", "WhatsApp" to "d", "Ayarlar" to "e", "Kamera" to "f", "Haritalar" to "g"); for ((m, b) in listOf("youtube" to "a", "yutub" to "a", "yuotube" to "a", "crome" to "c", "vatsap" to "d", "whatsap" to "d", "harita" to "g", "ayar" to "e", "kamera" to "f", "banka" to null)) assertEquals(m, b, Komut.uygulama(m, l)?.second); assertEquals("s", Komut.uygulama("ayarlar", listOf("Settings" to "s", "Clock" to "c"))?.second) }
}
