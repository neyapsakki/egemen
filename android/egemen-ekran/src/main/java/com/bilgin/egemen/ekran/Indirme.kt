package com.bilgin.egemen.ekran

import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.net.HttpURLConnection
import java.security.MessageDigest

/** 1.0.23 — Büyük dosyayı kaldığı yerden indirir (Android'siz; IndirmeTest dener).
 *  İşletme sahibi 26.12.2026: «Wi-Fi olsun, Wi-Fi'siz olsun direktmen güncellesin.» Mobil veride bağlantı koptukça baştan inmesi internet paketini yerdi. */
object Indirme {
    class Bozuk : IllegalStateException("Dosya bozuk indi, kurulmadı. Yeniden deneyin.")
    /** [ac]: verilen bayttan başlayan bağlantı (200 ya da 206). Bağlantı kopunca en çok [deneme] kez sürdürülür; yine olmazsa inen parça sonraki sefere kalır. */
    fun indir(ac: (Long) -> HttpURLConnection, f: File, boyut: Long, ozet: String, deneme: Int = 6, bekle: (Int) -> Unit = { Thread.sleep(it * 5000L) }, ilerle: (Int) -> Unit = {}) {
        var kalan = deneme; var y = -1
        while (boyut <= 0 || f.length() < boyut) {
            val once = f.length()
            try {
                val h = ac(once)
                try {
                    val ek = once > 0 && h.responseCode == 206; var n = if (ek) once else 0L
                    h.inputStream.use { g -> FileOutputStream(f, ek).use { c -> val b = ByteArray(1 shl 16); while (true) { val k = g.read(b); if (k < 0) break; c.write(b, 0, k); n += k
                        if (boyut > 0) { val p = (n * 100 / boyut).toInt(); if (p != y) { y = p; ilerle(p) } } } } }
                } finally { h.disconnect() }
                if (boyut <= 0) break
                if (f.length() < boyut) throw IOException("yarım")
            } catch (e: IOException) {
                if (f.length() - once > 1_000_000) kalan = deneme      // ilerliyorsa vazgeçilmez
                if (--kalan <= 0) throw e
                bekle(deneme - kalan)
            }
        }
        val o = MessageDigest.getInstance("SHA-256"); f.inputStream().use { i -> val b = ByteArray(1 shl 16); while (true) { val k = i.read(b); if (k < 0) break; o.update(b, 0, k) } }
        if (o.digest().joinToString("") { "%02x".format(it) } != ozet) { f.delete(); throw Bozuk() }
    }
}
