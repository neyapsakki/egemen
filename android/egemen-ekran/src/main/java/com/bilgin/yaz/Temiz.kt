package com.bilgin.yaz

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import java.nio.FloatBuffer
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.log10
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * 1.0.39 — Gürültü ayıklama (GTCRN, MIT). Ölçüldü: temizlenmiş sesi yazıya dökmek yanlışı ARTIRIYOR, o yüzden yazıya ham ses gider;
 * bu yalnız gürültüde sözün bittiğini anlamak için konuşmanın yüksekliğini verir (makine gürültüsünde erken kesme 30'da 20'den 11'e indi).
 */
class Temiz(model: ByteArray) : AutoCloseable {
    private val o = OrtEnvironment.getEnvironment(); private val m = OrtSession.SessionOptions().use { it.setIntraOpNumThreads(1); it.setInterOpNumThreads(1); it.addConfigEntry("session.intra_op.allow_spinning", "0"); o.createSession(model, it) }
    private val pen = FloatArray(N) { sqrt(.5 - .5 * cos(2 * PI * it / N)).toFloat() }; private val tut = FloatArray(N); private val yeni = FloatArray(HOP); private var dolu = 0; private val re = FloatArray(N); private val im = FloatArray(N)
    private var a = FloatArray(2 * 16 * 16 * 33); private var b = FloatArray(2 * 3 * 16); private var c = FloatArray(2 * 33 * 16)
    /** Yeni ses konuldu: ayıklanmış sesin yüksekliği (dB). Bir adımlık ses birikmediyse null. */
    fun besle(s: ShortArray, n: Int): Float? { var top = 0.0; var kac = 0; for (i in 0 until n) { yeni[dolu++] = s[i] / 32768f; if (dolu == HOP) { dolu = 0; System.arraycopy(tut, HOP, tut, 0, N - HOP); System.arraycopy(yeni, 0, tut, N - HOP, HOP); top += adim(); kac++ } }; return if (kac == 0) null else (10 * log10(top / kac + 1e-12)).toFloat() }
    private fun adim(): Double { for (i in 0 until N) { re[i] = tut[i] * pen[i]; im[i] = 0f }; fft(); val x = FloatBuffer.allocate(514); for (k in 0..256) { x.put(re[k]); x.put(im[k]) }; x.rewind(); var e = 0.0
        OnnxTensor.createTensor(o, x, longArrayOf(1, 257, 1, 2)).use { t -> OnnxTensor.createTensor(o, FloatBuffer.wrap(a), longArrayOf(2, 1, 16, 16, 33)).use { ta -> OnnxTensor.createTensor(o, FloatBuffer.wrap(b), longArrayOf(2, 3, 1, 1, 16)).use { tb -> OnnxTensor.createTensor(o, FloatBuffer.wrap(c), longArrayOf(2, 1, 33, 16)).use { tc ->
            m.run(mapOf("mix" to t, "conv_cache" to ta, "tra_cache" to tb, "inter_cache" to tc)).use { r -> val y = (r[0] as OnnxTensor).floatBuffer; for (k in 0..256) { val p = y.get(2 * k).toDouble(); val q = y.get(2 * k + 1).toDouble(); e += (p * p + q * q) * if (k == 0 || k == 256) 1 else 2 }
                a = FloatArray(a.size).also { (r[1] as OnnxTensor).floatBuffer.get(it) }; b = FloatArray(b.size).also { (r[2] as OnnxTensor).floatBuffer.get(it) }; c = FloatArray(c.size).also { (r[3] as OnnxTensor).floatBuffer.get(it) } } } } } }
        return e / (N.toDouble() * N) / .5 }
    private fun fft() { var j = 0; for (i in 1 until N) { var bit = N shr 1; while (j and bit != 0) { j = j xor bit; bit = bit shr 1 }; j = j xor bit; if (i < j) { val t = re[i]; re[i] = re[j]; re[j] = t } }
        var u = 2; while (u <= N) { val y = u / 2; val ad = N / u; var i = 0; while (i < N) { for (k in 0 until y) { val co = COS[k * ad]; val si = SIN[k * ad]; val p = i + k; val q = p + y; val xr = re[q] * co - im[q] * si; val xi = re[q] * si + im[q] * co; re[q] = re[p] - xr; im[q] = im[p] - xi; re[p] += xr; im[p] += xi }; i += u }; u = u shl 1 } }
    override fun close() = m.close()
    companion object { private const val N = 512; private const val HOP = 256; private val COS = FloatArray(N / 2) { cos(2 * PI * it / N).toFloat() }; private val SIN = FloatArray(N / 2) { -sin(2 * PI * it / N).toFloat() } }
}
