import com.bilgin.defter.Kalem
import org.junit.Assert.assertEquals
import org.junit.Test

class KalemTest {
    private fun k(m: String) = Kalem.ayir(m).joinToString(" | ")
    @Test fun ayirir() { for ((m, b) in listOf("iki ekmek bir süt yarım kilo peynir" to "iki ekmek | bir süt | yarım kilo peynir", "süt ekmek yumurta" to "süt | ekmek | yumurta", "domates biber ve soğan" to "domates | biber | soğan", "deterjan ile sünger" to "deterjan | sünger", "peçeteyle deterjan" to "peçete | deterjan", "diş macunu tuvalet kağıdı süt" to "diş macunu | tuvalet kağıdı | süt", "on beş yumurta iki kilo un" to "on beş yumurta | iki kilo un", "süt, ekmek, yumurta" to "süt | ekmek | yumurta", "2 kg un 1 paket maya" to "2 kg un | 1 paket maya", "çadır fener ip" to "çadır | fener | ip")) assertEquals(m, b, k(m)) }
    @Test fun bolmez() { for (m in listOf("diş macunu", "kedi maması", "beyaz peynir", "boyacıyı ara", "elektrikçiye parasını öde", "iki kilo domates", "arka kapının kilidi", "küçük boy tencere", "bir şey")) assertEquals(m, k(m)) }
    private val l = listOf("Süt" to false, "İki ekmek" to false, "Diş macunu" to false, "Yumurta" to true)
    @Test fun alinan() { assertEquals(listOf(0), Kalem.alinan("Sütü aldım.", l)); assertEquals(listOf(1, 0), Kalem.alinan("ekmekle sütü aldım", l)); assertEquals(listOf(2), Kalem.alinan("diş macununu aldık", l)); assertEquals(listOf(0, 1), Kalem.alinan("süt ve ekmek tamam", l)); for (m in listOf("peyniri aldım", "sütü ve peyniri aldım", "yumurtayı aldım", "randevu aldım", "nefes aldım", "süt aldın mı")) assertEquals(m, emptyList<Int>(), Kalem.alinan(m, l)) }
    private fun i(m: String) = com.bilgin.soz.Isler.coz(m, com.bilgin.soz.An.coz("2026-12-28 10:00"))
    @Test fun listeler() { assertEquals(com.bilgin.soz.Is.ListeOku(""), i("listemi oku")); assertEquals(com.bilgin.soz.Is.ListeOku(""), i("listede ne kaldı")); assertEquals(com.bilgin.soz.Is.ListeOku("Alışveriş listesi"), i("alışveriş listesinde ne var")); assertEquals(com.bilgin.soz.Is.ListeAc("Kamp listesi", ""), i("yeni liste aç adı kamp olsun")); assertEquals(com.bilgin.soz.Is.ListeAc("Kamp listesi", "çadır fener su"), i("kamp listesi oluştur çadır fener su")); assertEquals(com.bilgin.soz.Is.NotaEkle("\u0001son", "parası ödendi"), i("son notuma ekle parası ödendi")) }
    @Test fun adi_yalniz_liste_olan_not_da_listedir() { val m = com.bilgin.defter.Metin.ekParagraflar("Liste", "iki ekmek bir süt", ""); assertEquals(listOf("İki ekmek", "Bir süt"), m.map { it.metin }); assertEquals("todo", m[0].bicim); assertEquals("p", com.bilgin.defter.Metin.ekParagraflar("Listelenen fikirler", "süt ekmek", "")[0].bicim) }
}
