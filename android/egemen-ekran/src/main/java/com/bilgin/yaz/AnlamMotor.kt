package com.bilgin.yaz

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import java.io.File
import java.nio.LongBuffer
import kotlin.math.sqrt

/** 1.0.39 — Yazının anlamını 768 sayıya çevirir (EmbeddingGemma 300M, 4 bit). Yazı telefondan çıkmaz. */
class AnlamMotor(yer: File, iplik: Int = 4) : AutoCloseable {
    private val h = GemmaHece(File(yer, "anlamheceler.txt")); private val o = OrtEnvironment.getEnvironment()
    private val m = OrtSession.SessionOptions().use { it.setIntraOpNumThreads(iplik); it.addConfigEntry("session.intra_op.allow_spinning", "0"); o.createSession(File(yer, "model_q4.onnx").path, it) }
    fun not(baslik: String, metin: String) = bak("title: ${baslik.ifBlank { "none" }} | text: $metin")
    fun soru(s: String) = bak("task: search result | query: $s")
    private fun bak(s: String): FloatArray { val id = h.kodla(s); val b = longArrayOf(1, id.size.toLong()); OnnxTensor.createTensor(o, LongBuffer.wrap(id), b).use { x -> OnnxTensor.createTensor(o, LongBuffer.wrap(LongArray(id.size) { 1 }), b).use { y -> m.run(mapOf("input_ids" to x, "attention_mask" to y), setOf("sentence_embedding")).use { r -> val v = FloatArray(768); (r[0] as OnnxTensor).floatBuffer.get(v); var t = 0f; for (q in v) t += q * q; t = sqrt(t); for (i in v.indices) v[i] /= t; return v } } } }
    override fun close() = m.close()
}

/** Gemma heceleyicisi: en küçük numaralı birleşim önce yapılır; bilinmeyen harf baytlarına ayrılır. */
class GemmaHece(f: File) {
    private val no = HashMap<String, Int>(400_000); private val sakla = HashMap<String, LongArray>()
    init { var i = 0; f.bufferedReader().useLines { l -> for (x in l) no[if ('\\' in x) coz(x) else x] = i++ }; check(i == 262144) { "heceler eksik: $i" } }
    private fun coz(x: String): String { val b = StringBuilder(); var i = 0; while (i < x.length) { if (x[i] == '\\' && i + 1 < x.length) { when (x[i + 1]) { 'n' -> b.append('\n'); 'r' -> b.append('\r'); 't' -> b.append('\t'); 'v' -> b.append('\u000b'); 'f' -> b.append('\u000c'); 'u' -> { b.append(x.substring(i + 2, i + 6).toInt(16).toChar()); i += 4 }; else -> b.append(x[i + 1]) }; i += 2 } else b.append(x[i++]) }; return b.toString() }
    fun kodla(s: String, en: Int = 512): LongArray { val r = ArrayList<Long>(); r.add(2); val t = s.replace(' ', '▁'); var b = 0; for (i in 1..t.length) if (i == t.length || t[i] == '▁' && t[i - 1] != '▁') { for (x in parca(t.substring(b, i))) r.add(x); b = i; if (r.size >= en) break }; val l = r.take(en - 1).toMutableList(); l.add(1); return l.toLongArray() }
    private fun parca(w: String): LongArray { sakla[w]?.let { return it }; val p = ArrayList<String>(); var i = 0; while (i < w.length) { val c = w.codePointAt(i); val k = Character.charCount(c); val x = w.substring(i, i + k); if (x in no) p.add(x) else for (y in x.toByteArray()) p.add("<0x%02X>".format(y.toInt() and 255)); i += k }
        while (p.size > 1) { var en = Int.MAX_VALUE; var j = -1; for (q in 0 until p.size - 1) { val n = no[p[q] + p[q + 1]] ?: continue; if (n < en) { en = n; j = q } }; if (j < 0) break; p[j] = p[j] + p[j + 1]; p.removeAt(j + 1) }
        val r = LongArray(p.size) { (no[p[it]] ?: 3).toLong() }; if (sakla.size < 20_000) sakla[w] = r; return r }
}
