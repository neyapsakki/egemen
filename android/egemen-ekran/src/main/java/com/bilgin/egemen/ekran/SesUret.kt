package com.bilgin.egemen.ekran

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.os.Handler
import android.os.Looper
import com.bilgin.yaz.DogalSes
import com.bilgin.yaz.Okunus
import java.util.concurrent.Executors
import java.util.concurrent.LinkedBlockingQueue

/** 1.0.39 — Doğal ses: indirilince sesli cevabı bu okur. İlk cümle hazır olur olmaz çalar, kalanı arkada üretilir. */
object SesUret {
    val SES = listOf("F1" to "1 numara", "M3" to "8 numara", "M5" to "10 numara")
    val paket = Paket("ses-dogal", "https://huggingface.co/Supertone/supertonic-3/resolve/3cadd1ee6394adea1bd021217a0e650ede09a323/", listOf(
        Paket.D("onnx/unicode_indexer.json", 277676, "9bf7346e43883a81f8645c81224f786d43c5b57f3641f6e7671a7d6c493cb24f"), Paket.D("onnx/duration_predictor.onnx", 3700147, "c3eb91414d5ff8a7a239b7fe9e34e7e2bf8a8140d8375ffb14718b1c639325db"),
        Paket.D("voice_styles/F1.json", 292046, "bbdec6ee00231c2c742ad05483df5334cab3b52fda3ba38e6a07059c4563dbc2"), Paket.D("voice_styles/M3.json", 290198, "ea1ac35ccb91b0d7ecad533a2fbd0eec10c91513d8951e3b25fbba99954e159b"), Paket.D("voice_styles/M5.json", 291469, "dd22b92740314321f8ae11c5e87f8dd60d060f15dd3a632b5adf77f471f77af2"),
        Paket.D("onnx/text_encoder.onnx", 36416150, "c7befd5ea8c3119769e8a6c1486c4edc6a3bc8365c67621c881bbb774b9902ff"), Paket.D("onnx/vocoder.onnx", 101424195, "085de76dd8e8d5836d6ca66826601f615939218f90e519f70ee8a36ed2a4c4ba"), Paket.D("onnx/vector_estimator.onnx", 256534781, "883ac868ea0275ef0e991524dc64f16b3c0376efd7c320af6b53f5b780d7c61c")))
    fun acik(c: Context) = Ayar(c).dogalSes && paket.hazirMi(c)
    private val ana = Handler(Looper.getMainLooper()); private val sira = Executors.newSingleThreadExecutor { Thread(it, "egemen-dogal").apply { isDaemon = true; priority = Thread.NORM_PRIORITY + 1 } }
    private var motor: DogalSes? = null; private var sayac = 0; @Volatile private var is_ = 0; @Volatile var konusuyor = false; private set; @Volatile private var iz: AudioTrack? = null
    private val SON = FloatArray(0)
    fun sicak(c0: Context) { val c = c0.applicationContext; if (acik(c)) sira.execute { try { if (motor == null) motor = DogalSes(paket.yer(c)) } catch (e: Throwable) { android.util.Log.w("EgemenSes", "açılmadı", e) }; bosalt() } }
    private fun bosalt() { val k = ++sayac; ana.postDelayed({ sira.execute { if (k == sayac) { motor?.close(); motor = null } } }, 180_000) }
    fun birak() { sus(); sira.execute { motor?.close(); motor = null } }
    fun sus() { is_++; konusuyor = false; try { iz?.pause(); iz?.flush() } catch (_: Exception) {} }
    /** Cümle cümle verilen yazıyı sırayla okur (sohbet cevabı yazılırken konuşmaya başlasın diye). */
    class Akis internal constructor(private val soz: LinkedBlockingQueue<String>, private val dil: String) { fun ekle(m: String) { if (dil != "tr") { for (x in Okunus.parcala(m.take(3000))) soz.put(x); return }; for (x in Okunus.parcala(m.take(3000))) Okunus.yaz(x).let { if (it.any { c -> c.isLetter() }) soz.put(it) } }; fun tamam() { soz.put("") } }
    fun oku(c: Context, m: String, bitince: () -> Unit, dil: String = "tr", olmadi: () -> Unit) { val a = akis(c, bitince, dil, olmadi); a.ekle(m); a.tamam() }
    /** [olmadi]: hiç ses üretilemezse telefonun kendi sesi okusun diye. */
    fun akis(c0: Context, bitince: () -> Unit, dil: String = "tr", olmadi: () -> Unit): Akis { val c = c0.applicationContext; sus(); val no = is_; konusuyor = true; val soz = LinkedBlockingQueue<String>()
        val kuyruk = LinkedBlockingQueue<FloatArray>(); val ad = Ayar(c).dogalAd; val hiz = Ayar(c).dogalHiz; var bosMu = true
        sira.execute { var hata = false; try { val d = motor ?: DogalSes(paket.yer(c)).also { motor = it }; while (no == is_) { val x = soz.poll(500, java.util.concurrent.TimeUnit.MILLISECONDS) ?: continue; if (x.isEmpty()) break; val t0 = android.os.SystemClock.uptimeMillis(); val w = d.uret(x, ad, 5, hiz, dil); android.util.Log.i("EgemenSes", "%d ms'de %.1f sn ses".format(android.os.SystemClock.uptimeMillis() - t0, w.size / 44100f)); bosMu = false; kuyruk.put(w) } } catch (e: Throwable) { hata = true; android.util.Log.w("EgemenSes", "üretilemedi", e) } finally { if (!hata) bosMu = false; kuyruk.put(SON); bosalt() } }
        Thread { var caldi = false; val enAz = AudioTrack.getMinBufferSize(DogalSes.HIZ, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
            try { val a = AudioTrack.Builder().setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()).setAudioFormat(AudioFormat.Builder().setSampleRate(DogalSes.HIZ).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build()).setBufferSizeInBytes(maxOf(enAz, 17640)).setTransferMode(AudioTrack.MODE_STREAM).build(); iz = a; a.play(); var yazilan = 0L
                while (no == is_) { val w = kuyruk.take(); if (w === SON) break; if (w.isEmpty()) continue; caldi = true; val s = ShortArray(w.size + 6600); for (i in w.indices) s[i] = (w[i].coerceIn(-1f, 1f) * 32767).toInt().toShort(); var b = 0; while (b < s.size && no == is_) { val n = a.write(s, b, minOf(4410, s.size - b)); if (n <= 0) break; b += n; yazilan += n } }
                if (no == is_ && caldi) { val bas = android.os.SystemClock.uptimeMillis(); while (no == is_ && (a.playbackHeadPosition.toLong() and 0xffffffffL) < yazilan - 6000 && android.os.SystemClock.uptimeMillis() - bas < 3000) Thread.sleep(30) }
                if (iz === a) iz = null; try { a.stop() } catch (_: Exception) {}; a.release()
            } catch (e: Exception) { android.util.Log.w("EgemenSes", "çalınamadı", e) }
            ana.post { if (no == is_) { konusuyor = false; if (caldi || !bosMu) bitince() else olmadi() } } }.start(); return Akis(soz, dil) }
}
