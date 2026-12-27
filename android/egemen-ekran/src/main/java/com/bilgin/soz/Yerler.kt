package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/** Sözün içindeki yer adı. 1.0.44: iller ve bilinen yerler eki ne olursa olsun tanınır; «İzmir için», «Dalaman hava durumu» da olur. Android'e bağımlı değildir. */
object Yerler {
    private val EK = Regex("^(.{3,30}?)(?:n?[dt][ae]|n[iu]n|[iu]n)?$")
    /** Bilinen sözler çıkınca kalan bir iki sözcük yer adı mı? Boş: yer söylenmemiş; null: tanınmayan başka söz var. */
    fun ayikla(m0: String, kalan0: String): String? { val kalan = kalan0.replace(Regex("(?<= )(?:da|de|ta|te|nin|in|un|nun)(?= |$)"), "").replace(Regex("\\s+"), " ").trim(); if (kalan.isEmpty()) return ""; bilinen(m0)?.let { return it }; if (kalan.split(' ').size > 2) return null
        val g = EK.find(kalan)?.groupValues?.get(1) ?: return null; val w = m0.split(Regex("\\s+")); val i = w.indexOfFirst { duz(it).startsWith(g.split(' ')[0]) }; if (i < 0) return null; val ham = w.subList(i, minOf(w.size, i + g.split(' ').size)).joinToString(" "); if (g.length == kalan.length && !ham[0].isUpperCase() && !ham.contains('\'') && !ham.contains('’')) return null
        return ZamanSoz.buyut(ham.substringBefore('\'').substringBefore('’').take(maxOf(g.length, 3))) }

    private val AD = ("Adana,Adıyaman,Afyonkarahisar,Afyon,Ağrı,Aksaray,Amasya,Ankara,Antalya,Ardahan,Artvin,Aydın,Balıkesir,Bartın,Batman,Bayburt,Bilecik,Bingöl,Bitlis,Bolu,Burdur,Bursa,Çanakkale,Çankırı,Çorum,Denizli,Diyarbakır,Düzce,Edirne,Elazığ,Erzincan,Erzurum,Eskişehir,Gaziantep,Antep,Giresun,Gümüşhane,Hakkari,Hatay,Iğdır,Isparta,İstanbul,İzmir,Kahramanmaraş,Maraş,Karabük,Karaman,Kars,Kastamonu,Kayseri,Kırıkkale,Kırklareli,Kırşehir,Kilis,Kocaeli,İzmit,Konya,Kütahya,Malatya,Manisa,Mardin,Mersin,Muğla,Muş,Nevşehir,Niğde,Ordu,Osmaniye,Rize,Sakarya,Adapazarı,Samsun,Siirt,Sinop,Sivas,Şanlıurfa,Urfa,Şırnak,Tekirdağ,Tokat,Trabzon,Tunceli,Uşak,Van,Yalova,Yozgat,Zonguldak," +
        "Alanya,Bodrum,Marmaris,Fethiye,Kuşadası,Çeşme,Didim,Dalaman,Datça,Kaş,Kemer,Manavgat,Bandırma,Edremit,Ayvalık,İskenderun,Tarsus,Gebze,İnegöl,Çorlu,Kadıköy,Beşiktaş,Üsküdar,Taksim,Pendik,Kartal,Esenyurt,Çankaya,Keçiören,Pursaklar,Polatlı,Karşıyaka,Bornova,Akhisar,Ereğli,Safranbolu,Ürgüp,Girne,Lefkoşa,Londra,Paris,Berlin,Roma,Moskova,Bakü,Tokyo,Dubai,Mekke,Medine,Amsterdam,Viyana,Atina,Sofya,Tiflis,New York,Almanya,Hollanda").split(',')
    private val BIL = AD.associateBy { duz(it) }; private val YERSOZ = BIL.keys.sortedByDescending { it.length }.joinToString("|"); private val BILEK = Regex("(?<!\\p{L})(?!musun|musum)($YERSOZ)(?:['’]?(?:n?y?[ae]|n?[dt][ae](?:n|ki|yim|yiz)?|n?[iu]n|deki|daki))?(?![\\p{L}'’])")
    private val DUR = Regex("^(?:bugun\\w*|yarin\\w*|dun\\w*|obur|hafta\\w*|gun\\w*|ay\\w*|aksam\\w*|sabah\\w*|gece\\w*|ogle\\w*|pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar|ocak|subat|mart\\w*|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik|su|bu|o|an|anda|simdi\\w*|hava\\w*|bana|benim|bizim|disari\\w*|iceri\\w*|burada|bura|orada|ora|sehrim\\w*|semt\\w*|yer\\w*|oldugum|evde|ev|lutfen|peki|egemen|tamam|merhaba|google|siri|alexa|olly|hey|guncel\\w*|mevcut|genel|detayli|kac|en|nasil\\w*|yagmur\\w*|kar|sicaklik|derece|semsiye|mont|ne|sen|acaba|telefon\\w*|gelecek|onumuzdeki|sonra\\w*|once\\w*|toplam|ortalama|piknik|yuruyus|onun|bunun|icin|saat\\w*|hafta|sonu|is|iste|okul\\w*|deniz\\w*|gunluk|haftalik|tatil\\w*|yolculuk|spor|kosu|bahce\\w*)$")
    /** İl ya da bilinen yer; yoksa null. Birkaçı geçiyorsa «-da/-de» alan, yoksa sonuncusu. */
    fun bilinen(m: String): String? { val l = BILEK.findAll(duz(m)).toList(); if (l.isEmpty()) return null; val x = l.lastOrNull { Regex("[dt][ae]$").containsMatchIn(it.value) && it.value != it.groupValues[1] } ?: l.last(); return BIL[x.groupValues[1]] }
    /** Hava sorusundaki yer; bulunamazsa null (kayıtlı şehir kullanılır). */
    fun bul(m: String): String? { bilinen(m)?.let { return it }; val w = m.split(Regex("\\s+")).map { it.trim('.', ',', '?', '!', ':', '"', '«', '»') }.filter { it.isNotEmpty() }; fun ok(x: String) = x.length >= 3 && !DUR.matches(duz(x)) && x.all { it.isLetter() || it == '-' }
        for (x in w.reversed()) { val k = x.indexOfFirst { it == '\'' || it == '’' }; if (k > 2 && Regex("^(?:n?[dt][ae]\\w*|n?[iu]n|n?y?[ae])$").matches(duz(x.substring(k + 1))) && ok(x.substring(0, k))) return ZamanSoz.buyut(x.substring(0, k)) }
        for ((i, x) in w.withIndex()) { if (!x[0].isUpperCase()) continue; val y = w.getOrNull(i + 1)?.let { duz(it) } ?: ""; if (ok(x) && y in listOf("da", "de", "ta", "te", "icin", "hava", "havasi", "merkez", "merkezde")) return x; if (x.length >= 5 && Regex("[dt][ae]$").containsMatchIn(duz(x)) && ok(x) && ok(x.dropLast(2))) return x.dropLast(2) }
        return null }
}
