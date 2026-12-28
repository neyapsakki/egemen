package com.bilgin.soz

/** 1.0.39 — «Bunu İngilizceye çevir», «Almancada teşekkür ederim nasıl denir», «ekranı Türkçeye çevir». */
object Cevir {
    /** [dil] iki harfli kod; [metin] boşsa seçili ya da ekrandaki yazı çevrilir. */
    data class Sey(val dil: String, val metin: String)
    val DIL = linkedMapOf("en" to "İngilizce", "de" to "Almanca", "ar" to "Arapça", "ru" to "Rusça", "fr" to "Fransızca", "es" to "İspanyolca", "it" to "İtalyanca", "fa" to "Farsça", "nl" to "Hollandaca", "bg" to "Bulgarca", "el" to "Yunanca", "ro" to "Romence", "uk" to "Ukraynaca", "ka" to "Gürcüce", "pt" to "Portekizce", "pl" to "Lehçe", "zh" to "Çince", "ja" to "Japonca", "ko" to "Korece", "tr" to "Türkçe")
    private fun kod(ad: String) = DIL.entries.firstOrNull { Isler.sade(it.value) == Isler.sade(ad) }?.key
    private val D = "(" + DIL.values.joinToString("|") + ")"; private const val C = "(?:çevir(?:ir misin(?:iz)?|sene|iver|in|iniz)?|tercüme et(?:er misin)?)"; private const val SON = "[.!?\\s]*$"
    private val BUNU = "(?:bunu|şunu|burayı|ekranı|ekrandaki(?:ni|leri)?|(?:bu|şu|ekrandaki|seçili|seçtiğim) (?:yazı|sayfa|mesaj|ekran|metn|cümle|haber|ileti)[yn]?[ıiuü]?)"
    fun coz(ham0: String): Sey? { val ham = ham0.trim(); fun a(k: String) = rx(k, true).find(ham)
        a("^$BUNU?\\s*${D}(?:'?y[ea]|'?[ea])?\\s+$C$SON")?.let { return Sey(kod(it[1]!!) ?: return null, "") }
        a("^$C\\s+$BUNU\\s+${D}(?:'?y[ea])?$SON")?.let { return Sey(kod(it[1]!!) ?: return null, "") }
        a("^(?:(?:bunu|şunu)\\s+)?${D}(?:'?y[ea])?\\s+$C\\s*[:,;]?\\s+(.{2,})$")?.let { return sey(it[1]!!, it[2]!!) }
        a("^${D}(?:'?(?:de|da|si|sinde))?\\s+(.{2,}?)\\s+(?:nasıl (?:denir|deniyor|derim|dersin|söylenir|söylerim|yazılır)|ne demek(?:tir)?|ne denir)$SON")?.let { return sey(it[1]!!, it[2]!!) }
        a("^(.{2,}?)\\s+${D}(?:'?(?:de|da|si|sinde))?\\s+(?:nasıl (?:denir|deniyor|derim|dersin|söylenir|söylerim|yazılır)|ne demek(?:tir)?|ne(?:dir)?|ne denir)$SON")?.let { return sey(it[2]!!, it[1]!!) }
        a("^(.{2,}?)[,:]?\\s+(?:(?:bunu|şunu|cümlesini|sözünü|yazısını|kelimesini)\\s+)?${D}(?:'?y[ea])\\s+$C$SON")?.let { return sey(it[2]!!, it[1]!!) }
        return null }
    private fun sey(d: String, m: String): Sey? { val t = m.trim().trim('«', '»', '"', '“', '”', '\'', ':', ',').trim(); val k = kod(d) ?: return null; return if (t.isEmpty()) null else Sey(k, if (rx("^$BUNU$", true).find(t) != null) "" else t.replaceFirstChar { if (it == 'i') "İ" else it.uppercase() }) }
    private val TARA = Regex("^(?:(?:bana|bir|bi|bu|su|sunu|bunu) )*(?:k[aâ]g[iı][dt]|belge|evrak|fis|fatura|dokuman|sozlesme|sayfa)\\w*(?: \\w+)? (?:tara$|tarat|taray|tarar|taramak|tarayip)")
    fun taraMi(sade: String) = TARA.containsMatchIn(sade)
}
