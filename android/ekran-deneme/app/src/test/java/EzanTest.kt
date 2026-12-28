import com.bilgin.soz.*
import org.junit.Assert.*
import org.junit.Test

/** 1.0.54: ezan vaktine göre söylenen hatırlatmalar. Yer: Ankara'nın kuzeyi (40.6, 33.61). Sözler uydurmadır. */
class EzanTest {
    private val s = An(An.gunNo(2026, 12, 28), 14 * 60 + 50)
    private fun k(m: String, a: An = s) = (Isler.coz(Zincir.temizle(Dolgu.at(Rahat.coz(Ezan.coz(m, a, 40.6, 33.61)!!.soz))), a) as Is.Kur).also { assertEquals(m, "", it.suphe) }.l.single().let { "${it.zaman!!.gun - a.gun} ${it.zaman!!.saatYazi} ${it.metin}" }
    @Test fun `vakte gore`() { for ((m, b) in listOf("Akşam ezanında haber ver bana, iftarlık alacağım" to "0 17:33 İftarlık alacağım", "Akşam ezanında hatırlat" to "0 17:33 Ezan okunuyor", "Akşam ezanından yarım saat önce çorbayı koymayı hatırlat" to "0 17:03 Çorbayı koymayı", "İkindiye on beş dakika kala haber ver" to "0 14:57 Ezana az kaldı", "Yarın öğle namazına yirmi dakika kala hatırlat" to "1 12:33 Namaza az kaldı", "Cuma namazına yarım saat kala bana haber ver" to "4 12:24 Namaza az kaldı", "Sahura uyandır" to "1 05:30 Uyanma vakti", "Yatsı ezanı okununca kapıyı kilitlemeyi hatırlat" to "0 18:59 Kapıyı kilitlemeyi", "İmsaktan on dakika önce uyandır" to "1 06:20 Uyanma vakti", "Bana ikindi namazını hatırlat" to "0 15:12 Namaz vakti")) assertEquals(m, b, k(m)) }
    @Test fun `gecmisse yarin`() = assertEquals("1 17:34 Süt al", k("Akşam ezanında süt al diye hatırlat", An(s.gun, 20 * 60)))
    @Test fun `her gun denirse soylenir`() { assertTrue(Ezan.coz("Her akşam ezanında haber ver", s, 40.6, 33.61)!!.bir); assertFalse(Ezan.coz("Akşam ezanında haber ver", s, 40.6, 33.61)!!.bir) }
    @Test fun `baska soze karismaz`() { for (m in listOf("Akşam ezanı kaçta", "İftara ne kadar var", "Akşam namazına gidiyorum diye Orhan'a mesaj at", "Yarın akşam yedide hatırlat", "İftarlık alacağımı yarın beşte hatırlat", "Cuma günü dokuzda hatırlat", "Listeye iftarlık ekle", "Sahur için un al diye not al", "Ezan sesiyle uyandır yarın yedide")) assertFalse(m, Ezan.mi(m)) }
}
