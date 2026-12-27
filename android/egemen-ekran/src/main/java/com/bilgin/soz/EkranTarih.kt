package com.bilgin.soz

/** 1.0.41 — «Bu faturayı hatırlat», «bu randevuyu takvime ekle»: ekrandaki ya da seçili yazıdaki tarih ve saati bulur. Yapay zekâ kullanmaz; kurmadan önce kullanıcı seçer. */
object EkranTarih {
    /** [dk] yoksa yazıda saat geçmiyor. */
    data class T(val gun: Int, val dk: Int?, val yazi: String)
    class Secenek(val ad: String, val an: An, val yazi: String)
    private val AYLAR = listOf("ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos", "eylül", "ekim", "kasım", "aralık")
    private val ISTEK = Regex("(?iu)^(?:egemen |hadi |lütfen )*(?:bunu|şunu|(?:(?:bu|şu|buradaki|ekrandaki)\\s+)?(?:son ödeme|randevu|toplantı|fatura|etkinlik|tarih|davet|duyuru|mail|mesaj|haber|yazı|sınav|ders|uçuş|bilet|kargo|teslimat|taksit|gün)\\p{L}*(?:\\s+(?:gün|tarih|saat)\\p{L}*)?)\\s+(?:bana\\s+)?(?:hatırlat\\p{L}*(?:\\s+(?:mısın|misin))?|hatırlatma\\s+(?:kur|yap|ekle)\\p{L}*(?:\\s+(?:mısın|misin))?|takvim\\p{L}*\\s+(?:ekle|yaz|koy|kaydet)\\p{L}*(?:\\s+(?:mısın|misin))?|unutturma\\p{L}*)[\\s.!?]*$")
    fun istekMi(m: String) = m.length < 90 && ISTEK.matches(m.trim())
    private val SAYILI = Regex("(?<![\\d./-])(\\d{1,2})([./-])(\\d{1,2})\\2(20\\d{2}|\\d{2})(?![\\d./-]*\\d)"); private val ADLI = Regex("(?iu)(?<!\\d)(\\d{1,2})\\s+(ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)(?!\\p{Ll}{3})(?:\\p{L}{0,2})?(?:\\s+(20\\d{2}))?")
    private val YARIN = Regex("(?iu)(?<!\\p{L})(yarın|bugün)(?!\\p{L})"); private val SAAT = Regex("(?iu)(?<![\\d.,/-])(?:saat\\s*)?([01]?\\d|2[0-3])[.:]([0-5]\\d)(?![\\d]|[.,/-]\\d)"); private val SAATLI = Regex("(?iu)saat\\s*([01]?\\d|2[0-3])(?![\\d.:]|\\s*(?:lira|tl))")
    private fun kucuk(s: String) = s.replace('İ', 'i').replace('I', 'ı').lowercase()
    private fun gun(y: Int, a: Int, g: Int) = if (a in 1..12 && g in 1..An.ayGun(y, a)) An.gunNo(y, a, g) else null
    /** Tarihin yakınındaki saat: önce arkasındaki, yoksa hemen önündeki. */
    private fun saat(c: String, bas: Int, son: Int): Int? { val ar = c.substring(son, minOf(c.length, son + 45)); val on = c.substring(maxOf(0, bas - 22), bas); val m = SAAT.find(ar) ?: SAAT.findAll(on).lastOrNull(); if (m != null) return m.groupValues[1].toInt() * 60 + m.groupValues[2].toInt(); return SAATLI.find(ar)?.let { it.groupValues[1].toInt() * 60 } }
    private val KONU = Regex("(?iu)fatura|randevu|rezervasyon|sınav|davet|toplantı|sigorta|poliçe|aidat|kira|taksit|kredi|vergi|sipariş|uçuş|bilet|kargo|muayene|servis"); private val SELAM = Regex("(?iu)^(?:merhaba|merhabalar|selam|iyi günler|günaydın|sayın \\p{L}+(?: \\p{L}+)?)\\s*[,!:.]\\s*")
    fun bul(yazi: String, simdi: An, istek: String = ""): List<T> { val y0 = An.tarih(simdi.gun).first; val l = ArrayList<T>(); var once = ""; val konu = yazi.lines().map { it.trim() }.filter { it.isNotEmpty() }.take(12).firstOrNull { it.length in 5..50 && KONU.containsMatchIn(it) && it.none { c -> c.isDigit() } } ?: ""
        for (satir in yazi.lines().map { it.replace(Regex("\\s+"), " ").trim() }.filter { it.isNotEmpty() }) { for (c in satir.split(Regex("(?<=[!?…])\\s+|(?<=[^\\d.]\\.)\\s+(?=\\p{Lu})"))) {
                val b = ArrayList<Triple<Int, Int, Int>>()      // gün, başı, sonu
                for (m in SAYILI.findAll(c)) { val y = m.groupValues[4].toInt().let { if (it < 100) 2000 + it else it }; gun(y, m.groupValues[3].toInt(), m.groupValues[1].toInt())?.let { b.add(Triple(it, m.range.first, m.range.last + 1)) } }
                for (m in ADLI.findAll(c)) { val a = AYLAR.indexOf(kucuk(m.groupValues[2])) + 1; val g = m.groupValues[1].toInt(); val y = m.groupValues[3].toIntOrNull(); (if (y != null) gun(y, a, g) else listOf(y0, y0 + 1).mapNotNull { gun(it, a, g) }.firstOrNull { it >= simdi.gun && it - simdi.gun < 330 })?.let { b.add(Triple(it, m.range.first, m.range.last + 1)) } }
                if (b.isEmpty()) YARIN.find(c)?.let { b.add(Triple(simdi.gun + if (kucuk(it.value) == "yarın") 1 else 0, it.range.first, it.range.last + 1)) }
                for ((g, x, y) in b.sortedBy { it.second }) { val dk = saat(c, x, y); if (g < simdi.gun || g == simdi.gun && (dk ?: 1439) <= simdi.dk) continue; val kalan = (c.substring(0, x) + " " + c.substring(y)).count { it.isLetter() }; val e = if (kalan >= 6) SELAM.replace(c, "") else if (once.isNotEmpty()) (if (konu.isNotEmpty() && kucuk(konu) != kucuk(once) && once.length < 40) "$konu: ${kucuk(once.take(1))}${once.drop(1)}" else once) else c
                    val t = T(g, dk, e.trim(' ', ':', '-', '•', ',').let { if (it.length > 90) it.take(90).substringBeforeLast(' ') + "…" else it }); if (l.none { it.gun == g && (it.dk == dk || dk == null) }) l.add(t) }
                once = c } }
        val k = com.bilgin.egemen.ekran.Komut.duz(istek).split(Regex("[^a-z0-9]+")).filter { it.length > 3 && it !in setOf("hatirlat", "hatirlatma", "ekrandaki", "buradaki", "takvime", "takvim", "bunu", "sunu") }.map { it.take(5) }
        fun puan(t: T) = com.bilgin.egemen.ekran.Komut.duz(t.yazi).let { y -> k.count { it in y } * 3 + (if (Regex("son|randevu|toplanti|saat|teslim|basla").containsMatchIn(y)) 1 else 0) + (if (t.dk != null) 1 else 0) }
        return l.sortedByDescending { puan(it) }.take(3) }
    /** Kullanıcının seçeceği hatırlatma zamanları. Saat yazmıyorsa sabah dokuz; bir gün öncesi de sunulur. */
    fun secenekler(l: List<T>, simdi: An): List<Secenek> { val o = ArrayList<Secenek>(); fun ad(z: An) = ZamanSoz.buyut(ZamanSoz.gunYazi(z, simdi)) + " " + z.saatYazi
        for (t in l) { val z = An(t.gun, t.dk ?: 540); if (z > simdi) o.add(Secenek(ad(z), z, t.yazi)); if (l.size > 2) continue; val on = if (t.dk != null) z.arti(-60) else An(t.gun - 1, 600); if (on > simdi) o.add(Secenek((if (t.dk != null) "1 saat önce · " else "1 gün önce · ") + ad(on), on, t.yazi)) }
        return o.take(5) }
}
