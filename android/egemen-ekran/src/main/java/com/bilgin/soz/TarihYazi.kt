package com.bilgin.soz

/**
 * Yazılı tarihler: «05.01.2027 saat 14:30», «5 Ocak 2027», «Randevunuz 12/01/2027 tarihinde saat 09:15'tedir».
 * Konuşurken böyle söylenmez ama mesajlardan, sayfalardan seçilen yazıda böyle durur. Rakamlı tarih «5 Ocak» yapılır, yıl ayrıca tutulur.
 * 1.0.36'dan önce «05.01.2027» saat sanılıyor, hatırlatma aynı güne kuruluyordu.
 */
object TarihYazi {
    class Sonuc(val metin: String, /** söylenen kesin gün (epoch gün), yıl belirtildiyse */ val gun: Int?, val gecmis: Boolean)
    private val AY = listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
    private const val EK = "(?:['’]?(?:de|da|te|ta|deki|daki|teki|taki|ye|ya|e|a)(?!\\p{L}))?(?:\\s+(?:tarihinde|tarihindeki|tarihine|tarihli|günü)(?!\\p{L}))?"
    private const val HAFTA = "(?:\\s*,?\\s*\\(?(?:pazartesi|salı|çarşamba|perşembe|cumartesi|cuma|pazar)(?:\\s+günü)?\\)?(?!\\p{L}))?"
    private val TAM = Regex("(?iu)(?<![\\d.,/])(\\d{1,2})\\s?([./-])\\s?(\\d{1,2})\\s?\\2\\s?(20\\d{2}|\\d{2})(?![\\d/]|[.,]\\d)$EK$HAFTA"); private val YILLI = Regex("(?iu)(?<!\\d)(\\d{1,2})\\s+(${AY.joinToString("|")})\\s+(20\\d{2})(?!\\d)$EK$HAFTA")
    /** Yılsız «05.01»: ikinci sayı saatin dakikası gibi durmuyorsa (01, 07 gibi) ve sözde ayrıca saat varsa tarihtir. */
    private val KISA = Regex("(?<![\\d.,:/])(\\d{1,2})[./](0[1-46-9])(?![\\d.,/])$EK"); private val SAATLI = Regex("\\d{1,2}[:.]\\d{2}\\s*[^\\d]*$|(?iu:saat\\s+\\d)")
    /** «saat 09:15'tedir» → «saat 09:15» */
    private val DIR = Regex("(\\d{1,2}[:.]\\d{2})['’]?(?:te|ta|de|da)?(?:dir|dır|tir|tır)(?!\\p{L})")
    private fun ay(s: String) = AY.indexOfFirst { it.equals(s, true) || it.lowercase(java.util.Locale("tr")) == s.lowercase(java.util.Locale("tr")) } + 1
    fun al(m0: String, simdi: An): Sonuc { var gun: Int? = null; val m = DIR.replace(m0, "$1")
        fun koy(g: Int, a: Int, y0: Int?, ham: String): String { if (a !in 1..12 || g !in 1..31) return ham; val y = y0?.let { if (it < 100) 2000 + it else it }; if (y != null) { if (y !in 2000..2099 || g > An.ayGun(y, a)) return ham; gun = An.gunNo(y, a, g) }; return "$g ${AY[a - 1]}" }
        var bir = false; var s = TAM.replace(m) { if (bir) it.value else { val v = it.groupValues; val x = koy(v[1].toInt(), v[3].toInt(), v[4].toInt(), it.value); if (x != it.value) { bir = true; "$x " } else x } }
        if (!bir) s = YILLI.replace(s) { if (bir) it.value else { val v = it.groupValues; val x = koy(v[1].toInt(), ay(v[2]), v[3].toInt(), it.value); if (x != it.value) { bir = true; "$x " } else x } }
        if (!bir) KISA.find(s)?.let { v -> val kalan = s.removeRange(v.range); if (SAATLI.containsMatchIn(kalan) || v.groupValues[1].toInt() > 23) s = s.replaceRange(v.range, koy(v.groupValues[1].toInt(), v.groupValues[2].toInt(), null, v.value) + " ") }
        s = s.replace(Regex("[ \\t]{2,}"), " ").replace(Regex("\\s+(?=[.,!?])"), "").trim(); return Sonuc(if (s == m0.trim()) m0 else s, gun, gun?.let { it < simdi.gun } == true) }
    /** Anlaşılan zamanı söylenen yıla taşır. */
    fun tasi(i: Is?, gun: Int?): Is? = if (gun == null || i !is Is.Kur || i.l.size != 1) i else i.copy(l = i.l.map { h -> val z = h.zaman; if (z == null || h.tekrar != null) h else h.copy(zaman = An(gun, z.dk)) })
}
