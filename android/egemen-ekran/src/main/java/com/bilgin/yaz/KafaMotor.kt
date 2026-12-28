package com.bilgin.yaz

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import java.io.File
import java.nio.LongBuffer
import kotlin.math.exp

/**
 * 1.0.34 — Egemen'in «kafası»: kuralların tanımadığı dağınık sözden ne istendiğini bulan küçük, internetsiz model (söz telefondan çıkmaz).
 * Eğitimi ve ölçümü sistem/testler/kafa'dadır; konuyu ve zamanı [com.bilgin.soz.Anla] çıkarır. Emin değilse iş yapılmaz.
 */
class KafaMotor(yer: File) : AutoCloseable {
    private val o = OrtEnvironment.getEnvironment(); private val m = OrtSession.SessionOptions().use { it.setIntraOpNumThreads(2); it.addConfigEntry("session.intra_op.allow_spinning", "0"); o.createSession(File(yer, "kafa.onnx").path, it) }
    private val h = Heceleyici(File(yer, "kafaheceler.txt").readLines()); private val sinif = File(yer, "kafasinif.txt").readLines().filter { it.isNotEmpty() }
    /** Olası niyetler, en güçlüsü başta. */
    fun bak(s: String): List<Pair<String, Float>> { val id = h.kodla(s); val b = longArrayOf(1, id.size.toLong()); OnnxTensor.createTensor(o, LongBuffer.wrap(id), b).use { x -> OnnxTensor.createTensor(o, LongBuffer.wrap(LongArray(id.size) { 1 }), b).use { y -> m.run(mapOf("ids" to x, "maske" to y)).use { r ->
        @Suppress("UNCHECKED_CAST") val p = (r[0].value as Array<FloatArray>)[0]; val en = p.max(); val e = p.map { exp(it - en) }; val t = e.sum(); return sinif.zip(e.map { it / t }).sortedByDescending { it.second }.take(3) } } } }
    override fun close() { m.close() }
}

/** BERT sözcük parçalayıcısı (Türkçe sözlük). */
class Heceleyici(l: List<String>) {
    private val kod = HashMap<String, Long>(l.size * 2).apply { l.forEachIndexed { i, s -> put(s, i.toLong()) } }; private val yok = kod["[UNK]"] ?: 1L
    private val kucuk = l.none { it.length > 3 && it[0].isUpperCase() }      // sözlükte büyük harfli sözcük yoksa model küçük harfle çalışır
    private fun ayri(c: Char) = c.code in 33..47 || c.code in 58..64 || c.code in 91..96 || c.code in 123..126 || Character.getType(c).let { it == Character.DASH_PUNCTUATION.toInt() || it == Character.START_PUNCTUATION.toInt() || it == Character.END_PUNCTUATION.toInt() || it == Character.CONNECTOR_PUNCTUATION.toInt() || it == Character.OTHER_PUNCTUATION.toInt() || it == Character.INITIAL_QUOTE_PUNCTUATION.toInt() || it == Character.FINAL_QUOTE_PUNCTUATION.toInt() }
    fun kodla(m: String, en: Int = 48): LongArray { val s = (if (kucuk) java.text.Normalizer.normalize(m.lowercase(java.util.Locale.ROOT), java.text.Normalizer.Form.NFD).filter { Character.getType(it) != Character.NON_SPACING_MARK.toInt() } else m); val w = ArrayList<String>(); val b = StringBuilder(); fun at() { if (b.isNotEmpty()) { w.add(b.toString()); b.setLength(0) } }
        for (c in s) if (c.isWhitespace()) at() else if (ayri(c)) { at(); w.add(c.toString()) } else if (!c.isISOControl()) b.append(c); at()
        val r = ArrayList<Long>(); r.add(kod["[CLS]"]!!); for (x in w) { val p = ArrayList<Long>(); var i = 0; while (i < x.length) { var j = x.length; var k: Long? = null; while (j > i) { k = kod[(if (i > 0) "##" else "") + x.substring(i, j)]; if (k != null) break; j-- }; if (k == null) { p.clear(); p.add(yok); break }; p.add(k); i = j }; r.addAll(p) }
        return (r.take(en - 1) + kod["[SEP]"]!!).toLongArray() }
}
