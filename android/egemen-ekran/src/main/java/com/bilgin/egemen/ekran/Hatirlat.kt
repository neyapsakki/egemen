package com.bilgin.egemen.ekran

import android.app.AlarmManager
import android.app.Activity
import android.app.Application
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.ContentProvider
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.database.Cursor
import android.media.AudioAttributes
import android.media.RingtoneManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale
import java.util.concurrent.Executors
import com.bilgin.egemen.ekran.HatirlatMantik.Is

/** Hatırlatmalar telefonun içinde durur ve telefonun alarmıyla çalar: internet, sunucu, bilgisayar gerekmez. Titreşim yoktur. */
object Hatirlat {
    private const val KANAL = "egemen_hatirlatma"
    const val CAL = "com.bilgin.egemen.HATIRLAT_CAL"; const val TAMAM = "com.bilgin.egemen.HATIRLAT_TAMAM"; const val ERTELE = "com.bilgin.egemen.HATIRLAT_ERTELE"; const val ERTELE1 = "com.bilgin.egemen.HATIRLAT_ERTELE1"; const val YETER = "com.bilgin.egemen.HATIRLAT_YETER"; const val SUS = "com.bilgin.egemen.HATIRLAT_SUS"
    private val hv = Executors.newSingleThreadExecutor(); private val ana = Handler(Looper.getMainLooper()); private val kilit = Any()
    /** Telefon yeniden başlamış, kilidi daha hiç açılmamış: uygulamanın öbür verileri okunamaz. */
    fun kilitli(c: Context) = Build.VERSION.SDK_INT >= 24 && !(c.getSystemService(Context.USER_SERVICE) as android.os.UserManager).isUserUnlocked
    private val AYNA = listOf("liste", "kurallar", "bekleyen", "gecmis", "kuyruk", "ekranda"); private val AYNA_KUME = listOf("calinan", "israrli", "sessiz", "alarm", "birinci", "cevapsiz"); private var aynaBakildi = false
    @android.annotation.TargetApi(24) private fun ayna(c: Context) = c.applicationContext.createDeviceProtectedStorageContext().getSharedPreferences("egemen_hatirlat_kilitli", Context.MODE_PRIVATE)
    private fun kopyala(k: android.content.SharedPreferences, h: android.content.SharedPreferences): Boolean { val e = h.edit(); var n = 0; for (a in AYNA) { val v = k.getString(a, null); if (v != h.getString(a, null)) { e.putString(a, v); n++ } }; for (a in AYNA_KUME) { val v = k.getStringSet(a, null)?.toSet(); if (v != h.getStringSet(a, null)) { e.putStringSet(a, v); n++ } }; if (n > 0) e.commit(); return n > 0 }
    /**
     * Hatırlatmaların kaydı. 1.0.31: gece kendiliğinden yeniden başlayan telefonda kilit açılmadan da çalsın diye listenin bir kopyası kilitliyken okunabilen yerde durur;
     * kilitliyken o kullanılır, kilit açılınca orada olanlar (çalan, ertelenen, kapatılan) asıl kayda geçer.
     */
    private fun p(c: Context): android.content.SharedPreferences { val asil = { c.applicationContext.getSharedPreferences("egemen_hatirlat", Context.MODE_PRIVATE) }; if (Build.VERSION.SDK_INT < 24 || aynaBakildi) return asil()
        val y = ayna(c); if (kilitli(c)) { if (!y.getBoolean("kilitliyken", false)) y.edit().putBoolean("kilitliyken", true).commit(); return y }
        aynaBakildi = true; if (y.getBoolean("kilitliyken", false)) { if (y.contains("liste")) kopyala(y, asil()); y.edit().remove("kilitliyken").commit() }; return asil() }
    private fun aynala(c: Context) { if (Build.VERSION.SDK_INT >= 24 && !kilitli(c)) try { kopyala(p(c), ayna(c)) } catch (_: Exception) {} }

    // ---- saklama
    private fun oku(s: String?): List<Is> = try { val a = JSONArray(s ?: "[]"); (0 until a.length()).map { val o = a.getJSONObject(it); Is(o.optInt("id"), o.getString("metin"), o.getLong("ms"), o.optString("tekrar"), o.optBoolean("yerel")) } } catch (e: Exception) { emptyList() }
    private fun yaz(l: List<Is>) = JSONArray(l.map { JSONObject().put("id", it.id).put("metin", it.metin).put("ms", it.ms).put("tekrar", it.tekrar).put("yerel", it.yerel) }).toString()
    fun liste(c: Context) = oku(p(c).getString("liste", null))
    private fun calinan(c: Context): Set<String> = p(c).getStringSet("calinan", emptySet())!!.toSet()
    private fun calindi(c: Context, a: Collection<String>) { val sinir = System.currentTimeMillis() - 2 * HatirlatMantik.ESKI_MS; p(c).edit().putStringSet("calinan", (calinan(c) + a).filter { (it.substringBefore('|').toLongOrNull() ?: 0) > sinir }.toSet()).commit() }
    /** Çalmış, henüz basılmamış: anahtar → (son çalma, kaç kez) */
    private fun bekleyen(c: Context): MutableMap<String, Pair<Long, Int>> { val m = HashMap<String, Pair<Long, Int>>(); try { val o = JSONObject(p(c).getString("bekleyen", "{}")!!); for (k in o.keys()) { val a = o.getJSONArray(k); m[k] = a.getLong(0) to a.getInt(1) } } catch (_: Exception) {}; return m }
    private fun bekleyenYaz(c: Context, m: Map<String, Pair<Long, Int>>) { val o = JSONObject(); m.forEach { (k, v) -> o.put(k, JSONArray().put(v.first).put(v.second)) }; p(c).edit().putString("bekleyen", o.toString()).commit() }
    private fun kuyrugaKoy(c: Context, i: Is, ne: String) { if (i.id <= 0) return; val a = try { JSONArray(p(c).getString("kuyruk", "[]")) } catch (e: Exception) { JSONArray() }; a.put(JSONObject().put("id", i.id).put("metin", i.metin).put("ms", i.ms).put("ne", ne)); p(c).edit().putString("kuyruk", a.toString()).commit() }

    fun izinVar(c: Context) = (c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).let { n -> n.areNotificationsEnabled() && Build.VERSION.SDK_INT >= 26 && (n.getNotificationChannel(KANAL)?.importance ?: 4) >= 3 }
    fun saatYaz(ms: Long): String { val b = Calendar.getInstance(); val z = Calendar.getInstance().apply { timeInMillis = ms }; val s = SimpleDateFormat("HH:mm", Locale.US).format(z.time)
        val f = z.get(Calendar.DAY_OF_YEAR) - b.get(Calendar.DAY_OF_YEAR) + 365 * (z.get(Calendar.YEAR) - b.get(Calendar.YEAR)); return (if (f == 0) "bugün " else if (f == 1) (if (z.get(Calendar.HOUR_OF_DAY) < 5 && b.get(Calendar.HOUR_OF_DAY) >= 18) "bu gece " else "yarın ") else SimpleDateFormat("d MMMM ", Locale("tr")).format(z.time)) + s }

    // ---- alarm
    private fun niyet(c: Context, eylem: String, i: Is? = null, no: Int = 0): PendingIntent = PendingIntent.getBroadcast(c, no, Intent(c, HatirlatAlici::class.java).setAction(eylem).apply { if (i != null) { data = Uri.parse("egemen-hatirlat://" + eylem.hashCode() + "/" + i.ms + "/" + i.metin.hashCode()); putExtra("is", yaz(listOf(i))) } }, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    /** «Kapatana kadar çal»: ses susmaz, kilitli ekranda tam sayfa açılır. İki dakikada kendiliğinden susar, 5 dakika sonra yine çalar. */
    fun israrli(c: Context, metin: String) = metin in p(c).getStringSet("israrli", emptySet())!!
    fun israr(c: Context, metin: String, v: Boolean) { val s = p(c).getStringSet("israrli", emptySet())!!; if ((metin in s) != v) p(c).edit().putStringSet("israrli", if (v) s + metin else s - metin).commit() }
    // ---- 1.0.36: alarm ve hatırlatma kapatılana kadar sesli çalar. Alarm hep seslidir; hatırlatmayı kullanıcı sessiz yapabilir.
    private const val CALAN = "egemen_alarm_calan"
    fun alarmMi(c: Context, metin: String) = metin in p(c).getStringSet("alarm", emptySet())!!
    fun alarm(c: Context, metin: String, v: Boolean) = kume(c, "alarm", metin, v)
    fun sessizMi(c: Context, metin: String) = !alarmMi(c, metin) && metin in p(c).getStringSet("sessiz", emptySet())!!
    fun sessiz(c: Context, metin: String, v: Boolean) { kume(c, "sessiz", metin, v); aynala(c) }
    private fun kume(c: Context, ad: String, metin: String, v: Boolean) { val s = p(c).getStringSet(ad, emptySet())!!; if ((metin in s) != v) p(c).edit().putStringSet(ad, if (v) s + metin else s - metin).commit() }
    @android.annotation.TargetApi(26) private fun calanKanal(c: Context) { val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager; if (n.getNotificationChannel(CALAN) == null) n.createNotificationChannel(NotificationChannel(CALAN, "Çalan alarm", NotificationManager.IMPORTANCE_HIGH).apply { description = "Ses Egemen'in kendisinden gelir"; enableVibration(false); setSound(null, null); lockscreenVisibility = Notification.VISIBILITY_PUBLIC; setBypassDnd(true) }) }
    /** Telefon elde ve açıkken kart zaten ekranda: bildirim onun altında ikinci kez belirmesin diye sessizce çekmecede durur. */
    private const val SAKIN = "egemen_calan_sakin"
    private fun elde(c: Context) = EkranServisi.BU != null && (c.getSystemService(Context.POWER_SERVICE) as android.os.PowerManager).isInteractive && !(c.getSystemService(Context.KEYGUARD_SERVICE) as android.app.KeyguardManager).isKeyguardLocked
    @android.annotation.TargetApi(26) private fun calanYer(c: Context): String { if (!elde(c)) { calanKanal(c); return CALAN }; val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager; if (n.getNotificationChannel(SAKIN) == null) n.createNotificationChannel(NotificationChannel(SAKIN, "Çalan alarm (telefon elinizdeyken)", NotificationManager.IMPORTANCE_LOW).apply { enableVibration(false); setSound(null, null); lockscreenVisibility = Notification.VISIBILITY_PUBLIC }); return SAKIN }
    /** Çalarken görünen bildirim; sesi [CalServisi] çalar. */
    @android.annotation.TargetApi(26) fun calanBildirim(c: Context, i: Is): Notification { val yer = calanYer(c); return bildirim(c, i, yer, saatYaz(i.ms).replaceFirstChar { if (it == 'i') "İ" else it.uppercase() } + if (i.tekrar.isNotEmpty()) " · " + i.tekrar else "", true).setOngoing(true).setDeleteIntent(niyet(c, SUS, i)).apply { if (yer == CALAN) setFullScreenIntent(calSayfa(c, i), true) }.build() }
    private fun calSayfa(c: Context, i: Is) = PendingIntent.getActivity(c, no(i), Intent(c, CalActivity::class.java).setData(Uri.parse("egemen-hatirlat://cal/" + i.ms + "/" + i.metin.hashCode())).putExtra("k", yaz(listOf(i))).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    // ---- çalan hatırlatma ekranda, bütün uygulamaların üstünde durur; yalnız ✕ (ya da erteleme) kaldırır. Kartı EkranServisi çizer.
    fun ekranda(c: Context): List<Is> = oku(p(c).getString("ekranda", null))
    private fun ekrandaYaz(c: Context, l: List<Is>) { p(c).edit().putString("ekranda", yaz(l)).commit(); ana.post { EkranServisi.BU?.uyariCiz() } }
    // 1.0.38: ilk «Tamam» yalnız susturur, uyuyakalınırsa diye üç dakika sonra bir daha çalar; ikinci «Tamam» tamamen kapatır.
    fun birinci(c: Context, metin: String) = metin in p(c).getStringSet("birinci", emptySet())!!
    /** Birazdan bir daha çalacak mı (ya da sessizse yeniden çıkacak mı). */
    fun yineVar(c: Context, metin: String) = bekleyen(c).keys.any { it.substringAfter('|') == metin }
    fun cevapsiz(c: Context, metin: String) = metin in p(c).getStringSet("cevapsiz", emptySet())!!
    /** Ses kendiliğinden bitti, kimse basmadı: üç dakika sonra yine; onuncu da cevapsız kaldıysa susar ve bunu yazar. */
    @android.annotation.TargetApi(26) fun sesBitti(c: Context, k: String) { synchronized(kilit) { val b = bekleyen(c); val v = b[k] ?: return; val i = ekranda(c).firstOrNull { it.anahtar == k || it.metin == k.substringAfter('|') } ?: Is(0, k.substringAfter('|'), k.substringBefore('|').toLongOrNull() ?: System.currentTimeMillis())
        val son = v.second >= HatirlatMantik.EN_COK_CALMA; if (son) { b.remove(k); kume(c, "cevapsiz", i.metin, true); kume(c, "birinci", i.metin, false) } else b[k] = System.currentTimeMillis() to v.second; bekleyenYaz(c, b); dursun(c, i, if (son) "${HatirlatMantik.EN_COK_CALMA} kez çaldı, cevap verilmedi" else saatYaz(i.ms)); kur(c); ana.post { EkranServisi.BU?.uyariCiz() } } }
    /** Çalmazken ekranda kalan: kartı ekran yardımcısı çizer, o kapalıysa sessiz bildirim durur. */
    @android.annotation.TargetApi(26) private fun dursun(c: Context, i: Is, yazi: String) { val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager; if (EkranServisi.BU != null) n.cancel("hatirlat", no(i)) else { calanKanal(c); n.notify("hatirlat", no(i), bildirim(c, i, CALAN, yazi).setOngoing(true).setOnlyAlertOnce(true).build()) } }
    /** İlk basış: ses kesilir, hatırlatma ekranda kalır, üç dakika sonra bir daha çalar. İkinci basış tamamen kapatır. */
    @android.annotation.TargetApi(26) fun sustur(c: Context, i: Is): Unit = synchronized(kilit) { if (CalServisi.su.substringAfter('|') == i.metin) CalServisi.dur(c); val sz = sessizMi(c, i.metin); if (birinci(c, i.metin) || sz && !AlarmSes.ikiTamam(c)) { basildi(c, i, TAMAM); return@synchronized }; val b = bekleyen(c); val eski = b.keys.filter { it.substringAfter('|') == i.metin }; val kac = eski.maxOfOrNull { b[it]!!.second } ?: 1; eski.forEach { b.remove(it) }
        if (AlarmSes.ikiTamam(c)) { b[i.anahtar] = System.currentTimeMillis() to minOf(kac, HatirlatMantik.EN_COK_CALMA - 1); kume(c, "birinci", i.metin, true) }; bekleyenYaz(c, b); val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (sz) ekrandaYaz(c, ekranda(c).filter { it.metin != i.metin })      // sessiz olan ekrandan gider, üç dakika sonra bir kez daha çıkar
        if (EkranServisi.BU != null || sz) n.cancel("hatirlat", no(i)) else { calanKanal(c); n.notify("hatirlat", no(i), bildirim(c, i, CALAN, saatYaz(i.ms)).setOngoing(true).setOnlyAlertOnce(true).build()) }; kur(c); ana.post { EkranServisi.BU?.uyariCiz() }; Unit }
    /** Sık kurulan saatler (dakika olarak), saat sırasıyla; en az iki kez kurulmuş olanlar. */
    fun sikSaatler(c: Context, en: Int = 6): List<Int> = try { val o = JSONObject(p(c).getString("sik", "{}")!!); o.keys().asSequence().map { it.toInt() to o.getInt(it) }.filter { it.second >= 2 }.sortedByDescending { it.second }.take(en).map { it.first }.sorted().toList() } catch (_: Exception) { emptyList() }
    fun saatSay(c: Context, dk: Int) { try { val o = JSONObject(p(c).getString("sik", "{}")!!); o.put("$dk", o.optInt("$dk") + 1); p(c).edit().putString("sik", o.toString()).apply() } catch (_: Exception) {} }
    /** Hatırlatmanın bağlı olduğu not (metniyle bulunur). */
    fun notu(c: Context, metin: String): String? = try { JSONObject(p(c).getString("notu", "{}")!!).optString(metin).ifEmpty { null }?.takeIf { com.bilgin.defter.Defter.al(c).al(it) != null } } catch (_: Exception) { null }
    fun bagla(c: Context, metin: String, not: String?) { val o = try { JSONObject(p(c).getString("notu", "{}")!!) } catch (_: Exception) { JSONObject() }; if (not == null) o.remove(metin) else o.put(metin, not); p(c).edit().putString("notu", o.toString()).commit() }
    /** Çalan bildirime dokununca: ne yapılacağı sorulan sayfa. */
    private fun caldi(c: Context, i: Is): PendingIntent = PendingIntent.getActivity(c, no(i), Intent(c, EvActivity::class.java).setData(Uri.parse("egemen-hatirlat://caldi/" + i.ms + "/" + i.metin.hashCode())).putExtra("ac", "caldi").putExtra("k", yaz(listOf(i))).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    /** Karttaki yazıya dokununca: «Yarın sabah», «Notunu aç» gibi bütün seçenekler. */
    fun sayfasi(c: Context, i: Is) { try { c.startActivity(Intent(c, EvActivity::class.java).putExtra("ac", "caldi").putExtra("k", yaz(listOf(i))).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } catch (_: Exception) {} }
    fun coz(s: String?): Is? = oku(s).firstOrNull()
    private fun ac(c: Context): PendingIntent = PendingIntent.getActivity(c, 7, Intent(c, EvActivity::class.java).putExtra("ac", "hatirlat").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)

    // ---- 1.0.24: telefonda söylenip telefonda kurulanlar (Depo bilmez, internet gerekmez)
    data class Kural(val no: Long, val metin: String, val ilk: Long, val tekrar: String, val atla: Long)
    private fun kurallar(c: Context): List<Kural> = try { val a = JSONArray(p(c).getString("kurallar", "[]")); (0 until a.length()).map { val o = a.getJSONObject(it); Kural(o.getLong("no"), o.getString("metin"), o.getLong("ilk"), o.getString("tekrar"), o.optLong("atla")) } } catch (e: Exception) { emptyList() }
    private fun kurallarYaz(c: Context, l: List<Kural>) = p(c).edit().putString("kurallar", JSONArray(l.map { JSONObject().put("no", it.no).put("metin", it.metin).put("ilk", it.ilk).put("tekrar", it.tekrar).put("atla", it.atla) }).toString()).commit()
    /** Tekrarlayanların önümüzdeki günlerini listeye açar; biten kural silinir. */
    private fun kurallariAc(c: Context) {
        val k = kurallar(c); if (k.isEmpty()) return; val s = System.currentTimeMillis(); val kalan = ArrayList<Kural>(); val yeni = ArrayList<Is>()
        for (x in k) { val l = HatirlatMantik.ac(x.ilk, x.tekrar, maxOf(s, x.atla)); if (l.isNotEmpty()) kalan.add(x); val yz = com.bilgin.soz.Tekrar.yazi(x.tekrar); l.forEach { yeni.add(Is(0, x.metin, it, yz, true)) } }
        if (kalan.size != k.size) kurallarYaz(c, kalan)
        p(c).edit().putString("liste", yaz(HatirlatMantik.birlestir(yeni, liste(c).filterNot { it.yerel && it.id == 0 && it.tekrar.isNotEmpty() && it.ms > s }, calinan(c), s, true))).commit()
    }
    /** Kurar; döner: çalacağı ilk an. */
    fun ekle(c: Context, metin: String, ms: Long, tekrar: String? = null): Long { synchronized(kilit) {
        if (tekrar.isNullOrEmpty()) p(c).edit().putString("liste", yaz((liste(c).filterNot { it.metin == metin && it.ms == ms } + Is(0, metin, ms, "", true)).sortedBy { it.ms })).commit()
        else kurallarYaz(c, kurallar(c).filterNot { it.metin == metin && it.tekrar == tekrar && it.ilk == ms } + Kural(System.nanoTime(), metin, ms, tekrar, 0))
        }; kur(c); return ms }
    /** Son çalanlar (en yenisi başta). */
    fun gecmis(c: Context): List<Is> = oku(p(c).getString("gecmis", null)).sortedByDescending { it.ms }
    /** Aynı metinli, birbirinin tekrarı olanlar tek satır: silme ve gösterme bunlarla yapılır. */
    fun gruplar(c: Context): List<Is> = liste(c).filter { it.ms > System.currentTimeMillis() }.groupBy { it.metin + "|" + it.tekrar + (if (it.tekrar.isEmpty()) "|" + it.ms else "") }.map { (_, l) -> l.minBy { it.ms } }.sortedBy { it.ms }
    /** Telefondan siler. Depo'da kayıtlı olan da telefonda bir daha çalmaz; tek seferlikse Depo'ya bildirilir. */
    fun sil(c: Context, i: Is) { synchronized(kilit) {
        kurallarYaz(c, kurallar(c).filterNot { it.metin == i.metin && com.bilgin.soz.Tekrar.yazi(it.tekrar) == i.tekrar })
        val ayni: (Is) -> Boolean = { it.metin == i.metin && it.tekrar == i.tekrar && (i.tekrar.isNotEmpty() || it.ms == i.ms) }
        val e = p(c).edit().putString("liste", yaz(liste(c).filterNot(ayni))); if (i.id > 0) e.putStringSet("silinen", (p(c).getStringSet("silinen", emptySet())!! + i.id.toString()).toSet()); e.commit()
        (c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).cancel("hatirlat", no(i)); if (i.id > 0 && i.tekrar.isEmpty()) kuyrugaKoy(c, i, "tamam")
        }; kur(c); esitle(c) }

    /** Tekrarın kuralı: telefonda kurulduysa kendi kuralı, Depo'dan geldiyse yazısından bulunur; bulunamazsa null. */
    fun kod(c: Context, i: Is): String? { if (i.tekrar.isEmpty()) return null; kurallar(c).firstOrNull { it.metin == i.metin && com.bilgin.soz.Tekrar.yazi(it.tekrar) == i.tekrar }?.let { return it.tekrar }
        val h = com.bilgin.soz.An.ms(i.ms).hafta.toString(); return (listOf("0,1,2,3,4,5,6", "0,1,2,3,4", "5,6", h) + (1..31).map { "ay:$it" } + com.bilgin.soz.Tekrar.yil(com.bilgin.soz.An.ms(i.ms).gun)).firstOrNull { com.bilgin.soz.Tekrar.yazi(it) == i.tekrar } }
    /** Silmeyi geri alır. */
    fun geriKoy(c: Context, i: Is, tekrar: String?) { p(c).edit().putStringSet("silinen", p(c).getStringSet("silinen", emptySet())!!.minus(i.id.toString())).commit(); if (i.tekrar.isEmpty() || tekrar != null) ekle(c, i.metin, i.ms, tekrar) else esitle(c) }

    /** Sıradakine alarm kurar. Her değişiklikte, açılışta ve her çalmadan sonra çağrılır. Döner: kurulan an ya da null. */
    fun kur(c: Context): Long? = synchronized(kilit) {
        try { kurallariAc(c) } catch (_: Exception) {}
        if (!kilitli(c)) { try { Sabah.kur(c) } catch (_: Exception) {}; EvAraci.tazele(c) }; aynala(c)
        val am = c.getSystemService(Context.ALARM_SERVICE) as AlarmManager; val pi = niyet(c, CAL)
        val t = HatirlatMantik.siradaki(liste(c), calinan(c), bekleyen(c), System.currentTimeMillis())
        if (t == null) { am.cancel(pi); return null }
        try { am.setAlarmClock(AlarmManager.AlarmClockInfo(t, ac(c)), pi) } catch (e: SecurityException) { am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, pi) }
        t
    }

    @android.annotation.TargetApi(26)
    private fun kanal(c: Context) {
        val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager; if (n.getNotificationChannel(KANAL) != null) return
        n.createNotificationChannel(NotificationChannel(KANAL, "Hatırlatmalar", NotificationManager.IMPORTANCE_HIGH).apply {
            description = "Egemen'e söylediğiniz hatırlatmalar"; enableVibration(false); lockscreenVisibility = Notification.VISIBILITY_PUBLIC
            setSound(RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM) ?: RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION), AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build())      // telefon sessizdeyken de duyulur
        })
    }

    @android.annotation.TargetApi(26)
    private fun bildirim(c: Context, i: Is, kanal: String, yazi: String, calar: Boolean = false): Notification.Builder { val ilk = !birinci(c, i.metin) && !cevapsiz(c, i.metin) && (calar || sessizMi(c, i.metin) || yineVar(c, i.metin)); val b = Notification.Builder(c, kanal).setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle("⏰ " + i.metin).setContentText(yazi)
            .setStyle(Notification.BigTextStyle().bigText(i.metin)).setCategory(Notification.CATEGORY_ALARM).setVisibility(Notification.VISIBILITY_PUBLIC).setOngoing(false).setAutoCancel(false).setShowWhen(true).setWhen(i.ms).setContentIntent(caldi(c, i)).setDeleteIntent(niyet(c, if (ilk) SUS else TAMAM, i))
            .addAction(Notification.Action.Builder(null, if (ilk) "Tamam" else "Tamam, kapat", niyet(c, if (ilk) SUS else TAMAM, i)).build()).addAction(Notification.Action.Builder(null, "10 dakika sonra", niyet(c, ERTELE, i)).build())
        return if (!i.sikMi) b.addAction(Notification.Action.Builder(null, "1 saat sonra", niyet(c, ERTELE1, i)).build()) else b.addAction(Notification.Action.Builder(null, "Bugünlük yeter", niyet(c, YETER, i)).build()) }
    @android.annotation.TargetApi(26)
    private fun goster(c: Context, i: Is, gec: Boolean, sessiz: Boolean = false): Boolean {
        ekrandaYaz(c, (ekranda(c).filter { it.metin != i.metin } + i).takeLast(12))
        if (Build.VERSION.SDK_INT < 26) return true; val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        // geç kalmış (telefon kapalıyken geçmiş) ya da kullanıcının sessiz yaptığı hatırlatma yalnız yazıyla gelir
        if (!sessiz && !gec && !sessizMi(c, i.metin)) { val oldu = CalServisi.basla(c, yaz(listOf(i))); if (oldu) { n.cancel("hatirlat", no(i)); sayfaAc(c, i); return true } }
        val sz = sessiz || sessizMi(c, i.metin); val yer = if (sz) calanYer(c) else { kanal(c); KANAL }
        n.notify("hatirlat", no(i), bildirim(c, i, yer, if (gec) saatYaz(i.ms) + " · telefon kapalıyken geçti" else saatYaz(i.ms).replaceFirstChar { if (it == 'i') "İ" else it.uppercase() } + (if (i.tekrar.isNotEmpty()) " · " + i.tekrar else "") + if (sz && !sessiz) " · sessiz" else "").setOnlyAlertOnce(sessiz).build()); return !sz && !gec
    }
    /** Tam sayfa: bildirim açmazsa (kimi telefon kısıyor) doğrudan açılır. */
    private fun sayfaAc(c: Context, i: Is) = ana.postDelayed({ try { val kapali = !(c.getSystemService(Context.POWER_SERVICE) as android.os.PowerManager).isInteractive || (c.getSystemService(Context.KEYGUARD_SERVICE) as android.app.KeyguardManager).isKeyguardLocked; if (!CalActivity.acik && CalServisi.su == i.anahtar && (kapali || alarmMi(c, i.metin) || EkranServisi.BU == null)) c.startActivity(Intent(c, CalActivity::class.java).putExtra("k", yaz(listOf(i))).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } catch (_: Exception) {} }, 900)
    private fun no(i: Is) = i.metin.hashCode()      // aynı hatırlatmanın yenisi eskisinin yerine geçer, ekran dolmaz

    /** Alarm geldi (ya da telefon yeni açıldı). */
    fun cal(c: Context) = synchronized(kilit) {
        val s = System.currentTimeMillis(); val l = liste(c); val b = bekleyen(c)
        val gelen = HatirlatMantik.zamaniGelen(l, calinan(c), s)
        gelen.groupBy { it.metin }.values.forEach { g -> val son = g.maxBy { it.ms }; b.keys.filter { it.substringAfter('|') == son.metin }.forEach { b.remove(it) }; kume(c, "birinci", son.metin, false); kume(c, "cevapsiz", son.metin, false); if (goster(c, son, s - son.ms > 20 * 60_000L)) b[son.anahtar] = s + HatirlatMantik.SES_MS to 1 }
        for ((k, v) in b.toMap()) if (gelen.none { it.anahtar == k } && v.second < HatirlatMantik.EN_COK_CALMA && s - v.first >= HatirlatMantik.YINE_MS - 3000) { if (CalServisi.su == k) { b[k] = s to v.second; continue };  val ms = k.substringBefore('|').toLong(); val yine = l.plus(oku(p(c).getString("gecmis", null))).firstOrNull { it.anahtar == k } ?: Is(0, k.substringAfter('|'), ms); if (goster(c, yine, false)) b[k] = s + HatirlatMantik.SES_MS to v.second + 1 else b.remove(k) }
        calindi(c, gelen.map { it.anahtar }); bekleyenYaz(c, b.filterValues { it.second <= HatirlatMantik.EN_COK_CALMA })
        p(c).edit().putString("gecmis", yaz((gelen + oku(p(c).getString("gecmis", null))).take(20))).putString("liste", yaz(l.filter { i -> gelen.none { it.anahtar == i.anahtar } })).commit(); kur(c); esitle(c)
    }

    /** [an]: seçilen başka zaman (yarın sabah gibi). */
    fun basildi(c: Context, i: Is, ne: String, an: Long = 0) = synchronized(kilit) {
        if (CalServisi.su == i.anahtar || CalServisi.su.substringAfter('|') == i.metin) CalServisi.dur(c)
        kume(c, "birinci", i.metin, false); kume(c, "cevapsiz", i.metin, false); ekrandaYaz(c, ekranda(c).filter { it.metin != i.metin })
        (c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).cancel("hatirlat", no(i)); val b = bekleyen(c); b.keys.filter { it.substringAfter('|') == i.metin }.forEach { b.remove(it) }; bekleyenYaz(c, b); val s = System.currentTimeMillis()
        when (ne) {
            ERTELE, ERTELE1 -> { p(c).edit().putString("liste", yaz((liste(c) + Is(0, i.metin, if (an > s) an else s + if (ne == ERTELE1) 3600_000L else HatirlatMantik.ERTELE_MS, "", true)).sortedBy { it.ms })).commit(); kuyrugaKoy(c, i, "tamam") }
            YETER -> { val g = Calendar.getInstance().apply { set(Calendar.HOUR_OF_DAY, 23); set(Calendar.MINUTE, 59); set(Calendar.SECOND, 59) }.timeInMillis; p(c).edit().putString("liste", yaz(HatirlatMantik.bugunYeter(liste(c), i.metin, s, g))).commit(); kurallarYaz(c, kurallar(c).map { if (it.metin == i.metin) it.copy(atla = g) else it }); kuyrugaKoy(c, i, "bitir") }
            else -> kuyrugaKoy(c, i, "tamam")
        }
        kur(c); esitle(c)
    }

    // ---- Depo ile eşitleme (internet varsa). [sonra]: (tamam mı, yeni gelen ilk hatırlatma)
    fun esitle(c0: Context, sonra: ((Boolean, Is?) -> Unit)? = null) {
        val c = c0.applicationContext; if (kilitli(c)) return
        if (!com.bilgin.defter.Esitleme.izinli(c)) { if (sonra != null) ana.post { sonra(false, null) }; return }      // 1.0.26: yalnız Wi-Fi (ayardan mobil veri de açılabilir)
        hv.execute {
            var ok = false; var yeni: Is? = null
            try {
                val a = Ayar(c); val kuyruk = p(c).getString("kuyruk", "[]") ?: "[]"
                if (a.bagli) {
                    val h = (URL(a.adres + "/v1/egemen/hatirlatmalar").openConnection() as HttpURLConnection).apply { connectTimeout = 10000; readTimeout = 20000; requestMethod = if (kuyruk.length > 2) "POST" else "GET"; setRequestProperty("Authorization", "Bearer " + a.anahtar); setRequestProperty("Content-Type", "application/json"); doOutput = kuyruk.length > 2 }
                    if (kuyruk.length > 2) h.outputStream.use { it.write(JSONObject().put("isler", JSONArray(kuyruk)).toString().toByteArray()) }
                    if (h.responseCode == 200) {
                        val l = oku(JSONObject(h.inputStream.bufferedReader().readText()).getJSONArray("hatirlatmalar").toString())
                        synchronized(kilit) {
                            val eski = liste(c); val s = System.currentTimeMillis(); val sil = p(c).getStringSet("silinen", emptySet())!!; val y = HatirlatMantik.birlestir(l.filter { it.id.toString() !in sil }, eski, calinan(c), s); if (sil.isNotEmpty()) p(c).edit().putStringSet("silinen", sil.filter { x -> l.any { it.id.toString() == x } }.toSet()).commit()
                            yeni = y.firstOrNull { i -> eski.none { it.metin == i.metin && it.ms == i.ms } && i.ms > s }
                            val simdiki = p(c).getString("kuyruk", "[]") ?: "[]"; val e = p(c).edit().putString("liste", yaz(y)).putLong("esit", s)
                            if (kuyruk.length > 2) { val n = JSONArray(simdiki); val g = JSONArray(kuyruk).length(); e.putString("kuyruk", JSONArray((g until n.length()).map { n.get(it) }).toString()) }      // giderken basılanlar kaybolmasın
                            e.commit(); kur(c); ok = true
                        }
                    }
                    h.disconnect()
                }
            } catch (_: Exception) {}      // internet yok: telefondaki liste çalmaya devam eder
            if (sonra != null) ana.post { sonra(ok, yeni) }
        }
    }
    fun sonEsitleme(c: Context) = p(c).getLong("esit", 0)
    /** Ayar sayfasındaki «10 saniye sonra dene». */
    fun dene(c: Context) { synchronized(kilit) { p(c).edit().putString("liste", yaz((liste(c) + Is(0, "Deneme: hatırlatma telefonda çalışıyor", System.currentTimeMillis() + 10_000, "", true)).sortedBy { it.ms })).commit() }; kur(c) }
}

class HatirlatAlici : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        when (i.action) {
            Hatirlat.TAMAM, Hatirlat.ERTELE, Hatirlat.ERTELE1, Hatirlat.YETER -> { val o = try { JSONArray(i.getStringExtra("is")).getJSONObject(0) } catch (e: Exception) { return }; Hatirlat.basildi(c, Is(o.optInt("id"), o.getString("metin"), o.getLong("ms"), o.optString("tekrar"), o.optBoolean("yerel")), i.action!!) }
            SonraIsi.EYLEM -> if (!Hatirlat.kilitli(c)) SonraIsi.bak(c)
            Sabah.EYLEM -> if (!Hatirlat.kilitli(c)) { val b = goAsync(); Sabah.goster(c) { try { b.finish() } catch (_: Exception) {} } }
            Hatirlat.SUS -> Hatirlat.coz(i.getStringExtra("is"))?.let { if (Build.VERSION.SDK_INT >= 26) Hatirlat.sustur(c, it) }
            else -> { Hatirlat.cal(c); if (!Hatirlat.kilitli(c)) SonraIsi.bak(c) }      // alarm, telefon açıldı, uygulama güncellendi, saat değişti: zamanı gelen çalar, sıradaki yeniden kurulur
        }
    }
}

/** Uygulama her açıldığında ve ekranından her çıkıldığında liste tazelenir (sohbet ekranında söylenen hatırlatma da hemen telefona girsin). */
class HatirlatBaslat : ContentProvider() {
    override fun onCreate(): Boolean {
        val c = context ?: return false
        try { Hatirlat.kur(c) } catch (_: Exception) {}
        (c.applicationContext as? Application)?.registerActivityLifecycleCallbacks(object : Application.ActivityLifecycleCallbacks {
            private val h = Handler(Looper.getMainLooper()); private var acik = false
            private val don = object : Runnable { override fun run() { if (!acik) return; Hatirlat.esitle(c); h.postDelayed(this, 30000) } }
            override fun onActivityResumed(a: Activity) { if (!acik) { acik = true; h.post(don) } }
            override fun onActivityPaused(a: Activity) { acik = false; h.removeCallbacks(don); Hatirlat.esitle(c) }
            override fun onActivityCreated(a: Activity, b: Bundle?) {} override fun onActivityStarted(a: Activity) {} override fun onActivityStopped(a: Activity) {} override fun onActivitySaveInstanceState(a: Activity, b: Bundle) {} override fun onActivityDestroyed(a: Activity) {}
        })
        return true
    }
    override fun query(u: Uri, p: Array<out String>?, s: String?, a: Array<out String>?, o: String?): Cursor? = null
    override fun getType(u: Uri): String? = null
    override fun insert(u: Uri, v: ContentValues?): Uri? = null
    override fun delete(u: Uri, s: String?, a: Array<out String>?) = 0
    override fun update(u: Uri, v: ContentValues?, s: String?, a: Array<out String>?) = 0
}

/** Her sabah o günün hatırlatmaları ve açık yapılacaklar tek bildirimde; söyleyecek bir şey yoksa susar. */
object Sabah {
    const val EYLEM = "com.bilgin.egemen.SABAH"; private const val KANAL = "egemen_sabah"
    private fun niyet(c: Context) = PendingIntent.getBroadcast(c, 9, Intent(c, HatirlatAlici::class.java).setAction(EYLEM), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    fun kur(c: Context) { val am = c.getSystemService(Context.ALARM_SERVICE) as AlarmManager; val d = Ayar(c).sabah; if (d < 0) { am.cancel(niyet(c)); return }; val s = com.bilgin.soz.An.simdi(); val z = com.bilgin.soz.An(if (d > s.dk) s.gun else s.gun + 1, d).ms(); try { am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, z, niyet(c)) } catch (e: SecurityException) { am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, z, niyet(c)) } }
    /** (başlık, yazı) ya da null */
    fun ozet(c: Context): Pair<String, String>? { val s = com.bilgin.soz.An.simdi(); val h = Hatirlat.liste(c).filter { it.ms > System.currentTimeMillis() - 60000 && com.bilgin.soz.An.ms(it.ms).gun == s.gun }.sortedBy { it.ms }; val tek = h.filter { !it.sikMi } + h.filter { it.sikMi }.distinctBy { it.metin }
        val y = com.bilgin.defter.Defter.al(c).liste(en = 40).flatMap { n -> n.satirlar.filter { it.bicim == "todo" && !it.tamam && it.metin.isNotBlank() } }; if (tek.isEmpty() && y.isEmpty()) return null
        val b = listOfNotNull(if (tek.isNotEmpty()) "${tek.size} hatırlatma" else null, if (y.isNotEmpty()) "${y.size} yapılacak" else null).joinToString(", "); val l = tek.take(6).map { com.bilgin.soz.An.ms(it.ms).saatYazi + "  " + it.metin } + (if (tek.size > 6) listOf("ve ${tek.size - 6} hatırlatma daha") else emptyList()) + y.take(4).map { "☐  " + it.metin.lines()[0] } + (if (y.size > 4) listOf("ve ${y.size - 4} yapılacak daha") else emptyList()); return "Bugün $b" to l.joinToString("\n") }
    @android.annotation.TargetApi(26)
    fun goster(c: Context, bitti: () -> Unit = {}) { kur(c); if (Build.VERSION.SDK_INT < 26 || Ayar(c).sabah < 0) { bitti(); return }; val o = ozet(c); if (o != null) bildir(c, o.first, o.second); ek(c) { e -> if (e.isNotEmpty()) bildir(c, o?.first ?: "Günaydın", listOfNotNull(o?.second, e).joinToString("\n\n")); bitti() } }
    /** İstenmişse hava ve haber başlıkları. Önce hatırlatmalar gösterilir, bunlar gelince altına eklenir; internet yoksa ya da dokuz saniyede gelmezse eklenmez. */
    fun ek(c: Context, sonra: (String) -> Unit) { val a = Ayar(c); val konu = a.sabahHaber.split(",").map { it.trim() }.filter { it.isNotEmpty() }.take(4); val sh = a.sehir.takeIf { a.sabahHava && it.isNotBlank() }; if (konu.isEmpty() && sh == null) { sonra(""); return }
        val h = Handler(Looper.getMainLooper()); var hava = ""; val hb = arrayOfNulls<String>(konu.size); var kalan = konu.size + (if (sh != null) 1 else 0); var oldu = false; fun son() { if (oldu) return; oldu = true; sonra((listOf(hava) + hb.map { it ?: "" }).filter { it.isNotEmpty() }.joinToString("\n\n")) }; fun bir() { if (--kalan == 0) son() }; h.postDelayed({ son() }, 9000)
        if (sh != null) Bilgi.yer(sh) { y, _ -> if (y == null) bir() else Bilgi.hava(y) { x -> if (x != null) hava = Bilgi.havaSoz(x, 0, com.bilgin.soz.An.simdi().gun); bir() } }
        for ((i, k) in konu.withIndex()) Bilgi.haber(if (k == "*") "" else k) { l -> hb[i] = if (l.isNullOrEmpty()) "" else (if (k == "*") "Haberler" else com.bilgin.soz.ZamanSoz.buyut(k)) + ":\n" + l.take(if (konu.size == 1) 4 else 2).joinToString("\n") { "• " + it.baslik }; bir() } }
    @android.annotation.TargetApi(26) private fun bildir(c: Context, b: String, y: String) { val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (n.getNotificationChannel(KANAL) == null) n.createNotificationChannel(NotificationChannel(KANAL, "Sabah özeti", NotificationManager.IMPORTANCE_DEFAULT).apply { enableVibration(false) })
        n.notify("sabah", 1, Notification.Builder(c, KANAL).setSmallIcon(R.drawable.eg_zil).setContentTitle(b).setContentText(y.lines()[0]).setStyle(Notification.BigTextStyle().bigText(y)).setAutoCancel(true).setOnlyAlertOnce(true).setContentIntent(PendingIntent.getActivity(c, 8, Intent(c, EvActivity::class.java).putExtra("ac", "hatirlat").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)).build()) }
}
