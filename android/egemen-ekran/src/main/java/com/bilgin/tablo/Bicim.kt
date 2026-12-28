package com.bilgin.tablo

import com.bilgin.soz.trDesen

import java.math.BigDecimal
import java.math.RoundingMode
import kotlin.math.abs
import kotlin.math.log10

/** Sayının ekranda ve dosyada görünüşü. Kalıplar Excel'in kendi kalıplarıdır; dosyada da aynen durur. */
object Bicim {
    const val GENEL = "General"; const val SAYI = "#,##0"; const val SAYI2 = "#,##0.00"; const val PARA = "#,##0.00\\ \"₺\""; const val YUZDE = "0%"; const val YUZDE2 = "0.00%"; const val TARIH = "dd\\.mm\\.yyyy"; const val TARIH_SAAT = "dd\\.mm\\.yyyy\\ hh:mm"; const val SAAT = "hh:mm"; const val METIN = "@"
    private val AY = listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"); private val GUN = listOf("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"); private val GUNK = listOf("Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz")
    private val DUZ = Regex("^[+-]?(\\d{1,3}(\\.\\d{3})+|\\d+)?(,\\d+)?$"); private val NOKTA = Regex("^[+-]?\\d*\\.\\d+$"); private val US = Regex("^[+-]?\\d+(?:[.,]\\d+)?[eE][+-]?\\d+$")
    /** «1.250,5», «1250.5», «%20», «20%», «250 ₺», «250 TL» → sayı. */
    fun sayiOku(m0: String): Double? { var m = m0.trim().replace("\u00a0", " "); if (m.isEmpty()) return null; var b = 1.0; if (m.startsWith("%")) { m = m.substring(1).trim(); b = .01 } else if (m.endsWith("%")) { m = m.dropLast(1).trim(); b = .01 }; m = m.removeSuffix("₺").removeSuffix("TL").removeSuffix("tl").removePrefix("₺").trim(); if (m.startsWith("(") && m.endsWith(")")) { m = "-" + m.substring(1, m.length - 1) }; m = m.replace('−', '-')
        if (m.isEmpty() || m.none { it.isDigit() }) return null; val s = if (DUZ.matches(m)) m.replace(".", "").replace(',', '.') else if (NOKTA.matches(m) || US.matches(m)) m.replace(',', '.') else return null; return s.toDoubleOrNull()?.let { if (b == 1.0) it else BigDecimal(s).movePointLeft(2).toDouble() } }
    /** Genel görünüş: gereksiz sıfır yok, en çok 10 anlamlı basamak. */
    fun genel(v: Double): String { if (v == 0.0) return "0"; val a = abs(v); if (a >= 1e15 || a < 1e-9) return BigDecimal(v).round(java.math.MathContext(6)).let { d -> val e = d.precision() - d.scale() - 1; d.movePointLeft(e).stripTrailingZeros().toPlainString().replace('.', ',') + "E" + (if (e < 0) "-" else "+") + "%02d".format(abs(e)) }
        val tam = if (a >= 1) log10(a).toInt() + 1 else 1; val d = BigDecimal(v).setScale(maxOf(0, 11 - tam).coerceAtMost(10), RoundingMode.HALF_UP).stripTrailingZeros(); return d.toPlainString().replace('.', ',') }
    /** Türkçe yazılmış kalıp («#.##0,00», «gg.aa.yyyy») → Excel'in içteki kalıbı. */
    fun trKalip(k: String): String { val t = Regex(trDesen("[gay]"), RegexOption.IGNORE_CASE).containsMatchIn(k.replace(Regex("\"[^\"]*\""), "")) && k.none { it == '#' || it == '0' }; if (t || k.contains("ss") || k.contains("yy")) return k.replace(Regex("[gG]"), "d").replace(Regex("[aA]"), "m").replace(Regex("s{1,2}(?=:)")) { "h".repeat(it.value.length) }.replace("dk", "mm").replace("sn", "ss")
        return if (k.contains(',') && Regex("#\\.##0|0,0|,0+").containsMatchIn(k) && !Regex("#,##0").containsMatchIn(k)) k.replace('.', '\u0001').replace(',', '.').replace('\u0001', ',') else k }
    fun tarihMi(k: String): Boolean { val s = k.replace(Regex("\"[^\"]*\"|\\\\.|\\[[^\\]]*\\]"), ""); return s.any { it in "dmyhsDMYHS" } && s.none { it == '#' || it == '0' && !s.contains("ss.0") } }

    fun kalip(v: Double, k0: String): String { if (k0.isEmpty() || k0 == GENEL) return genel(v); if (k0 == METIN) return genel(v); val p = bol(k0); val k: String; var x = v
        if (p.size >= 2 && v < 0) { k = p[1]; x = -v } else if (p.size >= 3 && v == 0.0) k = p[2] else k = p[0]
        val kk = k.replace(Regex("\\[[^\\]]*\\]"), ""); if (kk == GENEL) return genel(x); if (kk.isEmpty()) return ""; return if (tarihMi(kk)) tarih(x, kk) else sayi(x, kk) }
    private fun bol(k: String): List<String> { val l = ArrayList<String>(); val s = StringBuilder(); var t = false; var i = 0; while (i < k.length) { val c = k[i]; if (c == '\\' && i + 1 < k.length) { s.append(c).append(k[i + 1]); i += 2; continue }; if (c == '"') t = !t; if (c == ';' && !t) { l.add(s.toString()); s.clear() } else s.append(c); i++ }; l.add(s.toString()); return l }
    private fun sayi(v0: Double, k: String): String { val on = StringBuilder(); val son = StringBuilder(); var tam = 0; var ond = 0; var ondEn = 0; var bin = false; var nokta = false; var yuz = 0; var basladi = false; var bitti = false; var i = 0; var us = false
        while (i < k.length) { val c = k[i]; val h = if (basladi) son else on
            when { c == '\\' && i + 1 < k.length -> { h.append(k[i + 1]); i++ }; c == '"' -> { val j = k.indexOf('"', i + 1).let { if (it < 0) k.length else it }; h.append(k, i + 1, j); i = j }; c == '_' -> { h.append(' '); i++ }; c == '*' -> i++
                c == '0' || c == '#' || c == '?' -> { if (!bitti || son.isEmpty()) { basladi = true; if (nokta) { ond++; if (c == '0') ondEn = ond } else if (c == '0') tam++ } }; c == ',' && basladi && !nokta -> bin = true; c == '.' -> { nokta = true; basladi = true }; c == '%' -> { yuz++; h.append('%'); if (basladi) bitti = true }; (c == 'E' || c == 'e') && basladi -> us = true
                else -> { h.append(c); if (basladi) bitti = true } }; i++ }
        if (!basladi) return (if (v0 < 0) "-" else "") + on; if (us) return genel(v0)
        var d = BigDecimal(abs(v0)).round(java.math.MathContext(15)); repeat(yuz) { d = d.movePointRight(2) }; d = d.setScale(ond, RoundingMode.HALF_UP); var m = d.toPlainString(); var o = ""; val n = m.indexOf('.'); if (n >= 0) { o = m.substring(n + 1); m = m.substring(0, n) }
        while (o.length > ondEn && o.endsWith("0")) o = o.dropLast(1); if (tam == 0 && m == "0") m = ""; while (m.length < tam) m = "0$m"; if (bin) m = m.reversed().chunked(3).joinToString(".").reversed()
        val eksi = v0 < 0 && (m + o).any { it in '1'..'9' }; if (k == YUZDE || k == YUZDE2) return (if (eksi) "-" else "") + "%" + m + (if (o.isNotEmpty()) ",$o" else "")      // Türkçe yazım: %18
        return (if (eksi) "-" else "") + on + m + (if (o.isNotEmpty()) ",$o" else "") + son }
    private fun tarih(v: Double, k: String): String { if (v < 0) return "####"; val s = StringBuilder(); val sn = Gun.saniye(v); val g = if (sn == 0 && v - Math.floor(v) > .5) v + .5 else v; val (y, a, gun) = Gun.yag(g); var i = 0; var saatti = false
        while (i < k.length) { val c = k[i]; if (c == '\\' && i + 1 < k.length) { s.append(k[i + 1]); i += 2; continue }; if (c == '"') { val j = k.indexOf('"', i + 1).let { if (it < 0) k.length else it }; s.append(k, i + 1, j); i = j + 1; continue }
            val l = c.lowercaseChar(); if (l !in "dmyhs") { s.append(c); i++; continue }; var j = i; while (j < k.length && k[j].lowercaseChar() == l) j++; val n = j - i
            when (l) { 'y' -> { s.append(if (n <= 2) "%02d".format(y % 100) else y.toString()); saatti = false }; 'd' -> { s.append(when (n) { 1 -> gun.toString(); 2 -> "%02d".format(gun); 3 -> GUNK[Gun.haftaGunu(g)]; else -> GUN[Gun.haftaGunu(g)] }); saatti = false }; 'h' -> { s.append(if (n == 1) (sn / 3600).toString() else "%02d".format(sn / 3600)); saatti = true }; 's' -> s.append(if (n == 1) (sn % 60).toString() else "%02d".format(sn % 60))
                'm' -> if (saatti || k.substring(j).trimStart(':', '.', ' ', '\\').startsWith("s", true)) { s.append(if (n == 1) (sn / 60 % 60).toString() else "%02d".format(sn / 60 % 60)); saatti = false } else s.append(when (n) { 1 -> a.toString(); 2 -> "%02d".format(a); 3 -> AY[a - 1].take(3); else -> AY[a - 1] }) }
            i = j }
        return s.toString() }
}
