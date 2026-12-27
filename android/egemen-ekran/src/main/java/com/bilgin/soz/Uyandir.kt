package com.bilgin.soz

/** «Uyandır» ve «alarm kur» sözleri: türü, sabah saati ve ekranda yazacak nedeni. */
object Uyandir {
    private val ALARM = Regex("(?iu)(?<!\\p{L})(?:alarm\\p{L}*|uyandır\\p{L}*|uyan(?:dırma|ma)?\\p{L}{0,3}|kaldır(?:ır mısın|sana)?)(?!\\p{L})")
    private val UYAN = Regex("(?iu)(?<!\\p{L})uyandır"); private val SAATLI = Regex("(?iu)\\d|(?<!\\p{L})(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|yarım|buçuk|çeyrek)\\p{L}{0,5}(?!\\p{L})")
    private val BENI_KALDIR = Regex("(?iu)(?<!\\p{L})(beni\\s.{2,40}?|.{2,40}?\\sbeni\\s)kaldır(?=\\P{L}|$)"); private val ONCE = Regex("(?iu)^((?:bana\\s+)?(?:bir\\s+)?(?:alarm|hatırlatma)\\s+(?:kur|ayarla)\\p{L}{0,8})[\\s,:]+(.{3,60})$")
    /** Kurulacak şey alarm mı (hep sesli), hatırlatma mı. */
    fun alarmMi(m: String) = ALARM.containsMatchIn(m) && !Regex("(?iu)hatırlat").containsMatchIn(m)
    /** «Beni sekizde kaldır» → «uyandır»; «alarm kur yediye» → «yediye alarm kur» */
    fun duz(m: String): String { var s = m; if (SAATLI.containsMatchIn(s)) s = BENI_KALDIR.replace(s) { it.value.dropLast(6) + "uyandır" }; ONCE.find(s.trim().trimEnd('.', '!'))?.let { g -> val k = g.groupValues[2]; if (SAATLI.containsMatchIn(k) && k.split(" ").size <= 4) s = k + " " + ZamanSoz.kucuk(g.groupValues[1]) }; return s }
    private val BAS = Regex("(?iu)^(?:beni\\s+)?(?:uyandır\\p{L}*|kaldır|alarm)?[\\s,.:]*(?:(?:çünkü|zira|nedeni|sebebi|neden olarak|sebep olarak|(?:şu|bu)\\s+(?:sebep(?:ten|le)|neden(?:den|le))(?:\\s+dolayı)?|(?:diye|için))[\\s,.:]+)*(?:uyandır\\p{L}*[\\s,.:]+)?")
    private val SON = Regex("(?iu)[\\s,.:]+(?:(?:diye|için|çünkü|dolayı)[\\s,.:]*)?(?:beni\\s+)?(?:uyandır\\p{L}*|kaldır)[\\s.!]*$|[\\s,.:]+(?:diye|için|dolayı)[\\s.!]*$")
    /** Ekranda yazacak neden; söylenmediyse «Uyanma vakti» ya da «Alarm». */
    fun neden(metin: String, soz: String): String { var x = metin.trim(); for (i in 0..1) { x = BAS.replaceFirst(x, "").trim(); x = SON.replace(x, "").trim() }; return if (x.isEmpty() || Regex("(?iu)^(?:hatırlatma|uyanma vakti|uyandır|alarm|beni)$").matches(x)) (if (UYAN.containsMatchIn(soz)) "Uyanma vakti" else "Alarm") else ZamanSoz.buyut(x) }
    private val AKSAM = Regex("(?iu)akşam|gece|öğle|ikindi|bugün|sonra|dakika|(?<!\\d)(?:1[3-9]|2[0-3])(?!\\d)")
    /** «Yedide uyandır» sabahtır: akşam denmedikçe 16.00–23.59 arası ertesi sabaha alınır. */
    fun duzelt(l: List<ZamanSoz.Hatirlatma>, soz: String, simdi: An): List<ZamanSoz.Hatirlatma> = l.map { h -> var z = h.zaman; if (z != null && UYAN.containsMatchIn(soz) && z.dk >= 16 * 60 && !AKSAM.containsMatchIn(soz)) { val s = z.dk - 720; val g = if (z.gun == simdi.gun && s <= simdi.dk) z.gun + 1 else z.gun; z = An(g, s) }; h.copy(zaman = z, metin = neden(h.metin, soz), alarm = true) }
}
