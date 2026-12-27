package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/**
 * Kısa bilgi sorusu: «Everest kaç metre», «Türkiye'nin başkenti neresi», «telefonu kim icat etti». Cevap uydurulmaz: Vikipedi'nin
 * o konudaki sayfasından, sorulanı içeren cümle aynen gösterilir; böyle bir cümle yoksa «bulamadım» denir.
 */
class Soru(val ozne: String, val ek: String, private val iste: Regex, private val ipucu: List<String>, private val kimMi: Boolean = false) {
    val ara get() = (ozne + " " + ek).trim()
    /** Sayfanın adı tam sorulan şey mi: «Everest Dağı», «İstanbul'un Fethi», «Mustafa Kemal Atatürk». «İstanbul Fetih Cemiyeti» başka bir şeydir. */
    fun uyar(ad: String): Boolean { val a = nd(ad).split(Regex("[^a-z0-9]+")).filter { it.isNotEmpty() }; val w0 = nd(ozne).split(Regex("[^a-z0-9]+")).filter { it.length > 1 }; val w = w0.filter { it !in TUR }.ifEmpty { w0 }; val e = nd(ek).split(" ").filter { it.isNotEmpty() }; if (w.isEmpty()) return false
        val es = { x: String, y: String -> x == y || minOf(x.length, y.length) >= 4 && (x.startsWith(y) || y.startsWith(x)) && kotlin.math.abs(x.length - y.length) <= 3 }
        if (!w.all { x -> a.any { es(x, it) } } || !e.all { x -> a.any { it.startsWith(x.take(4)) } }) return false; val fazla = a.filter { y -> w.none { es(it, y) } && e.none { y.startsWith(it.take(4)) } && y !in TUR && y.length > 2 }
        return fazla.isEmpty() || e.isEmpty() && w.size == 1 && fazla.size <= 2 && es(w[0], a.last()) && a.last().length >= 5 }      // «Atatürk» → «Mustafa Kemal Atatürk»
    /** Sayfanın adı başka ama ilk cümlesinde «bilinen adıyla Fatih Sultan Mehmed» diyor. */
    fun takma(metin: String): Boolean { val b = nd(metin.take(260)); val o = nd(ozne).split(Regex("[^a-z0-9]+")).filter { it.isNotEmpty() }; if (o.isEmpty() || o.joinToString("").length < 6) return false
        return Regex("(?:bilinen adiyla|kisaca|ya da|veya|diger adiyla|asil adi)[^.]{0,40}?\\b" + o.joinToString("[^a-z0-9]+") { Regex.escape(it.dropLast(if (it.length > 5) 1 else 0)) + "\\w{0,3}" }).containsMatchIn(b) }
    fun cumle(metin: String): String? { val l = metin.replace(Regex("\\s+"), " ").split(BOL).map { it.trim() }.filter { it.length in 12..420 }
        return l.map { c -> val d = nd(c); val p = if (iste.containsMatchIn(d)) 2 + ipucu.count { Regex(it).containsMatchIn(d) } else 0; c to p }.filter { it.second > 0 && (ipucu.isEmpty() || it.second > 2) }.filter { !kimMi || KISI.containsMatchIn(it.first) }.maxByOrNull { it.second }?.first }

    companion object {
        private fun nd(x: String) = duz(x.replace('â', 'a').replace('Â', 'A').replace('î', 'i').replace('Î', 'I').replace('û', 'u'))
        private val TUR = setOf("dagi", "dag", "golu", "gol", "nehri", "irmagi", "cayi", "ili", "il", "ilcesi", "adasi", "denizi", "sehir", "kent", "ulke", "bogazi", "koyu", "kulesi", "kalesi", "camii", "koprusu", "nin", "nun", "bolgesi", "colu", "ovasi")
        private val BOL = Regex("(?<=[\\p{L})\\d»\"]{2}[.!?])\\s+(?=[\\p{Lu}\\d«\"])")
        private val YIL = Regex("\\b(?:1\\d{3}|20\\d{2}|\\d{1,2}\\. ?yuzyil|mo|milattan)\\b"); private val KISI = Regex("(?<=[\\p{L},] )\\p{Lu}\\p{L}+(?: \\p{Lu}[\\p{L}.]*)+")
        private const val KENDI = "ben|bana|benim|bende|bizim|biz|sen|sana|senin|bu|su|o|onun|bunun|sunun|burasi|burada|bugun|yarin|dun|simdi|saat|alarm|not\\w*|liste\\w*|masraf\\w*|annem|babam|telefonum|egemen|toplanti|maas|kira"
        private val OLCU = listOf("yuksekligi" to "metre|\\bm\\b", "uzunlugu" to "kilometre|metre|\\bkm\\b|\\bm\\b", "derinligi" to "metre|\\bm\\b", "nufusu" to "nufus", "yuzolcumu" to "yuzolcum|kilometrekare|km", "agirligi" to "kilogram|\\bkg\\b|ton", "genisligi" to "metre|\\bkm\\b", "sicakligi" to "derece|°")
        private val BIRIM = mapOf("metre" to "metre|\\bm\\b", "kilometre" to "kilometre|\\bkm\\b", "km" to "kilometre|\\bkm\\b", "kilo" to "kilogram|\\bkg\\b", "derece" to "derece|°", "kisi" to "nufus|kisi", "kisilik" to "nufus|kisi", "litre" to "litre", "yil" to "yil")
        private val FIIL = listOf("kurul" to ("kuruluşu" to "kurul"), "fethedil" to ("fethi" to "feth|fetih|alin"), "dogdu" to ("" to ""), "icat" to ("icadı" to "icat|bulun|patent|gelistir"), "basladi" to ("" to "basla"), "bitti" to ("" to "bit|sona er|son bul"), "batti" to ("" to "bat"), "yapil" to ("" to "yapil|insa|tamamlan"), "acil" to ("" to "acil"), "yazil" to ("" to "yazil|yayimlan"), "kesfedil" to ("keşfi" to "kesfed|kesif|bulun"), "bulun" to ("" to "bulun|icat|kesf"), "ilan edil" to ("ilanı" to "ilan"), "cik" to ("" to "cik|piyasa|tanit"))
        private fun duzelt(s: String) = s.trim().replace(Regex("['’]\\p{L}{1,5}$"), "").trim()
        private fun tamlayan(s: String): String { val x = duzelt(s); return if (x != s.trim()) x else x.replace(Regex("(?<=\\p{L}{3})(?<=[aeıioöuü])n[ıiuü]n$"), "").let { if (it != x) it else x.replace(Regex("(?<=\\p{L}{3})[ıiuü]n$"), "") } }
        private fun kur(ozne: String, ek: String, iste: String, ipucu: List<String>, kim: Boolean = false): Soru? { val o = ozne.trim(' ', ',', '.'); val w = duz(o).split(" ").filter { it.isNotEmpty() }; return if (w.isEmpty() || w.size > 5 || o.length < 3 || w.any { Regex(KENDI).matches(it) }) null else Soru(o, ek, Regex(iste), ipucu, kim) }

        fun coz(m0: String): Soru? {
            val m = m0.trim().trimEnd('?', '.', '!', ' ').replace(rx("^(?:peki|acaba|ya|söyle bakalım|bana söyle|biliyor musun)[\\s,]+", true), "").replace(rx("[\\s,]+(?:acaba|biliyor musun|söyler misin)$", true), ""); val d = duz(m); if (m.length !in 6..90 || d.length != m.length) return null
            // «Everest'in yüksekliği ne kadar», «İzmir'in nüfusu kaç»
            for ((a, b) in OLCU) Regex("^(.{2,40}?) $a(?: (?:ne kadar|kac(?: \\w+)?|nedir|ne))?$").find(d)?.let { val o = when (a) { "yuksekligi" -> "yuksek|rakim"; "uzunlugu" -> "uzunlu"; "derinligi" -> "derin"; "genisligi" -> "genis"; "agirligi" -> "agirli"; "yuzolcumu" -> "yuzolcum|alan"; "nufusu" -> "nufus"; else -> "sicakli" }      // sayı, sorulan ölçünün yanında olmalı: «2.411 km boyunca gemiyle» uzunluk değildir
                return kur(tamlayan(m.substring(it.groups[1]!!.range)), "", "(?:$o)\\w*[^,;%]{0,32}\\d|\\d[\\d.,]*\\s*(?:$b)?[^,;]{0,24}(?:$o)", listOf(when (a) { "nufusu" -> "nufus"; "derinligi" -> "derin"; "yuksekligi" -> "(?:yuksek|rakim)"; "uzunlugu" -> "uzun"; "yuzolcumu" -> "(?:yuzolcum|alan|kilometrekare)"; "agirligi" -> "agir"; "genisligi" -> "genis"; else -> "sicak" })) }
            Regex("^(.{2,40}?) (?:kac) (${BIRIM.keys.joinToString("|")})(?:dir|dur| yukseklikte| uzunlukta| yuksekliginde| uzunlugunda)?$").find(d)?.let { val b = BIRIM[it.groupValues[2]]!!; return kur(duzelt(m.substring(it.groups[1]!!.range)), "", "\\d[^.]{0,30}(?:$b)|(?:$b)[^.]{0,30}\\d", emptyList()) }
            Regex("^(.{2,40}?) baskenti(?: (?:neresi|nedir|ne|hangisi|hangi sehir))?$").find(d)?.let { return kur(tamlayan(m.substring(it.groups[1]!!.range)), "", "baskent", emptyList()) }
            // «İstanbul ne zaman fethedildi», «Atatürk hangi yılda doğdu»
            Regex("^(.{2,40}?) (?:ne zaman|hangi yil(?:da|inda)?|kac yilinda|hangi tarihte) (.{3,20})$").find(d)?.let { g -> val f = g.groupValues[2]; val o = duzelt(m.substring(g.groups[1]!!.range)); if ("öldü" in m || "vefat" in f || f.startsWith("dogdu") || f.startsWith("dogmus")) return kur(o, "", YIL.pattern, emptyList()); val x = FIIL.firstOrNull { f.startsWith(it.first) } ?: return null
                return kur(o, x.second.first, YIL.pattern, x.second.second.split("|").filter { it.isNotEmpty() }) }
            Regex("^(.{2,40}?) (?:nerede(?:dir)?|hangi (?:ulkede|ilde|sehirde|kitada)(?:dir)?)$").find(d)?.let { return kur(duzelt(m.substring(it.groups[1]!!.range)), "", "\\b(?:il|ilce|ulke|sehir|kent|kita|bolge|koy|ada|baskent|yer al|bulun)\\w*", emptyList()) }
            Regex("^(.{2,40}?) kim (icat etti|buldu|yazdi|kurdu|yapti|besteledi|cizdi|kesfetti|insa etti)$").find(d)?.let { g -> val o = duzelt(m.substring(g.groups[1]!!.range)).replace(Regex("(?<=\\p{L}{3}[aeıioöuü])y[ıiuü]$"), "").replace(Regex("(?<=\\p{L}{4})(?<=[^aeıioöuü])[ıiuü]$"), ""); return kur(o, "", when (g.groupValues[2].substringBefore(' ')) { "icat", "buldu" -> "icat|mucid|mucit|patent|tarafindan bul"; "yazdi" -> "yaz[ai]|eseri|kaleme|sozleri"; "kurdu" -> "kur[ua]"; "besteledi" -> "beste"; "cizdi" -> "ciz|ressam|tablo"; "kesfetti" -> "kesf|bulan"; else -> "yap|mimar|insa|tasarla" }, emptyList(), true) }
            return null }
    }
}
