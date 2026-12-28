package com.bilgin.defter

import android.app.job.JobInfo
import android.app.job.JobParameters
import android.app.job.JobScheduler
import android.app.job.JobService
import android.content.ComponentName
import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Handler
import android.os.Looper
import com.bilgin.egemen.ekran.Ayar
import com.bilgin.egemen.ekran.Ekler
import com.bilgin.egemen.ekran.NotKuyruk
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.UUID
import java.util.concurrent.Executors

/** Telefondaki notları Depo ile eşitler: normalde yalnız Wi-Fi'de; «Mobil veride de eşitle» açıksa mobil veride de. */
object Esitleme {
    private val hv = Executors.newSingleThreadExecutor(); private val ana = Handler(Looper.getMainLooper())
    private const val IS_ANI = 4026; private const val IS_SAAT = 4027
    @Volatile var suruyor = false; private set
    @Volatile var hata = ""; private set
    val izleyen = LinkedHashSet<() -> Unit>()
    private fun haber() = ana.post { izleyen.toList().forEach { it() } }

    fun izinli(c: Context, a: Ayar = Ayar(c)): Boolean { val m = c.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager; val y = try { m.getNetworkCapabilities(m.activeNetwork ?: return false) } catch (e: Exception) { null } ?: return false
        if (!y.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)) return false; return a.mobilEsit || y.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) || y.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET) }

    /** Uygulama açılışında bir kez: eski bekleyen notlar deftere alınır, saatlik eşitleme kurulur. */
    fun kur(c0: Context) { val c = c0.applicationContext; val d = Defter.al(c)
        for ((k, m, _) in NotKuyruk.liste(c)) { d.yazidan(m); NotKuyruk.sil(c, k) }
        d.degisince = { sonra(c); com.bilgin.egemen.ekran.Anlam.tazele(c) }; isKur(c)
        d.ekTasi = { l -> l.mapNotNull { s -> val f = Ekler.dosya(c, s); if (f.length() > 0) { val y = s.copy(k = Defter.kimlik(), id = 0, d = false); f.copyTo(Ekler.dosya(c, y), true); y } else null } }
        hv.execute { try { val v = d.ekKullanilan().flatMap { listOf(Ekler.dosya(c, it).name, Ekler.dosya(c, it, "pdf").name) }.toSet(); val z = System.currentTimeMillis() - 2 * 86400_000L; File(c.filesDir, "ekler").listFiles()?.forEach { if (it.name !in v && it.lastModified() < z) it.delete() } } catch (_: Exception) {} } }
    private fun isKur(c: Context) { val s = c.getSystemService(Context.JOB_SCHEDULER_SERVICE) as JobScheduler; val ag = if (Ayar(c).mobilEsit) JobInfo.NETWORK_TYPE_ANY else JobInfo.NETWORK_TYPE_UNMETERED
        try { val b = JobInfo.Builder(IS_SAAT, ComponentName(c, EsitleServisi::class.java)).setRequiredNetworkType(ag).setPeriodic(3600_000L).setPersisted(true).build(); if (s.allPendingJobs.none { it.id == IS_SAAT && it.networkType == ag }) s.schedule(b) } catch (_: Exception) {} }
    fun ayarDegisti(c: Context) { isKur(c.applicationContext); sonra(c.applicationContext) }

    private var bekleyen: Runnable? = null
    /** Yazı durulunca eşitler; ağ uygun değilse uygun olur olmaz sistem uyandırır. */
    fun sonra(c: Context, ms: Long = 4000) { ana.post { bekleyen?.let { ana.removeCallbacks(it) }; bekleyen = Runnable { bekleyen = null; if (izinli(c)) simdi(c) else aniIs(c) }.also { ana.postDelayed(it, ms) } } }
    /** Depo'ya üst üste kaç kez ulaşılamadı; her seferinde daha geç yeniden denenir (30 sn … 30 dk). */
    @Volatile private var olmadi = 0; private val ARA = longArrayOf(30, 60, 120, 300, 900, 1800)
    private fun yeniden(c: Context) { val n = olmadi++; aniIs(c, ARA[minOf(n, ARA.size - 1)] * 1000) }
    private fun aniIs(c: Context, gecikme: Long = 0) { try { (c.getSystemService(Context.JOB_SCHEDULER_SERVICE) as JobScheduler).schedule(JobInfo.Builder(IS_ANI, ComponentName(c, EsitleServisi::class.java)).setRequiredNetworkType(if (Ayar(c).mobilEsit) JobInfo.NETWORK_TYPE_ANY else JobInfo.NETWORK_TYPE_UNMETERED).setPersisted(true).apply { if (gecikme > 0) setMinimumLatency(gecikme) }.build()) } catch (_: Exception) {} }

    /** [bitti]: başarılı mı. Aynı anda bir eşitleme sürer. */
    fun simdi(c0: Context, bitti: ((Boolean) -> Unit)? = null) { val c = c0.applicationContext; val a = Ayar(c); val d = Defter.al(c)
        if (!a.bagli || !izinli(c, a)) { bitti?.let { ana.post { it(false) } }; return }
        hv.execute { suruyor = true; haber(); var ok = false
            try {
                var giden = emptyList<Not>(); anaDa { d.once?.invoke(); giden = d.degisenler() }
                val g = JSONObject().put("notlar", d.paket(giden)).put("bilinen", d.bilinen()).toString().toByteArray()
                val h = (URL(a.adres + "/v1/egemen/esitle?istek_id=" + UUID.randomUUID()).openConnection() as HttpURLConnection).apply { connectTimeout = 12000; readTimeout = 60000; requestMethod = "POST"; doOutput = true; setRequestProperty("Authorization", "Bearer " + a.anahtar); setRequestProperty("Content-Type", "application/json"); setFixedLengthStreamingMode(g.size) }
                h.outputStream.use { it.write(g) }; val kod = h.responseCode
                if (kod == 200) { val j = JSONObject(h.inputStream.bufferedReader().readText()); anaDa { d.once?.invoke(); d.uygula(giden, j) }; a.esitSon = System.currentTimeMillis(); hata = ""; ok = true; olmadi = 0; if (d.degisenler().isNotEmpty()) sonra(c, 1500) }
                else { if (kod != 404 && kod != 401) yeniden(c); hata = if (kod == 404) "Depo'nun güncellenmesi gerekiyor." else if (kod == 401) "Depo bu telefonu tanımadı; yeniden bağlayın." else "Depo cevap vermedi ($kod)." }
                h.disconnect(); if (ok) { resimler(c, a, d); tablolar(c, a, d) }
            } catch (e: Exception) { hata = "Depo'ya ulaşılamadı; kendiliğinden yeniden denenecek."; yeniden(c) }
            suruyor = false; haber(); if (bitti != null) ana.post { bitti(ok) } } }
    private val q = { m: String -> java.net.URLEncoder.encode(m, "UTF-8") }
    /** [yol]a dosyanın kendisini yollar; döner: Depo'nun cevabı ya da null. */
    private fun yolla(a: Ayar, yol: String, b: ByteArray): JSONObject? { val h = (URL(a.adres + "/v1/egemen/" + yol + "&istek_id=" + UUID.randomUUID()).openConnection() as HttpURLConnection).apply { connectTimeout = 12000; readTimeout = 60000; requestMethod = "POST"; doOutput = true; setRequestProperty("Authorization", "Bearer " + a.anahtar); setRequestProperty("Content-Type", "application/octet-stream"); setFixedLengthStreamingMode(b.size) }
        h.outputStream.use { it.write(b) }; val r = if (h.responseCode == 200) JSONObject(h.inputStream.bufferedReader().readText()) else null; h.disconnect(); return r }
    /** Nota telefonda eklenen resimler; not gittikten sonra. Aynı satır iki kez gitse de Depo'da bir kez durur. */
    private fun resimler(c: Context, a: Ayar, d: Defter) { for ((id, k, s) in d.ekGidecek()) try { val f = Ekler.dosya(c, s); if (f.length() == 0L || f.length() > 24L shl 20) continue; val r = yolla(a, "ek?not=$id&k=" + q(s.k) + "&ad=" + q(s.dosyaAd), f.readBytes()) ?: return; anaDa { d.ekGitti(k, s.k, r.getInt("id")) } } catch (e: java.io.IOException) { aniIs(c); return } catch (_: Exception) {} }
    /** Değişen tabloların Excel kopyası Depo'da «Tablolar» klasörüne konur; notlardan sonra, biri olmazsa sonraki eşitlemede. */
    private fun tablolar(c: Context, a: Ayar, d: Defter) { for ((k, ad) in d.tabloGidecek()) try { val kt = com.bilgin.tablo.Kitap.coz(d.tabloGidiyor(k) ?: continue); val o = java.io.ByteArrayOutputStream(); com.bilgin.tablo.Xlsx.yaz(kt, o); if (yolla(a, "tablo?k=" + q(k) + "&ad=" + q(com.bilgin.cikti.Belge.dosyaAdi(ad)), o.toByteArray()) != null) d.tabloGitti(k) else return } catch (e: java.io.IOException) { aniIs(c); return } catch (_: Exception) {} }
    /** Defter ana iplikte değişir; açık not araya girmesin. */
    private fun anaDa(f: () -> Unit) { val k = java.util.concurrent.CountDownLatch(1); var h: Throwable? = null; ana.post { try { f() } catch (e: Throwable) { h = e } finally { k.countDown() } }; k.await(); h?.let { throw it } }

    /** Notun içindeki resim: bir kez iner, telefonda kalır. */
    fun resim(c0: Context, satir: Int, sonra: (File?) -> Unit) { val c = c0.applicationContext; val f = File(File(c.cacheDir, "defter").apply { mkdirs() }, "$satir.jpg"); if (f.length() > 0) { sonra(f); return }; val a = Ayar(c); if (!a.bagli || !izinli(c, a)) { sonra(null); return }
        RESIM.execute { val ok = try { val h = (URL(a.adres + "/v1/egemen/resim?satir=$satir&en=1200").openConnection() as HttpURLConnection).apply { connectTimeout = 12000; readTimeout = 40000; setRequestProperty("Authorization", "Bearer " + a.anahtar) }; if (h.responseCode != 200) false else { val y = File(f.path + ".y"); h.inputStream.use { i -> y.outputStream().use { i.copyTo(it) } }; y.renameTo(f) } } catch (e: Exception) { false }; ana.post { sonra(if (ok) f else null) } } }
    private val RESIM = Executors.newFixedThreadPool(2)
}

class EsitleServisi : JobService() {
    override fun onStartJob(p: JobParameters): Boolean { if (!Ayar(this).bagli) return false; Esitleme.kur(this); Esitleme.simdi(this) { jobFinished(p, false) }; return true }
    override fun onStopJob(p: JobParameters) = p.jobId == 4026
}
