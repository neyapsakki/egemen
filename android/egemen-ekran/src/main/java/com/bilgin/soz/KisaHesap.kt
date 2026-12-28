package com.bilgin.soz

/** 1.0.50 — Küçük hesap sözleri: ayın kaç çektiği, iki saat ve iki tarih arası, alış satıştan kâr. */
object KisaHesap {
    private const val AYLAR = "ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık"; private val AD = listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
    private const val S = "(?:\\d[\\d.,]*|(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin|buçuk)(?: (?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin|buçuk)){0,6})"
    private fun r(s: String) = trR("(?iu)^$s[?.!\\s]*$")
    private val AY2 = r("($AYLAR) (?:ayı )?(?:kaç (?:çekiyor|çeker|gün|gün çekiyor|gün çeker|gün var))")
    private val SAATLER = r("(?:saat )?($S)(?:['’]?[dt][ae]n|['’]?y?l[ae]| ile)? (?:saat )?($S)(?:['’]?y?[ea])?(?: kadar)?(?: arası(?:nda)?)? kaç saat(?: (?:eder|var|sürer|yapar))?")
    private val TARIHLER = r("($S) ($AYLAR)(?:['’]?[dt][ae]n| ile|l[ae])? ($S) ($AYLAR)(?:['’]?y?[ea])?(?: kadar)?(?: arası(?:nda)?)? kaç gün(?: (?:var|eder|geçer))?"); private val TARIHLER2 = r("iki tarih arası kaç gün ($S) ($AYLAR) ($S) ($AYLAR)")
    private val KAR = r("($S) (?:lira )?alış ($S) (?:lira )?satış (?:kar|kâr)(?:ı|ım)?(?: yüzde)? (?:kaç|ne kadar|ne)|($S) (?:liraya|tl'ye) al(?:ıp|dım|dığımı) ($S) (?:liraya|tl'ye) sat(?:arsam|ınca|tım|sam|ıyorum) (?:kar|kâr)(?:ı|ım)?(?: yüzde)? (?:kaç|ne kadar|ne)(?: olur)?")
    private val BOL = r("(?:toplam )?($S) (?:lirayı|lira|tl['’]?yi|kiloyu|kilo|ekmeği|çuvalı|gramı) ($S|dörd|(?:[\\p{L}]+ ){1,3}dörd)['’]?(?:y?[ea])(?: eşit)? (?:böl|bölersek|bölünce|bölsem|bölersem)(?: (?:ne kadar|kaç|ne|kaç lira)(?: eder| olur| yapar)?)?")
    private fun sayi(s: String): Double? = SayiSoz.tek(Isler.sade(s))?.toDouble()
    private fun yaz(d: Double) = String.format(java.util.Locale("tr", "TR"), if (Math.abs(d - Math.rint(d)) < .005) "%,.0f" else "%,.2f", d).let { if (',' in it) it.trimEnd('0') else it }
    private fun saat(h: Double) = "%02d:%02d".format(java.util.Locale.ROOT, h.toInt() % 24, ((h - h.toInt()) * 60).toInt())
    private fun ay(s: String) = AD.indexOfFirst { ZamanSoz.kucuk(it) == ZamanSoz.kucuk(s) } + 1
    fun coz(m0: String, s: An): String? { val m = m0.trim(); val (y, a0, _) = An.tarih(s.gun)
        AY2.find(m)?.let { g -> val a = ay(g.groupValues[1]); return "${AD[a - 1]} $y, ${An.ayGun(y, a)} gün çekiyor." }; if (r("bu ay kaç (?:çekiyor|çeker|gün|gün çekiyor|gün var)").matches(m)) return "${AD[a0 - 1]} $y, ${An.ayGun(y, a0)} gün çekiyor."
        (TARIHLER.find(m) ?: TARIHLER2.find(m))?.let { g -> val d1 = sayi(g.groupValues[1])?.toInt() ?: return null; val d2 = sayi(g.groupValues[3])?.toInt() ?: return null; val a1 = ay(g.groupValues[2]); val a2 = ay(g.groupValues[4]); if (d1 !in 1..31 || d2 !in 1..31) return null; val b = An.gunNo(y, a1, d1); var c = An.gunNo(y, a2, d2); if (c < b) c = An.gunNo(y + 1, a2, d2); return "$d1 ${AD[a1 - 1]} ile $d2 ${AD[a2 - 1]} arası ${c - b} gün." }
        SAATLER.find(m)?.let { g -> val b = sayi(g.groupValues[1]) ?: return null; var c = sayi(g.groupValues[2]) ?: return null; if (b >= 24 || c > 24) return null; if (c <= b) c += if (b <= 12 && c < 12) 12.0 else 24.0; if (c <= b) c += 12.0; val f = c - b; val sa = f.toInt(); val dk = ((f - sa) * 60).toInt(); return "${saat(b)} ile ${saat(c)} arası " + listOf(if (sa > 0) "$sa saat" else "", if (dk > 0) "$dk dakika" else "").filter { it.isNotEmpty() }.joinToString(" ") + "." }
        BOL.find(m)?.let { g -> val b = sayi(g.groupValues[1]) ?: return null; val c = sayi(g.groupValues[2].replace(trR("(?iu)dörd$"), "dört")) ?: return null; return if (c <= 0) null else "${yaz(b)} ÷ ${yaz(c)} = ${yaz(b / c)}" }
        KAR.find(m)?.let { g -> val b = sayi(g.groupValues[1].ifEmpty { g.groupValues[3] }) ?: return null; val c = sayi(g.groupValues[2].ifEmpty { g.groupValues[4] }) ?: return null; if (b <= 0 || c <= 0) return null; val k = c - b; return if (k < 0) "Zarar ${yaz(-k)} lira, alışa göre yüzde ${yaz(-k * 100 / b)}." else "Kâr ${yaz(k)} lira: alışa göre yüzde ${yaz(k * 100 / b)}, satışa göre yüzde ${yaz(k * 100 / c)}." }
        return null }
}
