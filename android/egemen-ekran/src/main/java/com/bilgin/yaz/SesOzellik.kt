package com.bilgin.yaz

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.ln
import kotlin.math.pow

/**
 * Sesin yazıya çevrilmeden önceki hâli: 25 ms'lik pencereler, 10 ms adım, 80 kanal (Kaldi «fbank» düzeni; model böyle eğitilmiş).
 * Ses geldikçe hesaplar. Android'e bağımlı değildir; doğruluğu sherpa-onnx ile karşılaştırılarak denenir.
 */
class SesOzellik {
    companion object {
        const val KANAL = 80; private const val PEN = 400; private const val ADIM = 160; private const val N = 512
        private fun mel(f: Double) = 1127.0 * ln(1.0 + f / 700.0)
        private val PENCERE = DoubleArray(PEN) { (0.5 - 0.5 * cos(2 * PI * it / (PEN - 1))).pow(0.85) }
        private val BAS = IntArray(KANAL); private val AG = Array(KANAL) { FloatArray(0) }
        private val COS = DoubleArray(N / 2) { cos(2 * PI * it / N) }; private val SIN = DoubleArray(N / 2) { -kotlin.math.sin(2 * PI * it / N) }
        init {
            val a = mel(20.0); val b = mel(7600.0); val d = (b - a) / (KANAL + 1)
            for (k in 0 until KANAL) {
                val sol = a + k * d; val orta = sol + d; val sag = orta + d; val l = ArrayList<Float>(); var ilk = -1
                for (i in 0 until N / 2) { val m = mel(16000.0 / N * i); if (m > sol && m < sag) { if (ilk < 0) ilk = i; l.add((if (m <= orta) (m - sol) / d else (sag - m) / d).toFloat()) } }
                BAS[k] = maxOf(ilk, 0); AG[k] = l.toFloatArray()
            }
        }
    }

    private var ses = FloatArray(16000 * 20); var ornek = 0; private set
    private var oz = FloatArray(KANAL * 2000); var kare = 0; private set
    private var bitti = false
    private val re = DoubleArray(N); private val im = DoubleArray(N)

    /** 16 bit, tek kanal, 16 kHz. */
    fun ekle(pcm: ByteArray) {
        val n = pcm.size / 2; yer(n)
        for (i in 0 until n) ses[ornek + i] = ((pcm[2 * i].toInt() and 255) or (pcm[2 * i + 1].toInt() shl 8)) / 32768f
        ornek += n; hesapla()
    }
    fun ekle(x: FloatArray) { yer(x.size); x.copyInto(ses, ornek); ornek += x.size; hesapla() }
    private fun yer(n: Int) { if (ornek + n > ses.size) ses = ses.copyOf(maxOf(ses.size * 2, ornek + n)) }
    fun bitir() { bitti = true; hesapla() }

    /** [i]. karenin 80 değeri [hedef]e yazılır; kare yoksa false. */
    fun oku(i: Int, hedef: FloatArray, yer: Int): Boolean { if (i >= kare) return false; System.arraycopy(oz, i * KANAL, hedef, yer, KANAL); return true }

    /** [bas]–[son] arası karelerin ses gücü en düşük olanı (uzun konuşma sessiz yerden bölünür). */
    fun enSessiz(bas: Int, son: Int): Int {
        var en = bas; var enD = Float.MAX_VALUE
        for (i in bas until minOf(son, kare)) { var t = 0f; for (j in maxOf(0, i - 8)..minOf(kare - 1, i + 8)) for (k in 0 until KANAL step 4) t += oz[j * KANAL + k]; if (t < enD) { enD = t; en = i } }
        return en
    }

    private fun hesapla() {
        val hepsi = (ornek + ADIM / 2) / ADIM
        while (kare < hepsi) {
            val b = kare * ADIM + ADIM / 2 - PEN / 2
            if (!bitti && b + PEN > ornek) return
            pencere(b); kare++
        }
    }

    private fun pencere(b: Int) {
        var ort = 0.0
        for (i in 0 until PEN) { var j = b + i; while (j < 0 || j >= ornek) j = if (j < 0) -j - 1 else 2 * ornek - 1 - j; re[i] = ses[j].toDouble(); ort += re[i] }
        ort /= PEN
        for (i in 0 until PEN) re[i] -= ort
        for (i in PEN - 1 downTo 1) re[i] -= 0.97 * re[i - 1]
        re[0] -= 0.97 * re[0]
        for (i in 0 until PEN) re[i] *= PENCERE[i]
        for (i in PEN until N) re[i] = 0.0
        im.fill(0.0); fft()
        if ((kare + 1) * KANAL > oz.size) oz = oz.copyOf(oz.size * 2)
        for (k in 0 until KANAL) { var t = 0.0; val g = AG[k]; val s = BAS[k]; for (i in g.indices) t += g[i] * (re[s + i] * re[s + i] + im[s + i] * im[s + i]); oz[kare * KANAL + k] = ln(maxOf(t, 1.1920928955078125e-07)).toFloat() }
    }

    private fun fft() {
        var j = 0
        for (i in 1 until N) { var bit = N shr 1; while (j and bit != 0) { j = j xor bit; bit = bit shr 1 }; j = j xor bit; if (i < j) { val t = re[i]; re[i] = re[j]; re[j] = t } }
        var u = 2
        while (u <= N) {
            val y = u / 2; val ad = N / u; var i = 0
            while (i < N) { for (k in 0 until y) { val c = COS[k * ad]; val s = SIN[k * ad]; val p = i + k; val q = p + y; val xr = re[q] * c - im[q] * s; val xi = re[q] * s + im[q] * c; re[q] = re[p] - xr; im[q] = im[p] - xi; re[p] += xr; im[p] += xi }; i += u }
            u = u shl 1
        }
    }
}
