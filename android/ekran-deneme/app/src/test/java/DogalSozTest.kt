import com.bilgin.egemen.ekran.Komut
import com.bilgin.soz.*
import org.junit.Test

/** Gündelik, dağınık sözler: telefonun kendi başına ne anladığı. Yalnız döker; doğrusu elle karşılaştırılır. */
class DogalSozTest {
    private val u = listOf("Claude", "WhatsApp", "YouTube", "Spotify", "Trendyol", "Ayarlar", "Chrome", "Haritalar", "Kamera", "Instagram", "Gmail", "Hesap Makinesi", "Galeri").map { it to it }
    private fun ne(m: String): String { val s = An.coz("2026-12-28 10:00") ?: An.simdi()
        Uygulamada.coz(m) { Komut.varMi(it, u) }?.let { return "U " + it }
        if (Komut.arama(Zincir.temizle(m)) == null) Zincir.coz(m, s) { Komut.varMi(it, u) }?.let { return "Z " + it }
        Isler.coz(Zincir.temizle(m), s)?.let { return "İ " + it }; return "K " + Komut.coz(Zincir.temizle(m)) }
    @Test fun dok() { val d = java.io.File("/tmp/dogal.txt"); val g = java.io.File("/tmp/dogal-giris.txt"); if (!g.exists()) return; d.writeText(g.readLines().filter { it.isNotBlank() }.joinToString("\n") { x -> x + "\n      " + try { ne(x) } catch (e: Exception) { "HATA $e" } }) }
}
