package com.bilgin.yaz

import android.annotation.SuppressLint
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import java.util.concurrent.atomic.AtomicBoolean

/**
 * Uygulama sesi: 16000 Hz, tek kanal, 16 bit PCM, 100 ms'lik parçalar.
 * 100 ms = 1600 örnek = 3200 bayt.
 */
class MikrofonYakalayici(private val parca: (ByteArray) -> Unit) {

    @Volatile var calisiyorMu = false; private set
    /** Hemen kapatılırsa iplik daha açılmadan durdurulmuş olur; mikrofon açık kalmasın. */
    @Volatile private var dur = false

    private val isci = Thread({
        val hz = 16000
        val ornekSayisi = hz / 10  // 100 ms
        val baytSayisi = ornekSayisi * 2  // 16 bit
        val izin = AudioFormat.CHANNEL_IN_MONO
        val bicim = AudioFormat.ENCODING_PCM_16BIT
        val tamponBoy = maxOf(
            AudioRecord.getMinBufferSize(hz, izin, bicim),
            baytSayisi * 4
        )
        var kayit: AudioRecord? = null
        try {
            @SuppressLint("MissingPermission")
            val r = AudioRecord(
                MediaRecorder.AudioSource.MIC, hz, izin, bicim, tamponBoy
            )
            if (r.state != AudioRecord.STATE_INITIALIZED) { r.release(); return@Thread }
            kayit = r
            val buf = ByteArray(baytSayisi)
            if (dur) return@Thread
            r.startRecording()
            calisiyorMu = true
            while (!dur) {
                // 100 ms'lik parçayı tamamla
                var okunan = 0
                while (okunan < baytSayisi && !dur) {
                    val n = r.read(buf, okunan, baytSayisi - okunan)
                    if (n <= 0) { dur = true; break }      // mikrofon elden gitti: boş dönüp işlemciyi yormasın
                    okunan += n
                }
                if (okunan == baytSayisi) parca(buf.copyOf())
            }
            r.stop()
        } catch (e: Exception) {
            // izin yoksa ya da donanım yoksa sessizce çık
        } finally {
            calisiyorMu = false
            try { kayit?.release() } catch (e: Exception) {}
        }
    }, "egemen-mikrofon")
    .apply { isDaemon = true }

    fun basla() {
        if (calisiyorMu) return
        isci.start()
    }

    fun durdur() {
        dur = true
    }
}
