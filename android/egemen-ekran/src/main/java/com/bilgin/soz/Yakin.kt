package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/** «Kardeşim», «annem», «patron»: rehberde bu adla kayıtlı değilse kim olduğu bir kez sorulur, telefonda saklanır. */
object Yakin {
    private val ADLAR = listOf("kardeşim", "annem", "babam", "eşim", "karım", "kocam", "oğlum", "kızım", "abim", "ağabeyim", "ablam", "amcam", "dayım", "teyzem", "halam", "yengem", "eniştem", "dedem", "ninem", "babaannem", "anneannem",
        "kuzenim", "yeğenim", "kayınpederim", "kayınvalidem", "kayınbiraderim", "baldızım", "damadım", "gelinim", "patronum", "ustam", "ortağım", "muhasebecim", "doktorum", "avukatım", "komşum", "patron", "usta", "muhasebeci")
    private val SADE = ADLAR.associateBy { Komut.duz(it) }
    /** «kardeşimi», «annemin», «babama» → «kardeşim», «annem», «babam»; yakınlık sözü değilse null. */
    fun bul(s: String): String? { val d = Komut.duz(s).replace(Regex("['’].*$"), "").replace(Regex("^(?:benim|bizim) "), "").trim(); return SADE[d] ?: SADE[d.replace(Regex("(?:n?[iu]n|y?[iu]|y?[ae]|[dt][ae]n?|yl[ae]|l[ae])$"), "")] }
    /** Sorulacak söz: «Kardeşiniz rehberde hangi adla kayıtlı?» */
    fun soru(y: String): String { val k = if (y.endsWith("m")) y.dropLast(1) else y; val siz = if (!y.endsWith("m")) y else if (k.last() in "ıiuü") k + "niz".let { n -> if (k.last() in "ıu") if (k.last() == 'u') "nuz" else "nız" else if (k.last() == 'ü') "nüz" else n } else k + if (k.last() == 'a') "nız" else "niz"
        return ZamanSoz.buyut(siz) + " rehberde hangi adla kayıtlı?" }
    private val DEGIS = Regex("^(?:benim )?(\\p{L}{3,16}?)(?:['’]?(?:y?[iu]|n[iu]))? (?:kim oldugunu |kaydini )?(?:degistir|unut|duzelt)(?:ir misin|ur musun|sene|iver)?$")
    /** «kardeşimi değiştir»: saklanan unutulur, bir dahaki sefere yeniden sorulur. */
    fun degis(m: String): String? = DEGIS.find(Komut.duz(m).replace(Regex("[.!?]"), "").trim())?.let { bul(it.groupValues[1]) }
}
