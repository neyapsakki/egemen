package com.bilgin.egemen.ekran

import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Handler
import android.os.Looper
import com.bilgin.yaz.Noktala
import com.bilgin.yaz.SesTanima
import com.bilgin.yaz.SesYolu
import com.bilgin.yaz.TelefonTanima
import java.io.File
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.concurrent.Executors

/**
 * İnternetsiz mikrofonun dosyaları (ses tanıma + noktalama, 98 MB). Bir kez iner; sonra internet gerekmez.
 * Kaynak sabittir (projenin kendi deposu, tek bir sürüm) ve her dosyanın SHA-256 özeti burada yazılıdır; tutmayan dosya kullanılmaz.
 */
object SesModeli {
    private const val KAYNAK = "https://raw.githubusercontent.com/neyapsakki/egemen/62dc30378d6895a4ac6acbda18e3871b8ca2c8e2/"
    private class D(val ad: String, val boy: Long, val ozet: String)
    private val DOSYA = listOf(
        D("heceler.txt", 5739, "d76b4d3fed0e7a6cd9f3d1f294a86dd8e1eb0fdc92454577d3d8b9ca30a01557"),
        D("birlestirici.onnx", 163417, "560df254116a1c614c427626774ef66d6bb3fbda3eaa0d3d602ce3eae3a04980"),
        D("cozucu.onnx", 278030, "f856a1dc35983cb9090d7f1db9b39c1d38e8ff0b5838f37f6d1f05975c8f8e1d"),
        D("noktaheceler.txt", 437227, "4181a42ed7ff4a92f7350634e40121f460535cccab53d987177e74f8cfb32a29"),
        D("dil.onnx", 10263784, "4e9d344c2c195946e6cfa47c3bf4846202e1ab818036242e7999fc4eeb28493d"),
        D("canli.onnx", 23081809, "a6f846d2907f208c662997dac66d94e0a896047d11cd0f4e2305d9163214042c"),
        D("tam.onnx", 28150751, "f997550f7db7da936efdb636d4de8f698dde94673541bfc00d582799276d1646"),
        D("nokta.onnx", 35689821, "1cdbe2b211a045e73e9b914a6d8a1167978a9e6e0ddf8c6a9c6603c4a6e9f40c"))
    val BOYUT = DOSYA.sumOf { it.boy }
    private val ana = Handler(Looper.getMainLooper())
    @Volatile var suruyor = false; private set
    @Volatile var durum = ""; private set
    @Volatile private var dur = false
    var izle: (() -> Unit)? = null

    fun yer(c: Context) = File(c.filesDir, "ses-1")
    fun hazirMi(c: Context) = File(yer(c), "tamam").exists() && DOSYA.all { File(yer(c), it.ad).length() == it.boy }

    private fun yaz(m: String) { durum = m; ana.post { izle?.invoke() } }
    fun internetVar(c: Context): Boolean { val m = c.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager; val a = m.activeNetwork ?: return false; return m.getNetworkCapabilities(a)?.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) == true }
    /** 1.0.23: Wi-Fi ya da mobil veri fark etmez; yalnız dolaşımda (yurt dışı) kendiliğinden inmez. */
    fun inebilir(c: Context): Boolean { val m = c.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager; val k = m.getNetworkCapabilities(m.activeNetwork ?: return false) ?: return false; return k.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) && (android.os.Build.VERSION.SDK_INT < 28 || k.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_ROAMING)) }

    /** İnternet varken, daha inmediyse kendiliğinden iner. Olmazsa en erken on dakika sonra yeniden dener. */
    fun oto(c: Context) { val p = c.getSharedPreferences("ses_modeli", 0); val s = System.currentTimeMillis(); if (suruyor || hazirMi(c) || p.getBoolean("istemiyor", false) || !inebilir(c) || s - p.getLong("t", 0) < 600000) return; p.edit().putLong("t", s).apply(); indir(c) }

    fun indir(c0: Context) {
        if (suruyor) return
        val c = c0.applicationContext; suruyor = true; dur = false; c.getSharedPreferences("ses_modeli", 0).edit().putBoolean("istemiyor", false).apply(); yaz("İniyor…")
        Thread {
            val y = yer(c); y.mkdirs(); var bitti = 0L; var yuzde = -1
            val uyanik = try { (c.getSystemService(Context.POWER_SERVICE) as android.os.PowerManager).newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK, "egemen:ses").apply { acquire(20 * 60_000L) } } catch (e: Exception) { null }
            try {
                if (y.usableSpace < BOYUT + 80_000_000) throw IllegalStateException("Telefonda yer yok; 200 MB boşaltın.")
                for (d in DOSYA) {
                    val f = File(y, d.ad); if (f.length() == d.boy && ozet(f) == d.ozet) { bitti += d.boy; continue }; f.delete()
                    val g = File(y, d.ad + ".yarim"); if (g.length() >= d.boy) g.delete()
                    val b = g.length()      // yarıda kalan yerden sürer
                    val h = (URL(kaynak(c) + d.ad).openConnection() as HttpURLConnection).apply { connectTimeout = 20000; readTimeout = 30000; setRequestProperty("Accept-Encoding", "identity"); if (b > 0) setRequestProperty("Range", "bytes=$b-") }
                    val ek = h.responseCode == 206; if (!ek && h.responseCode != 200) throw IllegalStateException("Sunucu cevap vermedi (${h.responseCode}).")
                    var n = if (ek) b else 0L
                    h.inputStream.use { i -> FileOutputStream(g, ek).use { o -> val t = ByteArray(1 shl 16); while (true) { if (dur) throw IllegalStateException("Durduruldu."); val k = i.read(t); if (k < 0) break; o.write(t, 0, k); n += k; val p = ((bitti + n) * 100 / BOYUT).toInt(); if (p != yuzde) { yuzde = p; yaz("İniyor… yüzde $p") } } } }
                    if (g.length() != d.boy || ozet(g) != d.ozet) { if (g.length() >= d.boy) g.delete(); throw IllegalStateException("Dosya eksik ya da bozuk indi. Yeniden deneyin.") }
                    if (!g.renameTo(f)) throw IllegalStateException("Dosya yazılamadı."); bitti += d.boy
                }
                File(y, "tamam").writeText("1"); suruyor = false; yaz(""); ana.post { Kulak.oto(c) }
            } catch (e: Exception) { suruyor = false; yaz(if (e is IllegalStateException) e.message ?: "Olmadı." else "İnternet kesildi; kaldığı yerden sürer.") }
            finally { try { if (uyanik?.isHeld == true) uyanik.release() } catch (_: Exception) {} }
        }.start()
    }
    fun durdur() { dur = true }
    private fun kaynak(c: Context) = if (c.packageName.endsWith(".deneme")) c.getSharedPreferences("deneme", 0).getString("ses", KAYNAK)!! else KAYNAK
    private fun ozet(f: File): String { val o = MessageDigest.getInstance("SHA-256"); f.inputStream().use { i -> val b = ByteArray(1 shl 16); while (true) { val k = i.read(b); if (k < 0) break; o.update(b, 0, k) } }; return o.digest().joinToString("") { "%02x".format(it) } }
    fun sil(c: Context) { val a = c.applicationContext; a.getSharedPreferences("ses_modeli", 0).edit().putBoolean("istemiyor", true).apply(); arka { val t = tut; tut = false; kapatHemen(); tut = t; File(yer(a), "tamam").delete(); for (d in DOSYA) { File(yer(a), d.ad).delete(); File(yer(a), d.ad + ".yarim").delete() }; yaz("") } }

    // ------------------------------------------------------------------ kullanma: hepsi tek arka iplikte, sırayla
    private val sira = Executors.newSingleThreadExecutor { Thread(it, "egemen-ses").apply { isDaemon = true; priority = Thread.NORM_PRIORITY + 1 } }
    fun arka(f: () -> Unit) { sira.execute { try { f() } catch (e: Throwable) { android.util.Log.w("Egemen", "ses", e) } } }
    private var tanima: SesTanima? = null; private var nokta: Noktala? = null; private var kullanan = 0; private var sayac = 0
    /** 1.0.36: mikrofon beklemeden başlasın diye ses tanıma bellekte hazır durur (belleği az telefonda durmaz). */
    @Volatile var tut = false; fun sicak(c0: Context) { val c = c0.applicationContext; if (!tut || !hazirMi(c)) return; arka { if (tanima == null) tanima = SesTanima(yer(c), 2); if (nokta == null) nokta = try { Noktala(yer(c)) } catch (e: Exception) { null } } }
    fun bosalt() { tut = false; arka { kapatHemen() } }
    private fun kapatHemen() { if (kullanan > 0 || tut) return; tanima?.close(); nokta?.close(); tanima = null; nokta = null }
    /** Yalnız [arka] içinden. İki dakika kullanılmayınca belleği boşaltır. */
    fun ac(c: Context, ipucu: com.bilgin.yaz.Ipucu? = null): SesYolu.Tanima {
        val y = yer(c); val s = tanima ?: SesTanima(y, 2).also { tanima = it }
        val n = nokta ?: try { Noktala(y).also { nokta = it } } catch (e: Exception) { null }
        kullanan++; sayac++
        return TelefonTanima(s, n, ipucu) { kullanan--; val k = ++sayac; ana.postDelayed({ arka { if (k == sayac) kapatHemen() } }, 120000) }
    }
    /** Uzun iş kendi ipliğinde yapılır ki bu sırada mikrofon da çalışsın; model iş bitene kadar açık tutulur. Ana iplikten çağrılmaz. */
    fun <T> uzun(c: Context, f: (SesTanima, Noktala?) -> T): T { val k = java.util.concurrent.ArrayBlockingQueue<Any>(1); sira.execute { try { val y = yer(c); val s = tanima ?: SesTanima(y, 2).also { tanima = it }; val n = nokta ?: try { Noktala(y).also { nokta = it } } catch (e: Exception) { null }; kullanan++; sayac++; k.put(s to n) } catch (e: Throwable) { k.put(e) } }
        val r = k.take(); if (r is Throwable) throw IllegalStateException("ses tanıma açılamadı", r); @Suppress("UNCHECKED_CAST") val p = r as Pair<SesTanima, Noktala?>
        try { return f(p.first, p.second) } finally { arka { kullanan--; val q = ++sayac; ana.postDelayed({ arka { if (q == sayac) kapatHemen() } }, 120000) } } }
}
