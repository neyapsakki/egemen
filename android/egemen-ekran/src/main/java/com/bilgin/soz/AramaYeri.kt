package com.bilgin.soz

/** 1.0.48 — Nerede aranacağı (Google, Yandex…) ve hangi tarayıcı uygulamasında açılacağı AYRI AYRI seçilir. Android'e bağımlı değildir. */
object AramaYeri {
    /** [ad] ekranda yazan, [adres] içinde %s aranan söz. */
    class Yer(val kod: String, val ad: String, val de: String, val adres: String)
    val HEPSI = listOf(Yer("google", "Google", "Google'da", "https://www.google.com/search?q=%s"), Yer("yandex", "Yandex", "Yandex'te", "https://yandex.com.tr/search/?text=%s"), Yer("bing", "Bing", "Bing'de", "https://www.bing.com/search?q=%s"), Yer("duckduckgo", "DuckDuckGo", "DuckDuckGo'da", "https://duckduckgo.com/?q=%s"), Yer("brave", "Brave", "Brave'de", "https://search.brave.com/search?q=%s"))
    fun al(kod: String): Yer = HEPSI.firstOrNull { it.kod == kod } ?: HEPSI[0]
    private fun r(s: String) = Regex("(?iu)$s")
    private const val DE = "['’]?\\s?(?:da|de|ta|te|dan|den|tan|ten)(?!\\p{L})"; private const val TARAYICISI = "\\s+(?:tarayıcı(?:sı)?(?:n)?|uygulaması(?:n)?|browser)"
    private const val MOTOR = "google|gugıl|gugil|yandex|yandeks|bing|duck ?duck ?go|brave"; private const val TARAYICI = "chrome|krom|firefox|fayrfoks|opera|edge|samsung internet|vivaldi|kiwi"
    private val YER_T = r("(?<!\\p{L})(?:($TARAYICI)(?:$TARAYICISI)?|($MOTOR)$TARAYICISI)$DE"); private val YER_M = r("(?<!\\p{L})($MOTOR)(?: arama motorunda)?$DE"); private val NET = r("(?<!\\p{L})(?:internet(?:te|ten)|nette[n]?|(?:kendi |benim )?tarayıcı(?:m)?(?:da|dan))(?!\\p{L})")
    private const val KIP = "(?:ar mısın|t|tsana|ır mısın|sana|ıver|yıver|ma yap|ştır|ştırır mısın)?"; private val SON = r("^(.{2,200}?)[\\s,]+ara$KIP(?:[\\s,]+(?:bana|lütfen|bakalım|hadi))*[\\s.!?]*$"); private val BAS = r("^(?:bana\\s+|hadi\\s+|lütfen\\s+)?ara$KIP[\\s,:]+(.{2,200}?)[\\s.!?]*$")
    /** [motor] ya da [tarayici] boşsa kullanıcının seçtiği kullanılır. */
    class A(val motor: String, val tarayici: String, val aranan: String)
    private fun motorKod(x: String) = when (val y = ZamanSoz.kucuk(x).replace(" ", "")) { "gugıl", "gugil" -> "google"; "yandeks" -> "yandex"; else -> y }
    /** «Yandex'te kek tarifi ara», «Firefox'ta kek tarifi ara», «internette … ara». Yer söylenmediyse null. */
    fun coz(m0: String): A? { var m = m0.trim(); if (m.length > 230 || r("(?<!\\p{L})(?:hatırlat|not al|mesaj)").containsMatchIn(m)) return null; var motor = ""; var tar = ""; var net = false
        YER_T.find(m)?.let { g -> tar = g.groupValues[1].ifEmpty { g.groupValues[2] }; m = m.removeRange(g.range) }; YER_M.find(m)?.let { g -> motor = motorKod(g.groupValues[1]); m = m.removeRange(g.range) }; if (NET.containsMatchIn(m)) { net = true; m = NET.replace(m, " ") }
        if (motor.isEmpty() && tar.isEmpty() && !net) return null; m = m.replace(Regex("\\s+"), " ").trim(' ', ',')
        haber(m)?.let { return A(motor, tar, it) }; val x = (SON.find(m) ?: BAS.find(m))?.groupValues?.get(1) ?: return null; haberSozu(x)?.let { return A(motor, tar, it) }; val t = AraSoz.temiz(x, false); return if (t.length < 2) null else A(motor, tar, t) }
    private fun haberSozu(x: String): String? { val k = Gundelik.haber(x) ?: return null; return haberAranan(k, Isler.sade(x)) }
    fun haberAranan(konu: String, s: String = ""): String = if (konu.isNotEmpty()) "$konu haberleri" else if ("son dakika" in s) "son dakika haberleri" else "haberler"
    private val AC = Regex("\\b(?:ara|arat|arar misin|arasana|bul|bulur musun|bulsana|ac|acar misin|acsana|bak|goster|getir|gosterir misin)(?: (?:bana|bakalim|lutfen|hadi))*$"); private val SORU = Regex("\\b(?:ne|neler|nedir|var|varmis|oku\\w*|anlat\\w*|soyle\\w*|ozetle\\w*|nota)\\b")
    /** «Haberleri ara», «son dakika haberlerini bul»: tarayıcıda aranacak söz. «Haberler neler», «haberleri oku» ise null (Egemen kendi söyler). */
    fun haber(m: String): String? { val s = Isler.sade(m); if (',' in m || !AC.containsMatchIn(s) || SORU.containsMatchIn(s)) return null; val k = Gundelik.haber(m)?.trim() ?: return null; return haberAranan(k, s) }
    private val SEC = r("^(?:benim\\s+)?(?:arama (?:motor|yer|site)\\p{L}*|aramalar\\p{L}*|aramay[ıi])\\s+(?:artık\\s+|hep\\s+|her zaman\\s+)*(?:($MOTOR)\\p{L}*(?:['’]\\p{L}+)?\\s+)?(?:yap|olsun|seç|değiştir|kullan|ayarla|ara)\\p{L}*[\\s.!]*$|^(?:artık|hep|her zaman|bundan sonra)(?:\\s+(?:hep|her zaman))?\\s+($MOTOR)$DE\\s+ara\\p{L}*[\\s.!]*$")
    /** Arama yeri seçiliyor: kodu, adı söylenmediyse boş; başka sözse null. */
    fun sec(m: String): String? { val g = SEC.find(m.trim()) ?: return null; return motorKod(g.groupValues[1] + g.groupValues[2]) }
}
