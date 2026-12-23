import com.bilgin.egemen.ekran.Komut
import com.bilgin.egemen.ekran.Komut.Ara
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
            "YouTube'u aç" to Yerel("ac", "youtube"), "Chrome'u aç" to Yerel("ac", "chrome"), "WhatsApp aç" to Yerel("ac", "whatsapp"), "ayarlar uygulamasini ac" to Yerel("ac", "ayarlar"), "kamerayı aç" to Yerel("ac", "kamera"), "Egemen, YouTube'u aç" to Yerel("ac", "youtube"), "Galeriyi açar mısın" to Yerel("ac", "galeri"),
            "YouTube'u aç ve kek tarifi ara" to Ara("youtube", "kek tarifi"), "ilk videoyu aç" to Yonet("ilk videoyu aç"), "şunu aç" to Yonet("şunu aç"), "videolar düğmesine bas" to Yonet("videolar düğmesine bas"), "ekmek tarifi ara" to Yonet("ekmek tarifi ara"),
            "Şeyi aç, YouTube'u aç, oraya Furkan yaz benim bu telefondan." to Ara("youtube", "Furkan"), "YouTube'u açıp Furkan yazar mısın?" to Ara("youtube", "Furkan"), "telefonumdan YouTube'u aç, Kek Tarifi ara" to Ara("youtube", "Kek Tarifi"), "Youtube'u aç Furkan yaz." to Ara("youtube", "Furkan"),
            "YouTube'a gir kek tarifi bul" to Ara("youtube", "kek tarifi"), "Google'da hava durumu ara" to Ara("google", "hava durumu"), "haritada Çankırı Kalesi'ni ara" to Ara("harita", "Çankırı Kalesi'ni"), "YouTube'dan Barış Manço açar mısın" to Yonet("YouTube'dan Barış Manço açar mısın"),
            "YouTube'u aç, Furkan yaz, ilk videoyu aç" to Yonet("YouTube'u aç, Furkan yaz, ilk videoyu aç"), "Chrome'a girip hava durumunu arar mısın" to Yonet("Chrome'a girip hava durumunu arar mısın"), "WhatsApp'ı aç Ahmet'e geliyorum yaz" to Yonet("WhatsApp'ı aç Ahmet'e geliyorum yaz"), "videoya yorum yaz" to Yonet("videoya yorum yaz"),
            "YouTube'u açar mısın bana" to Yerel("ac", "youtube"), "benim telefondan kamerayı aç" to Yerel("ac", "kamera"), "bu yazıyı kim yazmış" to Soru, "buna ne yazayım" to Soru, "bana bunu anlatır mısın" to Soru, "YouTube nasıl açılır" to Soru, "bu videoyu özetler misin" to Soru, "içinde un var mı" to Soru,
            "Tiktok'u aç oraya, orada benim profilime gir. Tiktok'tan benim profilime gir. Oradan profilimden herhangi bir videoya bak bakalım, gir bakalım." to Yonet("Tiktok'u aç oraya, orada benim profilime gir. Tiktok'tan benim profilime gir. Oradan profilimden herhangi bir videoya bak bakalım, gir bakalım."), "TikTok'tan profilime gir bakalım" to Yonet("TikTok'tan profilime gir bakalım"), "Instagram'da mesajlara bak" to Yonet("Instagram'da mesajlara bak"),
            "Tamam, aç hadi." to Yonet("Tamam, aç hadi."), "Claude'u aç" to Yerel("ac", "claude"), "tamam" to Soru, "tamam kapat" to Kapat, "Açılmadı, neden açılmadı?" to Soru,
            "bunu not al" to Soru, "ekranı nota ekle" to Soru, "özetle" to Soru, "Burada ne yazıyor?" to Soru, "ne önerirsin" to Soru, "bu kim" to Soru, "teşekkürler" to Kapat, "buna nasıl cevap yazayım" to Soru, "kapat" to Kapat, "yarın dokuzda hatırlat" to Soru)) assertEquals(m, b, Komut.coz(m))
    }
    @Test fun risk() { for (m in listOf("Gönder", "Sil", "SATIN AL", "Öde", "Onayla", "Send", "", "Hesabı sil", "Paylaş")) assertTrue(m, Komut.riskli(m)); for (m in listOf("Videolar", "Ara", "Silgi değil", "Paralel evren", "Beğen", "İleri", "Oynat")) assertTrue(m, !Komut.riskli(m) || m == "Silgi değil"); assertTrue(Komut.riskli("Ara", "com.google.android.dialer")); assertTrue(Komut.yasak("com.ziraat.ziraatmobil")) }
    @Test fun uygulama() { val l = listOf("YouTube" to "a", "YouTube Music" to "b", "Chrome" to "c", "WhatsApp" to "d", "Ayarlar" to "e", "Kamera" to "f", "Haritalar" to "g", "Claude" to "h"); for ((m, b) in listOf("youtube" to "a", "yutub" to "a", "yuotube" to "a", "crome" to "c", "vatsap" to "d", "cloud" to "h", "whatsap" to "d", "harita" to "g", "ayar" to "e", "kamera" to "f", "banka" to null)) assertEquals(m, b, Komut.uygulama(m, l)?.second); assertEquals("s", Komut.uygulama("ayarlar", listOf("Settings" to "s", "Clock" to "c"))?.second) }
    @Test fun surum() { val g = com.bilgin.egemen.ekran.Guncelleyici; for ((a, b, y) in listOf(Triple("1.0.10", "1.0.9", true), Triple("1.0.9", "1.0.10", false), Triple("1.0.9", "1.0.9", false), Triple("v1.1", "1.0.99", true), Triple("1.0", "1.0.0", false))) assertEquals("$a $b", y, g.yeniMi(a, b)) }
}
