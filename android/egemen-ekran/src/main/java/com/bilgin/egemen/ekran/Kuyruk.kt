package com.bilgin.egemen.ekran

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.job.JobInfo
import android.app.job.JobParameters
import android.app.job.JobScheduler
import android.app.job.JobService
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.os.Build
import org.json.JSONArray
import org.json.JSONObject

/** İnternet yokken sorulan haber ya da bilgi: internet gelince bakılır, nota yazılır, bildirim verilir. Üç gün içinde bakılamayan düşer. */
object Kuyruk {
    class Soru(val haber: Boolean, val soz: String, val an: Long, /** "f": alışveriş sayfası, "a": araştırma */ val tur: String = "", val adres: String = "")
    private const val IS = 4031; private const val KANAL = "egemen_arastir"; private fun d(c: Context) = c.getSharedPreferences("egemen_kuyruk", Context.MODE_PRIVATE)
    @Synchronized fun liste(c: Context, simdi: Long = System.currentTimeMillis()): List<Soru> = try { val a = JSONArray(d(c).getString("l", "[]")); (0 until a.length()).map { a.getJSONObject(it) }.map { Soru(it.getBoolean("h"), it.getString("s"), it.getLong("z"), it.optString("t"), it.optString("a")) }.filter { simdi - it.an < 3 * 86400_000L } } catch (_: Exception) { emptyList() }
    @Synchronized private fun yaz(c: Context, l: List<Soru>) { d(c).edit().putString("l", JSONArray(l.map { JSONObject().put("h", it.haber).put("s", it.soz).put("z", it.an).put("t", it.tur).put("a", it.adres) }).toString()).apply() }
    fun ekle(c: Context, haber: Boolean, soz: String) = koy(c, Soru(haber, soz, System.currentTimeMillis())); fun fiyat(c: Context, soz: String, adres: String) = koy(c, Soru(false, soz, System.currentTimeMillis(), "f", adres)); fun arastir(c: Context, soz: String) = koy(c, Soru(false, soz, System.currentTimeMillis(), "a"))
    @Synchronized private fun koy(c: Context, s: Soru) { yaz(c, (liste(c).filter { !ayni(it, s) } + s).takeLast(10)); kur(c) }
    private fun ayni(a: Soru, b: Soru) = a.haber == b.haber && a.soz == b.soz && a.tur == b.tur
    @Synchronized private fun cikar(c: Context, s: Soru) = yaz(c, liste(c).filter { !ayni(it, s) })
    private fun kur(c: Context) { try { (c.getSystemService(Context.JOB_SCHEDULER_SERVICE) as JobScheduler).schedule(JobInfo.Builder(IS, ComponentName(c, KuyrukServisi::class.java)).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setBackoffCriteria(60_000, JobInfo.BACKOFF_POLICY_EXPONENTIAL).setPersisted(true).build()) } catch (e: Exception) { android.util.Log.w("EgemenAg", "kuyruk " + e.javaClass.simpleName) } }

    fun haberBasligi(konu: String) = if (konu.isBlank()) "Öne çıkan haberler" else com.bilgin.soz.ZamanSoz.buyut(konu) + " haberleri"
    fun haberNotu(konu: String, l: List<Bilgi.Haber>) = haberBasligi(konu) + ", " + java.text.SimpleDateFormat("d MMMM", java.util.Locale("tr")).format(java.util.Date()) to l.joinToString("\n") { "• " + it.baslik + (if (it.kaynak.isEmpty()) "" else " (${it.kaynak})") }

    fun arastirmaNotu(ne: String, l: List<Bilgi.Bulgu>) = com.bilgin.soz.ZamanSoz.buyut(ne) to l.joinToString("\n") { "• ${it.yazi} (${it.kaynak})" } + "\n\nKaynaklar\n" + l.map { it.adres }.distinct().joinToString("\n")

    /** Sıradaki soruların hepsine bakar; sonunda bakılamayan kalıp kalmadığını söyler. */
    fun bak(c: Context, bitti: (kaldi: Boolean) -> Unit) { val l = liste(c); fun sira(i: Int, kaldi: Boolean) { if (i >= l.size) return bitti(kaldi); val s = l[i]
        val not = { b: String, y: String, a: String -> val n = com.bilgin.defter.Defter.al(c).yeni(b, y.lines().map { com.bilgin.defter.Metin.paragrafOku(it) }, if (a.isEmpty()) "" else "Kaynak", a); cikar(c, s); haberVer(c, b, y, n.k); sira(i + 1, kaldi) }
        val yok = { cikar(c, s); haberVer(c, "«${s.soz}» için bir şey bulamadım", "", null); sira(i + 1, kaldi) }
        if (s.tur == "f") { cikar(c, s); haberVer(c, "«${s.soz}» fiyatları", "İnternet geldi. Dokununca ucuzdan pahalıya açılır.", null, s.adres); sira(i + 1, kaldi) }
        else if (s.tur == "a") Bilgi.arastir(s.soz) { l -> if (l == null) sira(i + 1, true) else if (l.isEmpty()) yok() else arastirmaNotu(s.soz, l).let { not(it.first, it.second, "") } }
        else if (s.haber) Bilgi.haber(s.soz) { h -> if (h == null) sira(i + 1, true) else if (h.isEmpty()) yok() else haberNotu(s.soz, h).let { not(it.first, it.second, "") } }
        else Bilgi.ozet(s.soz) { o, ag -> if (o != null) not(o.ad, o.yazi, o.adres) else if (ag) yok() else sira(i + 1, true) } }; sira(0, false) }
    private fun haberVer(c: Context, b: String, y: String, k: String?, adres: String = "") { val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager; if (Build.VERSION.SDK_INT >= 26 && n.getNotificationChannel(KANAL) == null) n.createNotificationChannel(NotificationChannel(KANAL, "Araştırma sonuçları", NotificationManager.IMPORTANCE_DEFAULT).apply { enableVibration(false) })
        @Suppress("DEPRECATION") val x = (if (Build.VERSION.SDK_INT >= 26) Notification.Builder(c, KANAL) else Notification.Builder(c)).setSmallIcon(R.drawable.eg_not).setContentTitle(b).setContentText(if (adres.isNotEmpty()) y else if (k == null) "" else "Notlarınıza yazdım").setAutoCancel(true); if (y.isNotEmpty()) x.setStyle(Notification.BigTextStyle().bigText(y))
        if (k != null) x.setContentIntent(PendingIntent.getActivity(c, k.hashCode(), Intent(c, EvActivity::class.java).setData(android.net.Uri.parse("egemen-not://$k")).putExtra("ac", "not").putExtra("k", k).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE))
        if (adres.startsWith("https://")) x.setContentIntent(PendingIntent.getActivity(c, adres.hashCode(), Intent(Intent.ACTION_VIEW, android.net.Uri.parse(adres)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE))
        try { n.notify("arastir", b.hashCode(), x.build()) } catch (_: SecurityException) { } }
}
class KuyrukServisi : JobService() {
    override fun onStartJob(p: JobParameters): Boolean { Kuyruk.bak(this) { kaldi -> jobFinished(p, kaldi) }; return true }
    override fun onStopJob(p: JobParameters) = true
}
