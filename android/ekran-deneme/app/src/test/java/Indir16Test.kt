import com.bilgin.yaz.Indir16
import org.junit.Assert.*
import org.junit.Test
import kotlin.math.*
class Indir16Test {
    private fun cik(hiz: Int, kanal: Int, frekans: Double, parca: Int): DoubleArray { val n = hiz * 2; val x = FloatArray(n * kanal) { (0.5 * sin(2 * PI * frekans * (it / kanal) / hiz)).toFloat() }; val d = Indir16(hiz, kanal); val o = java.io.ByteArrayOutputStream(); var i = 0; while (i < x.size) { val s = minOf(x.size, i + parca * kanal); o.write(d.ver(x.copyOfRange(i, s))); i = s }; val b = o.toByteArray(); return DoubleArray(b.size / 2) { ((b[2 * it].toInt() and 255) or (b[2 * it + 1].toInt() shl 8)) / 32768.0 } }
    private fun guc(a: DoubleArray, f: Double): Double { var s = 0.0; var c = 0.0; val l = a.copyOfRange(1600, a.size - 1600); l.forEachIndexed { i, v -> s += v * sin(2 * PI * f * i / 16000); c += v * cos(2 * PI * f * i / 16000) }; return 2 * hypot(s, c) / l.size }
    @Test fun ses_bozulmadan_iner() { for ((h, k) in listOf(48000 to 1, 48000 to 2, 44100 to 2, 24000 to 1, 16000 to 1, 8000 to 1)) for (p in listOf(960, 777)) { val a = cik(h, k, 1000.0, p); assertEquals("$h $k süre", 32000.0, a.size.toDouble(), 40.0); assertEquals("$h $k $p güç", 0.5, guc(a, 1000.0), 0.03) } }
    @Test fun ust_sesler_geri_katlanmaz() { val a = cik(48000, 1, 12000.0, 960); assertTrue("${guc(a, 4000.0)}", guc(a, 4000.0) < 0.01) }
}
