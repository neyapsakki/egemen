package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/**
 * 1.0.43 — Namaz vakitleri telefonda hesaplanır, internet gerekmez. Güneşin yeri ABD Deniz Gözlemevi'nin yaklaşık bağıntılarından; açılar ve temkin dakikaları Diyanet'in kullandıkları
 * (imsak 18°, yatsı 17°; güneş -7, öğle +5, ikindi +4, akşam +7). Yayımlanmış takvimle altı tarihte karşılaştırıldı: en çok iki dakika fark. Android'e bağımlı değildir.
 */
object Namaz {
    val AD = listOf("imsak", "güneş", "öğle", "ikindi", "akşam", "yatsı")
    private fun gunes(j: Double): Pair<Double, Double> { val d = j - 2451545.0; val g = Math.toRadians((357.529 + .98560028 * d).mod(360.0)); val q = (280.459 + .98564736 * d).mod(360.0); val l = Math.toRadians((q + 1.915 * Math.sin(g) + .02 * Math.sin(2 * g)).mod(360.0)); val e = Math.toRadians(23.439 - .00000036 * d)
        val ra = (Math.toDegrees(Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l))) / 15).mod(24.0); return Math.asin(Math.sin(e) * Math.sin(l)) to (q / 15 - ra + 12).mod(24.0) - 12 }
    /** [gun]: 1970'ten gün sayısı. Altı vaktin gece yarısından dakikası; Türkiye saatiyle. */
    fun vakitler(gun: Int, en: Double, boy: Double): List<Int> { val j0 = gun + 2440587.5 - boy / 360; val f = Math.toRadians(en)
        fun ogle(t: Double) = 12 - gunes(j0 + t).second
        fun yay(t: Double, s: Double): Double { val k = gunes(j0 + t).first; return Math.toDegrees(Math.acos(((s - Math.sin(k) * Math.sin(f)) / (Math.cos(k) * Math.cos(f))).coerceIn(-1.0, 1.0))) / 15 }
        fun aci(a: Double, t: Double, y: Int) = ogle(t) + y * yay(t, -Math.sin(Math.toRadians(a)))
        val ik = 13 / 24.0; val ikindi = ogle(ik) + yay(ik, Math.sin(Math.atan(1 / (1 + Math.tan(Math.abs(f - gunes(j0 + ik).first))))))
        val v = listOf(aci(18.0, 5 / 24.0, -1), aci(.833, 6 / 24.0, -1), ogle(.5), ikindi, aci(.833, 18 / 24.0, 1), aci(17.0, 18 / 24.0, 1)); val ek = listOf(0, -7, 5, 4, 7, 0)
        return v.indices.map { Math.floor((v[it] + 3 - boy / 15) * 60 + ek[it] + .5).toInt() } }
    fun turkiyeMi(en: Double, boy: Double) = en in 35.7..42.2 && boy in 25.5..44.9

    private fun r(s: String) = Regex(s)
    private val KONU = r("\\b(?:ezan\\w*|namaz\\w*|iftar\\w*|sahur\\w*|imsak\\w*)\\b|\\bgunes\\w* .*\\b(?:dog|bat)\\w*"); private val SORU = r("\\b(?:kac\\w*|ne zaman\\w*|ne kadar|vakt\\w*|vakit\\w*|saat\\w*)\\b"); private val DEGIL = r("\\b(?:hatirlat\\w*|alarm\\w*|kur|uyandir\\w*|yaz|ac|ara|not|nota|rekat\\w*|sure\\w*|dua\\w*|nasil|kaza|cenaze|bayram\\w*|menu\\w*|yemeg\\w*|davet\\w*|kisi\\w*)\\b")
    private val SOZ = r("\\b(?:ezan\\w*|namaz\\w*|iftar\\w*|sahur\\w*|imsak\\w*|gunes\\w*|dog\\w*|bat[ia]\\w*|kac\\w*|ne|zaman\\w*|kadar|vakt\\w*|vakit\\w*|saat\\w*|sabah\\w*|ogle\\w*|oglen\\w*|ikindi\\w*|aksam\\w*|yatsi\\w*|cuma\\w*|teravih\\w*|bugun\\w*|yarin\\w*|obur gun\\w*|var|kaldi\\w*|oku\\w*|nedir|neler|siradaki|sonraki|acaba|bana|soyle\\w*|goster\\w*|bir|olacak|simdi|su an|icin|hangi|oluyor|aciliyor|girecek|giriyor|cikiyor|mi|daha|dakika|bu|peki)\\b")
    /** «İftara ne kadar var», «yarın sabah ezanı kaçta», «Ankara'da namaz vakitleri». */
    fun coz(m0: String, s0: String): Is.Namaz? { val s = s0.replace(Regex("['’]"), " "); if (!KONU.containsMatchIn(s) || !SORU.containsMatchIn(s) || DEGIL.containsMatchIn(s) || s.split(' ').size > 10) return null
        val v = when { r("\\bimsak|\\bsahur").containsMatchIn(s) -> 0; r("gunes\\w* .*dog").containsMatchIn(s) -> 1; r("gunes\\w* .*bat").containsMatchIn(s) || "iftar" in s -> 4; r("\\bsabah").containsMatchIn(s) -> 0; r("\\bogle|\\bcuma").containsMatchIn(s) -> 2; "ikindi" in s -> 3; r("\\baksam").containsMatchIn(s) -> 4; r("\\byatsi|\\bteravih").containsMatchIn(s) -> 5; r("vakitler|saatleri").containsMatchIn(s) -> -1; else -> -2 }
        val yer = Yerler.ayikla(m0, SOZ.replace(s, " ")) ?: return null
        return Is.Namaz(yer, v, if ("obur gun" in s) 2 else if ("yarin" in s) 1 else 0, if ("iftar" in s) "İftar" else if ("sahur" in s) "Sahur" else if ("cuma" in s) "Cuma" else if (r("gunes\\w* .*bat").containsMatchIn(s)) "Güneşin batışı" else "") }

    private fun sure(d: Int) = if (d < 60) "$d dakika" else if (d % 60 == 0) "${d / 60} saat" else "${d / 60} saat ${d % 60} dakika"
    private fun sa(d: Int) = An(0, d).saatYazi
    /** Cevap: tek vakit ya da bütün gün. Geçmiş vakitte yarınki de söylenir. */
    fun soz(i: Is.Namaz, ad: String, en: Double, boy: Double, simdi: An): String { val g = vakitler(simdi.gun + i.gun, en, boy); val gad = listOf("Bugün", "Yarın", "Öbür gün")[i.gun]; val son = "\n($ad için telefonda hesaplandı; takvimden bir iki dakika oynayabilir.)"
        if (i.vakit == -1) return "$gad:\n" + AD.indices.joinToString("\n") { "• ${ZamanSoz.buyut(AD[it])} ${sa(g[it])}" } + son
        val v = if (i.vakit >= 0) i.vakit else (g.indices.firstOrNull { it != 1 && (i.gun > 0 || g[it] > simdi.dk) } ?: 6); val n = i.ad.ifEmpty { if (v == 0 || v == 6) "İmsak" else if (v == 1) "Güneşin doğuşu" else ZamanSoz.buyut(AD[v]) + " ezanı" }
        if (i.gun > 0) return "$gad $n ${Isler.saatEki(sa(g[v]))}.$son"
        if (v < 6 && g[v] > simdi.dk) return "$n ${Isler.saatEki(sa(g[v]))}, ${sure(g[v] - simdi.dk)} var.$son"
        val y = vakitler(simdi.gun + 1, en, boy)[v % 6]; return if (v == 6) "Sıradaki vakit yarın: imsak ${Isler.saatEki(sa(y))}.$son" else "$n bugün ${Isler.saatEki(sa(g[v]))}ydi".replace("teydi", "ydi").replace("taydi", "ydı") + ", yarın ${Isler.saatEki(sa(y))}.$son" }
}

/** Sözün içindeki yer adı: bilinen sözler çıkınca kalan bir iki sözcük. Boş: yer söylenmemiş; null: tanınmayan başka söz var. */
object Yerler {
    private val EK = Regex("^(.{3,30}?)(?:n?[dt][ae]|n[iu]n|[iu]n)?$")
    fun ayikla(m0: String, kalan0: String): String? { val kalan = kalan0.replace(Regex("(?<= )(?:da|de|ta|te|nin|in|un|nun)(?= |$)"), "").replace(Regex("\\s+"), " ").trim(); if (kalan.isEmpty()) return ""; if (kalan.split(' ').size > 2) return null
        val g = EK.find(kalan)?.groupValues?.get(1) ?: return null; val w = m0.split(Regex("\\s+")); val i = w.indexOfFirst { duz(it).startsWith(g.split(' ')[0]) }; if (i < 0) return null; val ham = w.subList(i, minOf(w.size, i + g.split(' ').size)).joinToString(" "); if (g.length == kalan.length && !ham[0].isUpperCase() && !ham.contains('\'') && !ham.contains('’')) return null
        return ZamanSoz.buyut(ham.substringBefore('\'').substringBefore('’').take(maxOf(g.length, 3))) }
}
