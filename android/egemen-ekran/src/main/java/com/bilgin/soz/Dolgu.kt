package com.bilgin.soz

/** 1.0.50 — Konuşurken araya giren sözler: «lütfen», «abi», «hemen», «sana zahmet», «sağ ol». Baştan ve sondan atılır, işin adına karışmaz; mesajın ve notun kendi sözüne dokunulmaz. */
object Dolgu {
    private fun r(s: String) = trR("(?iu)$s")
    private const val HITAP = "abi|abim|kardeşim|kardeş|canım|hocam|usta|dostum|egemen|egemenciğim"
    private const val B1 = "lütfen|bi zahmet|bir zahmet|sana zahmet|zahmet olmazsa|zahmet olmasın|rica etsem|hey egemen|egemen|abi|kardeşim|canım|hadi bakalım|hadi|haydi|bak şimdi|bir de|bi de|şey|ee+|ıı+|hımm?"
    private const val B2 = "ya|yaa|peki|tamam|şimdi|hani|öyleyse|o zaman|madem"
    private val BAS1 = r("^(?:$B1)[\\s,.!]+(?=\\S+\\s+\\S)"); private val BAS2 = r("^(?:$B2)[\\s,.!]+(?=\\S+\\s+\\S+\\s+\\S)"); private val BANA = r("^bana\\s+(?=\\S+['’](?:y?[ea])\\s|(?:whatsapp|saat kaç|dolar|euro|altın|bugün ayın|bu ay|bu hafta|pil|hava nasıl)|.{5,}\\s(?:ekle|aç|kapat|kıs|sil|kur|kilitle|durdur|sessize al)[.!]*$)")
    /** Cümleyi bitiren söz: arkasından gelen dolgu atılabilir. */
    private const val BITIS = "(?:aç|kapat|kapa|kur|ekle|sil|yaz|oku|ara|hatırlat|uyandır|kaldır|gönder|yolla|kıs|yükselt|çal|göster|al|et|kilitle|söyle|bul|durdur|çıkar|başlat|ertele|ver|yap|sor|at|bak|git|gir|geç|var mı|yok mu|ne|neler|nedir|neydi|kaç|kaçta|kaçı|kaçıncı|nasıl|nerede|nereye|kim|ne zaman|kaç lira|ne kadar|eder|m[ıiuü]|m[ıiuü]s[ıiuü]n|var|yaptım|yirmisi)"
    private val SON = r("(?<=(?:^|\\s)$BITIS)[\\s,.!?]+(?:(?:lütfen|ya|yaa|yahu|be|bakalım|olur mu|tamam mı|oldu mu|hadi|haydi|hadi bakalım|bi zahmet|bir zahmet|sana zahmet|zahmet olmazsa|çabuk|hemen|çabucak|acele|artık|$HITAP|sağ ol|sağol|eyvallah|teşekkürler|teşekkür ederim|rica ederim|rica etsem)[\\s,.!?]*)+$")
    /** «Selim'e yaz …», «not al …», «Claude'a sor …»: buradan sonrası kullanıcının yazılacak sözüdür. */
    private val ACIK = r("^(?:bunu |şunu )?not (?:al|et|düş)[\\s:,]+\\S|^(?:whatsapp\\S*\\s+)?\\S+?['’]?(?:y?[ea])\\s+(?:yaz|de ki|mesaj at|mesaj yaz|sor|söyle|ilet)[\\s:,]+(?!(?:gönder|yolla)?[\\s.!]*(?:lütfen|ya|hadi|abi|hemen|çabuk|sağ ol)?[\\s.!]*$)\\S")
    private val KIBAR: List<Pair<Regex, String>> = listOf("hatırlat" to "hatırlat", "uyandır" to "uyandır", "kapat" to "kapat", "durdur" to "durdur", "başlat" to "başlat", "göster" to "göster", "gönder" to "gönder", "çıkar" to "çıkar", "kaldır" to "kaldır", "aç" to "aç", "kur" to "kur", "ekle" to "ekle", "yaz" to "yaz", "sil" to "sil", "ara" to "ara", "söyle" to "söyle", "çal" to "çal", "kıs" to "kıs", "bul" to "bul", "oku" to "oku", "kilitle" to "kilitle").map { (k, y) -> r("(?<!\\p{L})$k(?:y?[ae]bil)?(?:[ıiuüae]?r) m[ıiuü]s[ıiuü]n(?:[ıiuü]z)?[?.!]*$") to y }
    fun at(m0: String): String { var m = m0.trim(); if (m.length !in 6..300) return m0
        repeat(3) { m = BAS2.replaceFirst(BAS1.replaceFirst(m, ""), "") }; m = BANA.replaceFirst(m, "")
        if (!ACIK.containsMatchIn(m)) { val x = SON.replace(m, ""); if (x.length >= 4) m = x; for ((a, b) in KIBAR) if (a.containsMatchIn(m)) { m = a.replace(m, b); break } }
        return if (m.length < 4) m0 else m }
}
