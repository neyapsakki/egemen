package com.bilgin.soz

/**
 * 1.0.45 — «Şunu ara», «şuna bak», «araştır»: ne aranacağı. Kullanıcı bunları hep kendi tarayıcısında görmek istiyor.
 * Telefonun kendi bilgileri (hava, döviz, saat, not, takvim, mesaj) önce kendi kurallarında çözülür; buraya yalnız onlardan geçen söz gelir. Android'e bağımlı değildir.
 */
object AraSoz {
    private const val S = "(?iu)(?<![\\p{L}'’])"; private const val E = "(?!\\p{L})"
    private const val NET = "(?:internet(?:te|ten|e|in içinde)?|nette[n]?|google['’]?(?:da|dan|a|la)?|gugıl(?:da|dan|a)?|tarayıcı(?:m)?(?:da|dan|ya)|chrome['’]?(?:da|dan)|krom(?:da|dan))"
    private const val KIP = "(?:ar mısın(?:ız)?|ır mısın(?:ız)?|r mısın(?:ız)?|ıver|sana|ın|alım|ayım|sak)?"
    private const val ARA = "(?:ara(?:t|ştır)?$KIP|arayıp (?:bul|göster|söyle)|araştırıp (?:söyle|anlat|özetle)|arama yap$KIP|araştırma yap$KIP)"; private const val BAK = "(?:bak$KIP|bakıp (?:söyle|anlat)|göz at$KIP)"; private const val BUL = "(?:bul(?:ur musun(?:uz)?|uver|sana)?|göster(?:ir misin(?:iz)?|sene)?|getir(?:ir misin)?)"
    private const val DOLGU = "(?:bana|benim için|bizim için|hadi|haydi|bir|bi|hemen|şimdi|lütfen|git|gir|sen|bakalım|bakayım|ya|hele|de|da|egemen|şöyle|biraz|iyice|güzelce|detaylı|sonra)"
    private const val SON = "(?:[\\s,.!?]+(?:bakalım|bakayım|lütfen|bana|hadi|hemen|ya|da|bir|göster|söyle|tamam mı|olur mu))*[\\s,.!?…]*$"
    private val BAS = Regex("(?iu)^(?:(?:$DOLGU|$NET)[\\s,]+)*(?:(şunu|şuna|şunlara|bunu|buna)[\\s,]+)?(?:(?:$DOLGU|$NET)[\\s,]+)*(?!bakal[ıi]m|bakay[ıi]m)($ARA|$BAK)((?:[\\s,]+(?:bakalım|bakayım|lütfen|hele|bana|bir|$NET)$E)*)\\s*([:,.;…]+)?\\s+(.{2,200}?)[\\s.!?…]*$")
    private val SONDA = Regex("(?iu)^(.{2,200}?)[\\s,.?]+(?:(?:$DOLGU|$NET|diye|ona|onu|bunu|buna|şuna|şunu)[\\s,]+)*($ARA|$BAK|$BUL)$SON")
    private val NETLI = Regex("$S$NET$E"); private val SORU = Regex("$S(?:ne|nedir|neresi|nerede|nereden|nasıl|nasılmış|neden|niye|niçin|kaç|kaça|kaçta|kaçıncı|kim|kimdir|kimin|hangi|hangisi|m[ıiuü]|m[ıiuü]d[ıiuü]r|m[ıiuü]ymış|ne kadar)$E")
    private val DIYE = Regex("(?iu)(?<!\\p{L})diye(?!\\p{L})")
    /** Bakılacak şey internette değil telefonda ya da odada: bunlar aranmaz. */
    private val KENDI = Regex("$S(?:ekran\\p{L}*|notlar\\p{L}*|notum\\p{L}*|nota|notu|hatırlat\\p{L}*|alarm\\p{L}*|takvim\\p{L}*|liste(?:m|ye|me|sine|yi)?|mesaj\\p{L}*|bildirim\\p{L}*|rehber\\p{L}*|galeri\\p{L}*|fotoğraf(?:lar)?(?:ım|ıma|ımı)\\p{L}*|kamera\\p{L}*|pil\\p{L}*|şarj(?:a|ıma|ım)|saat(?:e)?|kapı\\p{L}*|fırına|hamura|depo\\p{L}*|kasa(?:ya|da)|tablo\\p{L}*|mail\\p{L}*|e-?posta\\p{L}*|gelen kutu\\p{L}*|whatsapp\\p{L}*|instagram\\p{L}*|telefonuma|telefonumu|numara\\p{L}*|kendine|kendimize|keyfin\\p{L}*|çocuğ\\p{L}*|bilgisayar(?:ım|ıma|ımı)\\p{L}*)$E")
    private val BOS = Regex("(?iu)^(?:$DOLGU|$NET|şuna|buna|ona|şunu|bunu|onu|bana|ne|şey|şeyi|şeye|ikisine|hepsine|burası|buraya|şuraya|oraya|tekrar|yeniden|sağa|sola|önüne|arkana|bak|ara|yok|ne var|ne olmuş|güzel|ne güzel|iyi|iyi ki)(?:\\s+(?:$DOLGU|şey|şuna|buna|ona))*$")
    private val KISI = Regex("(?iu)^(?:(?:$DOLGU)\\s+)*[\\p{L}'’]+(?:\\s+[\\p{L}'’]+)?$")

    /** [kisi]: «… ara» sözü rehberdeki bir kişi de olabilir; önce rehbere bakılmalı. */
    class A(val aranan: String, val kisi: Boolean)

    fun coz(m: String): A? = bir(Zincir.temizle(m)) ?: bir(m)
    private fun bir(m0: String): A? {
        val m = m0.trim().trim('"', '«', '»'); if (m.length !in 5..260) return null
        SONDA.find(m)?.let { g -> val fiil = g.groupValues[2].lowercase(java.util.Locale.ROOT); val bak = Regex("(?iu)^(?:$BAK)$").matches(fiil); val bul = Regex("(?iu)^(?:$BUL)$").matches(fiil); val net = NETLI.containsMatchIn(m); val diye = DIYE.containsMatchIn(m.substring(g.groupValues[1].length.coerceAtMost(m.length))) || DIYE.containsMatchIn(g.groupValues[1])
            val x0 = g.groupValues[1]; if (!net && KENDI.containsMatchIn(x0)) return null
            val x = temiz(x0, bak); if (x.length < 2 || BOS.matches(x)) return null
            if (net) return A(x, false); if (bul) return null
            if (bak) return if (diye || SORU.containsMatchIn(x0) || yonelme(x0) || x.split(' ').size >= 2 && !fiilli(x)) A(x, false) else null
            val ars = fiil.startsWith("araş"); return A(x, !ars && !diye && !SORU.containsMatchIn(x0) && KISI.matches(x0)) }
        BAS.find(m)?.let { g -> val isaret = g.groupValues[1].isNotEmpty(); val x0 = g.groupValues[5]; val net = NETLI.containsMatchIn(m); val bak = Regex("(?iu)^(?:$BAK)$").matches(g.groupValues[2]); if (!net && KENDI.containsMatchIn(x0)) return null
            if (!(isaret || net || g.groupValues[4].isNotEmpty() && !bak || SORU.containsMatchIn(x0) || g.groupValues[2].lowercase(java.util.Locale.ROOT).startsWith("araş"))) return null
            val x = temiz(x0, false); return if (x.length < 2 || BOS.matches(x)) null else A(x, false) }
        return null
    }
    private fun fiilli(x: String) = Regex("(?iu)(?:d[ıiuü]m|t[ıiuü]m|yorum|yor|acak|ecek|m[ıiuü]ş|[ıiuü]p|erken|arken|sana|ince|ınca)$").containsMatchIn(x)
    private fun yonelme(x: String) = Regex("(?iu)(?:['’][yn]?[ae]|[ıiuü]n[ae]|[aeıioöuü]y[ae]|l[ae]r[ae]|[^aeıioöuü\\s][ae])$").containsMatchIn(x.trim())
    /** Aranacak söz: dolgu, «internetten», «diye» çıkar; sondaki «-e / -i» eki atılır. */
    fun temiz(x0: String, bak: Boolean): String { var x = Regex("$S(?:$NET)$E").replace(x0, " ").replace(Regex("\\s+"), " ").trim().trim(',', '.', ':', ';', '?', '!', ' ')
        while (true) { val y = Regex("(?iu)^(?:(?:$DOLGU|şunu|şuna|bunu|buna|onu|ona)[\\s,]+)+").replace(x, "").trim(); val z = Regex("(?iu)[\\s,]+(?:diye|ona|onu|bir|bana|hemen|lütfen|hakkında (?:bilgi|bir şeyler)|hakkında|konusunda|konusunu|ile ilgili(?: bilgi)?|kelimesini|yazısını)$").replace(y, "").trim(); if (z == x) break; x = z }
        if (SORU.containsMatchIn(x)) return x
        val son = x.substringAfterLast(' '); val bas = x.substring(0, x.length - son.length); Regex("^(.+?)['’][yn]?[ıiuüae]$").find(son)?.let { return bas + it.groupValues[1] }
        val y = when { bak && son.length > 4 && Regex("(?iu)[ıiuü]n[ae]$").containsMatchIn(son) -> son.dropLast(2); bak && son.length > 4 && Regex("(?iu)y[ae]$").containsMatchIn(son) -> son.dropLast(2); bak && Regex("(?iu)l[ae]r[ae]$").containsMatchIn(son) -> son.dropLast(1); bak && son.length > 4 && Regex("(?iu)ğ[ae]$").containsMatchIn(son) -> son.dropLast(2) + "k"; bak && son.length > 4 && Regex("(?iu)[^aeıioöuü][ae]$").containsMatchIn(son) -> son.dropLast(1)
            !bak && Regex("(?iu)(?:lar|ler)[ıi]$").containsMatchIn(son) -> son; !bak && son.length > 5 && Regex("(?iu)[ıiuü]n[ıiuü]$").containsMatchIn(son) -> son.dropLast(2); !bak && son.length > 4 && Regex("(?iu)[aeıioöuü]y[ıiuü]$").containsMatchIn(son) -> son.dropLast(2); else -> son }
        return (bas + y).trim() }
}
