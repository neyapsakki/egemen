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

    // ---- 1.0.26: bazı telefonlarda ekran dönünce servisin pencereleri eski yönde kalıyor: düğme 90° dönük çiziliyor, istenen yere değil dönmüş yerine konuyor.
    /** [cx],[cy] istenen, [ox],[oy] ekranda görülen orta nokta → pencerenin kaç derece (saat yönünde) dönük kaldığı; anlaşılmıyorsa null. */
    fun yon(cx: Int, cy: Int, ox: Int, oy: Int, en: Int, boy: Int, pay: Int): Int? = listOf(0, 90, 180, 270).map { y -> val (x, z) = goruntu(cx, cy, y, en, boy); y to maxOf(kotlin.math.abs(x - ox), kotlin.math.abs(z - oy)) }.minBy { it.second }.takeIf { it.second <= pay }?.first
    /** Dönük pencerede (cx, cy) isteği ekranda nerede görünür. */
    fun goruntu(cx: Int, cy: Int, yon: Int, en: Int, boy: Int) = when (yon) { 90 -> en - cy to cx; 180 -> en - cx to boy - cy; 270 -> cy to boy - cx; else -> cx to cy }
    /** Ekranda (x, y) noktasında görünmesi için istenecek nokta. */
    fun istek(x: Int, y: Int, yon: Int, en: Int, boy: Int) = when (yon) { 90 -> y to en - x; 180 -> en - x to boy - y; 270 -> boy - y to x; else -> x to y }

    // ---- 1.0.26: başka uygulamanın düğmesinin ya da yazı kutusunun üstünde durmaz.
    data class Alan(val sol: Int, val ust: Int, val sag: Int, val alt: Int)
    /** ([x], [y]) düğmenin sol üstü, [d] boyu. Altında [engel] varsa en yakın boş yer: önce hemen üstü, sonra yanı; [uzak]tan yakında bulunamazsa olduğu yer. */
    fun kac(x: Int, y: Int, d: Int, engel: List<Alan>, en: Int, bas: Int, ara: Int, uzak: Int = 1 shl 20): Pair<Int, Int> {
        fun carpan(a: Int, b: Int) = engel.firstOrNull { a < it.sag && a + d > it.sol && b < it.alt && b + d > it.ust }
        fun git(adim: (Int, Int, Alan) -> Pair<Int, Int>): Pair<Int, Int>? { var a = x; var b = y; repeat(12) { val e = carpan(a, b) ?: return if (a in 0..en - d && b >= bas) a to b else null; val (c, f) = adim(a, b, e); a = c; b = f }; return null }
        val yer = listOfNotNull(git { a, _, e -> a to e.ust - ara - d }, git { _, b, e -> e.sol - ara - d to b }, git { _, b, e -> e.sag + ara to b })
        return yer.map { it to kotlin.math.abs(it.first - x) + kotlin.math.abs(it.second - y) }.filter { it.second <= uzak }.minByOrNull { it.second }?.first ?: (x to y) }
}
