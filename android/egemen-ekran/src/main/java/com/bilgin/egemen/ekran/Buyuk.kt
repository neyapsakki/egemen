package com.bilgin.egemen.ekran

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.util.Log
import com.bilgin.yaz.BuyukTanima
import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean

/**
 * 1.0.50 — Yazı yazarken internetsiz, daha doğru ses tanıma. Kullanıcı isterse iner. Yazı yine hemen küçük tanımadan çıkar; söz bitince bu, sesin tamamını dinler ve doğrusunu koyar.
 * Kullanılmayınca iki dakikada bellekten çıkar; telefon yavaşsa ya da belleği daraldıysa kendini kapatır, küçük tanımayla sürer. Ses telefondan çıkmaz.
 */
object Buyuk {
    private const val BIZIM = "https://raw.githubusercontent.com/neyapsakki/egemen/0ef96471f7f37c13a9817eb7917b74e008e8d5fe/"
    private const val ASIL = "https://huggingface.co/erayyapagci/balbal-v2-manas/resolve/7a82e5b2fe2a4c97cbdd85b9c0bcf5b24f3517ca/"
    val paket = Paket("ses-3", BIZIM, listOf(
        Paket.D("bilgi.txt", 1732, "b45e49f7b6f4dc52e0e8bcdff2a555c4f92b6d6827ef70fb8d02dcd20084213f"),
        Paket.D("sicaklik.txt", 150, "b6ca29aa77b1e057cc6b1cd4c2c4c9a5befe5fcf340e67723a93160d00e80b58"),
        Paket.D("p0.onnx", 22925004, "3d2baca174b384c18dac9ba161f59e6ca9cc0611dac7c2dc25b4825c2fb6e41b"),
        Paket.D("p1.onnx", 193138, "652d98b44623ac0d53a1678dd7b4f95658a46cd01a121b786c26fe265d8c88ce"),
        Paket.D("p2.onnx", 129831, "303462fe92131e419fe7f1620ec6ab2b738ce37cb387cbd8b2529c79929aa9f4"),
        Paket.D("p3.onnx", 103908, "bda06a269777395ae6e8c7eef0028d6e94483909be8da7d0d79acb6dab90f0f4"),
        Paket.D(ASIL + "tokenizer/tokenizer.vocab", 49039, "c1ac2a67e5f2a10f85102208a5ff6bc5c38ac8975b7114d23f0773b84bc7a938"),
        Paket.D(ASIL + "mem-efficient/onnx/model.onnx.data", 202392128, "6b962eae91bf9c9864eb8a1dc41004fead109fe09116ac9f885f4fb712e2bbe0"),
        Paket.D(ASIL + "lm/model.binary", 692072338, "89b212bfb8b6949ea174c7a2ee0f3b691f0d1538123a29289833f006c911a8b7")))
    private val ana = Handler(Looper.getMainLooper())
    private val sira = Executors.newSingleThreadExecutor { Thread({ try { android.os.Process.setThreadPriority(5) } catch (_: Exception) {}; it.run() }, "egemen-buyuk").apply { isDaemon = true } }
    private var motor: BuyukTanima? = null; private var sayac = 0
    @Volatile private var yavas = 0
    /** En uzun söz (saniye); daha uzununda küçük tanıma sürer. Uzun söz konuşurken dinlendiği için bitince bekletmez. */
    const val EN_UZUN = 900
    /** Yazının düzelmesi en çok bu kadar beklenir (ms). */
    const val EN_COK_BEKLE = 40_000L
    private const val SANIYE = 32000

    private fun bellek(c: Context) = android.app.ActivityManager.MemoryInfo().also { (c.getSystemService(Context.ACTIVITY_SERVICE) as android.app.ActivityManager).getMemoryInfo(it) }
    fun sigar(c: Context) = bellek(c).totalMem > 4_800_000_000L
    private fun dar(c: Context) = bellek(c).let { it.lowMemory || motor == null && it.availMem < 900_000_000L }
    fun acik(c: Context) = Ayar(c).buyukSes && yavas < 3 && paket.hazirMi(c) && sigar(c)

    /** Mikrofon açılınca çağrılır: kullanıcı konuşurken hazır olsun, sonunda beklenmesin. */
    fun hazirla(c0: Context) { val c = c0.applicationContext; if (acik(c)) sira.execute { ac(c); dinlen() } }
    private fun ac(c: Context): BuyukTanima? {
        motor?.let { return it }
        if (dar(c)) return null
        val t0 = System.nanoTime()
        return try { BuyukTanima(paket.yer(c), Runtime.getRuntime().availableProcessors().coerceIn(2, 4)).also { motor = it; Log.i("EgemenBuyuk", "açıldı ${(System.nanoTime() - t0) / 1_000_000} ms") } }
        catch (e: Throwable) { Log.w("Egemen", "büyük ses", e); yavas += 3; null }
    }
    private fun dinlen() { val k = ++sayac; ana.postDelayed({ sira.execute { if (k == sayac) kapat() } }, 120_000) }
    private fun kapat() { motor?.close(); motor = null }
    /** Yazarken gelen ses; büyük tanıma dolan parçayı konuşma sürerken dinler. */
    class Tampon : java.io.ByteArrayOutputStream() { @Synchronized fun kes(a: Int, b: Int): ByteArray = buf.copyOfRange(a, minOf(b, count)) }
    fun ilerle(c0: Context, t: Tampon, a: BuyukTanima.Akis) { if (t.size() <= a.sinir || a.iptal || !a.surer.compareAndSet(false, true)) return; val c = c0.applicationContext
        sira.execute { try { val s = System.nanoTime(); val b = a.sinir; val m = if (a.iptal || !acik(c)) null else ac(c); if (m != null) { m.ilerlet(a, { t.size() }, t::kes) { a.iptal }; val g = (System.nanoTime() - s) / 1e9; val sn = (a.sinir - b) / SANIYE.toDouble(); if (sn > 0 && g > sn * 1.5) yavas++ else if (g < sn * .7) yavas = 0; Log.i("EgemenBuyuk", "konuşurken %.0f sn ses, %.2f sn".format(sn, g)) } } catch (e: Throwable) { if (!a.iptal) { Log.w("Egemen", "büyük ses", e); yavas++ } } finally { a.surer.set(false) }; dinlen() } }
    fun birak() { sira.execute { kapat() } }

    /** [pcm]: 16 kHz tek kanal. Sonuç arka iplikte bir kez verilir; olmadıysa ya da çok sürdüyse null: küçük tanımanınki kalır. */
    fun dinle(c0: Context, pcm: ByteArray, bekle: Long = EN_COK_BEKLE, enUzun: Int = EN_UZUN, akis: BuyukTanima.Akis? = null, sonra: (String?) -> Unit) {
        val c = c0.applicationContext
        if (!acik(c) || pcm.size < SANIYE / 2 || pcm.size > enUzun * SANIYE) { sonra(null); return }
        val vaz = AtomicBoolean(false); val verildi = AtomicBoolean(false); fun ver(r: String?) { if (verildi.compareAndSet(false, true)) sonra(r) }
        ana.postDelayed({ vaz.set(true); ver(null) }, bekle)
        val sn = pcm.size / SANIYE.toDouble()
        sira.execute {
            var r: String? = null
            try {
                val m = if (vaz.get()) null else ac(c)
                if (m != null) {
                    val t = System.nanoTime(); r = m.bitir(akis ?: BuyukTanima.Akis(), pcm) { vaz.get() }; val g = (System.nanoTime() - t) / 1e9
                    if (g > 4 && g > sn * .7) yavas++ else yavas = 0
                    Log.i("EgemenBuyuk", "%.1f sn ses, %.2f sn".format(sn, g) + if (c.packageName.endsWith(".deneme")) " → $r" else "")
                }
            } catch (e: Throwable) { Log.w("Egemen", "büyük ses", e); yavas++ }
            ver(r?.ifBlank { null }); dinlen()
        }
    }
    /** Arka iplikten çağrılır, bitene kadar bekler. */
    fun yaz(c: Context, pcm: ByteArray, bekle: Long = EN_COK_BEKLE, enUzun: Int = EN_UZUN): String? { val q = ArrayBlockingQueue<String>(1); dinle(c, pcm, bekle, enUzun) { q.offer(it ?: "") }; return q.poll(bekle + 1000, TimeUnit.MILLISECONDS)?.ifBlank { null } }
}
