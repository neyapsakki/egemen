import com.bilgin.soz.*
import org.junit.Assert.*
import org.junit.Test

class Yeni43Test {
    private val s = An(An.gunNo(2026, 12, 27), 15 * 60 + 50)
    private fun c(m: String) = Isler.coz(Zincir.temizle(m), s)
    @Test fun `namaz vakitleri yayimlanmis takvimle en cok iki dakika`() {
        val ankara = mapOf(Triple(2026, 12, 27) to "06:32 08:02 12:55 15:17 17:37 19:02", Triple(2026, 10, 24) to "05:38 07:01 12:38 15:35 18:05 19:23", Triple(2026, 9, 5) to "04:47 06:14 12:52 16:29 19:20 20:42", Triple(2026, 7, 1) to "03:22 05:17 12:57 16:55 20:28 22:15", Triple(2026, 2, 19) to "06:06 07:30 13:07 16:06 18:35 19:54", Triple(2026, 10, 10) to "05:23 06:46 12:41 15:51 18:26 19:43")
        for ((t, b) in ankara) Namaz.vakitler(An.gunNo(t.first, t.second, t.third), 39.92, 32.85).zip(b.split(' ')).forEach { (a, k) -> val d = k.take(2).toInt() * 60 + k.takeLast(2).toInt(); assertTrue("$t $k $a", Math.abs(a - d) <= 2) }
        assertEquals("06:14", An(0, Namaz.vakitler(An.gunNo(2026, 12, 20), 37.0, 35.32)[0]).saatYazi) }
    @Test fun `namaz sozleri`() {
        for ((m, v) in listOf("İftar kaçta?" to 4, "Akşam ezanı kaçta okunuyor" to 4, "Sabah namazı kaçta" to 0, "İmsak ne zaman" to 0, "Namaz vakitleri" to -1, "Bugünkü ezan saatleri" to -1, "Ezana ne kadar var" to -2, "Güneş kaçta batıyor" to 4, "Güneş kaçta doğacak" to 1, "Cuma namazı kaçta" to 2, "Yatsı ezanı saat kaçta" to 5, "Öğle namazı ne zaman" to 2, "İftara ne kadar kaldı" to 4)) { val i = c(m); assertTrue("$m → $i", i is Is.Namaz && i.vakit == v && i.yer == "" && i.gun == 0) }
        (c("Yarın sabah ezanı kaçta") as Is.Namaz).let { assertEquals(1, it.gun); assertEquals(0, it.vakit) }
        assertEquals("Ankara", (c("Ankara'da iftar kaçta") as Is.Namaz).yer); assertEquals("Çankırı", (c("Çankırı namaz vakitleri") as Is.Namaz).yer); assertEquals("Çankırı", (c("Çankırı'da akşam ezanı kaçta okunuyor") as Is.Namaz).yer)
        for (m in listOf("Akşam ezanında hatırlat", "Yarın sabah namazına kaldır saat altıda alarm kur", "Namaz nasıl kılınır", "İftar menüsü yaz", "Akşam yemeği kaçta", "Cuma günü saat kaçta uyanıyorum", "Sabah saat kaçta hatırlatacaktın", "İftara kaç kişi gelecek")) assertFalse("$m → ${c(m)}", c(m) is Is.Namaz) }
    @Test fun `namaz cevabi`() { val f = { m: String -> Namaz.soz(c(m) as Is.Namaz, "Ankara", 39.92, 32.85, s).lines()[0] }
        assertEquals("İftar 17:37'de, 1 saat 47 dakika var.", f("İftar kaçta")); assertEquals("Öğle ezanı bugün 12:55'ydi, yarın 12:55'te.", f("Öğle ezanı kaçta").replace("12:56", "12:55")); assertEquals("Akşam ezanı 17:37'de, 1 saat 47 dakika var.", f("Ezana ne kadar var")); assertTrue(f("Yarın imsak kaçta").startsWith("Yarın İmsak 06:3")) }
    @Test fun `deprem sozleri`() {
        for ((m, y) in listOf("Deprem mi oldu?" to true, "Son depremler" to false, "Az önce deprem oldu mu" to true, "Nerede deprem oldu" to false, "Sallandık mı az önce" to true, "Deprem oldu mu" to true, "Bugün deprem olmuş mu" to false, "Son deprem kaç büyüklüğündeydi" to false)) { val i = c(m); assertTrue("$m → $i", i is Is.Deprem && i.yer == "" && i.yakin == y) }
        assertEquals("Ankara", (c("Ankara'da deprem oldu mu") as Is.Deprem).yer)
        for (m in listOf("Deprem haberleri", "Deprem çantası listesi aç", "Deprem neden olur", "Deprem sigortasını yarın hatırlat", "1999 depremi kaç büyüklüğündeydi", "Depremde ne yapmalı")) assertFalse("$m → ${c(m)}", c(m) is Is.Deprem) }
    @Test fun `deprem cevabi`() { val l = listOf(Deprem.D(100, 3.4, "Sındırgı (Balıkesir)", 39.2, 28.2), Deprem.D(200, 1.8, "Bala (Ankara)", 39.5, 33.1), Deprem.D(50, 4.1, "Ege Denizi", 38.0, 26.0)); val z = { t: Long -> "T$t" }
        assertEquals("3 ve üstü 2 deprem:\n• T100, 3,4: Sındırgı (Balıkesir)\n• T50, 4,1: Ege Denizi\n(AFAD)", Deprem.soz(l, null, false, false, z))
        assertTrue(Deprem.soz(l, Triple("Ankara", 39.92, 32.85), true, false, z).startsWith("Son 24 saatte Ankara çevresinde 1 deprem:\n• T200, 1,8: Bala (Ankara), 5")); assertTrue(Deprem.soz(emptyList(), Triple("Ankara", 39.92, 32.85), false, true, z).startsWith("Son 24 saatte Ankara çevresinde (150 kilometre) kayıtlı deprem yok.\nTürkiye çevresinde")) }
    private fun d(son: String, m: String): Is? { val i = c(son); assertNotNull(son, i); return Devam.coz(i!!, m, s) }
    @Test fun `onceki isi surdurur`() {
        for (m in listOf("8 yap", "sekiz yap", "sekiz olsun", "yok sekiz", "onu sekize al", "Yok, 8 olsun.", "saat sekiz olsun", "sekizde olsun")) { val i = d("Yarın 9'a alarm kur", m); assertTrue("$m → $i", i is Is.Tasi); val k = (c("Yarın 9'a alarm kur") as Is.Kur).l[0]; assertEquals(m, 8 * 60, Gundelik.yeniZaman(k.zaman!!, (i as Is.Tasi).zaman, s)!!.dk) }
        for ((m, x) in listOf("yedi buçuk olsun" to 7 * 60 + 30, "altıya al" to 360, "dörde al" to 240, "10 yap" to 600, "ona al" to 600, "8.30 yap" to 510, "on bire çek" to 660, "yarım saat sonraya al" to 570)) { val i = d("Yarın 9'a alarm kur", m); assertTrue("$m → $i", i is Is.Tasi); val k = (c("Yarın 9'a alarm kur") as Is.Kur).l[0]; assertEquals("$m $i", x % 720, Gundelik.yeniZaman(k.zaman!!, (i as Is.Tasi).zaman, s)!!.dk % 720) }
        for ((m, x) in listOf("cumaya al" to 5, "öbür gün olsun" to 2, "bugün akşama al" to 0)) { val i = d("Yarın 9'a alarm kur", m); assertTrue("$m → $i", i is Is.Tasi); val k = (c("Yarın 9'a alarm kur") as Is.Kur).l[0]; assertEquals("$m $i", s.gun + x, Gundelik.yeniZaman(k.zaman!!, (i as Is.Tasi).zaman, s)!!.gun) }
        for (m in listOf("peynir de", "bir de peynir", "Peynir de ekle.", "bir de peynir ekle")) assertEquals(m, Is.NotaEkle((c("Alışveriş listesine süt ekle") as Is.NotaEkle).ad, "Peynir"), d("Alışveriş listesine süt ekle", m))
        assertEquals(1, (d("Bugün hava nasıl", "peki yarın?") as Is.Hava).gun); assertEquals("Ankara", (d("Bugün hava nasıl", "Ankara'da?") as Is.Hava).yer); assertEquals("Konya", (d("Ankara'da hava nasıl", "Peki Konya'da nasıl") as Is.Hava).yer)
        assertEquals("EUR", (d("Dolar kaç lira", "peki euro?") as Is.Doviz).kod); assertEquals(java.math.BigDecimal(100), (d("100 dolar kaç lira", "euro kaç") as Is.Doviz).miktar.setScale(0))
        assertEquals(Is.Ses(-1), d("Sesi kıs", "biraz daha")); assertEquals(Is.Sayac(900), d("10 dakikalık sayaç kur", "15 dakika olsun")); assertEquals(1, (d("İftar kaçta", "peki yarın") as Is.Namaz).gun) }
    @Test fun `baska soze karismaz`() {
        for (m in listOf("Orhan'ı ara", "sekizde beni ara diye hatırlat", "bugün günlerden ne", "teşekkürler", "sesi kıs", "yarın hava nasıl", "ekmek 8 lira yap", "olsun", "tamam", "bunu not al", "8 kilo un yaz", "sabah sekizde kahve yap", "sabah altı", "yarın hava nasıl olacak", "bugün şemsiye al", "yarın dışarısı kaç derece olacak", "akşam altıda ışıkları yak")) assertNull(m, d("Yarın 9'a alarm kur", m))
        for (m in listOf("sen de", "ben de", "ne dersin de", "Orhan'a selam söyle de", "Whatsapp'ı aç", "bir de feneri aç", "yok bir de o", "saat kaç")) assertNull(m, d("Alışveriş listesine süt ekle", m))
        for (m in listOf("burada", "yarın sekizde uyandır", "dolar kaç", "liste", "bugün nasılsın", "bugün hava nasıl")) assertNull(m, d("Bugün hava nasıl", m)) }
    @Test fun `yaygin soz bilgisayara okutulmaz`() { val z = { m: String -> Yaygin.belli(Zincir.coz(m, s) { it.lowercase().startsWith("claude") || it.lowercase().startsWith("whatsapp") }) }
        for (m in listOf("Claude'u aç, merhaba yaz, gönder", "Claude'u aç oraya iyi akşamlar yaz")) assertTrue(m, z(m)); for (m in listOf("Claude'u aç, bana lityum pilin ömrünü anlat yaz", "Claude'u aç", "Merhaba")) assertFalse(m, z(m)) }
    @Test fun `liste ac ve ekle`() { assertEquals("süt", (c("Alışveriş listesi aç, süt ekle") as Is.ListeAc).metin); assertEquals("", (c("Alışveriş listesi aç") as Is.ListeAc).metin); assertEquals("süt ve ekmek", (c("Alışveriş listesi aç içine süt ve ekmek yaz") as Is.ListeAc).metin) }
}
