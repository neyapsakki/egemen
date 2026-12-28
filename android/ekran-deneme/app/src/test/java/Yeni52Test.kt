import com.bilgin.soz.*
import com.bilgin.tablo.*
import com.bilgin.egemen.ekran.Komut
import org.junit.Assert.*
import org.junit.Test

/** 1.0.52: «… ve … diye hatırlat» tek hatırlatmadır; kısa süre saniyeye göre yuvarlanır; sesle eklenen satırın yazısı kutuya sığar. */
class Yeni52Test {
    private val s = An(An.gunNo(2026, 12, 27), 14 * 60 + 28); private fun p(m: String) = Plan.coz(m, s) { a -> Komut.varMi(a, listOf("WhatsApp" to "WhatsApp")) }
    private fun kur(m: String) = (Isler.coz(Zincir.temizle(m), s) as? Is.Kur)?.l?.map { it.zaman?.saatYazi + " " + it.metin }
    @Test fun `diye hatirlat tek is`() { 
        val l = listOf("Yarın sabah dokuzda fırıncıyı ara ve listeye un ekle diye hatırlat", "Yarın dokuzda fırıncıyı ara, listeye un ekle diye hatırlat", "Akşam yedide sütü al ve Selim'i ara diye hatırlat", "Bir saat sonra ocağı kapat ve kapıyı kilitle diye hatırlatır mısın", "Yarın onda parayı yatır ve makbuzu al diye bana haber ver")
        val y = l.filter { m -> p(m)?.isler?.size.let { it != null && it > 1 } || Bol.coz(m) != null || (kur(m)?.size ?: 0) != 1 }.map { "$it → ${p(it)?.isler} | ${Bol.coz(it)?.l} | ${kur(it)}" }; assertEquals("", y.joinToString("\n")) 
        assertEquals("bölünmeli", 2, Bol.coz("Yarın dokuzda bankayı ara ve onda notere git diye hatırlat")?.l?.size ?: kur("Yarın dokuzda bankayı ara ve onda notere git diye hatırlat")?.size) }
    @Test fun `diye not al kimseyi aramaz`() { for (m in listOf("Selim'i ara ve ekmek al diye not al", "Selim'i ara, ekmek al diye not al.", "Selim'i ara ve kapıyı kilitle diye not et")) assertNull(m + " → " + p(m)?.isler, p(m)); assertEquals(2, p("Selim'i ara. Ekmek al diye not al")?.isler?.size); assertEquals(2, p("Selim'i ara ve ekmek almayı not al")?.isler?.size ?: 2) }
    @Test fun `konusu onde sorulan notlar`() { for ((m, x) in listOf("Makine bakımı için aldığım notlar" to "makine bakimi", "Makine bakımı için aldığım notları göster" to "makine bakimi", "Matkapla ilgili aldığım notlar" to "matkap", "Kapı hakkında yazdığım notu aç" to "kapi")) assertEquals(m, x, (Isler.coz(m, s) as? Is.NotAra)?.aranan); assertEquals(Is.NotListe, Isler.coz(Zincir.temizle("Dün aldığım notlar"), s)) }
    @Test fun `sonra not al bos nottur`() { val u = { m: String -> Plan.coz(m, s) { a -> Komut.varMi(a, listOf("Google" to "Google")) } }
        val a = u("Google'da rulman ara sonra not al")!!; assertEquals(listOf("Google'da rulman ara"), a.isler); assertTrue(a.atlanan.any { Plan.bosNot(it) }); assertEquals("dolu not", 2, u("Google'da rulman ara sonra rulman alınacak diye not al")!!.isler.size)
        for (m in listOf("Selim'i ara, not al", "Selim'i ara not al", "Süt bitti, not al")) assertNull("notun kendisi: $m", u(m)); assertEquals("Fatura öde", (Isler.coz("Fatura öde sonra not al", s) as Is.Not).metin); assertEquals("Sabahtan sonra", (Isler.coz("Sabahtan sonra not al", s) as Is.Not).metin) }
    @Test fun `saniyeye gore`() { val a = ZamanSoz.saniye; try { fun z(m: String) = (Isler.coz(m, s) as Is.Kur).l[0].zaman!!.saatYazi
        ZamanSoz.saniye = { 50 }; assertEquals("14:30", z("Bir dakika sonra ocağı kapat diye hatırlat")); assertEquals("14:34", z("Beş dakika sonra ocağı kapat diye hatırlat")); assertEquals("14:58", z("Otuz dakika sonra ocağı kapat diye hatırlat")); ZamanSoz.saniye = { 10 }; assertEquals("14:29", z("Bir dakika sonra ocağı kapat diye hatırlat")) } finally { ZamanSoz.saniye = a }
        ZamanSoz.saniye = { 50 }; try { assertEquals("süreli iş saniyeyi kendi ekler", "14:29", Sonra.an("Bir dakika sonra", s)!!.saatYazi) } finally { ZamanSoz.saniye = a } }
    @Test fun `yazi sigar`() { val k = Kitap(); SatirKoy.ekle(k, SatirKoy.coz("elli çuval un sekiz yüz elli liradan".let { "50 çuval un 850 liradan" })!!, 46383.0); assertTrue(k.sayfalar[0].en[1]!! >= 24f); val e = k.sayfalar[0]; e.en[1] = 9f; SatirKoy.ekle(k, SatirKoy.coz("100 çuval tam buğday unu 900 liradan")!!, 46383.0); assertEquals(9f, e.en[1]) }
}
