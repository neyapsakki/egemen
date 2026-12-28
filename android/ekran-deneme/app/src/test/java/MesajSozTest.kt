import com.bilgin.egemen.ekran.Komut
import com.bilgin.soz.*
import org.junit.Assert.assertEquals
import org.junit.Test

/** Mesajı kime ve ne diye yazacağı, konuşur gibi söylenince de doğru çıkmalı. */
class MesajSozTest {
    private val s = An.coz("2026-12-28 10:00"); private val u = listOf("WhatsApp", "YouTube", "Spotify").map { it to it }
    private fun ne(m: String): String { val t = Zincir.temizle(m); val i = Isler.coz(t, s); if (i == null || i is Is.Mesaj) (Uygulamada.coz(m) { Komut.varMi(it, u) } ?: if (Komut.arama(t) == null) Zincir.coz(m, s) { Komut.varMi(it, u) } else null)?.let { l -> if (l.none { it is Zincir.Adim.Bilinmez }) return l.joinToString { when (it) { is Zincir.Adim.Sohbet -> "sohbet " + it.kim + (if (it.arama) " arama" else ""); is Zincir.Adim.Yap -> (it.i as? Is.Mesaj)?.let { x -> x.kime + ": " + x.metin } ?: "$it"; is Zincir.Adim.Adres -> it.uri.substringAfter("destination="); else -> "$it" } } }
        return when (i) { is Is.Mesaj -> i.kime + ": " + i.metin; is Is.Numara -> "numara " + i.kim; is Is.Ses -> "ses ${i.yon} ${i.yuzde}"; null -> (Komut.coz(t) as? Komut.KisiAra)?.let { "ara " + it.ad } ?: "yok"; else -> "$i" } }
    @Test fun mesaj() { val h = listOf("Orhan'a mesaj at yarın gelemiyorum de" to "Orhan: Yarın gelemiyorum", "Orhan'a yaz bakalım nerede kaldın" to "Orhan: Nerede kaldın", "Orhan'a WhatsApp'tan geç kalacağım yaz" to "Orhan: Geç kalacağım", "Orhan'a geliyorum de" to "Orhan: Geliyorum", "Orhan'a söyle ekmek alsın" to "Orhan: Ekmek alsın", "anneme iyi geceler yaz" to "annem: İyi geceler", "babama söyle yarın geleceğim" to "babam: Yarın geleceğim", "Orhan'a mesaj at" to "sohbet Orhan",
        "Orhan'ı WhatsApp'tan ara" to "sohbet Orhan arama", "Orhan'ı hoparlörden ara" to "ara orhan'i", "Orhan'ın numarası ne" to "numara Orhan", "ses seviyesini yüzde elli yap" to "ses 2 50", "eve git yol tarifi" to "Ev", "yarın sekizde dişçiyi hatırlat" to "Kur(l=[Hatirlatma(zaman=2026-12-29 08:00, metin=Dişçi, tekrar=null, alarm=false)], suphe=)")
        assertEquals("", h.map { it to ne(it.first) }.filter { it.first.second != it.second }.joinToString("\n") { "${it.first.first}\n   ${it.first.second} olmalı, çıkan ${it.second}" }) }
}
