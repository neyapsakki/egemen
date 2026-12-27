package com.bilgin.soz

import java.util.Calendar
import java.util.regex.Pattern

/** Türkçe harfleri sözcükten sayan düzenli ifade (bilgisayardaki denemede bayrak ister, Android'de kendiliğinden öyledir ve bayrağı kabul etmez). */
fun rx(s: String, buyukKucuk: Boolean = false): Regex {
    val f = if (buyukKucuk) Pattern.CASE_INSENSITIVE or Pattern.UNICODE_CASE else 0
    val d = if (buyukKucuk) trDesen(s) else s; return (try { Pattern.compile(d, f or 0x100) } catch (_: IllegalArgumentException) { Pattern.compile(d, f) }).toRegex()
}
operator fun MatchResult.get(i: Int): String? = groups[i]?.value

/** Dakika duyarlığında an. [gun]: 1970'ten beri gün, [dk]: günün dakikası. */
data class An(val gun: Int, val dk: Int) : Comparable<An> {
    val t get() = gun * 1440L + dk
    /** 0 = pazartesi */
    val hafta get() = Math.floorMod(gun + 3, 7)
    override fun compareTo(other: An) = t.compareTo(other.t)
    fun arti(d: Int) = (t + d).let { An(Math.floorDiv(it, 1440L).toInt(), Math.floorMod(it, 1440L).toInt()) }
    val saatYazi get() = "%02d:%02d".format(java.util.Locale.ROOT, dk / 60, dk % 60)
    fun ms(): Long = Calendar.getInstance().apply { clear(); val (y, a, g) = tarih(gun); set(y, a - 1, g, dk / 60, dk % 60) }.timeInMillis
    override fun toString() = iso(gun) + " " + saatYazi
    companion object {
        fun ms(m: Long): An = Calendar.getInstance().apply { timeInMillis = m }.let { An(gunNo(it.get(Calendar.YEAR), it.get(Calendar.MONTH) + 1, it.get(Calendar.DAY_OF_MONTH)), it.get(Calendar.HOUR_OF_DAY) * 60 + it.get(Calendar.MINUTE)) }
        fun simdi() = ms(System.currentTimeMillis())
        fun gunNo(y0: Int, a: Int, g: Int): Int { val y = if (a <= 2) y0 - 1 else y0; val c = Math.floorDiv(y, 400); val yo = y - c * 400; val d = (153 * (a + (if (a > 2) -3 else 9)) + 2) / 5 + g - 1; return c * 146097 + yo * 365 + yo / 4 - yo / 100 + d - 719468 }
        fun tarih(n: Int): Triple<Int, Int, Int> { val z = n + 719468; val c = Math.floorDiv(z, 146097); val d = z - c * 146097; val yo = (d - d / 1460 + d / 36524 - d / 146096) / 365; val gy = d - (365 * yo + yo / 4 - yo / 100); val m = (5 * gy + 2) / 153; val a = if (m < 10) m + 3 else m - 9; return Triple(yo + c * 400 + (if (a <= 2) 1 else 0), a, gy - (153 * m + 2) / 5 + 1) }
        fun ayGun(y: Int, a: Int) = when (a) { 2 -> if (y % 4 == 0 && (y % 100 != 0 || y % 400 == 0)) 29 else 28; 4, 6, 9, 11 -> 30; else -> 31 }
        fun iso(gun: Int) = tarih(gun).let { "%04d-%02d-%02d".format(java.util.Locale.ROOT, it.first, it.second, it.third) }
        fun coz(s: String): An { val g = s.substring(0, 10).split("-").map { it.toInt() }; val h = if (s.length > 11) s.substring(11).split(":").map { it.toInt() } else listOf(0, 0); return An(gunNo(g[0], g[1], g[2]), h[0] * 60 + h[1]) }
    }
}

/** Tekrarlayan hatırlatmalar: «0,2,4» haftanın günleri, «ay:5» ayın günü, «dk:60@08:00-22:00» gün içinde aralıkla (sonda «#tarih» varsa yalnız o gün). Depo'daki kuralla aynıdır. */
object Tekrar {
    val GUN_AD = listOf("pazartesi", "salı", "çarşamba", "perşembe", "cuma", "cumartesi", "pazar")
    val AY_AD = listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
    /** Yılda bir: «yil:03-05». */
    fun yil(gun: Int): String { val (_, a, d) = An.tarih(gun); return "yil:%02d-%02d".format(a, d) }
    private val DK = rx("^dk:(\\d{1,3})@([0-2]\\d:[0-5]\\d)-([0-2]\\d:[0-5]\\d)(?:#(\\d{4}-\\d\\d-\\d\\d)|#g([0-6]{1,6}))?$")
    /** Aralıklı tekrarın günleri: «hafta içi», «hafta sonu», «her gün». */
    fun dkGun(t: String): String = DK.find(t)?.get(5)?.let { g -> if (g == "01234") "hafta içi" else if (g == "56") "hafta sonu" else "her " + g.map { GUN_AD[it - '0'] }.joinToString(", ") } ?: "her gün"
    private fun dk(s: String) = s.substring(0, 2).toInt() * 60 + s.substring(3).toInt()

    private val ARA = rx("^(gun|nay):(\\d{1,3})@(\\d{4}-\\d\\d-\\d\\d)$")
    /** Arayla tekrar: [birim] «gun» ya da «nay» (ay), [gun] ilk günü. */
    fun arayla(birim: String, n: Int, gun: Int) = "$birim:$n@${An.iso(gun)}"
    fun araylaMi(t: String?) = t != null && ARA.containsMatchIn(t)
    /** Aynı aralık, başka günden başlayarak; arayla tekrar değilse olduğu gibi. */
    fun tasi(t: String?, gun: Int) = if (t == null) null else ARA.find(t)?.let { arayla(it[1]!!, it[2]!!.toInt(), gun) } ?: t
    /** [z]den ve [simdi]den sonraki ilk an; bittiyse null. */
    fun sonraki(z0: An, tekrar: String, simdi: An): An? {
        var z = z0
        DK.find(tekrar)?.let { m ->
            val gun = if (m[4] != null) An.coz(m[4]!!).gun else maxOf(z, simdi).gun
            for (i in 0 until if (m[4] != null) 1 else if (m[5] != null) 9 else 2) { var b = An(gun + i, dk(m[2]!!)); if (m[5]?.contains('0' + b.hafta) == false) continue; val s = An(gun + i, dk(m[3]!!)); while (b <= s) { if (b > z && b > simdi) return b; b = b.arti(m[1]!!.toInt()) } }
            return null
        }
        if (tekrar.startsWith("ay:")) { var (y, a, _) = An.tarih(simdi.gun); while (true) { val k = An(An.gunNo(y, a, minOf(tekrar.substring(3).toInt(), An.ayGun(y, a))), z.dk); if (k > simdi && k > z) return k; if (a == 12) { y++; a = 1 } else a++ } }
        if (tekrar.startsWith("yil:")) { val a = tekrar.substring(4, 6).toInt(); val d = tekrar.substring(7).toInt(); var y = An.tarih(simdi.gun).first; while (true) { val k = An(An.gunNo(y, a, minOf(d, An.ayGun(y, a))), z.dk); if (k > simdi && k > z) return k; y++ } }
        // gün aşırı, üç günde bir, iki haftada bir, altı ayda bir: başladığı günden sayılır
        ARA.find(tekrar)?.let { m -> val n = m[2]!!.toInt(); val b = An.coz(m[3]!!).gun
            if (m[1] == "gun") { val g = maxOf(z.gun, simdi.gun, b); var k = An(b + (g - b + n - 1) / n * n, z.dk); while (k <= z || k <= simdi) k = An(k.gun + n, z.dk); return k }
            val (y0, a0, d0) = An.tarih(b); var i = 0; while (true) { val s = a0 - 1 + i; val y = y0 + s / 12; val a = s % 12 + 1; val k = An(An.gunNo(y, a, minOf(d0, An.ayGun(y, a))), z.dk); if (k > z && k > simdi) return k; i += n } }
        val g = tekrar.split(",").map { it.toInt() }.toSet()
        if (z.gun < simdi.gun) z = An(simdi.gun - 1, z.dk)
        while (true) { z = An(z.gun + 1, z.dk); if (z.hafta in g && z > simdi) return z }
    }
    fun yazi(t: String?, kisa: Boolean = false): String {
        if (t.isNullOrEmpty()) return ""
        DK.find(t)?.let { m -> val n = m[1]!!.toInt(); val a = if (n == 60 && m[2]!!.endsWith(":00")) "saat başı" else if (n % 60 == 0) "${n / 60} saatte bir" else if (n == 90) "1,5 saatte bir" else "$n dakikada bir"; return if (kisa) a else (if (m[4] != null) "" else dkGun(t) + " ") + a + " (${m[2]}–${m[3]})" }
        ARA.find(t)?.let { m -> val n = m[2]!!.toInt(); return if (m[1] == "nay") "$n ayda bir" else if (n == 2) "gün aşırı" else if (n % 7 == 0) "${n / 7} haftada bir" else "$n günde bir" }
        if (t.startsWith("ay:")) return if (t == "ay:31") "her ayın son günü" else "her ayın ${t.substring(3)}. günü"
        if (t.startsWith("yil:")) return "her yıl ${t.substring(7).toInt()} ${AY_AD[t.substring(4, 6).toInt() - 1]}"
        val g = t.split(",").map { it.toInt() }
        return if (g.size == 7) "her gün" else if (g == listOf(0, 1, 2, 3, 4)) "hafta içi her gün" else if (g == listOf(5, 6)) "hafta sonu" else if (g.size == 6) "${GUN_AD[(0..6).first { it !in g }]} hariç her gün" else "her " + g.joinToString(", ") { GUN_AD[it] }
    }
}
