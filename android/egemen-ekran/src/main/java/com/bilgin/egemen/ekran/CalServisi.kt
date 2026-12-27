package com.bilgin.egemen.ekran

import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.MediaPlayer
import android.media.RingtoneManager
import android.media.audiofx.LoudnessEnhancer
import android.net.Uri
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import java.io.File

/**
 * Çalan alarm. 1.0.36'ya kadar ses bildirimin kendi sesiydi: telefonun alarm sesi kısıksa kısık çıkıyor, bir kez çalıp susuyor, kimi telefon ekran kapalıyken kesiyordu.
 * Artık ses burada çalınır: alarm sesi en yükseğe alınır, kapatılana kadar döner, kapatınca eski hâline döner. Titreşim yoktur.
 */
class CalServisi : Service() {
    private var calan: MediaPlayer? = null; private var guc: LoudnessEnhancer? = null; private var uyanik: PowerManager.WakeLock? = null; private val ana = Handler(Looper.getMainLooper()); private var odak: AudioFocusRequest? = null; private var kaynak = 0; private var kisa = false; private var basladi = 0L
    override fun onBind(i: Intent?): IBinder? = null
    override fun onStartCommand(n: Intent?, f: Int, no: Int): Int { val i = Hatirlat.coz(n?.getStringExtra("k")); if (i == null || Build.VERSION.SDK_INT < 26) { stopSelf(); return START_NOT_STICKY }
        try { val b = Hatirlat.calanBildirim(this, i); if (Build.VERSION.SDK_INT >= 29) startForeground(BILDIRIM, b, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK) else startForeground(BILDIRIM, b) } catch (e: Exception) { android.util.Log.w("Egemen", "alarm öne alınamadı: " + e.javaClass.simpleName) }
        su = i.anahtar; EkranServisi.BU?.alarmCaldi(); if (calan != null) return START_REDELIVER_INTENT
        basladi = android.os.SystemClock.elapsedRealtime(); uyanik = (getSystemService(Context.POWER_SERVICE) as PowerManager).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "egemen:alarm").apply { acquire(SURE + 60000) }
        val am = getSystemService(Context.AUDIO_SERVICE) as AudioManager; odak = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(OZ).build().also { am.requestAudioFocus(it) }; sesAc(this); kaynak = 0; cal(i.metin); ana.post(bakici); return START_REDELIVER_INTENT }
    /** Seçilen şarkı → Egemen'in zili → telefonun alarm sesi. Açılamayan atlanır, sessiz kalmaz. */
    private fun cal(metin: String) { calan?.release(); calan = null; val l = listOf<(MediaPlayer) -> Unit>({ m -> val d = AlarmSes.dosya(this, metin) ?: throw IllegalStateException(); m.setDataSource(d.path) }, { m -> resources.openRawResourceFd(R.raw.eg_guclu_zil).use { m.setDataSource(it.fileDescriptor, it.startOffset, it.length) } }, { m -> m.setDataSource(this, RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM)) })
        while (kaynak < l.size) { val m = MediaPlayer(); try { m.setAudioAttributes(OZ); l[kaynak](m); m.isLooping = false; m.setWakeMode(this, PowerManager.PARTIAL_WAKE_LOCK); m.setOnErrorListener { _, _, _ -> kaynak++; cal(metin); true }; m.prepare(); kisa = m.duration in 1..KISA_SES; m.isLooping = kisa; if (!kisa) m.setOnCompletionListener { bitti() }; val v = if (gorusmede()) .15f else 1f; m.setVolume(v, v); m.start(); calan = m; try { guc = LoudnessEnhancer(m.audioSessionId).apply { setTargetGain(if (gorusmede() || kaynak == 1) 0 else 900); enabled = true } } catch (_: Exception) {}
                if (packageName.endsWith(".deneme")) android.util.Log.i("EgemenAlarm", "caliyor kaynak=$kaynak ses=" + (getSystemService(Context.AUDIO_SERVICE) as AudioManager).let { "${it.getStreamVolume(AudioManager.STREAM_ALARM)}/${it.getStreamMaxVolume(AudioManager.STREAM_ALARM)}" }); return } catch (_: Exception) { m.release(); kaynak++ } } }
    /** Şarkı bir kez baştan sona çalındı (kısa zil bir dakika döndü), kimse basmadı. */
    private fun bitti() { val k = su; dur(this); if (k.isNotEmpty() && Build.VERSION.SDK_INT >= 26) Hatirlat.sesBitti(applicationContext, k) }
    /** Telefon görüşmesi sürerken kulağa en yüksek ses verilmez. */
    private fun gorusmede() = (getSystemService(Context.AUDIO_SERVICE) as AudioManager).mode.let { it == AudioManager.MODE_IN_CALL || it == AudioManager.MODE_IN_COMMUNICATION }
    private val bakici = object : Runnable { override fun run() { if (calan == null) return; val v = if (gorusmede()) .15f else 1f; try { calan?.setVolume(v, v) } catch (_: Exception) {}; if (v == 1f) sesAc(this@CalServisi); if (android.os.SystemClock.elapsedRealtime() - basladi > (if (kisa) HatirlatMantik.SES_MS else SURE)) { bitti(); return }; ana.postDelayed(this, 1500) } }
    override fun onDestroy() { su = ""; ana.removeCallbacksAndMessages(null); ana.post { CalActivity.bu?.finish(); EkranServisi.BU?.uyariCiz() }; try { guc?.release() } catch (_: Exception) {}; try { calan?.stop() } catch (_: Exception) {}; calan?.release(); calan = null; odak?.let { (getSystemService(Context.AUDIO_SERVICE) as AudioManager).abandonAudioFocusRequest(it) }; sesGeri(this); try { uyanik?.release() } catch (_: Exception) {}; super.onDestroy() }

    companion object {
        const val BILDIRIM = 4040; private const val SURE = 10 * 60_000L; private const val KISA_SES = 45_000      // şarkı bir kez, en çok on dakika; 45 saniyeden kısa ses bir dakika döner
        @Volatile var su = ""; private set      // şu an çalanın anahtarı
        private val OZ = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build()
        fun basla(c: Context, k: String): Boolean = try { val i = Intent(c, CalServisi::class.java).putExtra("k", k); if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i) else c.startService(i); true } catch (e: Exception) { android.util.Log.w("Egemen", "alarm: " + e.javaClass.simpleName); false }
        fun dur(c: Context) { c.stopService(Intent(c, CalServisi::class.java)) }
        private fun p(c: Context) = AlarmSes.kayit(c)
        /** Alarm sesi en yükseğe; eskisi yazılır ki uygulama kapansa bile geri konabilsin. */
        private fun sesAc(c: Context) { val am = c.getSystemService(Context.AUDIO_SERVICE) as AudioManager; if (!AlarmSes.enYuksek(c)) return; try { val v = am.getStreamVolume(AudioManager.STREAM_ALARM); val en = am.getStreamMaxVolume(AudioManager.STREAM_ALARM); if (v >= en) return; if (!p(c).contains("eski_ses")) p(c).edit().putInt("eski_ses", v).commit(); am.setStreamVolume(AudioManager.STREAM_ALARM, en, 0) } catch (_: Exception) {} }
        fun sesGeri(c: Context) { val v = p(c).getInt("eski_ses", -1); if (v < 0) return; try { (c.getSystemService(Context.AUDIO_SERVICE) as AudioManager).setStreamVolume(AudioManager.STREAM_ALARM, v, 0) } catch (_: Exception) {}; p(c).edit().remove("eski_ses").commit() }
    }
}

/** Alarmda çalınacak ses: kullanıcının seçtiği şarkı uygulamanın içine kopyalanır; dosya silinse, telefon yeniden başlayıp kilidi açılmamış olsa da çalar. */
object AlarmSes {
    private const val EN_BUYUK = 40L * 1024 * 1024
    private fun kok(c: Context) = if (Build.VERSION.SDK_INT >= 24) c.applicationContext.createDeviceProtectedStorageContext() else c.applicationContext
    fun kayit(c: Context): android.content.SharedPreferences = kok(c).getSharedPreferences("egemen_alarm", Context.MODE_PRIVATE)
    private fun yer(c: Context) = File(kok(c).filesDir, "alarm").apply { mkdirs() }
    /** İlk «Tamam»dan üç dakika sonra bir daha çalsın mı. */
    fun ikiTamam(c: Context) = kayit(c).getBoolean("iki_tamam", true); fun ikiTamam(c: Context, v: Boolean) = kayit(c).edit().putBoolean("iki_tamam", v).apply()
    fun enYuksek(c: Context) = kayit(c).getBoolean("en_yuksek", true); fun enYuksek(c: Context, v: Boolean) = kayit(c).edit().putBoolean("en_yuksek", v).apply()
    /** Hep çalan ses: (dosya adı, görünen ad); boşsa Egemen'in zili. */
    fun genel(c: Context): Pair<String, String> = (kayit(c).getString("ses", "") ?: "") to (kayit(c).getString("ses_ad", "") ?: "")
    fun genelYaz(c: Context, d: String, ad: String) { kayit(c).edit().putString("ses", d).putString("ses_ad", ad).commit(); temizle(c) }
    private fun ozeller(c: Context) = try { org.json.JSONObject(kayit(c).getString("ozel", "{}")!!) } catch (_: Exception) { org.json.JSONObject() }
    /** Yalnız bu alarma verilen ses; yoksa null. */
    fun ozel(c: Context, metin: String): Pair<String, String>? = ozeller(c).optJSONObject(metin)?.let { it.optString("d") to it.optString("a") }
    fun ozelYaz(c: Context, metin: String, s: Pair<String, String>?) { val o = ozeller(c); if (s == null) o.remove(metin) else o.put(metin, org.json.JSONObject().put("d", s.first).put("a", s.second)); kayit(c).edit().putString("ozel", o.toString()).commit(); temizle(c) }
    fun ad(c: Context, metin: String?): String = (metin?.let { ozel(c, it) } ?: genel(c)).second.ifEmpty { "Güçlü zil" }
    fun yol(c: Context, d: String): File? = d.takeIf { it.isNotEmpty() }?.let { File(yer(c), it) }?.takeIf { it.length() > 0 }
    fun dosya(c: Context, metin: String): File? = (ozel(c, metin) ?: genel(c)).first.takeIf { it.isNotEmpty() }?.let { File(yer(c), it) }?.takeIf { it.length() > 0 }
    /** Seçilen dosyayı içeri alır; çalınabildiği denenir. Döner: (dosya adı, görünen ad) ya da null. Arka planda çağrılır. */
    fun al(c: Context, u: Uri, ad0: String? = null): Pair<String, String>? = try { val ad = ad0 ?: c.contentResolver.query(u, arrayOf(android.provider.OpenableColumns.DISPLAY_NAME), null, null, null)?.use { if (it.moveToFirst()) it.getString(0) else null } ?: "Seçtiğim ses"
        val h = File(yer(c), "s" + System.currentTimeMillis()); c.contentResolver.openInputStream(u)!!.use { g -> h.outputStream().use { o -> val t = ByteArray(65536); var top = 0L; while (true) { val n = g.read(t); if (n < 0) break; top += n; if (top > EN_BUYUK) throw IllegalStateException("büyük"); o.write(t, 0, n) } } }
        val m = MediaPlayer(); try { m.setDataSource(h.path); m.prepare(); if (m.duration in 1..300) throw IllegalStateException() } catch (e: Exception) { h.delete(); throw e } finally { m.release() }; h.name to ad.substringBeforeLast('.').take(60) } catch (_: Exception) { null }
    private fun temizle(c: Context) { try { val o = ozeller(c); val k = o.keys().asSequence().map { o.getJSONObject(it).optString("d") }.toSet() + genel(c).first; yer(c).listFiles()?.filter { it.name !in k && System.currentTimeMillis() - it.lastModified() > 600000 }?.forEach { it.delete() } } catch (_: Exception) {} }
}
