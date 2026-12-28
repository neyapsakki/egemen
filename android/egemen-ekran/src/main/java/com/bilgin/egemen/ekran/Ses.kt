package com.bilgin.egemen.ekran

import android.annotation.SuppressLint
import android.content.Context
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import java.io.ByteArrayOutputStream
import java.util.Locale
import kotlin.math.log10
import kotlin.math.sqrt

/** Dinleme: konuşma bitince kendiliğinden durur. Sonuç 16 kHz tek kanal ham ses. */
class Dinleyici(private val seviye: (Float) -> Unit, private val parca: ((ByteArray) -> Unit)? = null, private val dosya: java.io.File? = null, private val temiz: com.bilgin.yaz.Temiz? = null, private val bitti: (ByteArray?, String) -> Unit) {
    @Volatile private var sur = true
    private val ana = Handler(Looper.getMainLooper())
    fun dur() { sur = false }
    /** İlk ses alındı: bu andan sonra söylenen kaçmaz. */
    var acildi: (() -> Unit)? = null
    @Volatile private var yazilan = false; @Volatile private var sonYazi = 0
    /** Telefon söz yakaladı: alçak sesle ya da gürültüde konuşulduğunda yalnız ses yüksekliğine bakmak yetmiyordu. */
    fun duyuldu() { yazilan = true; sonYazi = 0 }
    /** O ana kadar yazılan söze göre sessizlikte ne kadar beklenir; null ise [basla]daki olağan süre. */
    @Volatile var sus: Int? = null

    @SuppressLint("MissingPermission")
    /** [ara]: söz bittikten sonra bu kadar sessizlikte kendiliğinden biter (ms). Düğmeyle bitirilen dinlemede uzun tutulur ki düşünürken kesilmesin. */
    fun basla(beklemeSn: Int = 8, enCokSn: Int = 60, ara: Int = 950) = Thread {
        val hz = 16000; val n = 480      // 30 ms
        var r: AudioRecord? = null; var kayit = try { dosya?.readBytes() } catch (_: java.io.IOException) { null }; var ki = 0      // [dosya] yalnız deneme kabuğunda: mikrofon yerine kayıt
        var ses: ByteArray? = null; var hata = ""
        try {
            if (kayit == null) { r = AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, hz, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, maxOf(AudioRecord.getMinBufferSize(hz, 16, 2), hz))
            if (r.state != AudioRecord.STATE_INITIALIZED) throw IllegalStateException("Mikrofon açılamadı.")
            r.startRecording()
            if (Build.VERSION.SDK_INT >= 29 && r.activeRecordingConfiguration?.isClientSilenced == true) hata = "Android bu an mikrofonu vermedi." }
            val o = ByteArrayOutputStream(); val b = ShortArray(n); val bb = ByteArray(n * 2)
            val yig = ByteArrayOutputStream(); var taban = -50f; var konus = 0; var sessiz = 0; var t = 0; var basladi = false; var taban2 = -50f; var db2 = -60f
            while (sur && t < enCokSn * 1000 / 30) {
                val k = if (kayit != null) { for (i in 0 until n) { b[i] = if (ki + 1 < kayit.size) ((kayit[ki].toInt() and 255) or (kayit[ki + 1].toInt() shl 8)).toShort() else (i % 7 - 3).toShort(); ki += 2 }; Thread.sleep(30); n } else r!!.read(b, 0, n); if (k <= 0) break; if (t == 0) acildi?.invoke()
                var e = 0.0
                for (i in 0 until k) { e += b[i] * b[i].toDouble(); bb[2 * i] = b[i].toInt().toByte(); bb[2 * i + 1] = (b[i].toInt() shr 8).toByte() }
                o.write(bb, 0, k * 2); if (parca != null) { yig.write(bb, 0, k * 2); if (yig.size() >= 9600) { parca.invoke(yig.toByteArray()); yig.reset() } }      // telefon konuşurken de yazıya döker (300 ms)
                val db = (20 * log10(sqrt(e / k) / 32768 + 1e-6)).toFloat()
                if (t < 10) taban = if (t == 0) db else minOf(taban, db) else if (db < taban) taban = db else taban += 0.02f      // ortam gürültüsü yavaşça izlenir
                // gürültülü yerde konuşmanın kendisine bakılır: makine sesi söz sanılmasın, söz makine sesinde kaybolmasın
                if (temiz != null) { try { temiz.besle(b, k)?.let { db2 = it } } catch (_: Exception) {}; if (t < 10) taban2 = if (t == 0) db2 else minOf(taban2, db2) else if (db2 < taban2) taban2 = db2 else taban2 += 0.02f }
                val ko = if (temiz != null && taban > -44f) db2 > maxOf(taban2 + 12, -48f) else db > maxOf(taban + 12, -48f)
                if (ko) { konus++; sessiz = 0 } else sessiz++
                if (konus >= 6) basladi = true
                if (t % 3 == 0) ana.post { seviye(((db + 55) / 45).coerceIn(0f, 1f)) }
                if (yazilan) sonYazi++      // söz bitti: ses kesildi ve yazı durdu; gürültü sürse de yazı iki buçuk saniyedir değişmiyorsa biter
                val bek = sus ?: ara
                if (basladi && sessiz * 30 > bek && (!yazilan || sonYazi * 30 > 700)) break
                if (yazilan && sonYazi * 30 > (if (basladi) maxOf(2500, bek + 1000) else maxOf(1700, bek))) { basladi = true; break }
                if (!basladi && !yazilan && t * 30 > beklemeSn * 1000) break
                t++
            }
            if (yig.size() > 0) parca?.invoke(yig.toByteArray())
            if (basladi || yazilan) ses = o.toByteArray()      // alçak sesle söylenip düğmeyle bitirilen söz atılıyordu
        } catch (e: Exception) { hata = e.message ?: "Mikrofon açılamadı." } finally { try { r?.stop() } catch (_: Exception) {}; r?.release(); try { temiz?.close() } catch (_: Exception) {} }
        ana.post { bitti(ses, hata) }
    }.start()
}

/** Sesli cevap: telefonun kendi Türkçe sesi. */
class Okuyucu(c0: Context) {
    private val c = c0.applicationContext
    private var hazir = false; private var bekleyen: Pair<String, () -> Unit>? = null; private var son: (() -> Unit)? = null
    private val ana = Handler(Looper.getMainLooper())
    private lateinit var t: TextToSpeech
    init {
        t = TextToSpeech(c) { d ->
            hazir = d == TextToSpeech.SUCCESS && t.setLanguage(Locale("tr", "TR")) >= TextToSpeech.LANG_AVAILABLE
            bekleyen?.let { (m, f) -> bekleyen = null; oku(m, f) }
        }
        t.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(i: String?) {}
            override fun onDone(i: String?) { ana.post { son?.invoke(); son = null } }
            @Deprecated("") override fun onError(i: String?) { ana.post { son?.invoke(); son = null } }
        })
    }
    val turkce: Boolean get() = hazir || SesUret.acik(c)
    /** 1.0.39: indirilmişse doğal ses, değilse (ya da üretilemezse) telefonun kendi sesi. */
    fun oku(m: String, bitince: () -> Unit = {}) { if (SesUret.acik(c)) { try { t.stop() } catch (_: Exception) {}; son = null; bekleyen = null; SesUret.oku(c, m, bitince) { telefonOku(m, bitince) } } else telefonOku(m, bitince) }
    /** Çevrilen yazı kendi dilinde okunur. */
    fun okuDil(m: String, dil: String, bitince: () -> Unit = {}) { if (dil == "tr") { oku(m, bitince); return }; if (SesUret.acik(c) && dil in com.bilgin.yaz.DogalSes.DIL) { SesUret.oku(c, m, bitince, dil, bitince); return }
        if (!hazir || t.setLanguage(Locale(dil)) < TextToSpeech.LANG_AVAILABLE) { t.language = Locale("tr", "TR"); bitince(); return }; son = { t.language = Locale("tr", "TR"); bitince() }; t.speak(m.take(3000), TextToSpeech.QUEUE_FLUSH, Bundle(), "e") }
    /** Yazılırken okunan cevap: doğal ses cümle cümle okur, telefonun sesi bütününü sonunda okur. */
    fun akis(bitince: () -> Unit): (String, Boolean) -> Unit { if (SesUret.acik(c)) { val h = StringBuilder(); son = null; bekleyen = null; try { t.stop() } catch (_: Exception) {}; val k = SesUret.akis(c, bitince) { telefonOku(h.toString(), bitince) }; return { x, bit -> h.append(x).append(' '); if (x.isNotBlank()) k.ekle(x); if (bit) k.tamam() } }
        val h = StringBuilder(); return { x, bit -> h.append(x).append(' '); if (bit) telefonOku(h.toString().trim(), bitince) } }
    private fun telefonOku(m: String, bitince: () -> Unit) {
        if (!hazir) { bekleyen = m to bitince; ana.postDelayed({ if (bekleyen != null) { bekleyen = null; bitince() } }, 4000); return }
        son = bitince
        val s = m.replace(Regex("[*_#`>|]"), " ").replace(Regex("https?://\\S+"), "bağlantı").take(3000)
        t.speak(s, TextToSpeech.QUEUE_FLUSH, Bundle().apply { putInt(TextToSpeech.Engine.KEY_PARAM_STREAM, AudioManager.STREAM_MUSIC) }, "e")
    }
    val konusuyor get() = son != null || bekleyen != null || SesUret.konusuyor
    fun sus() { SesUret.sus(); son = null; bekleyen = null; try { t.stop() } catch (_: Exception) {} }
    fun kapat() { SesUret.sus(); t.shutdown() }
}
