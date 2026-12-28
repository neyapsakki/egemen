import com.bilgin.soz.*
import org.junit.Test

/** Niyeti bilinen dağınık sözlerden iş çıkarma: kural tanımıyorsa Anla. Yalnız döker. */
class AnlaTest {
    @Test fun dok() { val s = An.coz("2026-12-27 10:00"); val d = java.io.File("/tmp/anla.txt"); d.writeText(""); val u = listOf("WhatsApp", "YouTube", "Instagram", "Kamera", "Galeri")
        for (f in listOf("sozler.txt", "yeni.txt")) { var p = java.io.File("").absoluteFile; while (!java.io.File(p, "sistem/testler/kafa").exists()) p = p.parentFile ?: return
            for (x in java.io.File(p, "sistem/testler/kafa/$f").readLines().filter { "|" in it }) { val (m, ad) = x.split("|"); val r = try { Anla.isle(ad, m, s, u) } catch (e: Exception) { d.appendText("HATA $e\n"); null }; d.appendText("$ad | $m | ${r?.i ?: ""}${r?.z ?: ""}${r?.k ?: ""} ${r?.sor ?: "-"}\n") } } }
}
