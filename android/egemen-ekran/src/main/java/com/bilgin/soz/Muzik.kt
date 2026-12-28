package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/** 1.0.45 — «Arabesk müzik çal», «Sezen Aksu dinlemek istiyorum», «Tarkan'dan Şımarık'ı çalar mısın»: ne çalınacağını çıkarır. Android'e bağımlı değildir. */
object Muzik {
    private const val AD = "(?:müzi[kğ]\\p{L}*|muzi[kg]\\p{L}*|şarkı\\p{L}*|parça\\p{L}*|türkü\\p{L}*|ilahi\\p{L}*|alb[üu]m\\p{L}*|çalma liste\\p{L}*|playlist\\p{L}*|melodi\\p{L}*|oyun havas\\p{L}*|halay\\p{L}*|horon\\p{L}*|mehter\\p{L}*|arabesk\\p{L}*|uzun hava\\p{L}*)"
    private val CAL = rx("^(.{2,90}?)\\s+(?:çal|çalar mısın|çalabilir misin|çalsana|çaldırsana|çalıver|çalmaya başla|dinlet|dinletir misin|dinletsene|dinleyelim|dinleyeyim|dinlemek ist(?:iyorum|erim|iyoruz)|dinlesem|oynat)(?:\\s+(?:bakalım|lütfen|hadi|bana))*[\\s.!?]*$", true)
    private val AC = rx("^(.{0,80}?$AD)\\s+(?:aç|açar mısın|açsana|koy|koyar mısın|başlat|bul ve çal|duymak istiyorum|istiyorum)(?:\\s+(?:bakalım|lütfen|hadi|bana))*[\\s.!?]*$", true)
    private val DEGIL = Regex("\\b(?:sonraki|siradaki|onceki|alarm\\w*|zil\\w*|kapi\\w*|telefon\\w*|korna\\w*|ses|sesi\\w*|haber\\w*|not|notu\\w*|notlar\\w*|kitab\\w*|kitap\\w*|mesaj\\w*|kayd\\w*|kayit\\w*|video\\w*|podcast\\w*|oyun(?! havasi)\\w*|film\\w*|dizi\\w*|kaldigi\\w*|devam|neden|niye|nasil|kim\\w*|hangi\\w*|kac\\w*|bu|su|o|bunu|sunu|onu|seni|beni|hatirlat\\w*|hatirla|yaz|ekle|dakika\\w*|saniye\\w*|saat\\w*|sil|indir)\\b")
    private val ONCE = rx("^(?:(?:lütfen|bana|benim için|hadi|haydi|şimdi|hey|bir|biraz|birkaç|bir kaç|egemen|bütün|tüm)\\s+)+", true); private val ARA = rx("(?:^|\\s)(?:lütfen|benim için|adlı|isimli|şarkıcısının|kafama göre|rastgele|herhangi bir|biraz)(?=\\s|$)", true)
    private val SON = rx("(?:\\s+(?:şarkısı(?:nı)?|parçası(?:nı)?|türküsü(?:nü)?|şarkıyı|parçayı|türküyü|cd sini|klasörünü))$", true); private val COK = rx("\\s+(?:şarkıları?(?:nı|nı)?|parçaları?(?:nı)?|müzi[kğ]\\p{L}*|bir şey\\p{L}*|bir şarkı|bir parça|bir türkü)$", true)
    private val DAN = rx("^(.{2,40}?)\\s?['’]?(?:dan|den|tan|ten)\\s+(?=\\S)", true); private val BOS = Regex("^(?:(?:bir|biraz|guzel|hafif|baska|farkli|yeni|benim|muzik\\w*|muzig\\w*|sarki\\w*|parca\\w*|turku|sey\\w*|melodi\\w*|calma|liste\\w*|playlist\\w*|en|favori\\w*|sevdigim|i|yi)\\s?)*$")
    /** null: müzik sözü değil. Boş: «müzik çal», ne olduğu söylenmemiş. */
    fun coz(m0: String): String? { val m = m0.trim().trimEnd('.', '!', '?', ' '); val g = CAL.find(m) ?: AC.find(m) ?: return null; var x = g[1]!!.trim(); if (DEGIL.containsMatchIn(duz(x)) || x.split(' ').size > 9) return null
        x = ONCE.replaceFirst(x, ""); x = ARA.replace(x, " ").replace(Regex("\\s+"), " ").trim(); x = ONCE.replaceFirst(x, "").trim(' ', ',', '"', '«', '»'); if (BOS.matches(duz(x))) return ""
        x = SON.replace(x, ""); if (rx("['’]?(?:dan|den|tan|ten)\\s", true).containsMatchIn(x) || x.split(' ').size > 1) { val y = COK.replace(x, "").ifBlank { x }; x = if (y != x) y.replace(rx("\\s?['’]?(?:dan|den|tan|ten)$", true), "").ifBlank { y } else y }
        x = DAN.replace(x) { it[1]!!.trim() + " " }; x = x.replace(rx("\\s?['’](?:y?[ıiuü]|n[ıiuü])$", true), "").replace(rx("(?<=\\p{L}{3})\\s(?:y?[ıiuü])$", true), "").replace(rx("(alb[üu]m[üu])n[üu]$", true), "$1").replace(rx("(çalma listesi)ni$|çalma listemi$", true)) { "çalma listesi" }.trim()
        return if (x.length < 2) null else x }
}
