package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/** 1.0.44 — Tarayıcı seçme ve haberleri istenen tarayıcıda açma sözü. Android'e bağımlı değildir. */
object TarayiciSoz {
    /** [sec]: tarayıcı seçiliyor; değilse haber sayfası açılıyor. [ad] boşsa kullanıcının seçtiği tarayıcı. */
    class S(val sec: Boolean, val ad: String, val konu: String)
    private const val T = "(?:tarayici|taraycim|tarayicim|browser|brovser)"
    private val SEC = Regex("^(?:(?:benim|varsayilan|kendi) )*$T\\w*(?: (.{2,25}?))? (?:sec\\w*|degistir\\w*|yap\\w*|olsun|ayarla\\w*|kullan\\w*)(?: istiyorum)?$"); private val SEC2 = Regex("^(.{2,25}?) (?:benim )?$T\\w* (?:olsun|yap\\w*)$|^(?:sayfalari|interneti|siteleri|haberleri) (?:hep|artik|her zaman) (.{2,25}?) ?(?:da|de|ta|te|dan|den|tan|ten)? ac\\w*$")
    private val HABER = Regex("^(?:(.{2,40}?) )?haber\\w* (?:(?:bana|benim|kendi) )*(.{2,25}?)(?:da|de|ta|te|dan|den|tan|ten) (?:ac|bul|goster|getir|bak|oku|ara)\\w*$|^(?:(?:benim|kendi) )*(.{2,25}?)(?:da|de|ta|te|dan|den|tan|ten) (?:(.{2,40}?) )?haber\\w* (?:ac|bul|goster|getir|bak|oku|ara)\\w*$")
    private fun ek(x: String) = x.trim().replace(Regex("(?:da|de|ta|te|dan|den|tan|ten)$"), "").trim()
    fun coz(m0: String): S? { val s = Isler.sade(m0).replace(Regex("['’]"), ""); if (Regex("\\b(?:not|nota|hatirlat\\w*|yaz)\\b").containsMatchIn(s)) return null
        SEC.find(s)?.let { g -> val a = g.groupValues[1].trim(); return S(true, if (Regex("^(?:$T\\w*|bana|hangi\\w*|ben|kendim|olarak|nasil)$").matches(a)) "" else a.removePrefix("olarak ").removeSuffix(" olarak").replace(Regex("(?<=\\w{3})(?:u|i)$"), ""), "") }; SEC2.find(s)?.let { g -> return S(true, ek(g.groupValues[1].ifEmpty { g.groupValues[2] }), "") }
        HABER.find(s)?.let { g -> val a = (g.groupValues[2] + g.groupValues[3]).trim(); val k = (g.groupValues[1] + g.groupValues[4]).trim(); val konu = Regex("^(?:bugunku|bugunun|butun|tum|son|guncel|gunun|bana|bu|su)(?: (?:butun|tum|son|guncel))?$").replace(k, ""); val kendi = Regex("^(?:(?:benim|kendi) )*$T\\w*$").matches(a); if (!kendi && !Regex(TANI).containsMatchIn(a)) return null; return S(false, if (kendi) "" else a, konu) }
        return null }
    private const val TANI = "chrome|krom|firefox|fayrfoks|fayir ?foks|opera|brave|breyv|edge|ec\\b|samsung|duckduckgo|vivaldi|yandex|kiwi|via\\b|focus|mi tarayici|tor\\b|internet"
    private val ES = mapOf("krom" to "chrome", "fayrfoks" to "firefox", "fayirfoks" to "firefox", "breyv" to "brave", "samsung" to "internet", "samsunginternet" to "internet")
    /** Söylenen ada uyan yüklü tarayıcı: (ad, paket). */
    fun bul(ad: String, l: List<Pair<String, String>>): Pair<String, String>? { val x = duz(ad).replace(Regex("[^a-z0-9]"), "").let { ES[it] ?: it }; if (x.length < 2) return null; return l.firstOrNull { duz(it.first).replace(Regex("[^a-z0-9]"), "") == x } ?: l.filter { val y = duz(it.first).replace(Regex("[^a-z0-9]"), ""); y.startsWith(x) || x.startsWith(y) || x in y }.minByOrNull { it.first.length } }
}
