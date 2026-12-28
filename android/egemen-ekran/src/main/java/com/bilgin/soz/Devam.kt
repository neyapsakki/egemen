package com.bilgin.soz

/**
 * 1.0.43 — Az önce yapılan işi sürdüren eksik söz: «yarın 9'a alarm kur» → «8 yap»; «süt ekle» → «peynir de»; «hava nasıl» → «peki yarın?».
 * Yalnız iki dakika içinde ve yalnız açık kalıplarda çalışır; uymayan söz olduğu gibi kendi yolundan sürer. Android'e bağımlı değildir.
 */
object Devam {
    const val SURE = 120_000L
    private fun r(s: String) = Regex(s)
    private const val YAP = "(?:yap|olsun|al|cek|ayarla|degistir|kaydir|ertele)(?:sana|sene|iver|alim|elim|(?:[aei]?r|ir) m[iu]s[iu]n)?"
    private val ZAMAN = r("^(?:(?:yok|hayir|pardon|yanlis|onu|bunu|sunu|saatini|saati|hatirlatmayi|alarmi|peki|aslinda) )*(.{1,40}?) $YAP$"); private val ZAMAN2 = r("^(?:yok|hayir|pardon|yanlis) (.{1,30})$")
    private const val EKLI = "(?:['’]?(?:y?[ae]|[dt][ae]))?"
    /** Sözün hepsi zaman sözü olmalı; içinde başka tek sözcük varsa («sabah sekizde kahve yap», «yarın hava nasıl olacak») sürdürme sayılmaz. */
    private val VAKIT = r("^(?:(?:saat|\\d{1,2}(?:[:.]\\d\\d)?$EKLI|(?:bir|iki|uc|dort|dord|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli)$EKLI|bucuk\\w*|bucug[au]|yarim|ceyrek|sabah(?:a|leyin)?|ogle(?:n|ye|den)?|aksam(?:a)?|gece(?:ye)?|yarina?|bugune?|obur gune?|(?:pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar)(?:ye|ya|a)?|gunu(?:ne)?|haftaya|saat|dakika|dk|gun|hafta|sonra(?:ya)?|once(?:ye|sine)?|ileri(?:ye)?|geri(?:ye)?|daha|erken|gec)(?: |$))+$")
    private val DE1 = rx("^(?:(?:bir de|ha bir de|bir de şey)[\\s,]+)(.{2,60}?)(?:\\s+(?:da|de))?(?:\\s+(?:ekle|yaz|koy|al)\\S*)?[.!]*$", true); private val DE2 = rx("^(.{2,60}?)\\s+(?:da|de)(?:\\s+(?:ekle|yaz|koy|al)\\S*)?[.!]*$", true)
    private val FIIL = r("\\b(?:hatirlat\\w*|ara|ac|kapat|kur|gonder\\w*|yolla\\w*|sil|cal|goster\\w*|bul|git|oku|soyle\\w*|nasil|kac\\w*|ne|nerede|neden|kim|m[iu]\\w*|var|yok|olur|olsun|tamam|iyi|guzel|sen|ben|o|bu|su|onu|bunu|bana|lutfen|ver|ve|hepsi\\w*)\\b|(?:yor\\w*|y[iu]m|d[iu]m|c[ae][kg]\\w*|miyor\\w*)$")
    private val GUN = r("^(?:peki |ya |e )*(bugun|yarin|obur gun|hafta sonu|bu hafta|pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar)(?: gunu)?(?: (?:nasil|nasildi|ne olacak|kacta|peki|icin|olacak))*$"); private val YER = rx("^(?:peki |ya |e )*(\\p{L}{3,20}?)(?:['’](?:da|de|ta|te)|(?:da|de|ta|te)(?=\\s+(?:nasıl|kaçta|peki)))(?:\\s+(?:nasıl|kaçta|ne kadar|peki))*\\s*[?.!]*$", true)
    private val PARA = r("^(?:peki |ya )*(dolar|euro|avro|sterlin|frank|riyal|ruble|yen|manat|leva)(?: (?:ne kadar|kac\\w*|nedir|ne|lira|tl))*$"); private val TEKRAR = r("^(?:(?:biraz|bir|bi|birazcik|az) )?(?:daha)(?: (?:kis|ac|gec|yap|fazla)\\w*)?$|^yine$|^bir daha(?: \\w+)?$")
    private val SURE_DEGIS = r("^(?:yok |onu |pardon )?(.{1,20}? (?:dakika|saniye|saat|dk|sn)\\w*) $YAP$")
    /** [son]: az önce yapılan iş. Dönen: yapılacak yeni iş; null ise söz sürdürme değildir. */
    fun coz(son: Is, m0: String, simdi: An): Is? { val m = m0.trim(); val s = Isler.sade(m).replace("peki ", "").let { if (Komutsuz.containsMatchIn(it)) return null else it }; if (s.isEmpty() || s.split(' ').size > 7) return null
        when (son) {
            is Is.Kur -> { val h = son.l.singleOrNull() ?: return null; val x = ZAMAN.find(s)?.groupValues?.get(1) ?: ZAMAN2.find(s)?.groupValues?.get(1) ?: return null; if (!VAKIT.matches(x)) return null
                val z = zamanSoz(x); return if (h.zaman == null || Gundelik.yeniZaman(h.zaman, z, simdi) == null) null else Is.Tasi(h.metin, z) }
            is Is.Sayac -> SURE_DEGIS.find(s)?.let { g -> (Isler.coz(g.groupValues[1] + " sayaç kur", simdi) as? Is.Sayac)?.let { return it } }
            is Is.NotaEkle, is Is.ListeAc -> { val ad = if (son is Is.NotaEkle) son.ad else (son as Is.ListeAc).ad; val g = DE1.find(m) ?: DE2.find(m) ?: return null; val x = g[1]!!.trim().trim(','); if (x.split(' ').size > 5 || FIIL.containsMatchIn(Isler.sade(x))) return null; return Is.NotaEkle(ad, ZamanSoz.buyut(x)) }
            is Is.Hava -> { GUN.find(s)?.let { g -> return Gundelik.hava("${g.groupValues[1]} hava nasıl", g.groupValues[1] + " hava nasil", simdi)?.copy(yer = son.yer, yagis = son.yagis) }; yer(m, s)?.let { return son.copy(yer = it) } }
            is Is.Namaz -> { GUN.find(s)?.let { g -> val n = when (g.groupValues[1]) { "bugun" -> 0; "yarin" -> 1; "obur gun" -> 2; else -> return null }; return son.copy(gun = n) }; yer(m, s)?.let { return son.copy(yer = it) } }
            is Is.Deprem -> yer(m, s)?.let { return Is.Deprem(it, false) }
            is Is.Doviz -> PARA.find(s)?.let { g -> return Gundelik.doviz(son.miktar.stripTrailingZeros().toPlainString() + " " + g.groupValues[1] + " kac lira") }
            is Is.Ses -> if (son.yon in listOf(-1, 1) && TEKRAR.matches(s)) return son
            is Is.Medya -> if (son.ne in listOf("sonraki", "onceki") && TEKRAR.matches(s)) return son
            else -> {}
        }
        return null }
    private val Komutsuz = r("^(?:evet|hayir|tamam|sagol|tesekkur\\w*|dur|iptal|vazgec\\w*)$")
    private val SAAT = listOf("bir" to 1, "iki" to 2, "uc" to 3, "dor[td]" to 4, "bes" to 5, "alti" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9, "on bir" to 11, "on iki" to 12, "on" to 10).sortedByDescending { it.first.length }.map { (a, n) -> r("(?:^|(?<= ))$a(?:['’]?(?:y?[ae]|[dt][ae]))?$") to n }
    private val HARF = listOf("yarina?" to "yarın", "bugune?" to "bugün", "obur gune?" to "öbür gün", "ogle(?:n|ye|ne)?" to "öğle", "aksama?" to "akşam", "sabaha?" to "sabah", "geceye?" to "gece", "saliya?" to "salı", "carsambaya?" to "çarşamba", "persembeye?" to "perşembe", "cumaya" to "cuma", "cumartesiye" to "cumartesi", "pazartesiye" to "pazartesi", "pazara" to "pazar", "bucuk(?:ta|a)?" to "buçukta", "bucuga" to "buçukta", "ceyrek" to "çeyrek", "yarim" to "yarım", "uc" to "üç", "dort" to "dört", "bes" to "beş", "alti" to "altı", "kirk" to "kırk").map { (a, b) -> r("(?:^|(?<= ))$a(?= |$)") to b }
    /** Sonda yalın duran saat sözü «8'de» olur; harfleri düşmüş sözler yerine konur. */
    private fun zamanSoz(x0: String): String { var x = x0.replace(r("(?:^|(?<= ))(\\d{1,2}(?:[:.]\\d\\d)?)(?:['’]?(?:y?[ae]|[dt][ae]))?$"), "$1'de"); SAAT.firstOrNull { it.first.containsMatchIn(x) }?.let { (a, n) -> x = a.replace(x, "$n'de") }; for ((a, b) in HARF) x = a.replace(x, b); return x }
    private fun yer(m: String, s: String): String? { val g = YER.find(m) ?: return null; val x = g[1]!!; return if (x.length < 3 || r("^(?:bura|ora|sura|nere|bun|on|sen|ben|ev|is|o|bu)$").matches(com.bilgin.egemen.ekran.Komut.duz(x)) || s.split(' ').size > 4) null else ZamanSoz.buyut(x) }
}
