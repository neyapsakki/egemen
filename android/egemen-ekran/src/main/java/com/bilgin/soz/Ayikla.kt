package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * Komut söylemeden anlatılan sözden işleri çıkarır: «Usta Ali'ye 1500 lira verdim, haftaya salı tekrar gelecek, malzeme listesi de şöyle çimento, kum, demir»
 * → bir masraf, bir hatırlatma, bir liste. Yalnız öneri çıkarır; kullanıcı onaylamadan hiçbiri yazılmaz.
 */
object Ayikla {
    sealed class Oneri { data class Masraf(val kayit: String) : Oneri(); data class Hatirlat(val l: List<ZamanSoz.Hatirlatma>, val metin: String) : Oneri(); data class Liste(val ad: String, val kalemler: List<String>) : Oneri() }
    private val ODEDI = Regex("(?iu)(?<!\\p{L})(?:verdim|verdik|ödedim|ödedik|aldım|aldık|harcadım|harcadık|yatırdım|yatırdık|tuttu|gitti|yaptım|yaptık|ödendi|verildi|doldurdum|doldurduk|çıktı)(?!\\p{L})")
    private val GELECEK = Regex("(?iu)\\p{L}{2,}(?:acak|ecek|acağız|eceğiz|acağım|eceğim|acaklar|ecekler|ıcam|icem|ıcaz|icez)(?!\\p{L})|(?<!\\p{L})(?:lazım|gerek|gerekiyor|var|teslim|randevu\\p{L}*|toplantı\\p{L}*|unutma\\p{L}*)(?!\\p{L})|\\p{L}{2,}(?:malı|meli)(?:yım|yiz|yız|yim)?(?!\\p{L})")
    private val LISTE = rx("^(?:(.{0,30}?)\\s+listesi|(alınacaklar|yapılacaklar|eksikler|malzemeler|siparişler))\\s*(?:de|da)?\\s*(?:şöyle|şu|şunlar|şu şekilde|bunlar)?\\s*[:,]?\\s*(.*)$", true)
    private val BAS = Regex("(?iu)^(?:ve|bir de|ayrıca|sonra|bu arada|şimdi|işte|neyse|yani|ha|de|da|bugün için|not)\\s+")
    private fun kir(s: String): String { var x = s.trim().trim(',', '.', ';', ':', ' '); while (true) { val y = BAS.replace(x, ""); if (y == x) return x; x = y } }

    fun coz(m0: String, simdi: An): List<Oneri> { val m = m0.trim(); val l = ArrayList<Oneri>()
        val p = m.split(Regex("(?<=\\D)[,;](?=\\s)|(?<=\\d)[,;](?=\\s)|(?<=[.!?])\\s+|\\s+(?:ve bir de|bir de|ayrıca|bu arada)\\s+")).map { kir(it) }.filter { it.isNotEmpty() }; var i = 0
        while (i < p.size) { val x = p[i]
            val g = LISTE.find(x); if (g != null) { val ham = arrayListOf<String>(); if (g[3]!!.isNotBlank()) ham.add(g[3]!!); var j = i + 1; while (j < p.size && !isMi(p[j], simdi) && LISTE.find(p[j]) == null && p[j].split(" ").size <= 5) ham.add(p[j++]); val k = ham.flatMap { com.bilgin.defter.Kalem.ayir(it) }.map { kir(it).trim() }.filter { it.isNotEmpty() }
                if (k.size >= 2 || k.size == 1 && g[1] != null) { l.add(Oneri.Liste(ZamanSoz.buyut((g[1]?.trim()?.replace(Regex("(?iu)^(?:bu|şu|bizim|benim)\\s+"), "")?.ifEmpty { null }?.let { "$it listesi" }) ?: g[2] ?: "Liste"), k.map { ZamanSoz.buyut(it) })); i = j; continue } }
            if (odemeMi(x)) { l.add(Oneri.Masraf(masraf(Anla.rakam(x)))); i++; continue }
            val h = hatirlat(x, simdi); if (h != null) l.add(h) else alinacak(x)?.let { l.add(it) }; i++ }
        return l }
    private val ALINACAK = Regex("(?iu)^(.{2,80}?)\\s+(?:alınacak|alacağım|alacağız|almam(?:ız)?\\s+(?:lazım|gerek|gerekiyor)|almalıyım|almalıyız|alınması\\s+(?:lazım|gerek))$")
    /** «Süt ve ekmek almam lazım»: zamanı yoksa alınacaklar listesidir. */
    private fun alinacak(x: String): Oneri.Liste? { val g = ALINACAK.find(x) ?: return null; val k = com.bilgin.defter.Kalem.ayir(g.groupValues[1]).map { kir(it) }.filter { it.isNotEmpty() && it.split(" ").size <= 4 }; return if (k.isEmpty() || Regex("(?iu)(?<!\\p{L})(?:randevu|izin|not|haber|bilgi|karar)(?!\\p{L})").containsMatchIn(x)) null else Oneri.Liste("Alınacaklar", k.map { ZamanSoz.buyut(it) }) }
    private val HATIRLAT_SON = Regex("(?iu)[\\s,]+(?:diye\\s+)?(?:bana\\s+)?hatırlat(?:ır mısın|sana|ıver)?$")
    private fun odemeMi(x: String) = ODEDI.containsMatchIn(x) && Regex("(?iu)(?<!\\p{L})(?:tl|lira\\p{L}{0,3})(?!\\p{L})|₺").containsMatchIn(x) && Anla.rakam(x).any { it.isDigit() }
    private fun isMi(x: String, simdi: An) = odemeMi(x) || hatirlat(x, simdi) != null
    private fun masraf(x: String): String { val on = Regex("(?iu)(?<!\\p{L})(dün|dünkü)(?!\\p{L})").containsMatchIn(x); val y = Anla.kayitDuz(x.replace(Regex("(?iu)(?<!\\p{L})(?:dün|dünkü|bugün|sabah|akşam|öğlen|demin|az önce)(?!\\p{L})\\s*"), "").replace(Regex("(?iu)(?<!\\p{L})(?:tuttu|gitti|yaptım|yaptık|ödendi|verildi|doldurdum|doldurduk|çıktı|para|elden|toplam)(?!\\p{L})"), " ").replace(Regex("\\s+"), " ").trim()); return (if (on) "Dün " else "") + y }
    private fun hatirlat(x0: String, simdi: An): Oneri.Hatirlat? { val x = HATIRLAT_SON.replace(x0, ""); if (x == x0 && !GELECEK.containsMatchIn(x) || x.length > 160 || Regex("(?iu)hatırlat|\\?|(?<!\\p{L})(?:olsaydı|belki)(?!\\p{L})").containsMatchIn(x)) return null; val k = try { Isler.coz("$x hatırlat", simdi) as? Is.Kur } catch (_: Exception) { null } ?: return null; if (k.l.isEmpty() || k.l.any { h -> val z = h.zaman; z == null || z.gun < simdi.gun || z.gun == simdi.gun && z.dk <= simdi.dk }) return null; return Oneri.Hatirlat(k.l, x) }
    /** Yalnız ayrı ayrı işler anlatılmışsa önerilir: en az iki öneri ve en az biri masraf ya da liste. */
    fun oneri(m: String, simdi: An): List<Oneri> { if (m.length < 25 || m.length > 3000) return emptyList(); val l = coz(m, simdi); return if (l.size >= 2 && l.map { it.javaClass }.toSet().size >= 2) l else emptyList() }
}
