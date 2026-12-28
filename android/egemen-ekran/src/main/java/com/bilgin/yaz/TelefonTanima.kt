package com.bilgin.yaz

/** Tanıma + sayı + noktalama: telefonun içindeki bütün yol. Arka iplikte kullanılır. Android'e bağımlı değildir. */
class TelefonTanima(private val s: SesTanima, private val n: Noktala?, private val ipucu: Ipucu? = null, private val saat: () -> Long = { System.nanoTime() }, private val buyuk: ((ByteArray, () -> Boolean) -> String?)? = null, private val birakildi: () -> Unit = {}) : SesYolu.Tanima {
    private val c = s.canli(); private var ham = ""; private var yazi = ""; private var sureNs = 0L; private var kapandi = false
    private fun duzelt(m: String) = duzelt(n, m)
    /** Uzun konuşmada her seferinde baştan sona noktalama yapmak telefonu yavaşlatır; eski kısım sabitlenir, yalnız son 60 sözcük yeniden düzeltilir. Bitince hepsine yeniden bakılır. */
    private var sabitN = 0; private var sabit = ""
    private fun canliDuzelt(h: String): String {
        val m = Ara.uygula(ara, h).also { if (it == null) { ara = null; sabitN = 0; sabit = "" } } ?: h
        val l = m.split(' '); if (l.size < sabitN) { sabitN = 0; sabit = "" }
        if (l.size - sabitN > 60) { val k = l.size - 20; sabit = (sabit + " " + duzelt(l.subList(sabitN, k).joinToString(" "))).trim(); sabitN = k }
        if (sabitN == 0) return duzelt(m)
        val y = duzelt(l.subList(sabitN, l.size).joinToString(" ")); return sabit + " " + if (sabit.last() in ".?" || y.isEmpty()) y else (if (y[0] == 'İ') "i" else if (y[0] == 'I') "ı" else y[0].lowercase()) + y.substring(1)
    }
    /** Konuşma arasında susunca o ana kadarki söz, bitmiş gibi daha dikkatli okunur; düğmeye basmadan da ad ve sözcükler düzelir. */
    private var ara: Pair<String, String>? = null; private var araBakilan = ""
    override fun ara(dur: () -> Boolean): String? {
        if (ham.isBlank() || ham == araBakilan || c.oz.kare !in 60..ARA_KARE || sureNs / 1e9 > 6) return null; araBakilan = ham
        val y = s.tamMetin(c.oz, true, ipucu, dur)?.trim() ?: return null
        if (!Ara.olur(ham, y)) return null
        ara = ham to y; sabitN = 0; sabit = ""; yazi = canliDuzelt(ham); return yazi
    }
    private fun <T> olc(f: () -> T): T { val b = saat(); try { return f() } finally { sureNs += saat() - b } }
    private val hepsi = if (buyuk == null) null else java.io.ByteArrayOutputStream()      // büyük tanıma söz bitince sesin tamamını dinler
    override fun ses(pcm: ByteArray): String { hepsi?.let { if (it.size() < EN_COK) it.write(pcm) }; val m = olc { c.ses(pcm) }; if (m != ham) { ham = m; yazi = canliDuzelt(m) }; return yazi }
    override fun bitir(): String { ham = olc { c.bitir() }; yazi = duzelt(ham); return yazi }
    /** Tam geçiş canlıdan biraz daha uzun sürer; telefon yavaşsa ya da konuşma uzunsa dil modeli kullanılmaz, çok uzunsa hiç yapılmaz (kullanıcı beklemesin). */
    override fun iyilestir(dur: () -> Boolean): String? {
        if (buyuk != null && hepsi != null && hepsi.size() in 16_000 until EN_COK) { val b = buyuk.invoke(hepsi.toByteArray(), dur)?.trim(); if (!b.isNullOrEmpty() && olur(ham, b)) return SayiYaz.isle(b); if (dur()) return null }
        val sn = sureNs / 1e9
        if (c.oz.kare < 30 || sn > 14) return null
        return s.tamMetin(c.oz, sn < 7, ipucu, dur)?.let { duzelt(it) }?.ifBlank { null }
    }
    override fun kapat() { if (!kapandi) { kapandi = true; c.close(); birakildi() } }
    companion object { private const val ARA_KARE = 2500; private const val EN_COK = 6_000_000
        /** Büyüğün yazısı küçüğünkinin yarısından kısaysa sözün bir kısmını atlamıştır, alınmaz. */
        fun olur(kucuk: String, buyuk: String): Boolean { val a = kucuk.split(' ').count { it.isNotBlank() }; val b = buyuk.split(' ').count { it.isNotBlank() }; return b * 2 >= a && b <= a * 2 + 4 }
        /** Ham sözcüklere sayı, noktalama ve büyük harf. */
        fun duzelt(n: Noktala?, m: String) = if (m.isBlank()) "" else SayiYaz.isle(n?.isle(SayiYaz.ozel(m)) ?: Noktala.buyut(SayiYaz.ozel(m))) }      // 25 sn'den uzun sözde yalnız sonda bakılır
    /** Dikkatli okunmuş baş kısım ile ardından gelen canlı sözün birleştirilmesi. */
    object Ara {
        /** Canlı sözün başı hâlâ [ara]'daki sözse yerine dikkatli okunmuşu konur; baş değiştiyse null (eski yol). */
        fun uygula(ara: Pair<String, String>?, ham: String): String? { val (h, y) = ara ?: return ham; if (ham == h) return y; if (!ham.startsWith("$h ")) return null; return y + ham.substring(h.length) }
        /** Dikkatli okuma sözün bir kısmını atladıysa alınmaz. */
        fun olur(ham: String, y: String): Boolean { val a = ham.split(' ').size; val b = y.split(' ').count { it.isNotBlank() }; return b * 10 >= a * 7 && b <= a * 2 + 2 }
    }
}
