package com.bilgin.soz

/**
 * 1.0.49 — Android'in düzenli ifadesi, harf büyüklüğüne bakmazken bile «İ» ile «i»yi, «I» ile «ı»yı eş saymaz; bilgisayardaki deneme ise sayar.
 * «İki gün sonra», «İlahi aç» gibi büyük harfle başlayan söz bu yüzden yalnız telefonda anlaşılmıyordu. Desendeki her i / ı, dört hâlini de tanır.
 */
fun trDesen(s: String): String { val o = StringBuilder(s.length * 2); var i = 0; var sinif = 0
    while (i < s.length) { val c = s[i]
        if (c == '\\' && i + 1 < s.length) { val d = s[i + 1]
            if (d == 'Q') { val j = s.indexOf("\\E", i + 2).let { if (it < 0) s.length else it + 2 }; o.append(s, i, j); i = j; continue }
            if ((d == 'p' || d == 'P') && s.getOrNull(i + 2) == '{') { val j = s.indexOf('}', i) + 1; o.append(s, i, j); i = j; continue }
            o.append(c).append(d); i += 2; continue }
        if (sinif == 0 && c == '(' && s.getOrNull(i + 1) == '?') { var j = i + 2; while (j < s.length && (s[j].isLetter() || s[j] == '-')) j++; if (j > i + 2 && j < s.length && (s[j] == ')' || s[j] == ':')) { o.append(s, i, j + 1); i = j + 1; continue } }
        if (c == '[') sinif++ else if (c == ']' && sinif > 0) sinif--
        if (c == 'i' || c == 'ı' || c == 'İ' || c == 'I') { if (sinif > 0) o.append("iıİI") else o.append("[iıİI]") } else o.append(c); i++ }
    return o.toString() }
fun trR(s: String) = Regex(trDesen(s))
