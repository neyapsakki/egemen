package com.bilgin.soz

/** Bankanın «kartınızla … harcama yapıldı» bildirimi. Yalnız gerçekten yapılmış harcama tanınır; onay kodu, kampanya, limit, borç, iade ve gelen para atlanır. */
object Harcama {
    class Sey(val tutar: String, val yer: String, val yabanci: Boolean = false)
    private const val T = "(\\d{1,3}(?:\\.\\d{3})+(?:,\\d{1,2})?|\\d{1,7}(?:[.,]\\d{1,2})?)"; private const val P = "(?:TL|TRY|₺|lira)"; private const val YP = "(?:USD|EUR|GBP|\\$|€)"
    private val TUTAR = Regex("(?iu)(?<![\\d.,])$T\\s*(?:$P)(?!\\p{L}*\\s*(?:üzeri|ve üzeri|altı))|(?:₺)\\s*$T"); private val YABANCI = Regex("(?iu)(?<![\\d.,])$T\\s*$YP")
    private val YAPILDI = Regex("(?iu)harcama(?:nız)?\\s+(?:yap|gerçekleş|işle|onaylan)|harcama\\s*[:\\-]|(?:TL|TRY|₺)[^.]{0,25}harcama(?!\\s*(?:yapın|yaparak|yapana|hedef|limit))|alışveriş(?:iniz)?\\s+(?:yap[ıt]|gerçekleş|işle|onaylan)|işlem(?:iniz)?\\s+(?:yapıl|gerçekleş|onaylan)|ödeme(?:niz)?\\s+(?:yapıl|gerçekleş|alın|onaylan|başarı)|(?:kart|hesab)\\p{L}*\\s.{0,60}(?:çekil|tahsil edil)|ile ödediniz|harcadınız")
    private val DEGIL = Regex("(?iu)iade|iptal|yetersiz|reddedil|başarısız|onaylanmad|gerçekleşmed|gerçekleştirilem|yapılamad|son ödeme|ekstre|asgari|dönem borc|borcunuz|fırsat|kampanya|kazan|çekiliş|indirim kodu|puan (?:kazan|yükle)|davet|başvur|kredi (?:kullan|teklif|onay)|taksit(?:lendir| imkân| imkan)|yapın|yapana|harcamanıza|gelen (?:transfer|havale|eft|fast)|hesabınıza.{0,40}(?:geç|yat|gel|aktar)|yatırıl|maaş|onaylıyor musunuz|onay bekl|onaylamak")
    private val SONRA = Regex("(?iu)(?:limit|bakiye|puan|bonus|worldpuan|maxipuan|chip-?para|kalan)\\p{L}*[^\\d]{0,18}$")
    private val YERLER = listOf(
        Regex("(?iu)(?:tarihinde|saatinde|\\d{2}[:.]\\d{2}(?:'?\\p{L}{1,3})?|kartınız(?:la|dan|a)?|ile)\\s+(?!tarih|saat)([\\p{L}\\d][\\p{L}\\d .&*/'’-]{1,45}?)\\s*(?:iş ?yer\\p{L}*|firma\\p{L}*|üye işyer\\p{L}*|mağaza\\p{L}*)"),
        Regex("(?iu)([\\p{L}\\d][\\p{L}\\d .&*/-]{1,40}?)\\s*(?:iş ?yerin\\p{L}*|firmasın\\p{L}*|mağazasın\\p{L}*)"),
        Regex("(?iu)(?:tarihinde|saatinde|kartınız(?:la|dan)|ile)\\s+(?!tarih|saat|yapılan|sonu)([\\p{L}\\d][\\p{L}\\d .&*/-]{1,40}?)['’]?(?:[dt][ae]n?)\\s+$T\\s*$P"),
        Regex("(?iu)^\\s*([\\p{L}][\\p{L}\\d .&*/-]{1,40}?)['’](?:[dt][ae]n?)\\s+$T\\s*$P"),
        Regex("(?iu)harcama\\s*[:\\-]\\s*([\\p{L}][\\p{L}\\d .&*/-]{1,40}?)\\s*(?:[,;|\\n]|$)"), Regex("(?iu)iş ?yeri\\s*:\\s*([\\p{L}\\d][\\p{L}\\d .&*/-]{1,40}?)\\s*(?:[,;|\\n]|$)"))
    private val KUYRUK = Regex("(?iu)\\s+(?:a\\.?\\s?ş\\.?|san\\.?|tic\\.?|ltd\\.?|şti\\.?|ve|gıda|paz\\.?|tur\\b|tr)(?=\\s|$|\\.).*$|\\s*[*#/]?\\d{3,}.*$")
    private val TR = java.util.Locale("tr")
    private val MARKA = setOf("migros", "istanbul", "gratis", "vatan", "teknosa", "trendyol", "mediamarkt", "digiturk", "spotify", "netflix", "amazon", "google", "akaryakit")
    /** Bankalar «MIGROS», «BIM» diye Türkçe harfsiz yazar: noktasız I, ince ünlülü sözde i okunur. */
    private fun kucult(w: String): String { val x = w.lowercase(java.util.Locale.ROOT).replace("i̇", "i"); if (x in MARKA) return x; return if ('I' in w && w.none { it in "İ" } && w.none { it in "AOUaou" }) w.replace('I', 'İ').lowercase(TR) else w.lowercase(TR) }
    private fun yer(m: String): String { for (r in YERLER) { val x = r.find(m)?.groupValues?.get(1)?.trim() ?: continue; val y = KUYRUK.replace(x, "").trim(' ', '.', '-', '*', '/', '\'', '’').ifEmpty { x }; if (y.count { it.isLetter() } < 2 || Regex("(?iu)kart|hesap|tarih|saat|tutar|sonu").containsMatchIn(y)) continue; return y.split(Regex("\\s+")).joinToString(" ") { kucult(it).replaceFirstChar { c -> c.titlecase(TR) } }.take(32) }; return "" }
    /** Bildirim bir harcamayı söylüyorsa tutarı ve yeri; değilse null. */
    fun bul(baslik: String, yazi: String): Sey? { val m = (if (yazi.startsWith(baslik)) yazi else "$baslik\n$yazi").trim(); if (m.length !in 12..900 || Taninan.gizliMi(m) || DEGIL.containsMatchIn(m) || !YAPILDI.containsMatchIn(m)) return null
        val t = TUTAR.findAll(m).firstOrNull { !SONRA.containsMatchIn(m.substring(maxOf(0, it.range.first - 40), it.range.first)) }; val govde = if (yazi.isBlank()) m else yazi
        if (t == null) { val y = YABANCI.find(m) ?: return null; return Sey(duzTutar(y.groupValues[1]) ?: return null, yer(govde), true) }
        return Sey(duzTutar(t.groupValues.drop(1).first { it.isNotEmpty() }) ?: return null, yer(govde)) }
    /** «1.245,50» → «1245,5»; masraf tablosunun anladığı yazılış. */
    private fun duzTutar(s: String): String? { val x = if (Regex("^\\d+\\.\\d{1,2}$").matches(s)) s else s.replace(".", "").replace(',', '.'); val v = x.toBigDecimalOrNull() ?: return null; if (v.signum() <= 0 || v > java.math.BigDecimal(9999999)) return null; return v.setScale(2, java.math.RoundingMode.HALF_UP).toPlainString().removeSuffix(".00").replace('.', ',') }
}
