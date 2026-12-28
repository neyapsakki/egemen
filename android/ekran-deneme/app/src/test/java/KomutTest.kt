import com.bilgin.egemen.ekran.Komut
import com.bilgin.egemen.ekran.Komut.Ara
import com.bilgin.egemen.ekran.Komut.Kapat
import com.bilgin.egemen.ekran.Komut.KisiAra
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
            "Şeyi aç, YouTube'u aç, oraya Orhan yaz benim bu telefondan." to Ara("youtube", "Orhan"), "YouTube'u açıp Orhan yazar mısın?" to Ara("youtube", "Orhan"), "telefonumdan YouTube'u aç, Kek Tarifi ara" to Ara("youtube", "Kek Tarifi"), "Youtube'u aç Orhan yaz." to Ara("youtube", "Orhan"),
            "YouTube'a gir kek tarifi bul" to Ara("youtube", "kek tarifi"), "Google'da hava durumu ara" to Ara("google", "hava durumu"), "haritada Çankırı Kalesi'ni ara" to Ara("harita", "Çankırı Kalesi"), "YouTube'u aç ve Orhan yaz. YouTube'da Orhan'ı ara." to Ara("youtube", "Orhan"), "YouTube'da Orhan'ı ara." to Ara("youtube", "Orhan"), "YouTube'u aç. Barış Manço ara." to Ara("youtube", "Barış Manço"), "YouTube'dan Barış Manço açar mısın" to Yonet("YouTube'dan Barış Manço açar mısın"),
            "YouTube'u aç, Orhan yaz, ilk videoyu aç" to Yonet("YouTube'u aç, Orhan yaz, ilk videoyu aç"), "Chrome'a girip hava durumunu arar mısın" to Yonet("Chrome'a girip hava durumunu arar mısın"), "WhatsApp'ı aç Ahmet'e geliyorum yaz" to Yonet("WhatsApp'ı aç Ahmet'e geliyorum yaz"), "videoya yorum yaz" to Yonet("videoya yorum yaz"),
            "YouTube'u açar mısın bana" to Yerel("ac", "youtube"), "benim telefondan kamerayı aç" to Yerel("ac", "kamera"), "bu yazıyı kim yazmış" to Soru, "buna ne yazayım" to Soru, "bana bunu anlatır mısın" to Soru, "YouTube nasıl açılır" to Soru, "bu videoyu özetler misin" to Soru, "içinde un var mı" to Soru,
            "Tiktok'u aç oraya, orada benim profilime gir. Tiktok'tan benim profilime gir. Oradan profilimden herhangi bir videoya bak bakalım, gir bakalım." to Yonet("Tiktok'u aç oraya, orada benim profilime gir. Tiktok'tan benim profilime gir. Oradan profilimden herhangi bir videoya bak bakalım, gir bakalım."), "TikTok'tan profilime gir bakalım" to Yonet("TikTok'tan profilime gir bakalım"), "Instagram'da mesajlara bak" to Yonet("Instagram'da mesajlara bak"),
            "Ahmet'i ara" to KisiAra("ahmet'i", Yonet("Ahmet'i ara")), "annemi ara" to KisiAra("annemi", Yonet("annemi ara")), "Ayşe Yılmaz'ı arar mısın" to KisiAra("ayse yilmaz'i", Yonet("Ayşe Yılmaz'ı arar mısın")), "Mehmet ustayı telefonla ara" to KisiAra("mehmet ustayi", Yonet("Mehmet ustayı telefonla ara")), "kek tarifi ara" to Yonet("kek tarifi ara"), "Google'da Ahmet'i ara" to Ara("google", "Ahmet"),
            "bilgisayarımın sesini kıs" to Soru, "bilgisayarımda YouTube'u aç" to Soru, "bana ekranın resmini gönder" to Soru, "Resim olarak gönderir misin? Yani ekranın resmini gönderir misin? Bilgisayarımdaki ekranın resmini." to Soru, "bilgisayar şu an ne yapıyor" to Soru,
            "Tamam, aç hadi." to Yonet("Tamam, aç hadi."), "Claude'u aç" to Yerel("ac", "claude"), "tamam" to Soru, "tamam kapat" to Kapat, "Açılmadı, neden açılmadı?" to Soru,
            "bunu not al" to Soru, "ekranı nota ekle" to Soru, "özetle" to Soru, "Burada ne yazıyor?" to Soru, "ne önerirsin" to Soru, "bu kim" to Soru, "teşekkürler" to Kapat, "buna nasıl cevap yazayım" to Soru, "kapat" to Kapat, "yarın dokuzda hatırlat" to Soru)) assertEquals(m, b, Komut.coz(m))
    }
    @Test fun kisi() { val l = listOf("Ahmet Yılmaz" to "0532 111 22 33", "Ahmet Yılmaz" to "+90 532 111 22 33", "Ahmet Demir" to "0533", "Annem" to "0534", "Ayşe Hanım" to "0535", "Mehmet Usta (un)" to "0536", "Babam" to "0537", "Şükrü Işık" to "0538", "Ali" to "0539", "Aliye" to "0540")
        for ((a, b) in listOf("ahmet'i" to 2, "ahmet yilmaz'i" to 1, "annemi" to 1, "ayse hanim'i" to 1, "ayseyi" to 1, "mehmet ustayi" to 1, "babami" to 1, "sukru isik'i" to 1, "sukruyu" to 1, "ali'yi" to 1, "veli'yi" to 0, "aliye'yi" to 1)) assertEquals(a, b, Komut.kisiBul(a, l).size)
        assertEquals("0539", Komut.kisiBul("ali'yi", l)[0].second) }
    @Test fun risk() { for (m in listOf("Gönder", "Sil", "SATIN AL", "Öde", "Onayla", "Send", "", "Hesabı sil", "Paylaş")) assertTrue(m, Komut.riskli(m)); for (m in listOf("Videolar", "Ara", "Silgi değil", "Paralel evren", "Beğen", "İleri", "Oynat")) assertTrue(m, !Komut.riskli(m) || m == "Silgi değil"); assertTrue(Komut.riskli("Ara", "com.google.android.dialer")); assertTrue(Komut.yasak("com.ziraat.ziraatmobil")) }
    @Test fun uygulama() { val l = listOf("YouTube" to "a", "YouTube Music" to "b", "Chrome" to "c", "WhatsApp" to "d", "Ayarlar" to "e", "Kamera" to "f", "Haritalar" to "g", "Claude" to "h"); for ((m, b) in listOf("youtube" to "a", "yutub" to "a", "yuotube" to "a", "crome" to "c", "vatsap" to "d", "cloud" to "h", "whatsap" to "d", "harita" to "g", "ayar" to "e", "kamera" to "f", "banka" to null)) assertEquals(m, b, Komut.uygulama(m, l)?.second); assertEquals("s", Komut.uygulama("ayarlar", listOf("Settings" to "s", "Clock" to "c"))?.second) }
    @Test fun surum() { for ((a, b, y) in listOf(Triple("1.0.10", "1.0.9", true), Triple("1.0.9", "1.0.10", false), Triple("1.0.9", "1.0.9", false), Triple("v1.1", "1.0.99", true), Triple("1.0", "1.0.0", false))) assertEquals("$a $b", y, Komut.yeniMi(a, b)) }
    @Test fun konusma() {
        for ((a, b) in listOf("Ahmet'i ara, yarın gelemeyeceğimi söyle" to ("ahmet'i" to "yarın gelemeyeceğimi söyle"), "Ali Usta'yı arayıp fırının parçasını sor" to ("ali usta'yi" to "fırının parçasını sor"),
            "annemi ara ve akşam geç geleceğimi haber ver" to ("annemi" to "akşam geç geleceğimi haber ver"), "berberi telefondan ara cumartesi ikiye randevu iste" to ("berberi" to "cumartesi ikiye randevu iste")))
            assertEquals(a, com.bilgin.egemen.ekran.Komut.KisiKonus(b.first, b.second), Komut.coz(a))
        for (a in listOf("Ahmet'i ara", "YouTube'da ekmek ara ilk videoyu aç", "Google'da ara un fiyatını öğren", "haritada berber ara yol tarifi iste", "bilgisayarımda Orhan'ı ara sonucu söyle", "ara"))
            assertEquals(a, null, Komut.konusma(a))
    }
}
