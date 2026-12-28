package com.bilgin.egemen.ekran

import android.content.Context
import android.os.Handler
import android.os.Looper
import java.io.File
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest

/**
 * 1.0.39 — Kullanıcının isteyip indirdiği bölümler (doğal ses, sohbet, anlamca arama). Kaynak sabittir, her dosyanın SHA-256 özeti
 * yazılıdır; tutmayan dosya kullanılmaz. Yarıda kalan yerden sürer; internet gidip gelirse kendiliğinden devam eder.
 */
class Paket(private val no: String, private val kaynak: String, private val dosya: List<D>) {
    class D(val yol: String, val boy: Long, val ozet: String, ad0: String = "") { val ad = ad0.ifEmpty { yol.substringAfterLast('/') } }
    val boyut = dosya.sumOf { it.boy }; val ilkAd get() = dosya[0].ad; private val ana = Handler(Looper.getMainLooper())
    @Volatile var suruyor = false; private set; @Volatile var durum = ""; private set; @Volatile private var dur = false; var izle: (() -> Unit)? = null
    private fun p(c: Context) = c.applicationContext.getSharedPreferences("paket", 0)
    fun yer(c: Context) = File(c.filesDir, no); fun hazirMi(c: Context) = File(yer(c), "tamam").exists()
    fun isteniyor(c: Context) = p(c).getBoolean(no, false)
    private fun soyle(m: String) { durum = m; ana.post { izle?.invoke() } }
    /** Kullanıcı bir kez istedi ama yarıda kaldıysa sürdürür. */
    fun surdur(c: Context) { val s = System.currentTimeMillis(); if (suruyor || !isteniyor(c) || hazirMi(c) || !SesModeli.inebilir(c) || s - p(c).getLong("$no.t", 0) < 120_000) return; indir(c) }
    fun indir(c0: Context) { if (suruyor) return; val c = c0.applicationContext; suruyor = true; dur = false; p(c).edit().putBoolean(no, true).putLong("$no.t", System.currentTimeMillis()).apply(); soyle("İniyor…")
        Thread { val y = yer(c); y.mkdirs(); val uyanik = try { (c.getSystemService(Context.POWER_SERVICE) as android.os.PowerManager).newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK, "egemen:$no").apply { acquire(3 * 3600_000L) } } catch (_: Exception) { null }
            try { val kalan = boyut - dosya.sumOf { d -> File(y, d.ad).let { if (it.exists()) it.length() else File(y, d.ad + ".yarim").length() } }; if (y.usableSpace < kalan + 300_000_000) throw IllegalStateException("Telefonda yer yok; ${(kalan + 300_000_000 - y.usableSpace) / 1_000_000 + 1} MB boşaltın.")
                var bitti = 0L; for (d in dosya) { tek(c, y, d, bitti); bitti += d.boy }; File(y, "tamam").writeText("1"); suruyor = false; soyle("")
            } catch (e: Exception) { suruyor = false; soyle(if (e is IllegalStateException) e.message ?: "Olmadı." else "İnternet kesildi; gelince kaldığı yerden sürer.") } finally { try { if (uyanik?.isHeld == true) uyanik.release() } catch (_: Exception) {} } }.start() }
    private fun tek(c: Context, y: File, d: D, once: Long) { val f = File(y, d.ad); if (f.length() == d.boy) return      // özeti indirilirken denetlendi
        val g = File(y, d.ad + ".yarim"); var olmadi = 0; var yuzde = -1
        while (g.length() < d.boy) { val b = g.length()
            try { val h = (URL(if (d.yol.startsWith("https://")) d.yol else kok(c) + d.yol).openConnection() as HttpURLConnection).apply { connectTimeout = 20000; readTimeout = 30000; setRequestProperty("Accept-Encoding", "identity"); if (b > 0) setRequestProperty("Range", "bytes=$b-") }
                val ek = h.responseCode == 206; if (!ek && h.responseCode != 200) throw java.io.IOException("cevap ${h.responseCode}"); var n = if (ek) b else 0L
                h.inputStream.use { i -> FileOutputStream(g, ek).use { o -> val t = ByteArray(1 shl 17); while (true) { if (dur) throw IllegalStateException("Durduruldu."); val k = i.read(t); if (k < 0) break; o.write(t, 0, k); n += k; if (k > 0) olmadi = 0; val q = ((once + n) * 100 / boyut).toInt(); if (q != yuzde) { yuzde = q; soyle("İniyor… yüzde $q") } } } }
            } catch (e: java.io.IOException) { if (++olmadi > 6) throw e; soyle("Bağlantı bekleniyor… yüzde ${(once + g.length()) * 100 / boyut}"); for (i in 0 until olmadi * 5) { if (dur) throw IllegalStateException("Durduruldu."); Thread.sleep(1000) } } }
        if (boyut > 500_000_000) soyle("Denetleniyor…"); if (g.length() != d.boy || ozet(g) != d.ozet) { g.delete(); throw IllegalStateException("Dosya bozuk indi. Yeniden deneyin.") }; if (!g.renameTo(f)) throw IllegalStateException("Dosya yazılamadı.") }
    fun durdur(c: Context) { dur = true; p(c).edit().putBoolean(no, false).apply() }
    fun sil(c: Context) { durdur(c); File(yer(c), "tamam").delete(); yer(c).listFiles()?.forEach { it.deleteRecursively() }; soyle("") }
    /** Denemede dosyalar elden konabilsin diye. */
    private fun kok(c: Context) = if (c.packageName.endsWith(".deneme")) c.getSharedPreferences("deneme", 0).getString("paket", kaynak)!! else kaynak
    private fun ozet(f: File): String { val o = MessageDigest.getInstance("SHA-256"); f.inputStream().use { i -> val b = ByteArray(1 shl 18); while (true) { val k = i.read(b); if (k < 0) break; o.update(b, 0, k) } }; return o.digest().joinToString("") { "%02x".format(it) } }
    companion object {
        /** 1.0.42: sohbet beyni kaldırıldı (telefonu donduruyordu). İndirilmiş ya da yarım kalmış dosyası silinir, indirme bir daha başlamaz. */
        fun eskiBeyniSil(c0: Context) { val c = c0.applicationContext; val l = listOf("sohbet-4", "sohbet-2"); val s = c.getSharedPreferences("paket", 0); if (l.any { s.contains(it) }) s.edit().apply { l.forEach { remove(it); remove("$it.t") } }.apply(); val y = l.map { File(c.filesDir, it) }.filter { it.exists() }; if (y.isNotEmpty()) Thread { y.forEach { it.deleteRecursively() }; try { c.cacheDir.listFiles()?.filter { "gemma" in it.name.lowercase() || it.name.endsWith(".xnnpack_cache") }?.forEach { it.deleteRecursively() } } catch (_: Exception) {}; android.util.Log.i("Egemen", "sohbet beyni silindi") }.start() }
        fun hepsi() = listOf(SesUret.paket, Anlam.paket, Kulak.paket, SesModeli.yeni, Buyuk.paket) }
}
