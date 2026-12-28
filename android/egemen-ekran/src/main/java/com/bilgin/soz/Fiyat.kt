package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * Açılmış bir alışveriş sayfasındaki ürünleri okur: ekranda görünen yazılardan ad ve fiyat. Siteye istek göndermez, sepete eklemez, satın almaz.
 * Bir ürünün adı ile fiyatı aynı kartın içindedir; fiyattan yukarı doğru çıkıp en yakın adı bulur. Android'e bağımlı değildir.
 */
object Fiyat {
    /** Ekrandaki bir öğe; [yazi] kendi yazısı. */
    class Dal(val yazi: String, val ust: Int, val cocuk: List<Dal> = emptyList())
    data class Urun(val ad: String, val kurus: Long) { val yazi: String get() = para(kurus) }

    private const val TUTAR = "\\d{1,3}(?:\\.\\d{3})+(?:,\\d{1,2})?|\\d{1,7}(?:,\\d{1,2})?"
    private val PARA = Regex(trDesen("(?:₺|\\bTL)\\s?($TUTAR)(?![\\d.,]*\\d)|(?<![\\d.,])($TUTAR)\\s?(?:TL|₺|lira)(?!\\p{L})"), RegexOption.IGNORE_CASE)
    /** Fiyata benzeyen ama ürünün fiyatı olmayan tutarlar */
    private val DEGIL = Regex(trDesen("kupon|kargo|taksit|üzeri|indirim kazan|hediye|puan|peşin|x\\s*\\d|/\\s*ay|aylık|aydan|değerinde|bakiye|cüzdan|limit|ilk sipariş"), RegexOption.IGNORE_CASE)
    private val AD_DEGIL = Regex(trDesen("^(?:sponsorlu|reklam|sepete ekle|favori|hızlı teslimat|kargo bedava|ücretsiz kargo|en çok satan|çok satan|son \\d+ ürün|yarın kapında|filtrele|sırala|kategori|marka|ana sayfa|sepetim|hesabım|fiyatları? gör|satıcı|mağaza)|değerlendirme|\\byorum|^[\\d\\s.,()%+★]+$|ucuzdan pahalıya|arama sonu|için sonuç|sonuç listeleniyor|için \\d"), RegexOption.IGNORE_CASE)
    /** Sayfa ürün göstermek yerine «insan mısınız» diye soruyor. */
    private val ENGEL = Regex(trDesen("robot olmad|captcha|insan olduğunuzu|bir dakika lütfen|just a moment|verify you are human|bağlantınızın güvenli|erişiminiz engellendi|access denied"), RegexOption.IGNORE_CASE)
    fun engelMi(yazi: String) = yazi.length < 1500 && ENGEL.containsMatchIn(yazi)

    fun para(k: Long): String { val t = (k / 100).toString().reversed().chunked(3).joinToString(".").reversed(); return t + (if (k % 100 == 0L) "" else "," + (k % 100).toString().padStart(2, '0')) + " TL" }
    private fun kurus(s: String): Long? = s.replace(".", "").replace(',', '.').toBigDecimalOrNull()?.movePointRight(2)?.toLong()?.takeIf { it in 100..99_999_999_99 }
    private fun paralar(m: String): List<Long> = if (DEGIL.containsMatchIn(m) && m.length > 14) emptyList() else PARA.findAll(m).mapNotNull { kurus(it.groupValues[1].ifEmpty { it.groupValues[2] }) }.toList()
    private fun adMi(m: String): Boolean { val s = m.trim(); return s.length in 8..260 && s.count { it.isLetter() } >= 6 && ' ' in s && !AD_DEGIL.containsMatchIn(s) && !DEGIL.containsMatchIn(s.take(24)) }
    private val AD_SONU = trR("(?iu)\\s+(?:en ucuz|alarm kur|sepete ekle|hızlı teslimat|\\+\\d+ fiyat|%\\d+).*$")
    private fun duzAd(m: String) = PARA.replace(m, " ").replace(Regex("\\s*[|·•]\\s*"), " ").replace(Regex("\\s+"), " ").trim().let { AD_SONU.replace(it, "") }.trim(',', '-', ' ')

    private class Kart(val adlar: ArrayList<Pair<String, Int>> = ArrayList(), val fiyat: ArrayList<Pair<Long, Int>> = ArrayList())
    /** Sayfadaki ürünler, göründükleri sırayla. */
    fun oku(kok: Dal): List<Urun> { val l = ArrayList<Urun>(); topla(kok, l, 0); return l.distinctBy { Komut.duz(it.ad) to it.kurus } }
    private fun topla(d: Dal, l: ArrayList<Urun>, derin: Int): Kart {
        val k = Kart(); if (derin > 70) return k
        val p = paralar(d.yazi)
        if (p.isNotEmpty()) { val a = duzAd(d.yazi); if (adMi(a)) { l.add(Urun(a.take(140), p.min())); return k }; k.fiyat.add(p.min() to d.ust) } else if (adMi(d.yazi)) k.adlar.add(d.yazi.trim().replace(Regex("\\s+"), " ") to d.ust)
        for (c in d.cocuk) { val x = topla(c, l, derin + 1); k.adlar.addAll(x.adlar); k.fiyat.addAll(x.fiyat) }
        if (k.adlar.isEmpty() || k.fiyat.isEmpty()) return k
        // Yan yana duran kartlar ayrı dallardadır; bir dalda birkaç ürün varsa her fiyat kendinden önceki ada yazılır
        val n = l.size; val hep = (k.adlar.map { Triple(it.second, 0, it.first as Any) } + k.fiyat.map { Triple(it.second, 1, it.first as Any) }).sortedWith(compareBy({ it.first }, { it.second })); var ad: String? = null; var en: Long? = null
        fun yaz() { val a = ad; val e = en; if (a != null && e != null) l.add(Urun(duzAd(a).take(140), e)); en = null }
        for ((_, t, x) in hep) if (t == 0) { if (en != null) { yaz(); ad = x as String } else if (ad == null || (x as String).length > ad!!.length) ad = x as String } else if (ad != null) en = minOf(en ?: Long.MAX_VALUE, x as Long)
        yaz(); if (l.size == n) l.add(Urun(duzAd(k.adlar.maxByOrNull { it.first.length }!!.first).take(140), k.fiyat.minOf { it.first })); return Kart()
    }
    /** Adında aranan sözler geçenler, ucuzdan pahalıya. Aranan söz yoksa ürün başka bir şeydir (kılıf, kablo). */
    fun uygun(l: List<Urun>, aranan: String, en: Int = 5): List<Urun> { val s = Komut.duz(aranan).split(Regex("[^a-z0-9]+")).filter { it.length > 1 }; if (s.isEmpty()) return emptyList()
        fun puan(u: Urun): Int { val a = Komut.duz(u.ad).split(Regex("[^a-z0-9]+")); val b = a.joinToString(""); return s.count { w -> a.any { it == w || w.length >= 4 && it.startsWith(w.take(maxOf(4, w.length - 2))) } || w.length >= 4 && w in b } }
        val y = l.map { it to puan(it) }; val esik = if (s.size <= 2) s.size else (s.size * 2 + 2) / 3; val ust = maxOf(esik, y.maxOfOrNull { it.second } ?: 0); return y.filter { it.second >= ust }.map { it.first }.sortedBy { it.kurus }.distinctBy { Komut.duz(it.ad).take(40) }.take(en) }
    /** «En ucuzu 349,90 TL: …» */
    /** [sirali]: sayfa ucuzdan pahalıya açıldıysa ilk görünen gerçekten en ucuzudur; değilse yalnız bakılanların en ucuzu söylenir. */
    fun soz(l: List<Urun>, sirali: Boolean = true): String = (if (sirali) "En ucuzu " else "Baktığım sayfadaki en ucuzu ") + "${l[0].yazi}: ${kisa(l[0].ad)}."
    fun kisa(a: String, n: Int = 70) = if (a.length <= n) a else a.take(n).substringBeforeLast(' ').trimEnd(',', '-', ' ') + "…"
}
