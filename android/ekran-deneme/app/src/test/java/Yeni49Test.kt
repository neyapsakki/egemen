import com.bilgin.soz.*
import org.junit.Assert.*
import org.junit.Test

/** 1.0.49: «hatırlatma» her zaman «hatırlatma, bırak» demek değildir; liste sorularının başka söylenişleri. */
class Yeni49Test {
    private val s = An(An.gunNo(2026, 12, 28), 9 * 60)
    private fun i(m: String) = Isler.coz(Zincir.temizle(m), s)
    @Test fun `hatirlatma ad da olur`() { for (m in listOf("Toplantı hatırlatma", "Yeni hatırlatma", "Eski hatırlatma", "Randevu hatırlatma")) assertFalse("$m ${i(m)}", i(m) is Is.Sil); for (m in listOf("Toplantıyı hatırlatma", "İlacımı artık hatırlatma", "Un siparişini bir daha hatırlatma")) assertTrue("$m ${i(m)}", i(m) is Is.Sil) }
    @Test fun `liste sorusu`() { for (m in listOf("Listeyi bana bildir", "Listedeki öğeleri listele", "Listemi duyur")) assertEquals(m, i("Listede ne var")?.javaClass, i(m)?.javaClass) }
    @Test fun `gundelik sozler`() { for ((m, z) in listOf("Telefonun sesini sonuna kadar aç" to Is.Ses(2, 100), "Son notu sil" to Is.NotSil(""), "Un siparişi notunu sil" to Is.NotSil("un siparisi"), "Bunu bana oku" to Is.Ekran("oku"), "Telefonu yeniden başlat" to Is.Ekran("guc"), "Telefonu kapat" to Is.Ekran("kilit"))) assertEquals(m, z, i(m))
        for (m in listOf("Bu notu sil", "Bütün notları sil")) assertFalse(m, i(m) is Is.NotSil); for ((m, z) in listOf("Selim'e yoldayım yaz WhatsApp'tan" to "Selim", "Orhan'a geliyorum gönder WhatsApp'tan" to "Orhan")) assertEquals(m, z, (i(m) as Is.Mesaj).kime)
        for (m in listOf("Hafta içi altı buçukta kaldır", "Saat yedide kaldır", "Cuma günü ödeme var unutma", "Ayın on beşinde kira ödenecek unutma")) assertTrue("$m ${i(m)}", i(m) is Is.Kur); assertEquals("", (i("Şu alarmı bir saat ileri al") as Is.Tasi).aranan); assertEquals("", (i("Yarın işe geç gideceğim alarmı sekize al") as Is.Tasi).aranan)
        for ((m, z) in listOf("On beş çuval un iki bin üç yüz liradan ne eder" to "34.500", "Kaç gün sonra cuma" to "4 gün", "İki yüz gün sonra hangi tarih" to "2027")) assertTrue("$m ${i(m)}", (i(m) as Is.Cevap).soz.contains(z)) }
    private fun g(m: String) = Gunluk.coz(m)
    @Test fun `liste ve not gonderme`() { for ((m, z) in listOf("Listeyi Selim'e gönder" to Gunluk.G.Paylas(true, "", "Selim"), "Selim'e listeyi gönder" to Gunluk.G.Paylas(true, "", "Selim"), "Alışveriş listesini paylaş" to Gunluk.G.Paylas(true, "Alışveriş", ""), "Bu notu Orhan'a gönder" to Gunluk.G.Paylas(false, "", "Orhan"),
        "Selim'in numarasını kaydet 0532 111 22 33" to Gunluk.G.RehberEkle("Selim", "05321112233"), "Telefonu cevapla" to Gunluk.G.Cagri(true), "Aramayı kapat" to Gunluk.G.Cagri(false))) assertEquals(m, z, g(m))
        for (m in listOf("Selim'e notu aldım yaz", "Listeye süt ekle", "Notlarımı göster", "Selim'e yarın gel yaz")) assertFalse(m, g(m) is Gunluk.G.Paylas); assertEquals("Geç kalacağım", (i("Selim'e geç kalacağım mesajı gönder") as Is.Mesaj).metin) }
    @Test fun `hazir mesajlar`() { assertEquals("Çok teşekkür ederim, elinize sağlık", (i("Orhan'a teşekkür mesajı yaz") as Is.Mesaj).metin); assertTrue((i("Selim'e güzel bir doğum günü mesajı at") as Is.Mesaj).metin.startsWith("Doğum gününüz kutlu olsun")); assertFalse(i("Bana bir özür mesajı yaz") is Is.Mesaj) }
    @Test fun `ay ve randevu sozleri`() { fun z(m: String) = An.tarih((i(m) as Is.Kur).l[0].zaman!!.gun)
        assertEquals(Triple(2027, 5, 10), z("Beşinci ayın onunda düğün var")); assertEquals(Triple(2027, 3, 25), z("Üçüncü ayın yirmi beşinde vergiyi hatırlat")); assertEquals(Triple(2027, 1, 5), z("Gelecek ay beşinde sigorta bitiyor hatırlat")); assertEquals("Dişçi", (Onceden.adla("Dişçi randevusunu cumaya al") as Is.Tasi).aranan); assertEquals(Is.Cevap::class, i("Üç çuval un bin sekiz yüz lira ederse bir çuvalı kaç lira")!!::class) }
    @Test fun `gun sonra ve gun boyu`() { fun l(m: String) = (i(m) as Is.Kur).l.map { it.zaman.toString() }
        assertEquals(listOf("2026-12-30 07:00"), l("İki gün sonra yedide uyandır")); assertEquals(listOf("2027-01-04 10:00"), l("Bir hafta sonra saat onda dişçiyi hatırlat")); assertEquals(listOf("2026-12-29 07:00", "2026-12-30 07:00", "2026-12-31 07:00"), l("Üç gün boyunca sabah yedide uyandır")); assertEquals(7, l("Önümüzdeki hafta her gün altıda uyandır").size)
        for ((m, z) in listOf("Beş yüzden iki yüz seksen çıkar" to "220", "Bin beş yüzü dörde böl" to "375", "Yirmi beşin karesi" to "625")) assertTrue("$m ${i(m)}", (i(m) as Is.Cevap).soz.contains(z)); assertEquals("Fırını kapat", (i("Kırk beş dakika sonra fırını kapat de bana") as Is.Kur).l[0].metin) }
    /** Android'in düzenli ifadesi «İ» ile «i»yi eş saymaz; desende dört hâli de yazılı olmalı. */
    @Test fun `desende i nin dort hali`() { assertEquals("(?iu)^[iıİI]k[iıİI] g\\p{L}[abiıİI]$", trDesen("(?iu)^iki g\\p{L}[abi]$")); assertEquals("(?i:x)\\Qiki\\E[iıİI]", trDesen("(?i:x)\\Qiki\\Ei")) }
}
