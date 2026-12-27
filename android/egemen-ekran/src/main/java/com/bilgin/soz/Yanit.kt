package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/** 1.0.41 — Araştırmada bulunan cümlelerden kısa cevap. Cevabı telefondaki sohbet beyni yazar; cümlelerde geçmeyen sayı içeren söz burada elenir. Android'e bağımlı değildir. */
object Yanit {
    val TALIMAT = """Sana bir soru ve internetten alınmış cümleler verilecek. Soruyu YALNIZ bu cümlelere dayanarak cevapla.
Türkçe, sade, en çok iki kısa cümle yaz. İlk cümle doğrudan cevap olsun. Cümlelerde olmayan sayı, ad ya da bilgi ekleme; kendi bildiğini katma. Cümleler farklı sayı veriyorsa ikisini de söyle. Marka adı, reklam ve «şuraya bakın» gibi sözleri alma.
Cümlelerde sorunun cevabı yoksa yalnız YOK yaz."""
    fun istem(soru: String, l: List<String>) = "Soru: ${soru.trim()}\nCümleler:\n" + l.filter { !it.trim().endsWith("...") && !it.trim().endsWith("…") }.ifEmpty { l }.take(11).joinToString("\n") { "- " + it.trim().trimStart('•', '-', ' ').take(340) }
    private fun sayilar(m: String) = Regex("\\d+(?:[.,]\\d+)*").findAll(m).map { it.value.replace(',', '.') }.toSet()
    private val YAZIYLA = Regex("(?iu)(?<!\\p{L})(?:iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin|milyon|milyar)(?!\\p{L})")
    private val CEVAPSIZ = Regex("(?iu)^YOK(?!\\p{L})|(?<!\\p{L})YOK\\.?$|(?:bilgi|cevap|cevabı|yanıt)\\p{L}* (?:yok|bulunm|veril?m[ei]|yer alm)|belirtilm[ei]|verilmemiş|bahsedilm[ei]|cümlelerde .{0,60}(?:yok|geçm[ei]|bulunm)")
    /** Beynin yazdığından gösterilecek olan; dayanağı yoksa null. */
    fun denet(y0: String?, soru: String, l: List<String>): String? { val y = (y0 ?: return null).replace(Regex("\\s+"), " ").trim().trim('«', '»', '"'); if (y.length < 8 || CEVAPSIZ.containsMatchIn(y)) return null
        val kaynak = l.joinToString(" "); val s = sayilar("$kaynak $soru"); val k = Komut.duz("$kaynak $soru").split(Regex("[^a-z0-9]+")).toSet()
        val c = y.split(Regex("(?<=[.!?])\\s+(?=[\\p{Lu}\\d])")).filter { x -> !x.endsWith("...") && !x.endsWith("…") && sayilar(x).all { it in s } && YAZIYLA.findAll(x).all { Komut.duz(it.value) in k || it.value.lowercase() == "iki" } }.take(3); if (c.isEmpty() || c[0] != y.split(Regex("(?<=[.!?])\\s+(?=[\\p{Lu}\\d])"))[0]) return null
        val o = c.joinToString(" "); return if (o.length > 420) o.take(420).substringBeforeLast(' ') + "…" else o }
}
