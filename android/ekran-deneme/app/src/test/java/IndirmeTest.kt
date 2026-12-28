import com.bilgin.egemen.ekran.Indirme
import org.junit.Assert.*
import org.junit.Test
import java.io.File
import java.io.IOException
import java.net.HttpURLConnection
import java.net.ServerSocket
import java.net.URL
import java.security.MessageDigest

class IndirmeTest {
    private val veri = ByteArray(6_000_000) { (it * 31 + it / 257).toByte() }
    private val ozet = MessageDigest.getInstance("SHA-256").digest(veri).joinToString("") { "%02x".format(it) }
    /** [kes]: her bağlantıda en çok bu kadar bayt verip teli koparan sunucu; [aralik] yoksa hep baştan verir. */
    private inner class Sunucu(val kes: Int, val aralik: Boolean = true) : AutoCloseable {
        val s = ServerSocket(0); val istek = ArrayList<Long>(); @Volatile var giden = 0L
        init { Thread { try { while (true) s.accept().use { t ->
            var b = 0L; val r = t.getInputStream().bufferedReader(); while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) break; if (l.startsWith("Range:")) b = l.substringAfter("bytes=").substringBefore("-").toLong() }
            synchronized(istek) { istek.add(b) }; if (!aralik) b = 0
            val o = t.getOutputStream(); o.write("HTTP/1.1 ${if (b > 0) "206 Partial Content" else "200 OK"}\r\nContent-Length: ${veri.size - b}\r\nConnection: close\r\n\r\n".toByteArray())
            val k = minOf(kes.toLong(), veri.size - b).toInt(); o.write(veri, b.toInt(), k); o.flush(); giden += k
        } } catch (_: Exception) {} }.apply { isDaemon = true }.start() }
        fun ac(b: Long) = (URL("http://127.0.0.1:${s.localPort}/").openConnection() as HttpURLConnection).apply { if (b > 0) setRequestProperty("Range", "bytes=$b-") }
        override fun close() = s.close()
    }
    private fun dosya() = File.createTempFile("ind", ".yarim").apply { delete(); deleteOnExit() }
    @Test fun kopunca_kaldigi_yerden() = Sunucu(2_500_000).use { s -> val f = dosya(); Indirme.indir(s::ac, f, veri.size.toLong(), ozet, bekle = {}); assertArrayEquals(veri, f.readBytes()); assertEquals(3, s.istek.size); assertEquals("hiçbir bayt iki kez inmedi", veri.size.toLong(), s.giden) }
    @Test fun olmazsa_parca_kalir_sonra_surer() { val f = dosya()
        Sunucu(300_000).use { s -> try { Indirme.indir(s::ac, f, veri.size.toLong(), ozet, 3, {}); fail() } catch (_: IOException) {}; assertEquals(3, s.istek.size) }
        val kalan = f.length(); assertEquals(900_000, kalan); Sunucu(9_000_000).use { s -> Indirme.indir(s::ac, f, veri.size.toLong(), ozet, bekle = {}); assertEquals(listOf(kalan), s.istek) }; assertArrayEquals(veri, f.readBytes()) }
    @Test fun aralik_bilmeyen_sunucuda_bastan() = Sunucu(9_000_000, false).use { s -> val f = dosya(); f.writeBytes(ByteArray(1000) { 7 }); Indirme.indir(s::ac, f, veri.size.toLong(), ozet, bekle = {}); assertArrayEquals(veri, f.readBytes()) }
    @Test fun bozuk_dosya_silinir() = Sunucu(9_000_000).use { s -> val f = dosya(); try { Indirme.indir(s::ac, f, veri.size.toLong(), "0".repeat(64), bekle = {}); fail() } catch (_: Indirme.Bozuk) {}; assertFalse(f.exists()) }
    @Test fun inmis_dosya_yeniden_inmez() = Sunucu(9_000_000).use { s -> val f = dosya(); f.writeBytes(veri); Indirme.indir(s::ac, f, veri.size.toLong(), ozet, bekle = {}); assertEquals(0, s.istek.size) }
}
