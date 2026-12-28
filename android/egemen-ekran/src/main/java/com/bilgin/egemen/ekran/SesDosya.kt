package com.bilgin.egemen.ekran

import android.content.Context
import android.media.AudioFormat
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import android.net.Uri
import com.bilgin.yaz.Indir16

/** Paylaşılan ses dosyasını (WhatsApp sesli mesajı, ses kaydı) yazıya döker. Hepsi telefonun içinde olur, ses hiçbir yere gitmez. */
object SesDosya {
    const val EN_UZUN_SN = 30 * 60
    class Olmadi(m: String) : Exception(m)
    /** Dosyayı çözer; [ver] 16 kHz tek kanal parçalar alır. Döner: saniye. */
    fun coz(c: Context, u: Uri, dur: () -> Boolean, ver: (ByteArray) -> Unit): Int {
        val x = MediaExtractor(); var k: MediaCodec? = null; var toplam = 0L
        try {
            try { x.setDataSource(c, u, null) } catch (_: Exception) { throw Olmadi("Ses dosyası açılamadı.") }
            val i = (0 until x.trackCount).firstOrNull { x.getTrackFormat(it).getString(MediaFormat.KEY_MIME)?.startsWith("audio/") == true } ?: throw Olmadi("Bu dosyada ses yok.")
            val f = x.getTrackFormat(i); x.selectTrack(i); if (f.containsKey(MediaFormat.KEY_DURATION) && f.getLong(MediaFormat.KEY_DURATION) > EN_UZUN_SN * 1_000_000L) throw Olmadi("Ses yarım saatten uzun; daha kısa bir kayıt gönderin.")
            k = try { MediaCodec.createDecoderByType(f.getString(MediaFormat.KEY_MIME)!!).apply { configure(f, null, null, 0); start() } } catch (_: Exception) { throw Olmadi("Telefon bu ses türünü açamıyor.") }
            val b = MediaCodec.BufferInfo(); var girdi = false; var hiz = f.getInteger(MediaFormat.KEY_SAMPLE_RATE); var kanal = f.getInteger(MediaFormat.KEY_CHANNEL_COUNT); var ondalik = false; var ind: Indir16? = null; var bos = 0
            while (true) { if (dur()) return -1
                if (!girdi) { val q = k.dequeueInputBuffer(10_000); if (q >= 0) { val n = x.readSampleData(k.getInputBuffer(q)!!, 0); if (n < 0) { k.queueInputBuffer(q, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM); girdi = true } else { k.queueInputBuffer(q, 0, n, x.sampleTime, 0); x.advance() } } }
                val q = k.dequeueOutputBuffer(b, 10_000)
                if (q == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) { val y = k.outputFormat; hiz = y.getInteger(MediaFormat.KEY_SAMPLE_RATE); kanal = y.getInteger(MediaFormat.KEY_CHANNEL_COUNT); ondalik = y.containsKey(MediaFormat.KEY_PCM_ENCODING) && y.getInteger(MediaFormat.KEY_PCM_ENCODING) == AudioFormat.ENCODING_PCM_FLOAT; ind = null }
                else if (q >= 0) { bos = 0; if (b.size > 0) { val t = k.getOutputBuffer(q)!!.order(java.nio.ByteOrder.LITTLE_ENDIAN); t.position(b.offset); t.limit(b.offset + b.size); val a = if (ondalik) { val z = t.asFloatBuffer(); FloatArray(z.remaining()).also { z.get(it) } } else { val z = t.asShortBuffer(); FloatArray(z.remaining()) { z.get() / 32768f } }
                        val p = (ind ?: Indir16(hiz, kanal).also { ind = it }).ver(a); toplam += p.size; if (toplam / 32000 > EN_UZUN_SN) throw Olmadi("Ses yarım saatten uzun; daha kısa bir kayıt gönderin."); if (p.isNotEmpty()) ver(p) }
                    k.releaseOutputBuffer(q, false); if (b.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM != 0) break }
                else if (girdi && ++bos > 300) break }
            return (toplam / 32000).toInt()
        } finally { try { k?.stop() } catch (_: Exception) {}; k?.release(); x.release() }
    }
    /** [her]: o ana kadarki yazı ve yüzde (arka iplikte). Döner: yazı; durdurulduysa null. */
    fun yazi(c: Context, u: Uri, dur: () -> Boolean, her: (String, Int) -> Unit): String? { val oz = com.bilgin.yaz.SesOzellik(); val pcm = if (Buyuk.acik(c)) java.io.ByteArrayOutputStream() else null; if (coz(c, u, dur) { oz.ekle(it); if (pcm != null && pcm.size() < BUYUK_EN) pcm.write(it) } < 0) return null; oz.bitir(); if (oz.kare < 30) throw Olmadi("Ses çok kısa.")
        val l = ArrayList<String>(); var t = System.nanoTime(); var son = 0; var dilli = oz.kare < 30_000; val kucuk = SesModeli.uzun(c) { s, n -> s.parcaParca(oz, { dilli }, SesKaynagi.ipucular(), dur) { p, kare -> val sn = (System.nanoTime() - t) / 1e9; if (sn > (kare - son) / 100.0 * .8) dilli = false; t = System.nanoTime(); son = kare
            if (p.isNotBlank()) l.add(p); her(SesKaynagi.adDuzelt(com.bilgin.yaz.TelefonTanima.duzelt(n, l.joinToString(" "))), kare * 100 / oz.kare) } ?: return@uzun null; SesKaynagi.adDuzelt(com.bilgin.yaz.TelefonTanima.duzelt(n, l.joinToString(" "))) } ?: return null
        // İnternetsiz daha doğru yazma indiyse sesin tamamı bir de onunla dinlenir (on dakikaya kadar)
        if (pcm == null || pcm.size() >= BUYUK_EN || kucuk.isBlank() || dur()) return kucuk; her(kucuk, 101); return SesKaynagi.buyukle(c, pcm.toByteArray(), kucuk, true) }
    private const val BUYUK_EN = 600 * 32000
}
