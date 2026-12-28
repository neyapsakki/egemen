package com.bilgin.yaz

import java.io.File
import java.io.RandomAccessFile
import java.nio.ByteOrder
import java.nio.MappedByteBuffer
import java.nio.channels.FileChannel

/**
 * 1.0.50 — Dil bilgisi dosyasını (KenLM, sıkıştırılmamış «trie») okur: verilen birkaç heceden sonra hangi hecenin geleceğinin olasılığı. Dosya belleğe alınmaz, diskten
 * eşlenir; telefon belleği daralınca kendiliğinden bırakır. Biçim: başlık, sözcük özetleri (sıralı), tekli tablo, sonra her uzunluk için bit bit dizilmiş tablo.
 */
class KenLm(f: File, heceSayisi: Int) : AutoCloseable {
    private val ra = RandomAccessFile(f, "r"); private val b: MappedByteBuffer = ra.channel.map(FileChannel.MapMode.READ_ONLY, 0, ra.length()).also { it.order(ByteOrder.LITTLE_ENDIAN) }
    private val n = b.get(88).toInt(); private val say = LongArray(n) { b.getLong(108 + 8 * it) }; private val sozluk: Int; private val sozN: Int; private val tek: Int
    private class Kat(val yer: Long, val wb: Int, val nb: Int, val tot: Int); private val kat = arrayOfNulls<Kat>(n + 1)
    private val id: IntArray; val bas: Int; val son: Int
    init {
        require(n in 3..6 && b.getInt(96) == 2) { "dil dosyası beklenen biçimde değil" }
        var o = (108L + 8 * n + 7) / 8 * 8; sozN = b.getLong(o.toInt()).toInt(); sozluk = o.toInt() + 8; o += 8 + 8 * say[0]; tek = o.toInt(); o += (say[0] + 2) * 16; val wb = bit(say[0])
        for (k in 2..n) { val nb = if (k < n) bit(say[k]) else 0; val t = wb + if (k < n) 63 + nb else 31; kat[k] = Kat(o, wb, nb, t); o += ((1 + say[k - 1]) * t + 7) / 8 + 8 }
        require(o <= b.limit()) { "dil dosyası eksik" }
        id = IntArray(heceSayisi) { bul(String(Character.toChars(it + 100))) }; bas = bul("<s>"); son = bul("</s>") }
    private fun bit(x: Long) = 64 - java.lang.Long.numberOfLeadingZeros(x)
    private fun bul(s: String): Int { val h = ozet(s.toByteArray(Charsets.UTF_8)); var a = 0; var z = sozN; while (a < z) { val m = (a + z) ushr 1; val c = java.lang.Long.compareUnsigned(b.getLong(sozluk + 8 * m), h); if (c == 0) return m + 1; if (c < 0) a = m + 1 else z = m }; return 0 }
    private fun oku(yer: Long, bt: Long, n: Int): Long { val v = b.getLong((yer + (bt ushr 3)).toInt()); return (v ushr (bt and 7).toInt()) and ((1L shl n) - 1) }

    /** Son en çok beş hece ve geri çekilme payları. */
    class Hal(@JvmField val n: Int, @JvmField val h: IntArray, @JvmField val g: FloatArray)
    fun ilk() = Hal(1, intArrayOf(bas), floatArrayOf(b.getFloat(tek + 16 * bas + 4)))
    @JvmField var yeni: Hal? = null
    /** [hece]'nin (−1: cümle sonu) [d]'den sonra gelme olasılığı, log10. Yeni hâl [yeni]'ye konur. */
    fun puan(d: Hal, hece: Int): Float { val w = if (hece < 0) son else id[hece]; var p = b.getFloat(tek + 16 * w); var a = b.getLong(tek + 16 * w + 8); var z = b.getLong(tek + 16 * w + 24); var es = 0
        val th = IntArray(n - 1); val tg = FloatArray(n - 1); th[0] = w; tg[0] = b.getFloat(tek + 16 * w + 4); var tn = 1
        for (j in 0 until d.n) { val k = kat[j + 2] ?: break; var x = a; var y = z; var at = -1L; while (x < y) { val m = (x + y) ushr 1; val q = oku(k.yer, m * k.tot, k.wb).toInt(); if (q == d.h[j]) { at = m; break }; if (q < d.h[j]) x = m + 1 else y = m }; if (at < 0) break
            val bt = at * k.tot + k.wb; p = java.lang.Float.intBitsToFloat((oku(k.yer, bt, 31).toInt()) or Int.MIN_VALUE); es = j + 1; if (j + 2 == n) break
            val g = java.lang.Float.intBitsToFloat(oku(k.yer, bt + 31, 32).toInt()); a = oku(k.yer, bt + 63, k.nb); z = oku(k.yer, bt + 63 + k.tot, k.nb); if (tn < n - 1) { th[tn] = d.h[j]; tg[tn] = g; tn++ } }
        for (j in es until d.n) p += d.g[j]
        yeni = Hal(tn, th, tg); return p }
    override fun close() { try { ra.close() } catch (_: Exception) {} }
    companion object {
        /** MurmurHash64A, tohum 0. */
        fun ozet(s: ByteArray): Long { val m = -0x395b586ca42e166bL; var h = s.size * m; var i = 0; while (i + 8 <= s.size) { var k = 0L; for (j in 7 downTo 0) k = (k shl 8) or (s[i + j].toLong() and 255); k *= m; k = k xor (k ushr 47); k *= m; h = h xor k; h *= m; i += 8 }
            val r = s.size - i; if (r > 0) { for (j in r - 1 downTo 0) h = h xor ((s[i + j].toLong() and 255) shl (8 * j)); h *= m }; h = h xor (h ushr 47); h *= m; return h xor (h ushr 47) } }
}
