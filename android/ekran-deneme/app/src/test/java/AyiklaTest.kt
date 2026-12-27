import com.bilgin.soz.*
import com.bilgin.soz.Ayikla.Oneri
import org.junit.Assert.*
import org.junit.Test

class AyiklaTest {
    private val s = An.coz("2026-12-27 10:00")      // pazar
    private fun yaz(m: String) = Ayikla.oneri(m, s).map { when (it) { is Oneri.Masraf -> "M " + it.kayit; is Oneri.Hatirlat -> "H " + it.l.joinToString("; ") { h -> ZamanSoz.tarif(h, s) }; is Oneri.Liste -> "L " + it.ad + ": " + it.kalemler.joinToString("|") } }
    @Test fun rehberdeki_ornek() { val l = yaz("Ali ustaya 1500 lira verdim, haftaya salı tekrar gelecek, malzeme listesi de şöyle çimento, kum, demir"); println(l); assertEquals(3, l.size); assertTrue(l[0], l[0].startsWith("M ") && "1500" in l[0] && "li usta" in l[0]); assertTrue(l[1], "5 Ocak" in l[1] || "salı" in l[1].lowercase()); assertEquals("L Malzeme listesi: Çimento|Kum|Demir", l[2]) }
    @Test fun baska_anlatimlar() {
        println(Taninan.kur("Randevunuz 05.01.2027 saat 14:30 Orhan Diş", s)); println(yaz("Bugün ustaya elli lira verdim, pazartesi dokuzda kargo gelecek")); val a = yaz("Bugün mazota bin iki yüz lira verdim. Yarın saat üçte elektrikçi gelecek."); println(a); assertEquals(2, a.size); assertTrue(a[0], "1200" in a[0]); assertTrue(a[1], "15:00" in a[1])
        val b = yaz("Dün markette 640 lira harcadım, cuma günü saat ikide dişçi randevum var, alınacaklar: süt ekmek yumurta"); println(b); assertEquals(3, b.size); assertTrue(b[0], b[0].startsWith("M Dün")); assertTrue(b[1], "14:00" in b[1]); assertEquals("L Alınacaklar: Süt|Ekmek|Yumurta", b[2]) }
    /** 27.12 sanal telefonda yanlış anlaşıldı: masraf hatırlatma sanılmıştı. */
    @Test fun hatirlat_ve_alinacak() { val l = yaz("Bugün markete üç yüz lira verdim, yarın onda bankaya gitmem lazım hatırlat, bir de süt ve ekmek almam lazım"); assertEquals("$l", 3, l.size); assertTrue(l[0], l[0].startsWith("M ") && "300" in l[0]); assertTrue(l[1], "yarın" in l[1] && "10:00" in l[1] && "ankaya" in l[1]); assertEquals("L Alınacaklar: Süt|Ekmek", l[2]) }
    @Test fun oneri_cikmaz() { for (m in listOf("Bugün hava çok güzeldi, yürüyüşe çıktık.", "Yarın sekizde un siparişini hatırlat", "Markete 250 kasaba 400 verdim masrafa yaz", "Ahmet'e yarın geleceğim yaz", "Dün 500 lira verdim ama pişmanım")) assertEquals(m, emptyList<String>(), yaz(m)) }

    // ---- kopyalanan yazı
    private fun b(m: String) = Taninan.bul(m, s)?.let { it.tur.name + " " + it.deger }
    @Test fun kopyalanan() {
        assertEquals("IBAN TR33 0006 1005 1978 6457 8413 26", b("Hesap: TR330006100519786457841326 Orhan Deneme")); assertNull(b("TR330006100519786457841327"))
        assertEquals("KARGO 1234567890123", b("Kargonuz yola çıktı. Takip no: 1234567890123")); assertEquals("TELEFON 0532 111 22 33", b("+90 532 111 22 33"))
        assertEquals("TARIH", b("Randevunuz 05.01.2027 saat 14:30'da Orhan Diş Kliniği")?.substringBefore(" ")); assertNull(b("Toplantı 05.01.2020 saat 14:30'da"))
        for (m in listOf("Onay kodunuz: 482913. Kimseyle paylaşmayın.", "Doğrulama kodu 1234567890", "Merhaba nasılsın", "12345", "Tek kullanımlık şifreniz 0532 111 22 33")) assertNull(m, b(m)) }

    // ---- fiş
    @Test fun fis() {
        val x = Fis.coz("ORHAN MARKET\nAtatürk Cad. No:5\nTARİH : 26/12/2026  SAAT : 18:42\nFİŞ NO: 0042\nEKMEK %1  *15,00\nPEYNİR %1  *189,90\nTOPKDV  *2,03\nTOPLAM  *204,90\nNAKİT  *250,00\nPARA ÜSTÜ  *45,10")!!; assertEquals("204,90", x.tutar); assertEquals(Triple(2026, 12, 26), x.gun); assertEquals("Orhan Market", x.ad)
        val y = Fis.coz("DENEME ENERJİ A.Ş.\nFatura Tarihi: 03.12.2026\nAra Toplam 1.000,00 TL\nKDV %20 200,00 TL\nÖdenecek Tutar 1.200,00 TL")!!; assertEquals("1200", y.tutar); assertEquals("Deneme Enerji A.ş", y.ad)
        assertNull(Fis.coz("Bugün hava güzel\nYazı yok")) }
}
