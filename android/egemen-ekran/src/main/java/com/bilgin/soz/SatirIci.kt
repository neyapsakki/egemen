package com.bilgin.soz

import java.math.BigDecimal
import java.math.MathContext

/** Not yazarken satırın içindeki iş: «1450 * 3 =» yazınca sonuç, telefon numarası, IBAN, adres. Yalnız bulur; kendiliğinden bir şey yapmaz. */
object SatirIci {
    // ---------------------------------------------------------------- hesap
    private val ISLEM = Regex("([0-9%(][0-9.,+\\-−–*/×÷xX:%() ]*)=\\s*$")
    /** Satır «=» ile bitiyorsa sonucu: «1450 * 3 =» → «4.350». İşlem yoksa ya da anlaşılmıyorsa null. */
    fun hesap(satir: String): String? { val m = ISLEM.find(satir) ?: return null; val s = m.groupValues[1].replace(Regex("[xX×]"), "*").replace(Regex("[÷:]"), "/").replace(Regex("[−–]"), "-").replace(" ", ""); if (!Regex("[+\\-*/%]").containsMatchIn(s.drop(1))) return null
        return try { val o = Oku(s); val v = o.topla(); if (o.i != s.length) null else SayiSoz.yaz(v) } catch (_: Exception) { null } }
    private class Oku(val s: String) { var i = 0; private val c = MathContext(24)
        fun topla(): BigDecimal { var a = carp(); while (i < s.length && s[i] in "+-") { val o = s[i++]; val y = i < s.length && s[i] == '%'; var b = carp(); if (y || i > 0 && s[i - 1] == '%') b = a.multiply(b); a = if (o == '+') a.add(b) else a.subtract(b) }; return a }
        private fun carp(): BigDecimal { var a = tek(); while (i < s.length && s[i] in "*/") { val o = s[i++]; val b = tek(); a = if (o == '*') a.multiply(b, c) else a.divide(b, c) }; return a }
        private fun tek(): BigDecimal { if (s[i] == '-') { i++; return tek().negate() }; if (s[i] == '(') { i++; val v = topla(); require(s[i] == ')'); i++; return v }; val y = s[i] == '%'; if (y) i++; val b = i; while (i < s.length && (s[i].isDigit() || s[i] in ".,")) i++; var v = sayi(s.substring(b, i)); if (y) v = v.divide(BigDecimal(100)) else if (i < s.length && s[i] == '%') { i++; v = v.divide(BigDecimal(100)) }; return v } }
    /** «1.450», «1450,5», «12.50» */
    private fun sayi(x: String): BigDecimal { val t = if (',' in x) x.replace(".", "").replace(',', '.') else if (Regex("\\d{1,3}(?:\\.\\d{3})+").matches(x)) x.replace(".", "") else x; return BigDecimal(t) }

    // ---------------------------------------------------------------- dokununca açılabilenler
    enum class Tur { TELEFON, IBAN, ADRES, EPOSTA }
    class Bulunan(val tur: Tur, val deger: String, val bas: Int, val son: Int)
    private val IBAN = Regex("(?<![A-Za-z0-9])[Tt][Rr] ?\\d{2}(?: ?\\d){22}(?!\\d)"); private val WEB = Regex(trDesen("(?:https?://|www\\.)[^\\s«»\"<>]+"), RegexOption.IGNORE_CASE); private val EPOSTA = Regex("[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}")
    private val TELEFON = Regex("(?<![\\d.,])(?:\\+90|0090|0)[ .-]?\\(?[2-5]\\d{2}\\)?(?:[ .-]?\\d){7}(?!\\d)|(?<![\\d.,])5\\d{2}[ -]?\\d{3}[ -]?\\d{2}[ -]?\\d{2}(?!\\d)|(?<![\\d.,])444[ -]?\\d[ -]?\\d{3}(?!\\d)|(?<![\\d.,])0850(?:[ -]?\\d){7}(?!\\d)")
    fun hepsi(s: String): List<Bulunan> { val l = ArrayList<Bulunan>(); fun ek(t: Tur, r: Regex, f: (String) -> String?) { for (m in r.findAll(s)) if (l.none { m.range.first < it.son && m.range.last >= it.bas }) f(m.value)?.let { l.add(Bulunan(t, it, m.range.first, m.range.last + 1)) } }
        ek(Tur.EPOSTA, EPOSTA) { it }; ek(Tur.ADRES, WEB) { it.trimEnd('.', ',', ')', ';', ':', '!', '?') }; ek(Tur.IBAN, IBAN) { val x = it.uppercase(java.util.Locale.ROOT).replace(" ", ""); if (ibanMi(x)) x else null }; ek(Tur.TELEFON, TELEFON) { x -> x.filter { it.isDigit() || it == '+' } }; return l.sortedBy { it.bas } }
    /** İmlecin değdiği; yoksa null. */
    fun bul(s: String, i: Int): Bulunan? = hepsi(s).firstOrNull { i in it.bas..it.son }
    /** Denetim basamağı tutmayan (yanlış yazılmış) IBAN da söylenebilsin diye ayrı durur. */
    fun ibanMi(x: String): Boolean { if (x.length != 26) return false; var k = 0; for (c in x.substring(4) + x.substring(0, 4)) k = if (c.isDigit()) (k * 10 + (c - '0')) % 97 else (k * 100 + (c - 'A' + 10)) % 97; return k == 1 }
}
