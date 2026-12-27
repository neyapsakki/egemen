package com.bilgin.soz

/** 1.0.42 — Hazır kuralların tanımadığı söz bir bilgi sorusu mu: «hamur neden ekşir». Öyleyse internette araştırılır. Egemen'e ya da kullanıcının kendine dair sözler («sence», «nasılsın», «bana ne önerirsin») soru sayılmaz. */
object BilgiSorusu {
    private val SORU = Regex("(?iu)(?<!\\p{L})(?:ne|nedir|neresi|neresidir|nerede|nerededir|nereden|nasıl|neden|niye|niçin|kaç|kaçtır|kim|kimdir|kimin|hangi|hangisi|hangisidir|m[ıiuü]|m[ıiuü]d[ıiuü]r)(?!\\p{L})")
    private val KISISEL = Regex("(?iu)(?<!\\p{L})(?:sen|sence|seni|senin|sana|ben|bence|benim|beni|bana|bende|biz|bizim|bize|nasılsın|naber|m[ıiuü]s[ıiuü]n|m[ıiuü]s[ıiuü]n[ıiuü]z|m[ıiuü]y[ıiuü]m|m[ıiuü]y[ıiuü]z|burada|buna|bunu|bunun|bu|şu|şunu|orada|hatırlat\\p{L}*|notum\\p{L}*|notlar\\p{L}*)(?!\\p{L})")
    fun ayikla(m: String): String? { val s = m.trim().trimEnd('.', '?', '!', ' '); val k = s.split(Regex("\\s+")); return if (k.size in 2..14 && SORU.containsMatchIn(s) && !KISISEL.containsMatchIn(s)) s else null }
}
