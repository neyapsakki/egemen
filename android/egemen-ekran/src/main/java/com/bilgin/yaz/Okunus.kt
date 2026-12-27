package com.bilgin.yaz

/** 1.0.39 — Sesli okunacak yazı: sayı, saat, tarih, para ve kısaltmalar Türkçe okunuşuyla yazılır; ses modeli rakamı yanlış okuyabiliyor. */
object Okunus {
    private val BIR = listOf("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"); private val ON = listOf("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")
    private val AY = listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
    private fun uclu(n: Int): String = listOf(if (n >= 200) BIR[n / 100] else "", if (n >= 100) "yüz" else "", ON[n / 10 % 10], BIR[n % 10]).filter { it.isNotEmpty() }.joinToString(" ")
    fun sayi(n: Long): String { if (n == 0L) return "sıfır"; if (n < 0) return "eksi " + sayi(-n); val r = ArrayList<String>(); var k = n
        for ((b, ad) in listOf(1_000_000_000_000L to "trilyon", 1_000_000_000L to "milyar", 1_000_000L to "milyon", 1000L to "bin")) { val x = (k / b).toInt(); if (x > 0) { if (!(b == 1000L && x == 1)) r.add(uclu(x)); r.add(ad) }; k %= b }
        if (k > 0) r.add(uclu(k.toInt())); return r.joinToString(" ") }
    private fun oku(s: String): String { val t = s.replace(".", ""); return if (t.length > 15) t.map { BIR[it - '0'].ifEmpty { "sıfır" } }.joinToString(" ") else sayi(t.toLong()) }
    /** Virgülden sonrası: «3,5» üç buçuk değil üç virgül beş; baştaki sıfırlar söylenir. */
    private fun kesir(s: String) = s.takeWhile { it == '0' }.map { "sıfır" }.plus(s.trimStart('0').let { if (it.isEmpty()) emptyList() else listOf(if (it.length > 3) it.map { c -> BIR[c - '0'].ifEmpty { "sıfır" } }.joinToString(" ") else sayi(it.toLong())) }).joinToString(" ")
    private const val S = "(\\d{1,3}(?:\\.\\d{3})+|\\d+)"
    private val SIRA = mapOf("bir" to "birinci", "iki" to "ikinci", "üç" to "üçüncü", "dört" to "dördüncü", "beş" to "beşinci", "altı" to "altıncı", "yedi" to "yedinci", "sekiz" to "sekizinci", "dokuz" to "dokuzuncu", "on" to "onuncu", "yirmi" to "yirminci", "otuz" to "otuzuncu", "kırk" to "kırkıncı", "elli" to "ellinci", "altmış" to "altmışıncı", "yetmiş" to "yetmişinci", "seksen" to "sekseninci", "doksan" to "doksanıncı", "yüz" to "yüzüncü", "bin" to "bininci")
    private fun sira(s: String): String { val w = oku(s).split(" "); return (w.dropLast(1) + (SIRA[w.last()] ?: w.last())).joinToString(" ") }
    private val BIRIM = listOf("kg" to "kilo", "gr" to "gram", "g" to "gram", "km" to "kilometre", "cm" to "santim", "mm" to "milimetre", "m²" to "metrekare", "m" to "metre", "lt" to "litre", "L" to "litre", "ml" to "mililitre", "dk" to "dakika", "sn" to "saniye", "sa" to "saat", "GB" to "gigabayt", "MB" to "megabayt", "°C" to "derece", "°" to "derece", "km/sa" to "kilometre hızla").sortedByDescending { it.first.length }
    private val KISA = listOf("vb." to "ve benzeri", "vs." to "vesaire", "Dr." to "Doktor", "Av." to "Avukat", "Prof." to "Profesör", "Sn." to "Sayın", "Cad." to "Caddesi", "Sok." to "Sokak", "Mah." to "Mahallesi", "Tel." to "Telefon", "örn." to "örneğin", "Örn." to "Örneğin", "yy." to "yüzyıl")
    fun yaz(m: String): String { var s = m.replace(Regex("https?://\\S+|www\\.\\S+"), "bağlantı").replace(Regex("[*_#`>|•~]"), " ").replace(Regex("[\\x{1F000}-\\x{1FAFF}\\x{2600}-\\x{27BF}\\x{FE0F}\\x{200D}]"), " ")
        for ((k, u) in KISA) s = s.replace(Regex("(?<![\\p{L}])" + Regex.escape(k)), u)
        s = Regex("(?<!\\d)(\\d{1,2})[./](\\d{1,2})[./](\\d{4})(?!\\d)").replace(s) { val (g, a, y) = it.destructured; if (a.toInt() in 1..12) sayi(g.toLong()) + " " + AY[a.toInt() - 1] + " " + sayi(y.toLong()) else it.value }
        s = Regex("(?<![\\d:.])([01]?\\d|2[0-4]):([0-5]\\d)(?![\\d:])").replace(s) { val (h, d) = it.destructured; sayi(h.toLong()) + if (d == "00") "" else (if (d[0] == '0') " sıfır " else " ") + sayi(d.toLong()) }
        s = Regex("(?i)$S(?:,(\\d{1,2}))?\\s?(TL|₺|lira)(?!\\p{L})").replace(s) { val (a, k, _) = it.destructured; oku(a) + " lira" + if (k.trimEnd('0').isEmpty()) "" else " " + sayi((if (k.length == 1) k + "0" else k).toLong()) + " kuruş" }
        s = Regex("[$]\\s?$S").replace(s) { oku(it.groupValues[1]) + " dolar" }; s = Regex("$S\\s?[$]").replace(s) { oku(it.groupValues[1]) + " dolar" }; s = Regex("€\\s?$S|$S\\s?€").replace(s) { oku(it.groupValues[1].ifEmpty { it.groupValues[2] }) + " avro" }
        s = Regex("%\\s?$S(?:,(\\d+))?|$S(?:,(\\d+))?\\s?%").replace(s) { val g = it.groupValues; val a = g[1].ifEmpty { g[3] }; val k = g[2].ifEmpty { g[4] }; "yüzde " + oku(a) + if (k.isEmpty()) "" else " virgül " + kesir(k) }
        for ((k, u) in BIRIM) s = Regex("(?<=\\d)\\s?" + Regex.escape(k) + "(?![\\p{L}\\d/²])").replace(s, " $u")
        s = Regex("(?<![\\d\\p{L}])0(\\d{3})\\s?(\\d{3})\\s?(\\d{2})\\s?(\\d{2})(?!\\d)").replace(s) { it.groupValues.drop(1).joinToString(", ", "sıfır ") { p -> if (p[0] == '0') "sıfır " + sayi(p.toLong()) else sayi(p.toLong()) } }
        s = Regex("(?<![\\d,.])-(?=\\d)").replace(s, "eksi "); s = Regex("(?<=\\d)\\s?[-–]\\s?(?=\\d)").replace(s, " ile ")
        s = Regex("$S,(\\d+)").replace(s) { oku(it.groupValues[1]) + " virgül " + kesir(it.groupValues[2]) }
        s = Regex("(?<![\\d.])(\\d{1,3})\\.(?=\\s\\p{Ll})").replace(s) { sira(it.groupValues[1]) }
        s = Regex(S).replace(s) { oku(it.groupValues[1]) }; s = Regex("(?<=\\p{L})['’](?=\\p{Ll})").replace(s, "")
        for ((k, u) in listOf("&" to " ve ", "+" to " artı ", "=" to " eşittir ", "₺" to " lira ")) s = s.replace(k, u)
        return s.replace(Regex("[ \\t]+"), " ").replace(Regex(" ([.,!?;:])"), "$1").trim() }
    /** Cümle cümle böler ki ilk ses hemen çıksın; uzun cümle virgülden, o da yoksa boşluktan bölünür. */
    fun parcala(m: String, ilk: Int = 90, en: Int = 180): List<String> { val r = ArrayList<String>(); for (c in m.split(Regex("(?<=[.!?…])\\s+|\\n+")).map { it.trim() }.filter { x -> x.any { it.isLetterOrDigit() } }) { var k = c
            while (k.length > (if (r.isEmpty()) ilk else en)) { val s = if (r.isEmpty()) ilk else en; val v = k.lastIndexOfAny(charArrayOf(',', ';', ':'), s).takeIf { it > s / 4 } ?: k.lastIndexOf(' ', s).takeIf { it > 0 } ?: s; r.add(k.substring(0, v + 1).trim()); k = k.substring(v + 1).trim() }
            if (k.isNotEmpty()) if (r.size > 1 && r.last().length + k.length < 70 && r.last().last() in ".!?") r[r.size - 1] = r.last() + " " + k else r.add(k) }; return r }
    /** [bas]'tan sonra bitmiş son cümlenin sonu; bitmiş cümle yoksa [bas]. «3. sırada» cümle sonu sayılmaz. */
    fun cumleSonu(m: String, bas: Int): Int { var r = bas; for (i in bas until m.length - 1) if ((m[i] in "!?…" || m[i] == '.' && !(i > 0 && m[i - 1].isDigit())) && m[i + 1].isWhitespace() || m[i] == '\n') r = i + 1; return r }
}
