package com.bilgin.yaz

import ai.onnxruntime.OnnxJavaType
import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import java.io.File
import java.io.RandomAccessFile
import java.nio.ByteOrder
import java.nio.FloatBuffer
import java.nio.channels.FileChannel
import kotlin.math.exp
import kotlin.math.ln
import kotlin.math.ln1p

/**
 * 1.0.50 — Telefonun içinde, internetsiz BÜYÜK ses tanıma. Söz bitince sesin tamamını dinler; büyük harf ve noktalamayı kendisi koyar.
 * Ses tanıma: balbal-v2-manas, Eray Yapağcı, balbal Community License 1.1 («Powered by balbal», github.com/erayyap/balbal). Değişiklik: çizim dörde bölündü, aradaki bellek okuması
 * ve dil bilgisi araması burada, Kotlin'de yapılır; başkasının derlenmiş kodu yoktur. 68 gerçek kayıtta, telefon mikrofonunun bozduğu seste yüz sözcükte yanlış 14,4 → 7.
 * Bir iki sözcüklük kısa işlerde küçük tanıma daha iyidir; yalnız yazı yazarken kullanılır. Android'e bağımlı değildir. Tek iplikten kullanılır.
 */
class BuyukTanima(private val yer: File, cekirdek: Int = 4) : AutoCloseable {
    companion object {
        /** Bir seferde dinlenen en uzun ses ve pencerelerin bindirmesi (örnek). */
        private const val PENCERE = 480_000; private const val BINDIR = 160_000; private const val ADIM = 640
        private const val ES = 1000; private const val B = 128; private const val K = 32; private const val G = 192
        private const val ISI = 1.2f; private const val DIL = .75; private const val HECE = 1.5; private const val ISIN = 64; private const val UST = 12; private const val ESIK = 4.0; private const val YER_VEKTOR = 153_354_240L; private const val YER_OLCEK = 201_392_128L; private const val YER_HARITA = 12_189_696L
        val DOSYALAR = listOf("p0.onnx", "p1.onnx", "p2.onnx", "p3.onnx", "bilgi.txt", "sicaklik.txt", "tokenizer.vocab", "model.onnx.data", "model.binary")
        /**
         * 1.0.52 — İki pencere tam ortadan kesilince bir hece iki kez yazılabiliyor ya da düşebiliyordu («gösteririmin»), çünkü ikisi aynı heceyi birkaç kare farkla duyar.
         * Kesme yeri, önündeki ve ardındaki ikişer hecede iki pencerenin de anlaştığı, ortaya en yakın karedir. [a], [b]: bindirmedeki karelerin en olası hecesi; [bos]: «hece yok».
         */
        fun ek(a: IntArray, b: IntArray, bos: Int): Int { val ust = minOf(a.size, b.size); val orta = minOf(BINDIR / 2 / ADIM, ust / 2)
            fun once(x: IntArray, k: Int, n: Int): List<Int> { val o = ArrayList<Int>(); var i = k - 1; while (i >= 0 && o.size < n) { if (x[i] != bos && (i == 0 || x[i - 1] != x[i])) o.add(x[i]); i-- }; return o }
            fun sonra(x: IntArray, k: Int, n: Int): List<Int> { val o = ArrayList<Int>(); var i = k; while (i < ust && o.size < n) { if (x[i] != bos && (i == k || x[i - 1] != x[i])) o.add(x[i]); i++ }; return o }
            for (n in intArrayOf(2, 1)) for (d in 0..ust) for (k in intArrayOf(orta - d, orta + d)) if (k in 1 until ust && a[k] == bos && b[k] == bos && once(a, k, n) == once(b, k, n) && sonra(a, k, n) == sonra(b, k, n)) return k
            return orta }
        private fun enOlasi(x: FloatArray): Int { var e = 0; for (i in x.indices) if (x[i] > x[e]) e = i; return e }
        /** Heceler → yazı. Sözlükte olmayan harfler «<0xC3>» gibi baytlarla gelir. */
        fun birlestir(l: List<String>): String {
            val o = java.io.ByteArrayOutputStream()
            for (x in l) if (x.length == 6 && x.startsWith("<0x")) o.write(x.substring(3, 5).toInt(16)) else if (!(x.length > 2 && x.startsWith("<") && x.endsWith(">"))) o.write(x.toByteArray(Charsets.UTF_8))
            return String(o.toByteArray(), Charsets.UTF_8).replace('\u2581', ' ').trim().replace(Regex(" {2,}"), " ")
        }
        fun hazirMi(y: File) = DOSYALAR.all { File(y, it).length() > 0 }
    }
    private val o = OrtEnvironment.getEnvironment(); private val par = ArrayList<OrtSession>(); private val bilgi = File(yer, "bilgi.txt").readLines().filter { it.isNotBlank() }.map { it.split('\t') }      // her parçanın girdileri
    private val veri = RandomAccessFile(File(yer, "model.onnx.data"), "r"); private fun esle(a: Long, n: Long) = veri.channel.map(FileChannel.MapMode.READ_ONLY, a, n).order(ByteOrder.LITTLE_ENDIAN)
    private val harita = esle(YER_HARITA, ES * ES * 4L).asIntBuffer(); private val vektor = esle(YER_VEKTOR, 250_000L * G); private val olcek = esle(YER_OLCEK, 1_000_000).asFloatBuffer()
    private val isi = File(yer, "sicaklik.txt").readText().trim().split(Regex("\\s+")).map { it.toFloat() }.toFloatArray()
    private val hece = File(yer, "tokenizer.vocab").readLines().filter { it.isNotEmpty() }.map { it.substringBefore('\t') }; private val V = hece.size; private val lm: KenLm
    init { try { OrtSession.SessionOptions().use { s -> s.setIntraOpNumThreads(cekirdek); s.setInterOpNumThreads(1); s.setOptimizationLevel(OrtSession.SessionOptions.OptLevel.ALL_OPT); s.setMemoryPatternOptimization(false); s.addConfigEntry("session.intra_op.allow_spinning", "0"); for (i in 0..3) par.add(o.createSession(File(yer, "p$i.onnx").path, s)) }; lm = KenLm(File(yer, "model.binary"), V) } catch (e: Throwable) { par.forEach { it.close() }; veri.close(); throw e } }

    /** Kare başına hece olasılıkları (ln), boşluk en sonda; 40 ms'de bir kare. */
    private fun olasilik(ses: FloatArray, dur: () -> Boolean): Array<FloatArray>? {
        val d = HashMap<String, OnnxTensor>(); val kapat = ArrayList<AutoCloseable>()
        try { val g = OnnxTensor.createTensor(o, FloatBuffer.wrap(ses), longArrayOf(1, ses.size.toLong())); kapat.add(g); d["audio"] = g
            for (i in 0..3) { if (dur()) return null; val r = par[i].run(bilgi[i].associateWith { d[it] ?: throw IllegalStateException("eksik: $it") }); kapat.add(r); for (e in r) d[e.key] = e.value as OnnxTensor
                if (i < 3) { val u = d["ust$i"]!!; val t = u.info.shape[u.info.shape.size - 2].toInt(); val m = OnnxTensor.createTensor(o, FloatBuffer.wrap(bellek(u.floatBuffer, d["yer$i"]!!.intBuffer, t)), longArrayOf(1, t.toLong(), G.toLong())); kapat.add(m); d["/model/ctc_extra/acoustic_memory${if (i == 0) "" else "_$i"}/PkmReadM_output_0"] = m } }
            val x = d["log_probs"]!!.floatBuffer; val n = V + 1; return Array(x.remaining() / n) { FloatArray(n).also { a -> x.get(a) } }
        } finally { kapat.forEach { try { it.close() } catch (_: Exception) {} } } }

    /** Bellek okuması: her baş için iki yandan en iyi 128 anahtar, çiftlerinden en iyi 32'si; onların satırları olasılıkla ağırlıklı toplanır. */
    private fun bellek(u: java.nio.FloatBuffer, y: java.nio.IntBuffer, t: Int): FloatArray {
        val c = FloatArray(t * G); val a = FloatArray(u.remaining()).also { u.get(it) }; val id = IntArray(y.remaining()).also { y.get(it) }; val sat = ByteArray(G); val cv = FloatArray(K); val ci = IntArray(K); val w = FloatArray(K); val vk = vektor.duplicate()
        for (h in 0 until 8) for (k in 0 until t) { val l = (h * 2 * t + k) * B; val r = ((h * 2 + 1) * t + k) * B; var m = 0; var en = 0; var mn = -1e30f; var p = 0
            while (p < B) { if (m == K && a[l + p] + a[r] <= mn) break; val e = id[l + p] * ES; var q = 0
                while (q < B) { val x = a[l + p] + a[r + q]; if (m == K && x <= mn) break; val s = harita.get(e + id[r + q]); q++; if (s < 0) continue
                    if (m < K) { cv[m] = x; ci[m++] = s; if (m < K) continue } else { cv[en] = x; ci[en] = s }
                    en = 0; for (z in 1 until K) if (cv[z] < cv[en]) en = z; mn = cv[en] }
                p++ }
            var mx = -1e30f; for (z in 0 until m) if (cv[z] > mx) mx = cv[z]; var top = 0f; for (z in 0 until m) { w[z] = exp((cv[z] - mx) * isi[h]); top += w[z] }
            val b = k * G; for (z in 0 until m) { val f = w[z] / top * olcek.get(ci[z]); vk.position(ci[z] * G); vk.get(sat); for (j in 0 until G) c[b + j] += f * sat[j] } }
        return c }

    private class Dugum(@JvmField val ata: Int, @JvmField val h: Int, @JvmField val hal: KenLm.Hal, @JvmField val p: Double) { @JvmField val c = HashMap<Int, Int>(4) }
    private class Aday(@JvmField val n: Int, @JvmField val bos: Boolean, @JvmField var s: Double)
    /** CTC ışın araması + dil bilgisi. */
    private fun coz(l0: List<FloatArray>): String {
        val l = ArrayList<FloatArray>(l0.size); val esik = ln(.99f); val dz = l0.map { x -> var m = -1e30f; val a = FloatArray(x.size) { i -> (x[i] / ISI).also { v -> if (v > m) m = v } }; var t = 0.0; for (v in a) t += exp((v - m).toDouble()); val g = m + ln(t).toFloat(); for (i in a.indices) a[i] -= g; a }
        for (i in dz.indices) if (i == dz.lastIndex || !(dz[i][V] > esik && dz[i + 1][V] > esik)) l.add(dz[i])      // uzun sessizlikler kısalır
        val dg = arrayListOf(Dugum(-1, -1, lm.ilk(), 0.0)); var isin = listOf(Aday(0, true, 0.0)); val ui = IntArray(UST); val up = FloatArray(UST)
        for (q in l) { var m = 0; for (i in 0..V) { if (m == UST && q[i] <= up[UST - 1]) continue; var j = if (m < UST) m++ else UST - 1; while (j > 0 && up[j - 1] < q[i]) { up[j] = up[j - 1]; ui[j] = ui[j - 1]; j-- }; up[j] = q[i]; ui[j] = i }
            val y = HashMap<Long, Aday>(512); var en = -1e300
            fun ekle(n: Int, b: Boolean, s: Double) { if (s < en - ESIK) return; if (s > en) en = s; val k = n * 2L + if (b) 1 else 0; val e = y[k]; if (e == null) y[k] = Aday(n, b, s) else { val x = maxOf(e.s, s); e.s = x + ln1p(exp(minOf(e.s, s) - x)) } }
            for (a in isin) for (r in 0 until UST) { val h = ui[r]; val s = a.s + up[r]; if (h == V) { ekle(a.n, true, s); continue }; if (!a.bos && dg[a.n].h == h) { ekle(a.n, false, s); continue }; if (s + HECE < en - ESIK) continue
                var n = dg[a.n].c[h]; if (n == null) { val p = DIL * lm.puan(dg[a.n].hal, h) + HECE; n = dg.size; dg.add(Dugum(a.n, h, lm.yeni!!, p)); dg[a.n].c[h] = n }; ekle(n, false, s + dg[n].p) }
            val sirali = y.values.filter { it.s >= en - ESIK }; isin = if (sirali.size > ISIN) sirali.sortedByDescending { it.s }.subList(0, ISIN) else sirali }
        var e = isin.maxByOrNull { it.s + DIL * lm.puan(dg[it.n].hal, -1) }!!.n; val c = ArrayList<String>(); while (e > 0) { c.add(hece[dg[e].h]); e = dg[e].ata }
        return birlestir(c.asReversed()) }

    /** [pcm]: 16 kHz, tek kanal, 16 bit. Uzun ses 30 saniyelik, birbirine binen pencerelerle okunur; dil bilgisi araması bütününde yapılır. [dur] true olursa null. */
    /** 1.0.51 — Uzun söz konuşurken parça parça dinlenir; bitince yalnız son parça kalır, düzeltme sözün uzunluğuyla gecikmez. Sonuç, sesin tamamı bir kerede dinlenmiş gibi aynıdır. */
    class Akis { internal val l = ArrayList<FloatArray>(); @Volatile internal var b = 0; @Volatile var iptal = false; val surer = java.util.concurrent.atomic.AtomicBoolean(false); /** Sıradaki parça için sesin ulaşması gereken bayt. */ val sinir get() = (b + PENCERE) * 2 }
    private fun adim(a: Akis, pcm: ByteArray, son: Boolean, dur: () -> Boolean): Boolean { val x = FloatArray(maxOf(pcm.size / 2, 4000)) { i -> if (2 * i + 1 < pcm.size) ((pcm[2 * i].toInt() and 255) or (pcm[2 * i + 1].toInt() shl 8)).toShort() / 32768f else 0f }
        val p = olasilik(x, dur) ?: return false; val ilk = a.b / ADIM; if (a.l.size > ilk) { val u = minOf(a.l.size - ilk, p.size); val k = ek(IntArray(u) { enOlasi(a.l[ilk + it]) }, IntArray(u) { enOlasi(p[it]) }, V); while (a.l.size > ilk + k) a.l.removeAt(a.l.size - 1); for (i in k until p.size) a.l.add(p[i]) } else a.l.addAll(p); if (!son) a.b += PENCERE - BINDIR; return true }
    /** Dolan parçaları dinler. [n]: elde olan bayt; [kes]: sesin o aralığı. */
    fun ilerlet(a: Akis, n: () -> Int, kes: (Int, Int) -> ByteArray, dur: () -> Boolean = { false }): Boolean { while (n() > a.sinir) if (!adim(a, kes(a.b * 2, a.sinir), false, dur)) return false; return true }
    fun bitir(a: Akis, pcm: ByteArray, dur: () -> Boolean = { false }): String? = if (ilerlet(a, { pcm.size }, { x, y -> pcm.copyOfRange(x, y) }, dur) && adim(a, if (a.b == 0) pcm else pcm.copyOfRange(a.b * 2, pcm.size), true, dur)) coz(a.l) else null
    fun yazi(pcm: ByteArray, dur: () -> Boolean = { false }): String? = bitir(Akis(), pcm, dur)
    override fun close() { par.forEach { it.close() }; lm.close(); veri.close() }
}
