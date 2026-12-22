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
class Dinleyici(private val seviye: (Float) -> Unit, private val bitti: (ByteArray?, String) -> Unit) {
    @Volatile private var sur = true
    private val ana = Handler(Looper.getMainLooper())
    fun dur() { sur = false }

    @SuppressLint("MissingPermission")
    fun basla(beklemeSn: Int = 8, enCokSn: Int = 60) = Thread {
        val hz = 16000; val n = 480      // 30 ms
        var r: AudioRecord? = null
        var ses: ByteArray? = null; var hata = ""
        try {
            r = AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, hz, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, maxOf(AudioRecord.getMinBufferSize(hz, 16, 2), hz))
            if (r.state != AudioRecord.STATE_INITIALIZED) throw IllegalStateException("Mikrofon açılamadı.")
            r.startRecording()
            if (Build.VERSION.SDK_INT >= 29 && r.activeRecordingConfiguration?.isClientSilenced == true) hata = "Android bu an mikrofonu vermedi."
            val o = ByteArrayOutputStream(); val b = ShortArray(n); val bb = ByteArray(n * 2)
            var taban = -50f; var konus = 0; var sessiz = 0; var t = 0; var basladi = false
            while (sur && t < enCokSn * 1000 / 30) {
                val k = r.read(b, 0, n); if (k <= 0) break
                var e = 0.0
                for (i in 0 until k) { e += b[i] * b[i].toDouble(); bb[2 * i] = b[i].toInt().toByte(); bb[2 * i + 1] = (b[i].toInt() shr 8).toByte() }
                o.write(bb, 0, k * 2)
                val db = (20 * log10(sqrt(e / k) / 32768 + 1e-6)).toFloat()
                if (t < 10) taban = if (t == 0) db else minOf(taban, db) else if (db < taban) taban = db else taban += 0.02f      // ortam gürültüsü yavaşça izlenir
                val ko = db > maxOf(taban + 12, -48f)
                if (ko) { konus++; sessiz = 0 } else sessiz++
                if (konus >= 6) basladi = true
                if (t % 3 == 0) ana.post { seviye(((db + 55) / 45).coerceIn(0f, 1f)) }
                if (basladi && sessiz * 30 > 1300) break
                if (!basladi && t * 30 > beklemeSn * 1000) break
                t++
            }
            if (basladi) ses = o.toByteArray()
        } catch (e: Exception) { hata = e.message ?: "Mikrofon açılamadı." } finally { try { r?.stop() } catch (_: Exception) {}; r?.release() }
        ana.post { bitti(ses, hata) }
    }.start()
}

/** Sesli cevap: telefonun kendi Türkçe sesi. */
class Okuyucu(c: Context) {
    private var hazir = false; private var bekleyen: Pair<String, () -> Unit>? = null; private var son: (() -> Unit)? = null
    private val ana = Handler(Looper.getMainLooper())
    private lateinit var t: TextToSpeech
    init {
        t = TextToSpeech(c.applicationContext) { d ->
            hazir = d == TextToSpeech.SUCCESS && t.setLanguage(Locale("tr", "TR")) >= TextToSpeech.LANG_AVAILABLE
            bekleyen?.let { (m, f) -> bekleyen = null; oku(m, f) }
        }
        t.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(i: String?) {}
            override fun onDone(i: String?) { ana.post { son?.invoke(); son = null } }
            @Deprecated("") override fun onError(i: String?) { ana.post { son?.invoke(); son = null } }
        })
    }
    val turkce: Boolean get() = hazir
    fun oku(m: String, bitince: () -> Unit = {}) {
        if (!hazir) { bekleyen = m to bitince; ana.postDelayed({ if (bekleyen != null) { bekleyen = null; bitince() } }, 4000); return }
        son = bitince
        val s = m.replace(Regex("[*_#`>|]"), " ").replace(Regex("https?://\\S+"), "bağlantı").take(3000)
        t.speak(s, TextToSpeech.QUEUE_FLUSH, Bundle().apply { putInt(TextToSpeech.Engine.KEY_PARAM_STREAM, AudioManager.STREAM_MUSIC) }, "e")
    }
    fun sus() { son = null; bekleyen = null; try { t.stop() } catch (_: Exception) {} }
    fun kapat() = t.shutdown()
}
