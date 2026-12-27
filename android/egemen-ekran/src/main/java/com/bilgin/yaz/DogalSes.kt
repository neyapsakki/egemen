package com.bilgin.yaz

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import java.io.File
import java.nio.FloatBuffer
import java.nio.LongBuffer
import java.text.Normalizer
import kotlin.math.ceil

/**
 * 1.0.39 — Doğal Türkçe ses: telefonda, internetsiz (Supertonic 3, OpenRAIL-M). Yazı → 44,1 kHz ses.
 * Dört küçük model sırayla çalışır: süre, yazı, ses taslağı (birkaç adım), dalga.
 */
class DogalSes(private val yer: File, iplik: Int = 4) : AutoCloseable {
    private val o = OrtEnvironment.getEnvironment()
    private fun ac(ad: String, n: Int) = OrtSession.SessionOptions().use { it.setIntraOpNumThreads(n); it.addConfigEntry("session.intra_op.allow_spinning", "0"); o.createSession(File(yer, ad).path, it) }
    private val sure = ac("duration_predictor.onnx", 1); private val yazi = ac("text_encoder.onnx", iplik); private val taslak = ac("vector_estimator.onnx", iplik); private val dalga = ac("vocoder.onnx", iplik)
    private val harf: IntArray = sayilar(File(yer, "unicode_indexer.json").readText()).let { l -> IntArray(l.size) { l[it].toInt() } }
    private class Kisi(val ttl: FloatArray, val dp: FloatArray); private val kisiler = HashMap<String, Kisi>(); private val zar = java.util.Random()
    private fun kisi(ad: String) = kisiler.getOrPut(ad) { val m = File(yer, "$ad.json").readText(); fun al(k: String): FloatArray { val i = m.indexOf("\"data\"", m.indexOf("\"$k\"")); var d = 0; var j = m.indexOf('[', i); val b = j; while (true) { if (m[j] == '[') d++ else if (m[j] == ']' && --d == 0) break; j++ }; return sayilar(m.substring(b, j + 1)) }; Kisi(al("style_ttl"), al("style_dp")) }
    private fun sayilar(m: String): FloatArray { val r = ArrayList<Float>(20000); var i = 0; while (i < m.length) { val c = m[i]; if (c == '-' || c.isDigit()) { var j = i + 1; while (j < m.length && (m[j].isDigit() || m[j] in ".eE+-")) j++; r.add(m.substring(i, j).toFloat()); i = j } else i++ }; return r.toFloatArray() }
    private fun f(v: FloatArray, vararg b: Long) = OnnxTensor.createTensor(o, FloatBuffer.wrap(v), b)
    /** Tek parça söyler. [adim]: 5 hızlı, 8 biraz daha düzgün. */
    fun uret(metin: String, ad: String, adim: Int = 5, hiz: Float = 1.05f, dil: String = "tr"): FloatArray {
        var m = Normalizer.normalize(metin, Normalizer.Form.NFKD).replace(Regex("[“”«»]"), "\"").replace(Regex("[‘’´`]"), "'").replace(Regex("[–—‑]"), "-").replace(Regex("[\\[\\]|/→←\\\\]"), " ").replace(Regex("\\s+"), " ").trim(); if (m.isEmpty()) return FloatArray(0); if (m.last() !in ".!?;:,'\")…") m += "."
        val id = "<$dil>$m</$dil>".map { c -> harf.getOrElse(c.code) { -1 } }.filter { it >= 0 }.map { it.toLong() }.toLongArray(); val n = id.size.toLong(); val k = kisi(ad); val kap = ArrayList<AutoCloseable>()
        fun <T : AutoCloseable> T.al(): T { kap.add(this); return this }
        try {
            val x = OnnxTensor.createTensor(o, LongBuffer.wrap(id), longArrayOf(1, n)).al(); val maske = f(FloatArray(id.size) { 1f }, 1, 1, n).al(); val ttl = f(k.ttl, 1, 50, 256).al(); val dp = f(k.dp, 1, 8, 16).al()
            val sn = (sure.run(mapOf("text_ids" to x, "style_dp" to dp, "text_mask" to maske)).al()[0] as OnnxTensor).floatBuffer.get(0) / hiz
            val g = yazi.run(mapOf("text_ids" to x, "style_ttl" to ttl, "text_mask" to maske)).al()[0] as OnnxTensor
            val ornek = (sn * HIZ).toInt(); val u = ceil(ornek / PARCA.toDouble()).toInt().coerceAtLeast(1); val lm = f(FloatArray(u) { 1f }, 1, 1, u.toLong()).al(); val top = f(floatArrayOf(adim.toFloat()), 1).al()
            var t = FloatArray(BOYUT * u) { zar.nextGaussian().toFloat() }
            for (a in 0 until adim) f(t, 1, BOYUT.toLong(), u.toLong()).use { nl -> f(floatArrayOf(a.toFloat()), 1).use { s -> taslak.run(mapOf("noisy_latent" to nl, "text_emb" to g, "style_ttl" to ttl, "text_mask" to maske, "latent_mask" to lm, "current_step" to s, "total_step" to top)).use { r -> (r[0] as OnnxTensor).floatBuffer.get(t) } } }
            return f(t, 1, BOYUT.toLong(), u.toLong()).use { l -> dalga.run(mapOf("latent" to l)).use { r -> val b = (r[0] as OnnxTensor).floatBuffer; FloatArray(minOf(ornek, b.remaining())).also { b.get(it) } } }
        } finally { kap.asReversed().forEach { try { it.close() } catch (_: Exception) {} } }
    }
    override fun close() { sure.close(); yazi.close(); taslak.close(); dalga.close() }
    companion object { const val HIZ = 44100; val DIL = setOf("tr", "en", "de", "ar", "ru", "fr", "es", "it", "nl", "bg", "el", "ro", "uk", "pt", "pl", "ja", "ko"); private const val PARCA = 512 * 6; private const val BOYUT = 24 * 6 }
}
