package com.bilgin.tablo

/** 1.0.40 — Kurala göre renk: «500'den büyükse kırmızı» gibi. Excel'in koşullu biçimlendirmesiyle aynıdır, dosyada karşılıklı gider gelir. [tur]: >, <, =, aralik, icerir, ayni (iki kez geçen), dolu. */
data class RenkKural(val alan: Alan4, val tur: String, val v1: String = "", val v2: String = "", val renk: Int) {
    fun uyar(d: Deger, say: () -> Int): Boolean { val n = (d as? Deger.Sayi)?.v; val a = Bicim.sayiOku(v1.trim()) ?: Gun.oku(v1.trim())?.first; val b = Bicim.sayiOku(v2.trim()) ?: Gun.oku(v2.trim())?.first
        return when (tur) { ">" -> n != null && a != null && n > a; "<" -> n != null && a != null && n < a; "=" -> if (n != null && a != null) n == a else d is Deger.Yazi && sade(d.v) == sade(v1); "aralik" -> n != null && a != null && b != null && n >= minOf(a, b) && n <= maxOf(a, b)
            "icerir" -> v1.isNotBlank() && sade((d as? Deger.Yazi)?.v ?: return false).contains(sade(v1)); "ayni" -> d !is Deger.Bos && say() > 1; "dolu" -> d !is Deger.Bos; else -> false } }
    /** Kullanıcıya söylenişi. */
    fun yazi() = when (tur) { ">" -> "$v1 üstü"; "<" -> "$v1 altı"; "=" -> "$v1 olan"; "aralik" -> "$v1 ile $v2 arası"; "icerir" -> "«$v1» geçen"; "ayni" -> "iki kez geçen"; else -> "dolu olan" }
    companion object { fun sade(s: String) = com.bilgin.defter.Metin.sade(s).trim() }
}
