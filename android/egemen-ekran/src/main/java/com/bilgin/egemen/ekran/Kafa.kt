package com.bilgin.egemen.ekran

import android.content.Context
import android.os.Handler
import android.os.Looper
import com.bilgin.yaz.KafaMotor
import java.io.File
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.concurrent.Executors

/** Kafanın dosyaları ve kullanımı. İnince kendiliğinden devreye girer, iki dakika kullanılmayınca bellekten çıkar. */
object Kafa {
    private class D(val ad: String, val boy: Long, val ozet: String)
    private const val KAYNAK = "https://raw.githubusercontent.com/neyapsakki/egemen/4a09e50b25e9c227a2021af0e6d3131097d4497f/"      // kendi depomuzdaki değişmez sürüm
    private val PARCA = listOf(D("kafaheceler.txt", 251003, "ca72d2012b1e46ed42f5df2dc9675f9da0b37a481601785cb4dff91f67fcca65"), D("kafasinif.txt", 253, "8b76457c5286b3796ed7c694503ccc8420f41a1d63cec4bdd600e8b1a13b7438"),
        D("kafa.onnx.0", 60000000, "c7c0ff53433a99049119faf064355379983a47fc42679d233dda86aa1dec72d7"), D("kafa.onnx.1", 50849609, "401777ff4544702d8df58b94cd16411ba20f7f911c6fc1134b7e6ad2617fce36")); private const val BUTUN = "6e823a5737b9e14c97cbd91b132d3155af5f34e268a0a72a3a6f81e8d13577ac"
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
    fun sicak(c0: Context) { val c = c0.applicationContext; if (SesModeli.tut && hazirMi(c)) sira.execute { if (motor == null) try { motor = KafaMotor(yer(c)) } catch (e: Throwable) { android.util.Log.w("Egemen", "kafa", e) } } }
    fun bosalt() { sira.execute { motor?.close(); motor = null } }
    fun sil(c0: Context) { val c = c0.applicationContext; p(c).edit().putBoolean("istemiyor", true).apply(); sira.execute { motor?.close(); motor = null; yer(c).listFiles()?.forEach { it.delete() }; soyle("") } }
    private fun ozet(f: File): String { val o = MessageDigest.getInstance("SHA-256"); f.inputStream().use { i -> val b = ByteArray(1 shl 16); while (true) { val k = i.read(b); if (k < 0) break; o.update(b, 0, k) } }; return o.digest().joinToString("") { "%02x".format(it) } }

    private val sira = Executors.newSingleThreadExecutor { Thread(it, "egemen-kafa").apply { isDaemon = true } }; private var motor: KafaMotor? = null; private var sayac = 0
    /** Sonuç ana iplikte gelir; kafa yoksa ya da açılamazsa boş liste. */
    fun sor(c0: Context, m: String, sonra: (List<Pair<String, Float>>) -> Unit) { val c = c0.applicationContext; if (!hazirMi(c)) { sonra(emptyList()); return }
        sira.execute { val t0 = System.currentTimeMillis(); val r = try { (motor ?: KafaMotor(yer(c)).also { motor = it }).bak(m) } catch (e: Throwable) { android.util.Log.w("Egemen", "kafa", e); emptyList() }; android.util.Log.i("EgemenKafa", "%s %.2f %d ms".format(r.firstOrNull()?.first, r.firstOrNull()?.second ?: 0f, System.currentTimeMillis() - t0)); val k = ++sayac; ana.post { sonra(r) }; ana.postDelayed({ sira.execute { if (k == sayac && !SesModeli.tut) { motor?.close(); motor = null } } }, 120000) } }

    // ---- seçtirilen sözler: bir daha sorulmaz (yalnız bu telefonda durur)
    private var secim: com.bilgin.soz.Secim? = null; private fun sec(c: Context) = secim ?: com.bilgin.soz.Secim(p(c).getString("secim", "") ?: "").also { secim = it }
    fun ogrenilen(c: Context, m: String) = sec(c).bul(m); fun ogren(c: Context, m: String, niyet: String) { sec(c).let { it.ekle(m, niyet); p(c).edit().putString("secim", it.yaz()).apply() } }
    fun ogrenilenSayi(c: Context) = sec(c).sayi; fun unut(c: Context) { p(c).edit().remove("secim").apply(); secim = null }

    // ---- anlaşılmayan sözler: yalnız telefonda durur; kullanıcı isterse kendisi paylaşır
    fun anlamadi(c: Context, m: String) { val x = m.trim().replace('\n', ' ').take(200); if (x.length < 4) return; val l = anlamadiklari(c).filter { it != x }.takeLast(59) + x; p(c).edit().putString("anlamadi", l.joinToString("\n")).apply() }
    fun anlamadiklari(c: Context) = (p(c).getString("anlamadi", "") ?: "").split("\n").filter { it.isNotBlank() }; fun anlamadiSil(c: Context) = p(c).edit().remove("anlamadi").apply()
}
