package com.bilgin.yaz

/** Tanıma + sayı + noktalama: telefonun içindeki bütün yol. Arka iplikte kullanılır. Android'e bağımlı değildir. */
class TelefonTanima(private val s: SesTanima, private val n: Noktala?, private val saat: () -> Long = { System.nanoTime() }, private val birakildi: () -> Unit = {}) : SesYolu.Tanima {
    private val c = s.canli(); private var ham = ""; private var yazi = ""; private var sureNs = 0L; private var kapandi = false
    private fun duzelt(m: String) = if (m.isBlank()) "" else SayiYaz.isle(n?.isle(SayiYaz.ozel(m)) ?: Noktala.buyut(SayiYaz.ozel(m)))
    private fun <T> olc(f: () -> T): T { val b = saat(); try { return f() } finally { sureNs += saat() - b } }
    override fun ses(pcm: ByteArray): String { val m = olc { c.ses(pcm) }; if (m != ham) { ham = m; yazi = duzelt(m) }; return yazi }
    override fun bitir(): String { val m = olc { c.bitir() }; if (m != ham) { ham = m; yazi = duzelt(m) }; return yazi }
    /** Tam geçiş canlıdan biraz daha uzun sürer; telefon yavaşsa ya da konuşma uzunsa dil modeli kullanılmaz, çok uzunsa hiç yapılmaz (kullanıcı beklemesin). */
    override fun iyilestir(dur: () -> Boolean): String? {
        val sn = sureNs / 1e9
        if (c.oz.kare < 30 || sn > 14) return null
        return s.tamMetin(c.oz, sn < 7, dur)?.let { duzelt(it) }?.ifBlank { null }
    }
    override fun kapat() { if (!kapandi) { kapandi = true; c.close(); birakildi() } }
}
