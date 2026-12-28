package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/** Bir solukta söylenen iki üç işi ayırır: «yumurta kaynıyor yedi dakika tut, ekmek de bitmiş yaz onu». Yalnız aday çıkarır; her parça ayrı ayrı anlaşılmıyorsa çağıran bölmez. */
object Bol {
    /** [acik]: araya «bir de», «sonra» gibi açık bir bağ girmiş (virgül tek başına zayıf işarettir). */
    class Parca(val l: List<String>, val acik: Boolean)
    private val BAG = rx("\\s*[,.;]?\\s+(?:ve\\s+)?(?:bir de|ayrıca|sonra da|ondan sonra|sonra|ardından|hem de|bitince de)\\s+", true); private val VE = rx("\\s+ve\\s+", true); private val VIRGUL = rx("\\s*[,.;]\\s+", true)
    private val BITIK = Regex("^(?:(?:ac|kapat|yaz|ekle|ara|sil|kur|tut|durdur|dursun|soyle|hatirlat|isle|bak|kis|yukselt|cal|bul|goster|oku|koy|cikar|not|al|et|say|ver|baslat|uyandir|yolla|gonder|ilet|gir|gec|kes|sustur|unutma|unutturma|kaldir|iptal|hesapla|topla|de)(?:iver|uver|ir misin|ar misin|sana|sene|in|un)?|\\w+(?:yorum|yoruz|dim|tim|dum|tum|dik|tik|duk|tuk|mis|mus|cagim|cegim|acak|ecek|acagiz|ecegiz|meli\\w*|mali\\w*)|bitti|kalmadi|lazim|gerek|var|yok|nasil|kac|lira|et)$")
    private val ISARET = Regex("^(?:onu|bunu|sunu|bana|artik|gitsin|bi|bir|de|da|ne|olur|lutfen|hemen|simdi|yaz\\w*|ekle\\w*|sil\\w*|tut|kur|cikar\\w*|isle\\w*|kaydet\\w*|hatirlat\\w*|soyle\\w*|et|al|not|dus\\w*|bak\\w*|kaldir\\w*|unutturma|unutma|haber|ver)$")
    private fun iyi(l: List<String>) = l.size in 2..4 && l.all { p -> p.split(" ").size >= 2 && p.split(Regex("\\s+")).any { !ISARET.matches(duz(it)) } } && l.dropLast(1).all { p -> BITIK.matches(duz(p.split(Regex("\\s+")).last())) }
    private fun kes(m: String, r: Regex) = m.split(r).map { it.trim().trim(',', '.', ';', '!') .trim() }.filter { it.isNotEmpty() }
    private val DE = Regex("^((?:\\S+\\s+){1,3}?)d[ae]\\s+(?=\\S)")
    /** 1.0.52 — «Yarın dokuzda fırıncıyı ara ve listeye un ekle diye hatırlat»: hepsi tek hatırlatmanın sözüdür. Son parçada kendi zamanı yoksa bölünmez; eskiden listeye «Un hatırlat» yazılıyordu. */
    private val DIYE = trR("(?iu)(?<!\\p{L})diye\\s+(?:bana\\s+|beni\\s+)?(?:hatırlat\\p{L}*|uyar\\p{L}*|haber ver\\p{L}*|not (?:al|et|düş)\\p{L}*)(?:\\s+(?:mısın|misin|lütfen|olur mu))?[\\s.!?]*$")
    private val VAKTI = Regex("\\d|\\b(?:yarin|bugun|obur gun|haftaya|pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar|sabah|aksam|ogle\\w*|gece|sonra|birde|ikide|ucte|dortte|beste|altida|yedide|sekizde|dokuzda|onda|bucukta|ceyrekte)\\b")
    /** Parçalar yalnız «ve» ya da virgülle bağlıysa ve son parça «… diye hatırlat / not al» ise hepsi tek sözdür: «Selim'i ara ve ekmek al diye not al» kimseyi aramaz. */
    fun tekSoz(m: String, l: List<String>) = l.size > 1 && tekSoz(Parca(l, false)) && Regex("(?:\\sve|,)\\s+" + Regex.escape(duz(l.last())) + "[\\s.!?]*$").containsMatchIn(m.lowercase(java.util.Locale("tr")).let { x -> x.split(Regex("\\s+")).joinToString(" ") { w -> if (w.endsWith(",")) duz(w) + "," else duz(w) } })
    private fun tekSoz(p: Parca?) = p != null && DIYE.containsMatchIn(p.l.last()) && !VAKTI.containsMatchIn(duz(p.l.last())) && p.l.dropLast(1).none { DIYE.containsMatchIn(it) }
    fun coz(m: String): Parca? = coz0(m).let { if (tekSoz(it)) null else it }
    private fun coz0(m: String): Parca? { Duzelt.ikiSaat(m)?.let { return Parca(it, true) }; return ayir(m)?.let { Parca(Duzelt.gunTasi(it.l.map { p -> yalin(p) }), it.acik) } }
    private fun ayir(m: String): Parca? { val a = kes(m, BAG); if (a.size >= 2 && iyi(a)) { val b = a.flatMap { p -> kes(p, VIRGUL).let { if (it.size > 1 && iyi(it)) it else listOf(p) } }; return Parca(if (iyi(b)) b else a, true) }
        for (r in listOf(VE, VIRGUL)) { val b = kes(m, r); if (iyi(b)) return Parca(b, false) }; return null }
    /** «yarın da gelecek» → «yarın gelecek»: önceki işe bağlayan «da / de» düşer. */
    fun yalin(p: String) = DE.replace(p, "$1")
}
