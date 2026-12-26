package com.bilgin.egemen.ekran

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInstaller
import android.net.Uri
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

/** 1.0.10 (24.12.2026, Furkan Bey: «her defasında kabloyla yükleyemem»): uygulama kendini günceller.
 *  Kaynak SABİTTİR: işletmenin GitHub yayınları. İnen dosyanın SHA-256 özeti yayındakiyle aynı değilse kurulmaz; Android de aynı imzayı şart koşar.
 *  1.0.16: «Kendiliğinden güncellensin» açıksa (kullanıcının isteği) ekran kapalıyken sessizce kurulur; telefon izin isterse ekrana pencere açılmaz, küçük haber çıkar. */
object Guncelleyici {
    private const val YAYIN = "https://api.github.com/repos/neyapsakki/egemen/releases/latest"
    class Surum(val ad: String, val adres: String, val ozet: String, val boyut: Long)
    private val ana = Handler(Looper.getMainLooper())
    @Volatile var suruyor = false; private set
    @Volatile var durum = ""; private set
    var izle: (() -> Unit)? = null

    fun surumum(c: Context): String = c.packageManager.getPackageInfo(c.packageName, 0).versionName ?: "0"
    private fun yayin(c: Context) = if (c.packageName.endsWith(".deneme")) c.getSharedPreferences("deneme", 0).getString("yayin", YAYIN)!! else YAYIN

    private fun ac(u: String, bas: Long = 0): HttpURLConnection {
        var a = u
        for (i in 0..5) {      // GitHub dosyayı başka bir sunucusundan verir; her adım https olmalı
            val h = (URL(a).openConnection() as HttpURLConnection).apply { connectTimeout = 20000; readTimeout = 60000; instanceFollowRedirects = false; setRequestProperty("User-Agent", "Egemen"); if (bas > 0) { setRequestProperty("Range", "bytes=$bas-"); setRequestProperty("Accept-Encoding", "identity") } }
            if (h.responseCode in 300..399) { val y = URL(URL(a), h.getHeaderField("Location") ?: throw IllegalStateException("Yönlendirme bozuk.")).toString(); h.disconnect(); if (a.startsWith("https://") && !y.startsWith("https://")) throw IllegalStateException("Güvensiz adres."); a = y; continue }
            if (h.responseCode != 200 && !(bas > 0 && h.responseCode == 206)) throw IllegalStateException("Sunucu cevap vermedi (${h.responseCode}).")
            return h
        }
        throw IllegalStateException("Çok fazla yönlendirme.")
    }

    fun coz(j: JSONObject): Surum? {
        val l = j.optJSONArray("assets") ?: return null
        for (i in 0 until l.length()) { val x = l.getJSONObject(i); val o = x.optString("digest").removePrefix("sha256:").lowercase()
            if (Regex("Egemen-[\\d.]+\\.apk").matches(x.optString("name")) && Regex("[0-9a-f]{64}").matches(o)) return Surum(j.optString("tag_name").removePrefix("v"), x.getString("browser_download_url"), o, x.optLong("size")) }
        return null
    }

    /** Yeni sürüm varsa verir, yoksa null; hata yazısı ikinci değerde. */
    fun bak(c: Context, son: (Surum?, String) -> Unit) = Thread {
        var s: Surum? = null; var h = ""
        try { s = coz(JSONObject(ac(yayin(c)).inputStream.bufferedReader().use { it.readText() })) ?: throw IllegalStateException("Yayın bilgisi okunamadı."); if (!Komut.yeniMi(s.ad, surumum(c))) s = null }
        catch (e: Exception) { s = null; h = if (e is IllegalStateException) e.message ?: "" else "İnternete ulaşılamadı." }
        ana.post { son(s, h) }
    }.start()

    private fun yaz(m: String) { durum = m; ana.post { izle?.invoke() } }
    fun izinVar(c: Context) = Build.VERSION.SDK_INT < 26 || c.packageManager.canRequestPackageInstalls()
    fun izinAc(c: Context) { if (Build.VERSION.SDK_INT >= 26) c.startActivity(Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + c.packageName)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }

    @Volatile var sessiz = false; private set      // kendiliğinden kurulum: pencere açılmaz
    @Volatile var onayBekleyen = ""; private set
    fun oto(c: Context) = c.getSharedPreferences("guncelle", 0).getBoolean("oto", true)
    fun otoYaz(c: Context, v: Boolean) { c.getSharedPreferences("guncelle", 0).edit().putBoolean("oto", v).apply() }
    fun onayGerek(c: Context) { c.getSharedPreferences("guncelle", 0).edit().putString("onay", onayBekleyen).apply() }

    fun kur(c0: Context, s: Surum, kendiliginden: Boolean = false) {
        if (suruyor) return
        val c = c0.applicationContext; suruyor = true; sessiz = kendiliginden; onayBekleyen = s.ad; yaz("İniyor…")
        Thread {
            val f = File(c.cacheDir, "egemen-${s.ozet.take(16)}.yarim"); var indi = false
            c.cacheDir.listFiles()?.forEach { if (it.name != f.name && (it.name == "egemen-yeni.apk" || Regex("egemen-[0-9a-f]{16}\\.yarim").matches(it.name))) it.delete() }
            val uyanik = try { (c.getSystemService(Context.POWER_SERVICE) as android.os.PowerManager).newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK, "egemen:guncelle").apply { acquire(15 * 60_000L) } } catch (e: Exception) { null }
            try {
                Indirme.indir({ b -> ac(s.adres, b) }, f, s.boyut, s.ozet) { p -> yaz("İniyor… yüzde $p") }; indi = true
                yaz("Kuruluyor…")
                val pi = c.packageManager.packageInstaller
                val p = PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL).apply { setAppPackageName(c.packageName); setSize(f.length()); if (Build.VERSION.SDK_INT >= 31) setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED) }
                pi.openSession(pi.createSession(p)).use { t ->
                    t.openWrite("egemen", 0, f.length()).use { w -> f.inputStream().use { it.copyTo(w, 1 shl 16) }; t.fsync(w) }; f.delete()      // kurulurken uygulama kapanır; dosya geride kalmasın
                    val i = Intent(c, GuncelleAlici::class.java)
                    t.commit(PendingIntent.getBroadcast(c, 7, i, PendingIntent.FLAG_UPDATE_CURRENT or (if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0)).intentSender)
                }
            } catch (e: Exception) { if (kendiliginden && (indi || e is Indirme.Bozuk)) onayGerek(c)      // kendi kendine baştan indirip durmasın, bir dokunuş istesin
                bitti(if (e is IllegalStateException) e.message ?: "Olmadı." else if (indi) "Kurulamadı." else "Güncellenemedi: internet kesildi. Kaldığı yerden sürer.") } finally { if (indi) f.delete(); try { if (uyanik?.isHeld == true) uyanik.release() } catch (_: Exception) {} }
        }.start()
    }
    fun bitti(m: String) { suruyor = false; yaz(m) }
    fun unut() { if (!suruyor) durum = "" }
}

/** Android'in kurulum cevabı: onay isterse sorusu açılır, reddederse nedeni yazılır. */
class GuncelleAlici : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        val st = i.getIntExtra(PackageInstaller.EXTRA_STATUS, -99)
        if (Guncelleyici.sessiz && st != PackageInstaller.STATUS_SUCCESS && st != PackageInstaller.STATUS_PENDING_USER_ACTION) Guncelleyici.onayGerek(c)      // 1.0.23: kurulamayan sürüm yarım saatte bir yeniden inmesin
        when (st) {
            PackageInstaller.STATUS_PENDING_USER_ACTION -> if (Guncelleyici.sessiz) { Guncelleyici.onayGerek(c); Guncelleyici.bitti("Telefon bu sürüm için bir dokunuş istiyor.") } else { @Suppress("DEPRECATION") val s: Intent? = if (Build.VERSION.SDK_INT >= 33) i.getParcelableExtra(Intent.EXTRA_INTENT, Intent::class.java) else i.getParcelableExtra(Intent.EXTRA_INTENT)
                Guncelleyici.bitti("Telefon soruyor: «Güncelle» deyin."); try { s?.let { c.startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } } catch (_: Exception) {} }
            PackageInstaller.STATUS_SUCCESS -> Guncelleyici.bitti("Güncellendi.")
            PackageInstaller.STATUS_FAILURE_ABORTED -> Guncelleyici.bitti("Vazgeçildi.")
            PackageInstaller.STATUS_FAILURE_BLOCKED -> Guncelleyici.bitti("Telefonun koruması kurulumu durdurdu.")
            PackageInstaller.STATUS_FAILURE_STORAGE -> Guncelleyici.bitti("Telefonda yer yok.")
            else -> Guncelleyici.bitti("Kurulamadı: " + (i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE) ?: "bilinmeyen neden").take(120))
        }
    }
}
