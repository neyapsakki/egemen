package com.bilgin.egemen.ekran

import android.content.Context
import android.os.Handler
import android.os.Looper
import com.bilgin.yaz.IkiKulak
import com.bilgin.yaz.SesOzellik
import com.bilgin.yaz.SesTanima
import java.util.concurrent.Executors

/**
 * 1.0.46 — İkinci kulak: Türkçe ve İngilizceyi birlikte öğrenmiş küçük ses tanıma (oayk/zipformer-asr-turkish-v2, Apache-2.0, 29 MB). Türkçeyi asıl tanıma yazar;
 * söz bitince bu bir kez daha dinler ve yalnız yabancı adları düzeltir. Sesi telefondan çıkarmaz. Kullanılmayınca bellekten çıkar; telefon yavaşsa kendini kapatır.
 */
object Kulak {
    val paket = Paket("kulak-1", "https://huggingface.co/oayk/zipformer-asr-turkish-v2/resolve/555093f5506d3cb11d99f39e1bc947ea6d21a218/offline-full-context/", listOf(
        Paket.D("tokens.txt", 12592, "c36bbc904e5578de3af599b0c713622205c488862be98cebe094e1c4c9906600", "heceler.txt"), Paket.D("joiner.int8.onnx", 333193, "67bf0bb41dc2768e4ca5f2826e1a3c8153ac7ebcface1ac8c38c3b373528b197", "birlestirici.onnx"),
        Paket.D("decoder.int8.onnx", 445711, "b338c2db65f6d204c6f64932b3ea7eeaf49e10983273100c2b9e3413fac32892", "cozucu.onnx"), Paket.D("encoder.int8.onnx", 28150751, "9b8b392c7c283f6d7899c7042b3f3d0ad12f77f9719905fb198e4a56a2380824", "tam.onnx")))
    private val ana = Handler(Looper.getMainLooper()); private val sira = Executors.newSingleThreadExecutor { Thread(it, "egemen-kulak").apply { isDaemon = true } }
    private var motor: SesTanima? = null; private var sayac = 0; @Volatile private var yavas = 0; @Volatile private var nesil = 0
    /** En uzun söz (saniye); daha uzununda yalnız asıl tanıma. */
    const val EN_UZUN = 25; private const val KARE = 32000

    fun uygun(c: Context): Boolean { val am = c.getSystemService(Context.ACTIVITY_SERVICE) as android.app.ActivityManager; val m = android.app.ActivityManager.MemoryInfo().also { am.getMemoryInfo(it) }; return !am.isLowRamDevice && m.totalMem > 3_500_000_000L && !m.lowMemory }
    fun acik(c: Context) = !SesModeli.yeniMi(c) && yavas < 3 && Ayar(c).kulak && paket.hazirMi(c) && uygun(c)
    /** Kapatılmadıysa kendiliğinden iner (asıl tanıma indikten sonra). */
    fun oto(c: Context) { val p = c.getSharedPreferences("kulak", 0); val s = System.currentTimeMillis(); if (SesModeli.yeniMi(c) || !Ayar(c).kulak || paket.suruyor || paket.hazirMi(c) || !SesModeli.hazirMi(c) || !uygun(c) || !SesModeli.inebilir(c) || s - p.getLong("t", 0) < 600_000) return; p.edit().putLong("t", s).apply(); paket.indir(c) }
    fun birak() { nesil++; sira.execute { motor?.close(); motor = null } }

    /** [pcm]: 16 kHz tek kanal. Sonuç arka iplikte verilir; olmadıysa null. */
    fun dinle(c0: Context, pcm: ByteArray, ipucu: com.bilgin.yaz.Ipucu?, sonra: (String?) -> Unit) { val c = c0.applicationContext; if (!acik(c) || pcm.size < KARE / 2 || pcm.size > EN_UZUN * KARE) { sonra(null); return }; val n = ++nesil
        sira.execute { var r: String? = null; val t0 = System.nanoTime()
            try { val s = motor ?: SesTanima(paket.yer(c), 2).also { motor = it }; val t = System.nanoTime(); val oz = SesOzellik(); oz.ekle(pcm); oz.bitir(); r = s.tamMetin(oz, true, ipucu) { n != nesil }; val sn = (System.nanoTime() - t) / 1e9; if (sn > 2.5 && sn > pcm.size / KARE.toDouble()) yavas++ else yavas = 0 } catch (e: Throwable) { android.util.Log.w("Egemen", "kulak", e); yavas++ }
            android.util.Log.i("EgemenKulak", "${(System.nanoTime() - t0) / 1_000_000} ms, ${pcm.size * 1000L / KARE} ms ses" + if (c.packageName.endsWith(".deneme")) " → $r" else ""); sonra(r); val k = ++sayac; ana.postDelayed({ sira.execute { if (k == sayac) { motor?.close(); motor = null } } }, 120_000) } }
    /** Arka iplikten çağrılır: en çok [ms] bekler. */
    fun bekle(c: Context, pcm: ByteArray, ipucu: com.bilgin.yaz.Ipucu?, ms: Long): String? { val q = java.util.concurrent.ArrayBlockingQueue<String>(1); dinle(c, pcm, ipucu) { q.offer(it ?: "") }; return q.poll(ms, java.util.concurrent.TimeUnit.MILLISECONDS)?.ifBlank { null } }
    /** Söz bittikten sonra ikinci kez dinlemeye değer mi: kendi kısa işleri («alarm kur», «sesi kıs») için gerekmez. */
    fun gerekMi(m: String): Boolean { val s = com.bilgin.soz.Zincir.temizle(m); val i = com.bilgin.soz.Isler.coz(s, com.bilgin.soz.An.simdi()); return i == null || i is com.bilgin.soz.Is.Not || i is com.bilgin.soz.Is.Mesaj || i is com.bilgin.soz.Is.Medya || i is com.bilgin.soz.Is.NotAra || i is com.bilgin.soz.Is.Bas }
}
