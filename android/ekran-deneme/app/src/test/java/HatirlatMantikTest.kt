import com.bilgin.egemen.ekran.HatirlatMantik as M
import com.bilgin.egemen.ekran.HatirlatMantik.Is
import org.junit.Assert.*
import org.junit.Test

class HatirlatMantikTest {
    private val s = 1_800_000_000_000L; private val dk = 60_000L
    @Test fun birlesir_tekrar_etmez_calinan_donmez() {
        val a = Is(1, "su", s + dk); val b = Is(2, "un", s + 2 * dk); val e = Is(0, "çay", s + 5 * dk, "", true); val y = Is(9, "eski sunucu kaydı", s + 9 * dk)
        assertEquals(listOf(a, b, e), M.birlestir(listOf(b, a, a), listOf(e, y), emptySet(), s)); assertEquals("çalan geri gelmez", listOf(b), M.birlestir(listOf(a, b), emptyList(), setOf(a.anahtar), s))
        assertEquals("çok eski gelmez", emptyList<Is>(), M.birlestir(listOf(Is(3, "x", s - M.ESKI_MS - 1)), emptyList(), emptySet(), s))
    }
    @Test fun zamani_gelen_ve_siradaki() {
        val l = listOf(Is(1, "a", s - dk), Is(2, "b", s + 1000), Is(3, "c", s + dk)); assertEquals(listOf(1, 2), M.zamaniGelen(l, emptySet(), s).map { it.id }); assertEquals(s + dk, M.siradaki(l, setOf(l[0].anahtar, l[1].anahtar), emptyMap(), s))
        assertEquals("basılmayan 3 dakika sonra yine çalar", s + 2 * dk, M.siradaki(listOf(Is(3, "c", s + 60 * dk)), emptySet(), mapOf("x" to (s - dk to 1)), s)); assertNull("on kez çaldıysa susar", M.siradaki(emptyList(), emptySet(), mapOf("x" to (s to 10)), s))
    }
    @Test fun bugunluk_yeter() { val gs = s + 600 * dk; val l = listOf(Is(1, "a", s + dk), Is(1, "a", s + 700 * dk), Is(2, "b", s + dk)); assertEquals(listOf(s + 700 * dk, s + dk), M.bugunYeter(l, "a", s, gs).map { it.ms }) }
    @Test fun calmasina_az_kala_liste_tazelenirse_atlanmaz() { val s = 1_800_000_000_000L; val l = listOf(Is(0, "sayaç", s + 400), Is(0, "yarın", s + 86400_000)); assertEquals(s + 400, M.siradaki(l, emptySet(), emptyMap(), s)); assertEquals("geçip çalmamış olan hemen", s + 5300, M.siradaki(l, emptySet(), emptyMap(), s + 5000)); assertEquals("çalınan yeniden çalmaz", s + 86400_000, M.siradaki(l, setOf(l[0].anahtar), emptyMap(), s + 5000)) }
}
