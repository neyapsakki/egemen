package com.bilgin.egemen.ekran

import android.app.AlarmManager
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import com.bilgin.soz.Is
import org.json.JSONArray
import org.json.JSONObject

/** 1.0.50 — «Bir saat sonra sesi aç», «feneri on dakika sonra kapat»: telefonun alarmıyla, uygulama kapalıyken de yapılır. Yalnız ses, fener ve müzik durdurma. */
object SonraIsi {
    const val EYLEM = "com.bilgin.egemen.SONRA"
    private fun p(c: Context) = c.applicationContext.getSharedPreferences("egemen_sonra", Context.MODE_PRIVATE)
    private fun oku(c: Context): List<Pair<String, Long>> = try { val a = JSONArray(p(c).getString("l", "[]")); (0 until a.length()).map { a.getJSONObject(it).let { o -> o.getString("ne") to o.getLong("ms") } } } catch (_: Exception) { emptyList() }
    private fun yaz(c: Context, l: List<Pair<String, Long>>) { p(c).edit().putString("l", JSONArray(l.map { JSONObject().put("ne", it.first).put("ms", it.second) }).toString()).commit() }
    private fun niyet(c: Context) = PendingIntent.getBroadcast(c, 11, Intent(c, HatirlatAlici::class.java).setAction(EYLEM), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    /** Zil sesine dokunmak için kullanıcının bir kez verdiği izin. */
    fun zilIzni(c: Context) = (c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).isNotificationPolicyAccessGranted
    fun ekle(c: Context, ne: String, ms: Long) { yaz(c, oku(c).filter { it.first != ne } + (ne to ms)); kur(c) }
    fun sil(c: Context, ne: String) { yaz(c, oku(c).filter { it.first != ne }); kur(c) }
    fun kur(c: Context) { val am = c.getSystemService(Context.ALARM_SERVICE) as AlarmManager; val t = oku(c).minOfOrNull { it.second }; if (t == null) { am.cancel(niyet(c)); return }; try { am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, niyet(c)) } catch (_: SecurityException) { am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, niyet(c)) } }
    /** Zamanı gelenleri yapar. Telefon kapalıyken saati geçen fener açma yapılmaz; ses açma ve kapatmalar geç de olsa yapılır. */
    fun bak(c: Context) { val s = System.currentTimeMillis(); val l = oku(c); val gelen = l.filter { it.second <= s + 1000 }; if (gelen.isNotEmpty()) { yaz(c, l - gelen.toSet()); for ((ne, ms) in gelen.sortedBy { it.second }) if (s - ms < 600_000 || ne == "sesac" || ne == "fenerkapa") try { yap(c, ne) } catch (_: Exception) {} }; kur(c) }
    fun yap(c: Context, ne: String): String { val t = TelefonIsi(c); return when (ne) { "sessiz" -> t.ses(Is.Ses(0)); "sesac" -> t.ses(Is.Ses(3)); "fenerac" -> t.fener(true); "fenerkapa" -> t.fener(false); else -> t.medya("dur") } }
}
