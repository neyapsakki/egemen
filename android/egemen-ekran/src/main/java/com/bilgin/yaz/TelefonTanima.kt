package com.bilgin.yaz

/** Tanıma + sayı + noktalama: telefonun içindeki bütün yol. Arka iplikte kullanılır. Android'e bağımlı değildir. */
class TelefonTanima(private val s: SesTanima, private val n: Noktala?, private val ipucu: Ipucu? = null, private val saat: () -> Long = { System.nanoTime() }, private val birakildi: () -> Unit = {}) : SesYolu.Tanima {
    private val c = s.canli(); private var ham = ""; private var yazi = ""; private var sureNs = 0L; private var kapandi = false
    private fun duzelt(m: String) = if (m.isBlank()) "" else SayiYaz.isle(n?.isle(SayiYaz.ozel(m)) ?: Noktala.buyut(SayiYaz.ozel(m)))
    /** Uzun konuşmada her seferinde baştan sona noktalama yapmak telefonu yavaşlatır; eski kısım sabitlenir, yalnız son 60 sözcük yeniden düzeltilir. Bitince hepsine yeniden bakılır. */
    private var sabitN = 0; private var sabit = ""
    private fun canliDuzelt(m: String): String {
        val l = m.split(' '); if (l.size < sabitN) { sabitN = 0; sabit = "" }
        if (l.size - sabitN > 60) { val k = l.size - 20; sabit = (sabit + " " + duzelt(l.subList(sabitN, k).joinToString(" "))).trim(); sabitN = k }
        if (sabitN == 0) return duzelt(m)
        val y = duzelt(l.subList(sabitN, l.size).joinToString(" ")); return sabit + " " + if (sabit.last() in ".?" || y.isEmpty()) y else (if (y[0] == 'İ') "i" else if (y[0] == 'I') "ı" else y[0].lowercase()) + y.substring(1)
    }
    private fun <T> olc(f: () -> T): T { val b = saat(); try { return f() } finally { sureNs += saat() - b } }
    override fun ses(pcm: ByteArray): String { val m = olc { c.ses(pcm) }; if (m != ham) { ham = m; yazi = canliDuzelt(m) }; return yazi }
    override fun bitir(): String { ham = olc { c.bitir() }; yazi = duzelt(ham); return yazi }
    /** Tam geçiş canlıdan biraz daha uzun sürer; telefon yavaşsa ya da konuşma uzunsa dil modeli kullanılmaz, çok uzunsa hiç yapılmaz (kullanıcı beklemesin). */
    override fun iyilestir(dur: () -> Boolean): String? {
        val sn = sureNs / 1e9
        if (c.oz.kare < 30 || sn > 14) return null
        return s.tamMetin(c.oz, sn < 7, ipucu, dur)?.let { duzelt(it) }?.ifBlank { null }
    }
    override fun kapat() { if (!kapandi) { kapandi = true; c.close(); birakildi() } }
}
