package com.bilgin.yaz

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import ai.onnxruntime.TensorInfo
import java.io.File
import java.nio.FloatBuffer
import java.nio.LongBuffer
import kotlin.math.exp
import kotlin.math.ln

/**
 * Telefonun içinde, internetsiz konuşma tanıma. Model: zipformer-asr-turkish-v1 (Apache-2.0, oayk / Turkish AI), yalnız Türkçe.
 * İki geçiş: konuşurken canlı yazı ([Canli]); bitince sesin tamamına yeniden bakan daha doğru geçiş ([tamMetin]).
 * Android'e bağımlı değildir; aynı kod bilgisayarda gerçek kayıtlarla denenir.
 */
class SesTanima(yer: File, cekirdek: Int = 2) : AutoCloseable {
    companion object {
        val DOSYALAR = listOf("canli.onnx", "tam.onnx", "cozucu.onnx", "birlestirici.onnx", "dil.onnx", "heceler.txt")
        private const val PENCERE = 77; private const val ATLA = 64; private const val BOS = 0; private const val BILINMEYEN = 2
        private const val K = SesOzellik.KANAL
        /** Tam geçişte bir seferde bakılan en uzun ses (kare = 10 ms). */
        private const val PARCA = 2600; private const val PARCA_EN_AZ = 1700
        private const val ISIN = 6
    }
    private val o = OrtEnvironment.getEnvironment()
    private fun ac(f: File, n: Int): OrtSession = OrtSession.SessionOptions().use { s -> s.setIntraOpNumThreads(n); s.setInterOpNumThreads(1); s.setOptimizationLevel(OrtSession.SessionOptions.OptLevel.ALL_OPT); s.addConfigEntry("session.intra_op.allow_spinning", "0"); o.createSession(f.path, s) }
    /** Dil modelinin ve iç dilin ağırlığı ses modeliyle birlikte gelir (ayar.txt: «0.3 -0.1»); dosya yoksa ilk modelinki. */
    private val agir = try { File(yer, "ayar.txt").readText().trim().split(Regex("\\s+")).map { it.toFloat() } } catch (_: Exception) { emptyList() }
    private val DIL = agir.getOrElse(0) { 0.45f }; private val IC = agir.getOrElse(1) { -0.2f }
    private var canliAcik = false; private val canliM by lazy { ac(File(yer, "canli.onnx"), cekirdek).also { canliAcik = true } }      // ikinci kulakta canlı dosya yoktur
    private var tamAcik = false
    private val tamM by lazy { ac(File(yer, "tam.onnx"), cekirdek).also { tamAcik = true } }
    private val coz = ac(File(yer, "cozucu.onnx"), 1); private val bir = ac(File(yer, "birlestirici.onnx"), 1)
    private val dil by lazy { ac(File(yer, "dil.onnx"), 1) }; private var dilAcik = false; private val dilVar = File(yer, "dil.onnx").exists()      // ikinci kulak dil modelsiz çalışır
    private val hece: Array<String>
    init { val l = File(yer, "heceler.txt").readLines().filter { it.isNotBlank() }; hece = Array(l.size) { "" }; l.forEach { val i = it.lastIndexOf(' '); hece[it.substring(i + 1).trim().toInt()] = it.substring(0, i) } }
    private val V = hece.size

    private fun f(a: FloatArray, vararg b: Long) = OnnxTensor.createTensor(o, FloatBuffer.wrap(a), b)
    private fun l(a: LongArray, vararg b: Long) = OnnxTensor.createTensor(o, LongBuffer.wrap(a), b)
    private fun al(t: Any): FloatArray { val b = (t as OnnxTensor).floatBuffer; return FloatArray(b.remaining()).also { b.get(it) } }
    private fun cozucu(h: List<IntArray>): FloatArray { val y = LongArray(h.size * 2) { h[it / 2][h[it / 2].size - 2 + it % 2].toLong() }; l(y, h.size.toLong(), 2).use { t -> coz.run(mapOf("y" to t)).use { return al(it[0]) } } }
    private fun birlestir(e: FloatArray, d: FloatArray, n: Int): FloatArray { val b = (d.size / n).toLong(); f(e, n.toLong(), b).use { x -> f(d, n.toLong(), b).use { y -> bir.run(mapOf("encoder_out" to x, "decoder_out" to y)).use { return al(it[0]) } } } }
    private fun yazi(h: IntArray): String { val s = StringBuilder(); for (i in 2 until h.size) s.append(hece[h[i]]); return s.toString().replace('\u2581', ' ').trim().replace(Regex(" +"), " ") }

    /** Hızlı çözüm: her karede en olası hece. Durumu dışarıda tutulur ki canlı yazıda kaldığı yerden sürsün. */
    private inner class Hizli { var h = intArrayOf(-1, BOS); private var d = cozucu(listOf(h)); private val b = d.size
        fun isle(e: FloatArray) { for (t in 0 until e.size / b) { val y = birlestir(e.copyOfRange(t * b, (t + 1) * b), d, 1); var en = 0; for (i in 1 until V) if (y[i] > y[en]) en = i; if (en != BOS && en != BILINMEYEN) { h += en; d = cozucu(listOf(h)) } } }
    }

    /** Konuşurken yazı. [ses] her çağrıda o ana kadarki yazıyı verir. */
    inner class Canli : AutoCloseable {
        val oz = SesOzellik(); private var yer = 0; private val c = Hizli(); private var durum: Map<String, OnnxTensor> = ilk(); private var eski: OrtSession.Result? = null; private val x = FloatArray(PENCERE * K); private var dolgu = false
        private fun ilk() = canliM.inputInfo.filterKeys { it != "x" }.mapValues { (_, v) -> val t = v.info as TensorInfo; val b = t.shape.map { if (it < 0) 1L else it }.toLongArray(); val n = b.fold(1L) { p, q -> p * q }.toInt(); if (t.type == ai.onnxruntime.OnnxJavaType.INT64) l(LongArray(n), *b) else f(FloatArray(n), *b) }
        fun ses(pcm: ByteArray): String { oz.ekle(pcm); yuru(oz.kare); return metin }
        fun bitir(): String { if (!dolgu) { dolgu = true; oz.bitir(); yuru(oz.kare + 100) }; return metin }      // sonda 1 sn sessizlik varmış gibi: son sözcük kesilmesin
        val metin get() = yazi(c.h)
        private fun yuru(son: Int) {
            while (yer + PENCERE <= son) {
                for (i in 0 until PENCERE) if (!oz.oku(yer + i, x, i * K)) x.fill(-15.942385f, i * K, (i + 1) * K)
                f(x, 1, PENCERE.toLong(), K.toLong()).use { t ->
                    val r = canliM.run(durum + ("x" to t)); c.isle(al(r[0]))
                    if (eski == null) durum.values.forEach { it.close() } else eski!!.close()
                    eski = r; durum = durum.keys.associateWith { r.get("new_$it").get() as OnnxTensor }
                }
                yer += ATLA
            }
        }
        override fun close() { if (eski != null) eski!!.close() else durum.values.forEach { it.close() } }
    }
    fun canli() = Canli()

    /** Sesin tamamına bakan geçiş. [oz] canlı geçişte hesaplanmış olandır, yeniden hesaplanmaz. [dur] true olursa yarıda bırakılır (null). */
    fun tamMetin(oz: SesOzellik, dilli: Boolean = true, ipucu: Ipucu? = null, dur: () -> Boolean = { false }): String? = parcaParca(oz, { dilli }, ipucu, dur) { _, _ -> }
    /** Uzun ses için: her parça bitince [her] çağrılır (parçanın yazısı, okunan kare). [dilli] her parçadan önce sorulur; telefon yavaşsa hızlı yola geçilebilir. */
    fun parcaParca(oz: SesOzellik, dilli: () -> Boolean, ipucu: Ipucu? = null, dur: () -> Boolean = { false }, her: (String, Int) -> Unit): String? {
        val p = ArrayList<String>(); var b = 0
        while (b < oz.kare) {
            val s = if (oz.kare - b <= PARCA) oz.kare else oz.enSessiz(b + PARCA_EN_AZ, b + PARCA)
            var yeni = ""; if (s - b >= 10) { if (dur()) return null
                val x = FloatArray((s - b) * K); for (i in b until s) oz.oku(i, x, (i - b) * K)
                f(x, 1, (s - b).toLong(), K.toLong()).use { t -> l(longArrayOf((s - b).toLong()), 1).use { n -> tamM.run(mapOf("x" to t, "x_lens" to n)).use { r -> val e = al(r[0]); val m = if (dilli()) isin(e, ipucu, dur) ?: return null else yazi(Hizli().also { it.isle(e) }.h); if (m.isNotEmpty()) { p.add(m); yeni = m } } } }
            }
            b = s; her(yeni, b)
        }
        return p.joinToString(" ")
    }

    private class Aday(val h: IntArray, var p: Double, val ds: FloatArray, val h0: FloatArray, val c0: FloatArray, val ip: Float = 0f)
    private fun lsm(y: FloatArray, b: Int) { var m = -1e30f; for (i in b until b + V) if (y[i] > m) m = y[i]; var t = 0.0; for (i in b until b + V) t += exp((y[i] - m).toDouble()); val g = m + ln(t).toFloat(); for (i in b until b + V) y[i] -= g }
    private fun dilAdim(tok: LongArray, h: FloatArray, c: FloatArray): Triple<FloatArray, FloatArray, FloatArray> { if (!dilVar) return Triple(FloatArray(tok.size * V), FloatArray(0), FloatArray(0)); val n = tok.size.toLong(); val kat = h.size / (tok.size * 768L)
        l(tok, n, 1).use { x -> f(h, kat, n, 768).use { a -> f(c, kat, n, 768).use { b -> dil.run(mapOf("x" to x, "h0" to a, "c0" to b)).use { r -> dilAcik = true; return Triple(al(r[0]), al(r[1]), al(r[2])) } } } } }
    private val dilKat by lazy { if (!dilVar) 0 else ((dil.inputInfo["h0"]!!.info as TensorInfo).shape[0]).toInt().coerceAtLeast(1) }

    /** Işın araması + küçük dil modeli (aynı yayının önerdiği düzen: dil 0.45, iç dil -0.2). */
    private fun isin(e: FloatArray, ipucu: Ipucu?, dur: () -> Boolean): String? {
        val s0 = dilAdim(longArrayOf(1), FloatArray(dilKat * 768), FloatArray(dilKat * 768)); val d0 = cozucu(listOf(intArrayOf(-1, BOS))); val b = d0.size; val bosE = FloatArray(b)
        var l = listOf(Aday(intArrayOf(-1, BOS), 0.0, s0.first, s0.second, s0.third)); val onb = HashMap<Long, Pair<FloatArray, FloatArray>>()      // aynı iki hece hep aynı sonucu verir
        for (t in 0 until e.size / b) {
            if (t and 31 == 0 && dur()) return null
            val kr = e.copyOfRange(t * b, (t + 1) * b); val n = l.size; val dd = FloatArray(n * b); val ic = arrayOfNulls<FloatArray>(n)
            for (i in 0 until n) { val a = l[i].h; val an = (a[a.size - 2].toLong() + 1) * 100000 + a[a.size - 1]; val p = onb.getOrPut(an) { val d = cozucu(listOf(a)); val y = birlestir(bosE, d, 1); y[BOS] = -1e20f; lsm(y, 0); d to y }; p.first.copyInto(dd, i * b); ic[i] = p.second }
            val ee = FloatArray(n * b); for (i in 0 until n) kr.copyInto(ee, i * b)
            val y = birlestir(ee, dd, n); for (i in 0 until n) lsm(y, i * V)
            // en olası ISIN aday: yalnız ses + geçmiş puanla
            val en = IntArray(ISIN) { -1 }; val enP = DoubleArray(ISIN) { -1e300 }
            for (i in 0 until n) for (v in 0 until V) { val p = l[i].p + y[i * V + v]; if (p > enP[ISIN - 1]) { var q = ISIN - 1; while (q > 0 && p > enP[q - 1]) { enP[q] = enP[q - 1]; en[q] = en[q - 1]; q-- }; enP[q] = p; en[q] = i * V + v } }
            val yeniI = en.indices.filter { en[it] >= 0 && en[it] % V != BOS && en[it] % V != BILINMEYEN }
            val dr = if (yeniI.isEmpty()) null else { val m = yeniI.size; val hh = FloatArray(dilKat * m * 768); val cc = FloatArray(hh.size); for (k in 0 until dilKat) yeniI.forEachIndexed { j, q -> val a = l[en[q] / V]; System.arraycopy(a.h0, k * 768, hh, (k * m + j) * 768, 768); System.arraycopy(a.c0, k * 768, cc, (k * m + j) * 768, 768) }; dilAdim(LongArray(m) { (en[yeniI[it]] % V).toLong() }, hh, cc) }
            val yeni = LinkedHashMap<List<Int>, Aday>()
            for (q in en.indices) { if (en[q] < 0) continue; val a = l[en[q] / V]; val v = en[q] % V; val j = yeniI.indexOf(q)
                val ad = if (j < 0) Aday(a.h, enP[q], a.ds, a.h0, a.c0, a.ip) else { val m = yeniI.size; val hh = FloatArray(dilKat * 768); val cc = FloatArray(dilKat * 768); for (k in 0 until dilKat) { System.arraycopy(dr!!.second, (k * m + j) * 768, hh, k * 768, 768); System.arraycopy(dr.third, (k * m + j) * 768, cc, k * 768, 768) }
                    val yh = a.h + v; val ip = ipucu?.puan(yazi(yh)) ?: 0f
                    Aday(yh, enP[q] + DIL * a.ds[v] + IC * ic[en[q] / V]!![v] + ip - a.ip, dr!!.first.copyOfRange(j * V, (j + 1) * V), hh, cc, ip) }
                val an = ad.h.asList(); val es = yeni[an]; if (es == null) yeni[an] = ad else { val bu = maxOf(es.p, ad.p); es.p = bu + ln(exp(es.p - bu) + exp(ad.p - bu)) } }
            l = yeni.values.toList()
        }
        return yazi(l.maxByOrNull { it.p / it.h.size }!!.h)
    }
    override fun close() { if (canliAcik) canliM.close(); coz.close(); bir.close(); if (dilAcik) dil.close(); if (tamAcik) tamM.close() }
}
