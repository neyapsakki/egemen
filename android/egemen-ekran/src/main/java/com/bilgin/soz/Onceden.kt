package com.bilgin.soz

/** 1.0.47 — «Yarın ikide toplantı var, on beş dakika önce hatırlat» → 13:45, yazısında asıl saat de durur. Android'e bağımlı değildir. */
object Onceden {
    private fun r(s: String) = Regex("(?iu)$s")
    private val SOZ = r("^(.{3,80}?)[,.]?\\s+(?:bana\\s+|beni\\s+|bundan\\s+|ondan\\s+)*((?:yarım|bir buçuk|iki buçuk|çeyrek|\\d{1,3}|(?:on|yirmi|otuz|kırk|elli)(?:\\s+(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))?|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))\\s+(dakika|dk|saat|gün|hafta)\\s+(?:önce|öncesinde|öncesinden|önceden|erken)(?:\\s+(?:de|da|bana|beni|bir|lütfen))*\\s+(hatırlat|haber ver|uyar|uyandır|bildir|alarm kur|alarm çal)(?:ır mısın|ir misin|sana|)[\\s.!]*$")
    private val KI = r("(?<=\\p{L}|\\d)(?:['’]?)([dt][ea])ki(?=\\s)"); private val SON = r("(?:\\s+(?:var|olacak|başlıyor|başlayacak|için|kalkıyor|kalkacak)|(?<=\\p{L}{3})(?:['’]?n?[dt][ae]n))$")
    private val GUN_SOR = r("^(?:bugünden )?(\\p{L}+(?: \\p{L}+)?|\\d{1,4}) (gün|hafta) (sonra|önce)(?:si|sı)? (?:günlerden ne|hangi gün|hangi güne geliyor|ayın kaçı|ne gün|hangi tarih|tarih ne|günlerden neydi|hangi gündü|ayın kaçıydı)[\\s?.!]*$")
    /** «İki hafta sonra hangi gün» */
    fun gunSor(m: String, simdi: An): Is? { val g = GUN_SOR.find(m.trim())?.groupValues ?: return null; val n = (TarihSoz.sayi(g[1]) ?: return null) * (if (g[2].lowercase() == "hafta") 7 else 1); return Is.Cevap(Isler.uzunGun(simdi.gun + (if (g[3].lowercase() == "sonra") n else -n)) + ".") }
    private val ETKINLIK = r("(?<!\\p{L})(?:toplantı|randevu|görüşme|buluşma|muayene|dişçi|doktor|nişan|düğün|maç|konser|sinema|tiyatro|davet|misafir|veli|kuaför|berber)"); private val AKSAMLIK = r("(?<!\\p{L})(?:düğün|nişan|maç|konser|sinema|tiyatro|davet|misafir|buluşma)"); private val DILIM = r("(?<!\\p{L})(?:sabah|akşam|gece|öğle|ikindi|şafak|uyandır|alarm)|(?<!\\d)0\\d(?!\\d)|\\d[:.]\\d\\d")
    /** «Yarın beşte toplantı» sabahın beşi değildir. Vakti söylenmeyen etkinlikte 5 ve 6 (düğün, maç gibi akşam işinde 7 de) öğleden sonraya alınır. */
    fun gunduz(l: List<ZamanSoz.Hatirlatma>, soz: String): List<ZamanSoz.Hatirlatma> { if (DILIM.containsMatchIn(soz) || !ETKINLIK.containsMatchIn(soz)) return l; val son = if (AKSAMLIK.containsMatchIn(soz)) 7 else 6
        return l.map { h -> val z = h.zaman; if (z != null && h.tekrar == null && z.dk / 60 in 5..son) h.copy(zaman = An(z.gun, z.dk + 720)) else h } }
    private val YAZILI = Regex(" \\((?:(\\d\\d)\\.(\\d\\d) )?(\\d\\d:\\d\\d)\\)$")
    /** Önceden çalan hatırlatmanın asıl işi başka saate alınınca haber de aynı arayla kayar. Null: önceden kurulmuş değil. */
    fun kaydir(metin: String, calma: An, zaman: String, simdi: An): Pair<An, String>? { val g = YAZILI.find(metin) ?: return null; val sa = g.groupValues[3].split(":").let { it[0].toInt() * 60 + it[1].toInt() }; var asil = An(calma.gun, sa); if (g.groupValues[1].isNotEmpty()) { var k = 0; while (asil.toString().substring(5, 10) != g.groupValues[2] + "-" + g.groupValues[1] && k++ < 60) asil = An(asil.gun + 1, sa) } else if (sa < calma.dk) asil = An(calma.gun + 1, sa)
        val y = Gundelik.yeniZaman(asil, zaman, simdi) ?: return null; val t = An.ms(y.ms() - (asil.ms() - calma.ms())); return t to metin.substring(0, g.range.first) + " (" + (if (g.groupValues[1].isNotEmpty()) y.toString().let { it.substring(8, 10) + "." + it.substring(5, 7) + " " } else "") + y.saatYazi + ")" }
    private val AD_AL = r("^(.{3,40}?)(?:['’]?[yn]?[ıiuü])\\s+(.{2,30}?)\\s+(?:al|ertele|kaydır|taşı|çek|ötele)(?:ır mısın|ir misin|r mısın|sana|)[\\s.!]*$"); private val AD_SIL = r("^(.{3,40}?)(?:['’]?[yn]?[ıiuü])\\s+(?:iptal et|iptal|unut gitsin|boş ver)[\\s.!]*$|^(.{3,40}?)\\s+(?:iptal oldu|iptal edildi|iptal)[\\s.!]*$")
    /** «Toplantıyı yarına al», «Dişçiyi iptal et»: içinde «hatırlatma» geçmez; ancak o adla kurulu hatırlatma varsa kullanılır. */
    fun adla(m: String): Is? { AD_SIL.find(m)?.let { return Is.Sil((it.groupValues[1] + it.groupValues[2]).trim()) }; val g = AD_AL.find(m)?.groupValues ?: return null; return Gundelik.tasi("${g[1]} hatırlatmasını ${g[2]} al") }
    fun mi(m: String) = SOZ.containsMatchIn(m)
    fun coz(m: String, simdi: An): Is? { val g = SOZ.find(m.trim())?.groupValues ?: return null; val dk = sure(g[2], g[3]) ?: return null
        var t = KI.replace(g[1].trim(), "$1").replace(r("yarınki(?=\\s)"), "yarın").replace(r("bugünkü(?=\\s)"), "bugün").replace(r("günkü(?=\\s)"), "günü"); t = SON.replace(t, "").trim(); if (t.isEmpty()) return null
        val k = Isler.coz("$t hatırlat", simdi); if (k is Is.NeZaman) return Is.NeZaman(m, ad(k.metin)); if (k !is Is.Kur || k.l.size != 1) return null; val h = k.l[0]; val z = h.zaman ?: return null; if (h.tekrar != null) return null
        val y = An.ms(z.ms() - dk * 60000L); if (y.ms() <= simdi.ms()) return Is.Cevap("${ad(h.metin)} ${z.saatYazi}'de; ${g[2].lowercase()} ${g[3]} öncesi geçti.".replace(Regex("(\\d\\d:\\d\\d)'de")) { Isler.saatEki(it.groupValues[1]) })
        val uzak = g[3] == "gün" || g[3] == "hafta"; return Is.Kur(listOf(h.copy(zaman = y, metin = "${ad(h.metin)} (${if (uzak) z.toString().substring(8, 10) + "." + z.toString().substring(5, 7) + " " else ""}${z.saatYazi})", alarm = h.alarm || g[4].lowercase().let { it.startsWith("uyan") || it.startsWith("alarm") })), k.suphe) }
    private fun ad(x: String) = ZamanSoz.buyut(r("(?<=\\p{L}{4})(?:s[ıiuü]n[ıiuü]|y[ıiuü])$").replace(x.trim()) { if (it.value.length == 4) it.value.take(2) else "" })
    private fun sure(n: String, b: String): Int? { val k = when (b.lowercase()) { "saat" -> 60; "gün" -> 1440; "hafta" -> 10080; else -> 1 }; return when (n.lowercase()) { "yarım" -> k / 2; "çeyrek" -> k / 4; "bir buçuk" -> k * 3 / 2; "iki buçuk" -> k * 5 / 2; else -> TarihSoz.sayi(n)?.let { it * k } } }
}
