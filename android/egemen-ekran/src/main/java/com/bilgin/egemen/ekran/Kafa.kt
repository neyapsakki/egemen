package com.bilgin.egemen.ekran

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import android.content.Context
import android.os.Handler
import android.os.Looper
import java.io.File
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.nio.LongBuffer
import java.security.MessageDigest
import java.util.concurrent.Executors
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

/** BERT sözcük parçalayıcısı (küçük harfli Türkçe sözlük). */
class Heceleyici(l: List<String>) {
    private val kod = HashMap<String, Long>(l.size * 2).apply { l.forEachIndexed { i, s -> put(s, i.toLong()) } }; private val yok = kod["[UNK]"] ?: 1L
    private fun ayri(c: Char) = c.code in 33..47 || c.code in 58..64 || c.code in 91..96 || c.code in 123..126 || Character.getType(c).let { it == Character.DASH_PUNCTUATION.toInt() || it == Character.START_PUNCTUATION.toInt() || it == Character.END_PUNCTUATION.toInt() || it == Character.CONNECTOR_PUNCTUATION.toInt() || it == Character.OTHER_PUNCTUATION.toInt() || it == Character.INITIAL_QUOTE_PUNCTUATION.toInt() || it == Character.FINAL_QUOTE_PUNCTUATION.toInt() }
    fun kodla(m: String, en: Int = 48): LongArray { val s = java.text.Normalizer.normalize(m.lowercase(java.util.Locale.ROOT), java.text.Normalizer.Form.NFD).filter { Character.getType(it) != Character.NON_SPACING_MARK.toInt() }; val w = ArrayList<String>(); val b = StringBuilder(); fun at() { if (b.isNotEmpty()) { w.add(b.toString()); b.setLength(0) } }
        for (c in s) if (c.isWhitespace()) at() else if (ayri(c)) { at(); w.add(c.toString()) } else if (!c.isISOControl()) b.append(c); at()
        val r = ArrayList<Long>(); r.add(kod["[CLS]"]!!); for (x in w) { val p = ArrayList<Long>(); var i = 0; while (i < x.length) { var j = x.length; var k: Long? = null; while (j > i) { k = kod[(if (i > 0) "##" else "") + x.substring(i, j)]; if (k != null) break; j-- }; if (k == null) { p.clear(); p.add(yok); break }; p.add(k); i = j }; r.addAll(p) }
        return (r.take(en - 1) + kod["[SEP]"]!!).toLongArray() }
}

/** Kafanın dosyaları ve kullanımı. İnince kendiliğinden devreye girer, iki dakika kullanılmayınca bellekten çıkar. */
object Kafa {
    private class D(val ad: String, val boy: Long, val ozet: String)
    private const val KAYNAK = ""      // yayımlanınca projenin kendi deposundaki sabit sürüm
    private val PARCA = listOf<D>(); private const val BUTUN = ""
    val BOYUT get() = PARCA.sumOf { it.boy }; private val ana = Handler(Looper.getMainLooper()); @Volatile var suruyor = false; private set; @Volatile var durum = ""; private set; @Volatile private var dur = false; var izle: (() -> Unit)? = null
    private fun p(c: Context) = c.applicationContext.getSharedPreferences("kafa", 0); private fun yer(c: Context) = File(c.filesDir, "kafa-1"); fun hazirMi(c: Context) = File(yer(c), "tamam").exists(); fun istenmiyor(c: Context) = p(c).getBoolean("istemiyor", false)
    private fun soyle(m: String) { durum = m; ana.post { izle?.invoke() } }
    fun oto(c: Context) { val s = System.currentTimeMillis(); if (PARCA.isEmpty() || suruyor || hazirMi(c) || istenmiyor(c) || !SesModeli.hazirMi(c) || !SesModeli.inebilir(c) || s - p(c).getLong("t", 0) < 600000) return; p(c).edit().putLong("t", s).apply(); indir(c) }
    fun indir(c0: Context) { if (suruyor) return; val c = c0.applicationContext; suruyor = true; dur = false; p(c).edit().putBoolean("istemiyor", false).apply(); soyle("İniyor…")
        Thread { val y = yer(c); y.mkdirs(); var bitti = 0L; var yuzde = -1; val uyanik = try { (c.getSystemService(Context.POWER_SERVICE) as android.os.PowerManager).newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK, "egemen:kafa").apply { acquire(20 * 60_000L) } } catch (e: Exception) { null }
            try { if (y.usableSpace < BOYUT * 2 + 80_000_000) throw IllegalStateException("Telefonda yer yok; ${BOYUT * 2 / 1000000 + 80} MB boşaltın.")
                for (d in PARCA) { val f = File(y, d.ad); if (f.length() == d.boy && ozet(f) == d.ozet) { bitti += d.boy; continue }; f.delete(); val g = File(y, d.ad + ".yarim"); if (g.length() >= d.boy) g.delete(); val b = g.length()
                    val h = (URL(KAYNAK + d.ad).openConnection() as HttpURLConnection).apply { connectTimeout = 20000; readTimeout = 30000; setRequestProperty("Accept-Encoding", "identity"); if (b > 0) setRequestProperty("Range", "bytes=$b-") }; val ek = h.responseCode == 206; if (!ek && h.responseCode != 200) throw IllegalStateException("Sunucu cevap vermedi (${h.responseCode})."); var n = if (ek) b else 0L
                    h.inputStream.use { i -> FileOutputStream(g, ek).use { o -> val t = ByteArray(1 shl 16); while (true) { if (dur) throw IllegalStateException("Durduruldu."); val k = i.read(t); if (k < 0) break; o.write(t, 0, k); n += k; val q = ((bitti + n) * 100 / BOYUT).toInt(); if (q != yuzde) { yuzde = q; soyle("İniyor… yüzde $q") } } } }
                    if (g.length() != d.boy || ozet(g) != d.ozet) { if (g.length() >= d.boy) g.delete(); throw IllegalStateException("Dosya eksik ya da bozuk indi. Yeniden deneyin.") }; if (!g.renameTo(f)) throw IllegalStateException("Dosya yazılamadı."); bitti += d.boy }
                val b = File(y, "kafa.onnx"); FileOutputStream(b).use { o -> for (d in PARCA.filter { "onnx" in it.ad }) File(y, d.ad).inputStream().use { it.copyTo(o) } }; if (ozet(b) != BUTUN) { b.delete(); throw IllegalStateException("Dosya bozuk. Yeniden deneyin.") }
                PARCA.filter { "onnx" in it.ad }.forEach { File(y, it.ad).delete() }; File(y, "tamam").writeText("1"); suruyor = false; soyle("")
            } catch (e: Exception) { suruyor = false; soyle(if (e is IllegalStateException) e.message ?: "Olmadı." else "İnternet kesildi; kaldığı yerden sürer.") } finally { try { if (uyanik?.isHeld == true) uyanik.release() } catch (_: Exception) {} } }.start() }
    fun durdur() { dur = true }
    fun sil(c0: Context) { val c = c0.applicationContext; p(c).edit().putBoolean("istemiyor", true).apply(); sira.execute { motor?.close(); motor = null; yer(c).listFiles()?.forEach { it.delete() }; soyle("") } }
    private fun ozet(f: File): String { val o = MessageDigest.getInstance("SHA-256"); f.inputStream().use { i -> val b = ByteArray(1 shl 16); while (true) { val k = i.read(b); if (k < 0) break; o.update(b, 0, k) } }; return o.digest().joinToString("") { "%02x".format(it) } }

    private val sira = Executors.newSingleThreadExecutor { Thread(it, "egemen-kafa").apply { isDaemon = true } }; private var motor: KafaMotor? = null; private var sayac = 0
    /** Sonuç ana iplikte gelir; kafa yoksa ya da açılamazsa boş liste. */
    fun sor(c0: Context, m: String, sonra: (List<Pair<String, Float>>) -> Unit) { val c = c0.applicationContext; if (!hazirMi(c)) { sonra(emptyList()); return }
        sira.execute { val r = try { (motor ?: KafaMotor(yer(c)).also { motor = it }).bak(m) } catch (e: Throwable) { android.util.Log.w("Egemen", "kafa", e); emptyList() }; val k = ++sayac; ana.post { sonra(r) }; ana.postDelayed({ sira.execute { if (k == sayac) { motor?.close(); motor = null } } }, 120000) } }
}
