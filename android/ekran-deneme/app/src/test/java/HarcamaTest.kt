import com.bilgin.soz.Harcama
import org.junit.Assert.*
import org.junit.Test

/** Bankaların bildirim kalıplarına benzetilmiş uydurma örnekler. */
class HarcamaTest {
    private fun b(m: String): String { return Harcama.bul("", m)?.let { it.yer + "|" + it.tutar + if (it.yabanci) "|y" else "" } ?: "yok" }
    @Test fun tanir() { val l = listOf(
        "1234 ile biten kartınızdan 27.12.2026 10:15 tarihinde MIGROS TIC. A.S. işyerinden 245,50 TL tutarında harcama yapılmıştır. Kullanılabilir limitiniz 12.345,00 TL" to "Migros|245,50",
        "Sonu 1234 olan kartınızla BIM'den 120,00 TL'lik işlem yapıldı." to "Bim|120",
        "SOK MARKET iş yerinde 89,90 TL tutarında alışveriş yaptınız. Kalan limit: 5.000 TL" to "Sok Market|89,90",
        "Kartınızla 1.250,75 TL harcama yapıldı. İş yeri: OPET ANKARA" to "Opet Ankara|1250,75",
        "Bakiyeniz 3.200,00 TL. Kartınızla 60 TL harcama yapıldı." to "|60")
        assertEquals("", l.map { it to b(it.first) }.filter { it.first.second != it.second }.joinToString("\n") { "${it.first.first}\n  ${it.first.second} olmalı, çıkan ${it.second}" }) }
    @Test fun baskasina_dokunmaz() { for (m in listOf("Onay kodunuz: 482913. 245,50 TL harcama için kimseyle paylaşmayın.", "500 TL ve üzeri harcama yapın, 50 TL kazanın!", "Hesabınıza 1.000,00 TL geçti.", "Ekstreniz hazır. Dönem borcu 4.320,10 TL, son ödeme tarihi 05.01.2027.", "120,00 TL tutarındaki harcamanız iade edildi.", "Yetersiz bakiye: 80 TL işlem gerçekleştirilemedi.", "Akşama 200 TL getirir misin", "Yeni alışveriş kampanyası başladı, 100 TL indirim!", "245,50 TL tutarındaki işlemi onaylıyor musunuz?")) assertEquals(m, "yok", b(m)) }
    @Test fun yabanci_para() { assertTrue(b("Kartınızla 12,99 USD harcama yapıldı.").endsWith("|y")) }
}
