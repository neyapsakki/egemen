package com.bilgin.yaz

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import java.io.File
import java.nio.LongBuffer

/**
 * Düz yazıya nokta, virgül, soru işareti ve büyük harf koyar; telefonda, internetsiz.
 * Model: punct_cap_seg_47_language (Apache-2.0, 1-800-BAD-CODE), 8 bite küçültüldü. Sözcükleri değiştirmez, yalnız işaret ve büyük harf ekler.
 */
class Noktala(yer: File) : AutoCloseable {
    companion object {
        val DOSYALAR = listOf("nokta.onnx", "noktaheceler.txt")
        private const val EN_COK = 120; private const val BAS = 1L; private const val SON = 2L; private const val YOK = 0
        private val ISARET = arrayOf("", ".", ",", "?")
        /** Cümle ortasında asla büyük yazılmayacak, model bazen büyüttüğü sözcükler. */
        internal val KUCUK = ("ben sen o biz siz onlar bu şu ve ile ama fakat ki de da mi mı mu mü bir iki üç bugün yarın dün şimdi sonra önce akşam sabah gece öğlen öğleden evet hayır tamam olur peki yani çünkü eğer belki daha çok az var yok ne nasıl neden niye kim hangi kaç " +
            "bana sana ona bize size onlara beni seni onu bizi sizi onları bunu şunu buna şuna burada orada şurada gel git al ver yap et ol dedi diye için gibi kadar hem ya veya abi abla hocam merhaba selam lütfen saat").split(" ").toSet()
        private val SORU_EKI = Regex("m[ıiuü](y?d[ıiuü].*|y[ıi]m|y[uü]m|s[ıiuü]n.*|y[ıi]z|y[uü]z|ym[ıiuü]ş.*)?")
        private val SURER = setOf("diye", "dedi", "dedim", "diyor", "diyorum", "dedik", "demiş", "der")
        fun buyut(s: String) = if (s.isEmpty()) s else when (s[0]) { 'i' -> "İ"; 'ı' -> "I"; else -> s[0].uppercase() } + s.substring(1)
    }
    private val o = OrtEnvironment.getEnvironment()
    private val m = OrtSession.SessionOptions().use { it.setIntraOpNumThreads(2); it.addConfigEntry("session.intra_op.allow_spinning", "0"); o.createSession(File(yer, "nokta.onnx").path, it) }
    private val kod = HashMap<String, Int>(); private val puan = HashMap<String, Float>(); private var uzun = 1
    init { File(yer, "noktaheceler.txt").forEachLine { val p = it.split('\t'); if (p.size == 3) { kod[p[1]] = p[0].toInt(); puan[p[1]] = p[2].toFloat(); if (p[1].length > uzun) uzun = p[1].length } } }

    /** Sözcüğü modelin hecelerine ayırır (en olası bölünme). Bilinmeyen harf tek başına «bilinmeyen» olur. */
    internal fun hecele(s: String): List<Pair<Int, String>> {
        val x = "\u2581$s"; val n = x.length; val d = FloatArray(n + 1) { -1e9f }; val g = IntArray(n + 1); d[0] = 0f
        for (i in 0 until n) { if (d[i] < -1e8f) continue
            for (j in i + 1..minOf(n, i + uzun)) { val p = puan[x.substring(i, j)] ?: continue; if (d[i] + p > d[j]) { d[j] = d[i] + p; g[j] = i } }
            if (d[i] - 30f > d[i + 1]) { d[i + 1] = d[i] - 30f; g[i + 1] = i } }
        val l = ArrayList<Pair<Int, String>>(); var j = n; while (j > 0) { val h = x.substring(g[j], j); l.add((kod[h] ?: YOK) to h); j = g[j] }
        return l.asReversed()
    }

    fun isle(metin: String): String {
        val s = metin.trim().split(Regex("\\s+")).filter { it.isNotEmpty() }; if (s.isEmpty()) return ""
        val h = s.map { hecele(it) }; val c = arrayOfNulls<String>(s.size); var b = 0
        while (b < s.size) {
            var t = 0; var e = b; while (e < s.size && (e == b || t + h[e].size <= EN_COK)) t += h[e++].size
            val y = pencere(s, h, b, e); val son = e == s.size
            // pencere yarıda kesildiyse son cümle bir sonrakinde yeniden bakılır
            var tut = e; if (!son) { tut = (e - 1 downTo b + 1).firstOrNull { y[it - 1 - b].last() in ".?" && e - it >= 3 } ?: maxOf(b + 1, e - 6) }
            for (i in b until tut) c[i] = y[i - b]; b = tut
        }
        // soru eki cümle başı olamaz («gönderir. misin»); «…mı? diye sor» sürer
        for (i in 1 until s.size) if (SORU_EKI.matches(s[i])) c[i - 1] = c[i - 1]!!.trimEnd('.', ',', '?')
        val sb = StringBuilder(); var bas = true
        for (i in s.indices) { var w = c[i]!!; if (i > 0 && bas && s[i] in SURER) bas = false; if (s[i] in KUCUK) w = s[i] + w.substring(minOf(w.length, s[i].length)); if (bas) w = buyut(w) else if (w.trimEnd('.', ',', '?').let { it != it.lowercase() && s[i] in KUCUK }) w = s[i] + w.substring(minOf(w.length, s[i].length)); if (i > 0) sb.append(' '); sb.append(w); bas = w.last() in ".?" }
        return sb.toString()
    }

    private fun pencere(s: List<String>, h: List<List<Pair<Int, String>>>, b: Int, e: Int): List<String> {
        val id = ArrayList<Long>(); id.add(BAS); for (i in b until e) h[i].forEach { id.add(it.first.toLong()) }; id.add(SON)
        OnnxTensor.createTensor(o, LongBuffer.wrap(id.toLongArray()), longArrayOf(1, id.size.toLong())).use { x -> m.run(mapOf("input_ids" to x)).use { r ->
            @Suppress("UNCHECKED_CAST") val is_ = (r.get("post_preds").get().value as Array<LongArray>)[0]; @Suppress("UNCHECKED_CAST") val bh = (r.get("cap_preds").get().value as Array<Array<BooleanArray>>)[0]
            var k = 1; return (b until e).map { i -> val w = StringBuilder(); var son = 0L
                for ((_, p) in h[i]) { p.forEachIndexed { j, ch -> if (ch != '\u2581') w.append(if (j < 16 && bh[k][j]) buyut(ch.toString()) else ch.toString()) }; son = is_[k]; k++ }
                w.append(if (son in 1..3) ISARET[son.toInt()] else "").toString() } } }
    }
    override fun close() = m.close()
}
