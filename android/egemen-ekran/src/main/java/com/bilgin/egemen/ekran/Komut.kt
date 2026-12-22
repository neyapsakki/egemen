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
    private val EK = Regex("['’]?(y?[ıiuü]|n[ıiuü])$")
    private val FIIL = Regex("\\b(aç|bas|tıkla|dokun|yaz|kaydır|in|çık|git|dön|geç|başlat|oynat|durdur|kapat|ara|seç|beğen|büyüt|küçült|gir|gönder|sil|ekle)\\b")
    private val SORU = Regex("\\b(ne|nedir|neden|niye|nasıl|kim|kaç|hangi|mi|mı|mu|mü|misin|mısın|özetle|açıkla|anlat|öner|çevir|yorumla|oku)\\b")

    fun coz(metin: String): K {
        val s = kucuk(metin).removePrefix("egemen ").removePrefix("egemen, ").removePrefix("lütfen ").removeSuffix(" lütfen").removeSuffix(" misin").removeSuffix(" mısın").trim()
        if (s in listOf("kapat", "tamam kapat", "teşekkürler", "teşekkür ederim", "sus", "dur", "yeter")) return Kapat
        if (Regex("^(bir )?(geri|geri (dön|git|gel|çık))$").matches(s)) return Yerel("geri")
        if (Regex("^ana (ekran|sayfa)(a|ya)?( (dön|git|çık))?$").matches(s)) return Yerel("ana")
        if (Regex("^(son|açık) uygulamalar(ı)?( (göster|aç))?$").matches(s)) return Yerel("son")
        Regex("^(biraz )?(daha )?(aşağı|aşağıya|yukarı|yukarıya|sağa|sola)( doğru)?( (in|çık|kaydır|git|geç))?$").find(s)?.let {
            return Yerel("kaydir", mapOf("aşa" to "asagi", "yuk" to "yukari", "sağ" to "saga", "sol" to "sola")[it.groupValues[3].take(3)]!!)
        }
        Regex("^(.{2,40}?) (uygulamasını |programını )?aç$").find(s)?.let { m ->
            val ad = m.groupValues[1]
            if (!Regex("\\b(ve|sonra|içinde|şu|bu|şunu|bunu|ilk|ikinci|üçüncü|son)\\b").containsMatchIn(ad)) return Yerel("ac", ad.replace(EK, "").trimEnd('\'', '’'))
        }
        if (SORU.containsMatchIn(s) && !Regex("(aç|tıkla|bas|kaydır|yaz)$").containsMatchIn(s)) return Soru
        if (Regex("\\bnot(a|lara|uma|larıma)?\\b").containsMatchIn(s)) return Soru      // «bunu not al»: Depo yapar
        if (Regex("(aç|tıkla|bas|dokun|kaydır|yaz|git|dön|geç|başlat|oynat|durdur|ara|seç|beğen|gir|kapat|gönder)$").containsMatchIn(s) || (FIIL.containsMatchIn(s) && s.contains(" ve "))) return Yonet(metin.trim())
        return Soru
    }

    /** Dokunmadan önce sorulacak düğmeler (Depo da denetler; burada ikinci kilit). */
    private val RISK = Regex("(gönder|yolla|paylaş|yayınla|sil|kaldır|temizle|boşalt|öde|satın|sepet|sipariş|onayla|kabul|havale|transfer|para |ara$|çağrı|abone|engelle|şikayet|çıkış|sıfırla|kur$|izin|send|share|post|delete|remove|pay|buy|order|confirm|accept|transfer|call|subscribe|block|log ?out|reset|install|allow)")
    fun riskli(ad: String) = ad.isBlank() || RISK.containsMatchIn(kucuk(ad))
    private val YASAK = Regex("bank|garanti|ziraat|akbank|isbank|yapikredi|halkbank|vakif|enpara|papara|edevlet|enabiz|wallet|authenticator|keepass|bitwarden|1password|packageinstaller|permissioncontroller|com\\.android\\.settings", RegexOption.IGNORE_CASE)
    fun yasak(paket: String) = YASAK.containsMatchIn(paket)

    /** «youtube» → yüklü uygulamalardan en yakını. */
    fun uygulama(ad: String, liste: List<Pair<String, String>>): Pair<String, String>? {
        val a = sade(ad); if (a.length < 2) return null
        return liste.map { it to sade(it.first) }.filter { (_, b) -> b == a || b.startsWith(a) || a.startsWith(b) && b.length > 3 || b.contains(a) || mesafe(a, b) <= if (a.length > 5) 2 else 1 }
            .minByOrNull { (_, b) -> (if (b == a) 0 else if (b.startsWith(a)) 1 else 5) * 100 + mesafe(a, b) }?.first
    }
    fun sade(s: String) = kucuk(s).map { "çcğgıiöoşsüu".let { h -> val i = h.indexOf(it); if (i >= 0 && i % 2 == 0) h[i + 1] else it } }.filter { it.isLetterOrDigit() }.joinToString("")
    private fun mesafe(a: String, b: String): Int {
        var o = IntArray(b.length + 1) { it }
        for (i in 1..a.length) { val y = IntArray(b.length + 1); y[0] = i; for (j in 1..b.length) y[j] = minOf(o[j] + 1, y[j - 1] + 1, o[j - 1] + if (a[i - 1] == b[j - 1]) 0 else 1); o = y }
        return o[b.length]
    }
}
