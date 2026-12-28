package com.bilgin.egemen.ekran

import android.app.NotificationManager
import android.content.Context
import android.content.Intent
import android.hardware.camera2.CameraCharacteristics
import android.hardware.camera2.CameraManager
import android.media.AudioManager
import android.net.Uri
import android.os.BatteryManager
import android.os.Build
import android.provider.Settings
import android.view.KeyEvent
import com.bilgin.soz.Is

/** 1.0.24 — İnternet gerektirmeyen telefon işleri. Her biri ne olduğunu söyleyen tek cümle döndürür; olmayan «oldu» denmez. */
class TelefonIsi(private val c: Context) {
    private val ses get() = c.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    private fun ac(i: Intent) = try { c.startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); true } catch (e: Exception) { false }

    fun ses(i: Is.Ses): String { val m = AudioManager.STREAM_MUSIC; val en = ses.getStreamMaxVolume(m); val once = ses.getStreamVolume(m); val adim = if (i.yon in intArrayOf(-1, 1) && i.yuzde > 0) maxOf(1, Math.round(en * i.yuzde / 100f)) else maxOf(1, en / 5)
        fun yaz(v: Int) { try { ses.setStreamVolume(m, v.coerceIn(0, en), AudioManager.FLAG_SHOW_UI) } catch (_: Exception) {} }
        fun simdi() = "%" + ses.getStreamVolume(m) * 100 / en
        return when (i.yon) {
            -1 -> { yaz(once - adim); if (once == 0) "Ses zaten kapalı." else "Ses kısıldı, şimdi ${simdi()}." }
            1 -> { yaz(once + adim); if (once == en) "Ses zaten sonuna kadar açık." else "Ses açıldı, şimdi ${simdi()}." }
            2 -> { yaz(Math.round(en * i.yuzde / 100f)); "Ses ${simdi()} oldu." }
            else -> { val on = c.applicationContext.getSharedPreferences("egemen_sonra", Context.MODE_PRIVATE); if (i.yon == 0) { if (once > 0) on.edit().putInt("ses", once).apply(); yaz(0) } else if (once == 0) yaz(on.getInt("ses", 0).takeIf { it in 1..en } ?: (en / 2))
                val n = c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager; val hedef = if (i.yon == 0) AudioManager.RINGER_MODE_SILENT else AudioManager.RINGER_MODE_NORMAL
                if (ses.ringerMode == hedef) return if (i.yon == 0) "Telefon sessizde." else "Telefonun sesi açık."
                if (n.isNotificationPolicyAccessGranted || i.yon != 0) try { ses.ringerMode = hedef } catch (_: Exception) {}
                if (ses.ringerMode == hedef) (if (i.yon == 0) "Telefon sessize alındı. Alarmlar ve hatırlatmalar yine çalar." else "Telefonun sesi açıldı.")
                else if (!n.isNotificationPolicyAccessGranted && !on.getBoolean("izin", false)) { on.edit().putBoolean("izin", true).apply(); ac(Intent(Settings.ACTION_NOTIFICATION_POLICY_ACCESS_SETTINGS)); "Müzik ve video sesini kapattım. Zil sesi için telefon bir kez izin istiyor: açılan sayfada Egemen'i açın, sonra yeniden söyleyin." }
                else { ac(Intent(if (Build.VERSION.SDK_INT >= 29) Settings.Panel.ACTION_VOLUME else Settings.ACTION_SOUND_SETTINGS)); "Müzik ve video sesini kapattım. Zil sesini kısmak için telefon benden ayrı izin istiyor; ses ayarını açtım, zil çubuğunu siz indirin." } }
        } }

    fun fener(a: Boolean): String { val k = c.getSystemService(Context.CAMERA_SERVICE) as CameraManager
        return try { val id = k.cameraIdList.firstOrNull { k.getCameraCharacteristics(it).get(CameraCharacteristics.FLASH_INFO_AVAILABLE) == true } ?: return "Bu telefonda fener yok."; k.setTorchMode(id, a); if (a) "Fener açık." else "Fener kapandı." } catch (e: Exception) { "Fener şu an kullanılamıyor; kamera açıksa kapatıp yeniden söyleyin." } }

    fun medya(ne: String, kez: Int = 1): String { val t = when (ne) { "ileri" -> KeyEvent.KEYCODE_MEDIA_FAST_FORWARD; "geri" -> KeyEvent.KEYCODE_MEDIA_REWIND; "cal" -> KeyEvent.KEYCODE_MEDIA_PLAY; "dur" -> KeyEvent.KEYCODE_MEDIA_PAUSE; "sonraki" -> KeyEvent.KEYCODE_MEDIA_NEXT; else -> KeyEvent.KEYCODE_MEDIA_PREVIOUS }
        if (ne != "cal" && !ses.isMusicActive) return "Şu an çalan bir şey yok."
        repeat(kez) { ses.dispatchMediaKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, t)); ses.dispatchMediaKeyEvent(KeyEvent(KeyEvent.ACTION_UP, t)) }; return when (ne) { "ileri", "geri" -> "Çalan uygulamaya ${if (ne == "ileri") "ileri" else "geri"} sarma söylendi. Oynamadıysa o uygulama bunu desteklemiyor."; "cal" -> "Kaldığı yerden çalması istendi."; "dur" -> "Durduruldu."; "sonraki" -> "Sonrakine geçildi."; else -> "Öncekine dönüldü." } }

    fun pil(): String { val b = c.getSystemService(Context.BATTERY_SERVICE) as BatteryManager; val y = b.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY); return "Pil yüzde $y" + if (b.isCharging) ", şarj oluyor." else "." }

    fun ayar(ne: String): String { val (ad, l) = when (ne) {
            "wifi" -> "Wi-Fi" to listOf(if (Build.VERSION.SDK_INT >= 29) Settings.Panel.ACTION_INTERNET_CONNECTIVITY else Settings.ACTION_WIFI_SETTINGS, Settings.ACTION_WIFI_SETTINGS)
            "bluetooth" -> "Bluetooth" to listOf(Settings.ACTION_BLUETOOTH_SETTINGS); "ucak" -> "Uçak kipi" to listOf(Settings.ACTION_AIRPLANE_MODE_SETTINGS); "veri" -> "Mobil veri" to listOf(Settings.ACTION_DATA_USAGE_SETTINGS, Settings.ACTION_WIRELESS_SETTINGS)
            "konum" -> "Konum" to listOf(Settings.ACTION_LOCATION_SOURCE_SETTINGS); "parlaklik" -> "Ekran parlaklığı" to listOf(Settings.ACTION_DISPLAY_SETTINGS); else -> "İnternet paylaşımı" to listOf("android.settings.TETHER_SETTINGS", Settings.ACTION_WIRELESS_SETTINGS) }
        return if (l.any { ac(Intent(it)) }) "$ad sayfası açıldı. Android bunu uygulamalara yaptırmıyor, düğmesine siz dokunun." else "$ad sayfası açılamadı." }

    /** Mesajı yazılmış hâlde açar; göndermeyi kullanıcı yapar. */
    private fun tamNo(no: String): String { val r = no.filter { it.isDigit() || it == '+' }; return when { r.startsWith("+") -> r.drop(1); r.startsWith("00") -> r.drop(2); r.startsWith("0") -> "9$r"; r.length == 10 -> "90$r"; else -> r } }
    /** Kişiyle sohbeti açar; bir şey yazmaz, göndermez. */
    fun sohbet(no: String, ad: String): String { for (pk in listOf("com.whatsapp", "com.whatsapp.w4b")) if (ac(Intent(Intent.ACTION_VIEW, Uri.parse("https://wa.me/${tamNo(no)}")).setPackage(pk))) return "WhatsApp'ta $ad açıldı."; return "WhatsApp açılamadı." }
    fun mesaj(no: String, metin: String, whatsapp: Boolean): String { val r = no.filter { it.isDigit() || it == '+' }; val tam = when { r.startsWith("+") -> r.drop(1); r.startsWith("00") -> r.drop(2); r.startsWith("0") -> "9$r"; r.length == 10 -> "90$r"; else -> r }
        if (whatsapp) { for (pk in listOf("com.whatsapp", "com.whatsapp.w4b")) if (ac(Intent(Intent.ACTION_VIEW, Uri.parse("https://wa.me/$tam?text=" + Uri.encode(metin))).setPackage(pk))) return "WhatsApp'ta yazılı hâlde açıldı. Göndermek için yeşil düğmeye siz basın."; return "WhatsApp açılamadı." }
        return if (ac(Intent(Intent.ACTION_SENDTO, Uri.fromParts("smsto", r, null)).putExtra("sms_body", metin))) "SMS yazılı hâlde açıldı. Göndermek için gönder düğmesine siz basın." else "SMS uygulaması açılamadı." }
}
