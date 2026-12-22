package com.bilgin.egemen.ekran

import java.util.Locale

/** Söylenenin ne olduğuna karar veren kesin kurallar (model yok, anında). */
object Komut {
    sealed class K
    object Soru : K()
    object Kapat : K()
    data class Yerel(val eylem: String, val deger: String = "") : K()      // geri, ana, son, kaydir(asagi…), ac(uygulama)
    data class Yonet(val istek: String) : K()                              // birkaç adım isteyen iş

    private val tr = Locale("tr", "TR")
    fun kucuk(s: String) = s.trim().lowercase(tr).trimEnd('.', '!', '?', ',', ' ').replace(Regex("\\s+"), " ")
    /** Türkçe harfsiz yazılsa da anlaşılsın: «asagi in», «aşağı in» aynıdır. */
    fun duz(s: String) = kucuk(s).map { val i = "çcğgıiöoşsüu".indexOf(it); if (i >= 0 && i % 2 == 0) "çcğgıiöoşsüu"[i + 1] else it }.joinToString("")
    private val EK = Regex("['’]?(y?[iu]|n[iu])$")
    private val FIIL = Regex("\\b(ac|bas|tikla|dokun|yaz|kaydir|in|cik|git|don|gec|baslat|oynat|durdur|kapat|ara|sec|begen|buyut|kucult|gir|gonder|sil|ekle)\\b")
    private val SORU = Regex("\\b(ne|nedir|neden|niye|nasil|kim|kac|hangi|mi|mu|misin|ozetle|acikla|anlat|oner|cevir|yorumla|oku)\\b")

    fun coz(metin: String): K {
        val s = duz(metin).removePrefix("egemen, ").removePrefix("egemen ").removePrefix("lutfen ").removeSuffix(" lutfen").removeSuffix(" misin").trim()
        if (s in listOf("kapat", "tamam kapat", "tesekkurler", "tesekkur ederim", "sus", "dur", "yeter")) return Kapat
        if (Regex("^(bir )?(geri|geri (don|git|gel|cik))$").matches(s)) return Yerel("geri")
        if (Regex("^ana (ekran|sayfa)(a|ya)?( (don|git|cik))?$").matches(s)) return Yerel("ana")
        if (Regex("^(son|acik) uygulamalar(i)?( (goster|ac))?$").matches(s)) return Yerel("son")
        Regex("^(biraz )?(daha )?(asagi|asagiya|yukari|yukariya|saga|sola)( dogru)?( (in|cik|kaydir|git|gec))?$").find(s)?.let {
            return Yerel("kaydir", mapOf("asa" to "asagi", "yuk" to "yukari", "sag" to "saga", "sol" to "sola")[it.groupValues[3].take(3)]!!)
        }
        Regex("^(.{2,40}?) (uygulamasini |programini )?ac$").find(s)?.let { m ->
            val ad = m.groupValues[1]
            if (!Regex("\\b(ve|sonra|icinde|su|bu|sunu|bunu|ilk|ikinci|ucuncu|son)\\b").containsMatchIn(ad)) return Yerel("ac", if (m.groupValues[2].isNotEmpty()) ad else ad.replace(EK, "").trimEnd('\'', '’'))
        }
        if (SORU.containsMatchIn(s) && !Regex("\\b(ac|tikla|bas|kaydir|yaz)$").containsMatchIn(s)) return Soru
        if (Regex("\\bnot(a|lara|uma|larima)?\\b").containsMatchIn(s)) return Soru      // «bunu not al»: Depo yapar
        if (Regex("\\b(ac|tikla|bas|dokun|kaydir|yaz|git|don|gec|baslat|oynat|durdur|ara|sec|begen|gir|kapat|gonder)$").containsMatchIn(s) || (FIIL.containsMatchIn(s) && s.contains(" ve "))) return Yonet(metin.trim())
        return Soru
    }

    /** Dokunmadan önce sorulacak düğmeler (Depo da denetler; burada ikinci kilit). */
    private val RISK = Regex("(gonder|yolla|paylas|yayinla|\\bsil|kaldir|temizle|bosalt|\\bode|satin|sepet|siparis|onayla|kabul|havale|transfer|\\bpara\\b|cagri|abone|engelle|sikayet|cikis|sifirla|\\bkur$|izin|\\bsend|\\bshare|\\bpost|delete|remove|\\bpay|\\bbuy|order|confirm|accept|\\bcall|subscribe|block|log ?out|reset|install|allow)")
    private val REHBER = Regex("dialer|contacts|phone|whatsapp|telegram|messag", RegexOption.IGNORE_CASE)
    fun riskli(ad: String, paket: String = "") = ad.isBlank() || RISK.containsMatchIn(duz(ad)) || (Regex("\\b(ara|arama)\\b").containsMatchIn(duz(ad)) && REHBER.containsMatchIn(paket))
    private val YASAK = Regex("bank|garanti|ziraat|akbank|isbank|yapikredi|halkbank|vakif|enpara|papara|edevlet|enabiz|wallet|authenticator|keepass|bitwarden|1password|packageinstaller|permissioncontroller|com\\.android\\.settings", RegexOption.IGNORE_CASE)
    fun yasak(paket: String) = YASAK.containsMatchIn(paket)

    /** «youtube» → yüklü uygulamalardan en yakını. */
    fun uygulama(ad: String, liste: List<Pair<String, String>>): Pair<String, String>? = yakin(sade(ad), liste) ?: ES[sade(ad)]?.let { yakin(it, liste) }
    /** Okunduğu gibi yazılan ya da telefonda İngilizce adıyla duran uygulamalar. */
    private val ES = mapOf("yutub" to "youtube", "yutup" to "youtube", "vatsap" to "whatsapp", "vatsapp" to "whatsapp", "krom" to "chrome", "feysbuk" to "facebook", "cimeyil" to "gmail", "ayarlar" to "settings", "ayar" to "settings", "kamera" to "camera", "galeri" to "gallery",
        "fotograflar" to "photos", "fotograf" to "photos", "mesajlar" to "messages", "mesaj" to "messages", "rehber" to "contacts", "kisiler" to "contacts", "takvim" to "calendar", "saat" to "clock", "telefon" to "phone", "haritalar" to "maps", "harita" to "maps", "hesapmakinesi" to "calculator", "dosyalar" to "files", "dosyalarim" to "files")
    private fun yakin(a: String, liste: List<Pair<String, String>>): Pair<String, String>? {
        if (a.length < 2) return null
        return liste.map { it to sade(it.first) }.filter { (_, b) -> b == a || b.startsWith(a) || a.startsWith(b) && b.length > 3 || b.contains(a) || mesafe(a, b) <= if (a.length > 5) 2 else 1 }
            .minByOrNull { (_, b) -> (if (b == a) 0 else if (b.startsWith(a)) 1 else 5) * 100 + mesafe(a, b) }?.first
    }
    fun sade(s: String) = duz(s).filter { it.isLetterOrDigit() }
    private fun mesafe(a: String, b: String): Int {
        var o = IntArray(b.length + 1) { it }
        for (i in 1..a.length) { val y = IntArray(b.length + 1); y[0] = i; for (j in 1..b.length) y[j] = minOf(o[j] + 1, y[j - 1] + 1, o[j - 1] + if (a[i - 1] == b[j - 1]) 0 else 1); o = y }
        return o[b.length]
    }
}
