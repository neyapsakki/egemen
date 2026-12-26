package com.bilgin.yaz

/**
 * Klavye üstündeki mikrofonun yeri. Kullanıcı nereye bırakırsa orada kalır (26.12.2026: «gönder butonunla aynı hizadaydı… istediğim yere koyabileyim»).
 * Yer, klavyenin üst kenarına göre saklanır: klavye büyüse küçülse, başka uygulamaya geçilse de aynı yerde durur. Klavyenin üzerine de konabilir.
 */
object MikrofonYeri {
    /** [x]: düğme ortasının ekran enine oranı; [yukari]: düğme ortasının klavye üst kenarından yüksekliği (dp; eksi = klavyenin üzerinde). */
    data class Yer(val x: Float, val yukari: Float)
    /** İlk yer: sağda, gönder düğmesinin bir sıra üstünde. */
    val ILK = Yer(.92f, 150f)

    /** Pencerenin sol üst köşesi (piksel). [bas]: ekranın üstünde boş kalacak pay. */
    fun koy(y: Yer, en: Int, boy: Int, klavye: Int, d: Int, yogunluk: Float, bas: Int): Pair<Int, Int> =
        (y.x * en - d / 2f).toInt().coerceIn(0, maxOf(0, en - d)) to (klavye - y.yukari * yogunluk - d / 2f).toInt().coerceIn(bas, maxOf(bas, boy - d))

    /** Servisin bildirdiği boy ([en], [boy]) ile ekrandaki pencerelerin boyu ([pen], [pboy]) yan / dik diye ayrışıyorsa pencereler geçerlidir. */
    fun ekran(en: Int, boy: Int, pen: Int, pboy: Int): Pair<Int, Int> = if (pen < 300 || pboy < 300) en to boy else if ((en > boy) != (pen > pboy)) minOf(en, boy).let { k -> val b = maxOf(en, boy); if (pen > pboy) b to k else k to b } else en to boy
    fun oku(sol: Int, ust: Int, en: Int, klavye: Int, d: Int, yogunluk: Float) = Yer((sol + d / 2f) / en, (klavye - ust - d / 2f) / yogunluk)
    fun yaz(y: Yer) = "${y.x};${y.yukari}"
    fun coz(s: String?): Yer = try { s!!.split(';').let { Yer(it[0].toFloat().coerceIn(0f, 1f), it[1].toFloat().coerceIn(-600f, 1200f)) } } catch (e: Exception) { ILK }
}
