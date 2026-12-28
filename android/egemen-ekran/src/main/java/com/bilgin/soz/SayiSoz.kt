package com.bilgin.soz

import java.math.BigDecimal
import java.math.MathContext
import java.math.RoundingMode

/** «Yüz elli çarpı on iki», «3500'ün yüzde 18'i», «480 liraya yüzde 20 zam» → sonuç. Söz [Komut.duz] ile sadeleşmiş gelir. */
object SayiSoz {
    private val BIR = mapOf("bir" to 1, "iki" to 2, "uc" to 3, "dort" to 4, "dord" to 4, "bes" to 5, "alti" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9, "sifir" to 0)
    private val ON = mapOf("on" to 10, "yirmi" to 20, "otuz" to 30, "kirk" to 40, "elli" to 50, "altmis" to 60, "yetmis" to 70, "seksen" to 80, "doksan" to 90)
    private val KAT = mapOf("bin" to 1000L, "milyon" to 1000000L, "milyar" to 1000000000L)
    private val HEP = BIR.keys + ON.keys + KAT.keys + "yuz"
    private val EK = Regex("^['’]?(?:(?:n?in|n?un|s?i|s?u|yi|yu|[yn]?e|[yn]?a|[dt][ea]n?|le|la|yle|yla))?$"); private val RAKAM = Regex("^(\\d{1,3}(?:\\.\\d{3})+|\\d+)(?:,(\\d+))?(.*)$")
    private val ISLEM = Regex("\\b(?:arti|eksi|carpi|bolu|kere|yuzde)\\b|%")
    private sealed class P { class S(val v: BigDecimal, val ek: String) : P(); class I(val c: Char) : P(); object Yuzde : P() }
    private fun kok(w: String): Pair<String, String>? { if (w in HEP) return w to ""; return HEP.filter { w.startsWith(it) && EK.matches(w.substring(it.length)) }.maxByOrNull { it.length }?.let { it to w.substring(it.length).trimStart('\'', '’') } }
    private val DOLGU = setOf("lira", "tl", "liranin", "liraya", "liradan", "lirayi", "kac", "kactir", "eder", "yapar", "ne", "nedir", "tane", "ekmek", "hesapla", "bana", "olur", "kadar", "bul", "sonucu", "toplami", "kurus", "egemen", "hesap", "et")

    private fun ayir(s: String): List<P>? {
        val l = ArrayList<P>(); val w = s.split(" ").filter { it.isNotEmpty() }; var i = 0
        while (i < w.size) { val x = w[i]
            when {
                x in listOf("arti", "topla", "+", "ekle") -> l.add(P.I('+')); x in listOf("eksi", "cikar", "-") -> l.add(P.I('-')); x in listOf("carpi", "kere", "x", "×", "*", "carp") -> l.add(P.I('*')); x in listOf("bolu", "/", "÷", "bol") -> l.add(P.I('/'))
                x == "yuzde" || x == "%" -> l.add(P.Yuzde)
                x.startsWith("%") && x.length > 1 -> { l.add(P.Yuzde); val m = RAKAM.find(x.substring(1)) ?: return null; l.add(P.S(BigDecimal(m.groupValues[1].replace(".", "") + if (m.groupValues[2].isEmpty()) "" else "." + m.groupValues[2]), m.groupValues[3].trimStart('\'', '’'))) }
                RAKAM.matches(x) -> { val m = RAKAM.find(x)!!; if (!EK.matches(m.groupValues[3])) return null; var v = BigDecimal(m.groupValues[1].replace(".", "") + if (m.groupValues[2].isEmpty()) "" else "." + m.groupValues[2]); var ek = m.groupValues[3].trimStart('\'', '’')
                    if (ek.isEmpty()) while (i + 1 < w.size) { val k = kok(w[i + 1]) ?: break; if (k.first !in KAT) break; v = v.multiply(BigDecimal(KAT[k.first]!!)); ek = k.second; i++ }
                    if (ek.isEmpty() && i + 1 < w.size && w[i + 1].startsWith("bucu")) { v = v.add(BigDecimal("0.5")); i++ }; l.add(P.S(v, ek)) }
                kok(x) != null -> { var top = 0L; var grup = 0L; var ek = ""; var son = 4
                    while (i < w.size) { val k = kok(w[i]) ?: break
                        when (k.first) { "yuz" -> { if (son <= 2) break; grup = (if (grup == 0L) 1 else grup) * 100; son = 2 }; in BIR -> { if (son <= 0) break; grup += BIR[k.first]!!; son = if (son == 4) 3 else 0 }; in ON -> { if (son <= 1 || son == 3) break; grup += ON[k.first]!!; son = 1 }; else -> { top += maxOf(grup, 1L) * KAT[k.first]!!; grup = 0; son = 4 } }
                        ek = k.second; i++; if (ek.isNotEmpty()) break }
                    var v = BigDecimal(top + grup); if (ek.isEmpty() && i < w.size && w[i].startsWith("bucu")) { v = v.add(BigDecimal("0.5")); i++ }
                    else if (ek.isEmpty() && i + 1 < w.size && w[i] == "virgul") { val k = kok(w[i + 1]) ?: return null; val o = (BIR[k.first] ?: ON[k.first] ?: return null); v = v.add(BigDecimal("0.$o")); ek = k.second; i += 2 }
                    l.add(P.S(v, ek)); continue }
                x in DOLGU -> { val o = l.lastOrNull(); if (o is P.S && o.ek.isEmpty() && x.length > 4 && x.startsWith("lira")) l[l.size - 1] = P.S(o.v, x.substring(4)) }
                x in listOf("zam", "zamli", "indirim", "indirimli", "dus", "kdv", "yap", "yaparsam", "yapinca", "eklersek", "eklersem", "dahil", "ile", "koy") -> l.add(P.I(when { x.startsWith("zam") || x.startsWith("ekle") || x == "kdv" -> 'Z'; x.startsWith("indir") || x == "dus" -> 'D'; else -> ' ' }))
                else -> return null
            }
            i++ }
        return l.filter { !(it is P.I && it.c == ' ') }
    }
    /** Söylenen tek sayı: «elli», «2 bin 500», «1,5». */
    fun tek(s: String): BigDecimal? = (ayir(s.trim())?.singleOrNull() as? P.S)?.v
    private val KISIYE = Regex("^(.{1,40}?)(?: (?:lira|tl|lirayi|liray\\w*))? (\\S+(?: \\S+)?) (kisi|parca|esit parca|ay|gun|hafta|taksit|ortak|kardes|cocuk)\\w* (?:bol|pay|dusen|kisi basi|kac)\\w*.*$")
    private val PAYDA = mapOf("ikide" to 2, "ucte" to 3, "dortte" to 4, "beste" to 5, "altida" to 6, "yedide" to 7, "sekizde" to 8, "dokuzda" to 9, "onda" to 10); private val PAY = mapOf("bir" to 1, "iki" to 2, "uc" to 3, "dort" to 4, "bes" to 5, "alti" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9)
    private val KESIR = Regex("^(.+?)(?:['’]?(?:n?in|n?un|nin|nun))? (${PAYDA.keys.joinToString("|")}) (${PAY.keys.joinToString("|")})\\w*(?: .*)?$"); private val YARI = Regex("^(.+?)(?:['’]?(?:n?in|n?un))? yarisi\\w*(?: .*)?$"); private val BIRIM_SON = Regex(" (?:lira|liranin|tl|kilo|kilonun|tane|gram|metre)\\w*$")
    /** %20'si, %30'u, %5'i */
    private fun ek(v: BigDecimal): String { val n = v.stripTrailingZeros(); val t = if (n.scale() > 0) n.unscaledValue().toLong() else n.toLong(); return "'" + if (t % 10 != 0L) listOf("", "i", "si", "ü", "ü", "i", "sı", "si", "i", "u")[(t % 10).toInt()] else if (t % 100 != 0L) listOf("", "u", "si", "u", "ı", "si", "ı", "i", "i", "ı")[(t % 100 / 10).toInt()] else "ü" }
    private val ESER = Regex("^(.+?) (?:tane|adet|cuval|kasa|koli|paket|kisi|kutu|torba|gun|ay|hafta)\\w*(?: \\w+)?? (\\S+(?: \\S+)??)(?:s?[ea]r) (?:kilo|lira|tl|gram|litre|tane|adet|metre|ekmek)\\w*(?: .*)?$"); private val DUSUR = Regex("^(.+?)(?:['’]?[dt][ae]n|['’]?y?[ae]|n?in|n?un)? yuzde (\\S+(?: (?:bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz))?) (dus|indir|cikar|in|ekle|zam|art|bin|koy)\\w*(?: .*)?$")
    private fun buda(x: String): BigDecimal? { val y = x.trim().replace(BIRIM_SON, "").trim(); return tek(y) ?: tek(y.replace(Regex("(?:n?in|n?un|[dt][ae]n|y?[ae])$"), "")) }
    /** Dolaylı hesap: «altı yüz liranın dörtte biri», «on iki çuvaldan ellişer kilo», «bin liradan yüzde on beş düşsek». */
    /** «dükkâna on sekiz» → 18: sondaki sayının tamamı alınır, yalnız son sözcüğü değil. */
    private fun sonSayi(x: String): BigDecimal? { val w = x.trim().split(" "); for (n in minOf(8, w.size) downTo 1) tek(w.takeLast(n).joinToString(" "))?.let { return it }; return null }
    fun gundelik(s0: String): String? { val s = s0.replace(Regex("[?!:;]|[.,](?=\\s|$)"), " ").replace(Regex("\\s+"), " ").trim()
        KESIR.find(s)?.let { g -> val a = buda(g.groupValues[1]) ?: return@let; val p = PAYDA[g.groupValues[2]]!!; val q = PAY[g.groupValues[3]]!!; return "${yaz(a)} sayısının $q/$p'i = ${yaz(a.multiply(BigDecimal(q)).divide(BigDecimal(p), MathContext(20)))}" }
        YARI.find(s)?.let { g -> val a = buda(g.groupValues[1]) ?: return@let; return "${yaz(a)} ÷ 2 = ${yaz(a.divide(BigDecimal(2)))}" }
        DUSUR.find(s)?.let { g -> val a = buda(g.groupValues[1]) ?: return@let; val y = tek(g.groupValues[2]) ?: return@let; val pay = a.multiply(y).divide(BigDecimal(100), MathContext(20)); val zam = g.groupValues[3] in listOf("ekle", "zam", "art", "bin", "koy"); return "${yaz(a)} ${if (zam) "+" else "−"} %${yaz(y)} = ${yaz(if (zam) a.add(pay) else a.subtract(pay))}" }
        ESER.find(s)?.let { g -> val a = sonSayi(g.groupValues[1]) ?: return@let; val h = g.groupValues[2]; val b = tek(h) ?: tek(h.removeSuffix("s")) ?: tek(h.removeSuffix("is")) ?: return@let; return "${yaz(a)} × ${yaz(b)} = ${yaz(a.multiply(b))}" }
        KASASI.find(s)?.let { g -> val a = sonSayi(g.groupValues[1]) ?: return@let; val b = buda(g.groupValues[2]) ?: return@let; return "${yaz(a)} × ${yaz(b)} = ${yaz(a.multiply(b))}" }
        return null }
    private val KASASI = Regex("^(.+?) (?:kasa|kilo|tane|adet|cuval|koli|paket|metre|litre|kutu)\\w*(?: \\w+){0,3}? (?:kasasi|kilosu|tanesi|adedi|cuvali|kolisi|paketi|metresi|litresi|kutusu) (.+?)(?: (?:lira\\w*|tl|ne|kac|toplam|eder|tutar|yapar).*)?$")
    /** «2450 lira üç kişiye bölünürse» */
    fun bol(s: String): String? { val g = KISIYE.find(s)?.groupValues ?: return null; if ("bol" !in s && "pay" !in s) return null; val a = tek(g[1]) ?: return null; val b = tek(g[2]) ?: return null; if (b.signum() == 0) return null; return "${yaz(a)} ÷ ${yaz(b)} = ${yaz(a.divide(b, MathContext(20)))}" }
    fun yaz(v: BigDecimal): String { val r = v.setScale(if (v.abs() < BigDecimal(1)) 4 else 2, RoundingMode.HALF_UP).stripTrailingZeros().let { if (it.scale() < 0) it.setScale(0) else it }; val p = r.abs().toPlainString().split("."); return (if (r.signum() < 0) "-" else "") + p[0].reversed().chunked(3).joinToString(".").reversed() + if (p.size > 1) "," + p[1] else "" }

    /** «250 × 12 = 3.000» ya da null (hesap sorusu değil). */
    fun hesap(s0: String): String? {
        var s = s0.replace(Regex("[?!:;]|[.,](?=\\s|$)"), " ").trim(); if (ISLEM.containsMatchIn(s)) { val w = s.split(" "); val i = w.indexOfFirst { RAKAM.matches(it) || kok(it) != null || it.startsWith("yuzde") }; if (i in 1..4) s = w.drop(i).joinToString(" ") }
        val l = ayir(s) ?: return null; val n = l.filterIsInstance<P.S>(); val yi = l.indexOf(P.Yuzde); val c = MathContext(20)
        if (yi >= 0) {
            val y = l.getOrNull(yi + 1) as? P.S ?: return null; val a = n.firstOrNull { it !== y } ?: return null; if (n.size != 2 || l.any { it is P.I && it.c in "*/" }) return null
            val pay = a.v.multiply(y.v).divide(BigDecimal(100), c); val is_ = l.filterIsInstance<P.I>().map { it.c }
            return if ('Z' in is_ || '+' in is_) "${yaz(a.v)} + %${yaz(y.v)} = ${yaz(a.v.add(pay))}" else if ('D' in is_ || '-' in is_) "${yaz(a.v)} − %${yaz(y.v)} = ${yaz(a.v.subtract(pay))}" else "${yaz(a.v)} sayısının %${yaz(y.v)}${ek(y.v)} = ${yaz(pay)}"
        }
        if (n.size < 2 || l.size != 2 * n.size - 1) return null
        for (i in l.indices) if ((i % 2 == 0) != (l[i] is P.S) || l[i] is P.I && (l[i] as P.I).c !in "+-*/") return null
        val t = ArrayList<BigDecimal>(); val o = ArrayList<Char>(); t.add(n[0].v)
        for (i in 1 until l.size step 2) { val k = (l[i] as P.I).c; val v = (l[i + 1] as P.S).v; if (k == '*') t[t.size - 1] = t.last().multiply(v, c) else if (k == '/') { if (v.signum() == 0) return "Sıfıra bölünmez."; t[t.size - 1] = t.last().divide(v, c) } else { o.add(k); t.add(v) } }
        var r = t[0]; for (i in o.indices) r = if (o[i] == '+') r.add(t[i + 1]) else r.subtract(t[i + 1])
        return l.joinToString(" ") { if (it is P.S) yaz(it.v) else when ((it as P.I).c) { '*' -> "×"; '/' -> "÷"; '-' -> "−"; else -> "+" } } + " = " + yaz(r)
    }
}
