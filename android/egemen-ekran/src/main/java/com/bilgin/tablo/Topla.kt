package com.bilgin.tablo

/** Bir tablonun tutar sütununu toplar: «bu ay ne kadar masraf yapmışım», «mazota ne kadar verdim». */
object Topla {
    /** [tarihsiz]: süre soruldu ama tabloda tarih yok, hepsi toplandı. */
    class Sonuc(val toplam: Double, val adet: Int, val sutun: String, val para: Boolean, val tarihsiz: Boolean)
    private val PARA = Regex("TUTAR|FIYAT|UCRET|LIRA|(^| )TL|ODE|BORC|ALACAK|GIDER|MASRAF|GELIR|MALIYET|PARA|TOPLAM|₺"); private val DEGIL = Regex("TARIH|^GUN$|^NO$|^SIRA|TELEFON|^YIL$")
    /** [gunler]: Excel gün numarası aralığı. Uygun sayı sütunu yoksa null. */
    fun coz(k: Kitap, gunler: ClosedFloatingPointRange<Double>?, suz: String, satir: ((Int, Double) -> Unit)? = null): Sonuc? { k.hepsiniHesapla(); val sf = k.sayfalar.firstOrNull() ?: return null; val (_, cn) = sf.sinir(); val (bas, _, son) = SatirKoy.yerler(sf); val sr = bas + 1..son
        val ad = { c: Int -> if (bas < 0) "" else (sf.al(bas, c)?.deger as? Deger.Yazi)?.v ?: "" }; val sayi = { r: Int, c: Int -> (sf.al(r, c)?.deger as? Deger.Sayi)?.v }; val tarihMi = { c: Int -> sr.any { r -> sf.al(r, c)?.let { it.deger is Deger.Sayi && Bicim.tarihMi(it.stil.bicim) } == true } }
        val aday = (0 until cn).filter { c -> !DEGIL.containsMatchIn(Fonk.sade(ad(c))) && !tarihMi(c) && sr.any { sayi(it, c) != null } }; if (aday.isEmpty()) return null
        val para = { c: Int -> PARA.containsMatchIn(Fonk.sade(ad(c))) || sr.any { sf.al(it, c)?.stil?.bicim == Bicim.PARA } }; val hesapli = { c: Int -> sr.any { sf.al(it, c)?.formul != null } }
        // adet × fiyat = tutar olan tabloda tutar, tek para sütununda o; hiçbiri yoksa en sağdaki sayı
        val c = aday.filter { para(it) }.let { p -> p.lastOrNull { hesapli(it) } ?: p.lastOrNull { Regex("TUTAR|TOPLAM").containsMatchIn(Fonk.sade(ad(it))) } ?: p.firstOrNull() } ?: aday.last()
        val tc = (0 until cn).firstOrNull { tarihMi(it) }; val w = Fonk.sade(suz).split(' ').filter { it.length > 1 }; var t = 0.0; var n = 0
        for (r in sr) { val v = sayi(r, c) ?: continue; if (gunler != null && tc != null) { val g = sayi(r, tc) ?: continue; if (Math.floor(g) !in gunler) continue }
            if (w.isNotEmpty()) { val y = (0 until cn).mapNotNull { (sf.al(r, it)?.deger as? Deger.Yazi)?.v }.flatMap { Fonk.sade(it).split(Regex("[^\\p{L}\\d]+")) }; if (!w.all { a -> y.any { b -> b.startsWith(a) || a.startsWith(b) && b.length >= 3 || a.length == b.length + 1 && a.startsWith(b) && a.last() in "AE" || kok(a, b) } }) continue }; t += v; n++; satir?.invoke(r, v) }
        return Sonuc(t, n, ad(c), para(c), gunler != null && tc == null) }
    /** Ne için ne kadar: ilk yazı sütunundaki ada göre toplam, çoktan aza. */
    fun gruplar(k: Kitap, gunler: ClosedFloatingPointRange<Double>?): Pair<Sonuc, List<Triple<String, Double, Int>>>? { val l = ArrayList<Pair<Int, Double>>(); val s = coz(k, gunler, "") { r, v -> l.add(r to v) } ?: return null; val sf = k.sayfalar[0]; val (_, cn) = sf.sinir()
        val ad = { r: Int -> (0 until cn).firstNotNullOfOrNull { (sf.al(r, it)?.deger as? Deger.Yazi)?.v?.trim()?.takeIf { x -> x.isNotEmpty() } } ?: "Adsız" }; return s to l.groupBy { Fonk.sade(ad(it.first)) }.values.map { g -> Triple(ad(g[0].first), g.sumOf { it.second }, g.size) }.sortedByDescending { it.second } }
    /** «mazota» / «mazot», «ekmeği» / «ekmek». */
    private fun kok(a: String, b: String): Boolean { var i = 0; while (i < a.length && i < b.length && a[i] == b[i]) i++; return i >= 4 && i >= b.length - 1 && a.length - i <= 3 }
    fun yaz(v: Double, para: Boolean): String = String.format(Hesap.TR, if (Math.abs(v - Math.rint(v)) < 0.005) "%,.0f" else "%,.2f", v) + if (para) " TL" else ""

    /** Yazısı olup tutarı boş kalan satırlar: (satır, tutar sütunu, yazının sütunu, bulunan tutar, temiz yazı). [duz] yazıyla söylenen sayıyı rakama çevirir («üç yüz elli» → «350»). Tutar yazıdan çıkmıyorsa null. */
    class Eksik(val r: Int, val c: Int, val yc: Int, val tutar: Double?, val yazi: String)
    fun eksikler(k: Kitap, duz: (String) -> String): List<Eksik> { k.hepsiniHesapla(); val sf = k.sayfalar.firstOrNull() ?: return emptyList(); val (_, cn) = sf.sinir(); val (bas, _, son) = SatirKoy.yerler(sf); if (bas < 0) return emptyList()
        val ad = { c: Int -> Fonk.sade((sf.al(bas, c)?.deger as? Deger.Yazi)?.v ?: "") }; val pc = (0 until cn).filter { PARA.containsMatchIn(ad(it)) && !DEGIL.containsMatchIn(ad(it)) }; val c = pc.lastOrNull { "TUTAR" in ad(it) || "TOPLAM" in ad(it) } ?: pc.singleOrNull() ?: return emptyList(); if ((bas + 1..son).any { sf.al(it, c)?.formul != null }) return emptyList()
        return (bas + 1..son).mapNotNull { r -> if (sf.al(r, c)?.bosMu == false) return@mapNotNull null; val y = (0 until cn).filter { it != c }.mapNotNull { x -> (sf.al(r, x)?.deger as? Deger.Yazi)?.v?.takeIf { it.isNotBlank() }?.let { x to it } }.ifEmpty { return@mapNotNull null }
            val b = y.firstNotNullOfOrNull { (x, m) -> SatirKoy.coz(duz(m))?.takeIf { it.sayilar.size == 1 && it.sayilar[0].second in listOf("", "TL") && it.ne.isNotBlank() }?.let { Triple(x, it.sayilar[0].first, it.ne) } }; Eksik(r, c, b?.first ?: y[0].first, b?.second, b?.third ?: y[0].second) } }
    /** Tutarı yazısından çıkan satırları doldurur; döner: doldurulan sayı. */
    fun doldur(k: Kitap, l: List<Eksik>): Int { val sf = k.sayfalar[0]; val d = l.filter { it.tutar != null }; for (e in d) { val v = java.math.BigDecimal(e.tutar!!).stripTrailingZeros().toPlainString().replace('.', ','); k.yaz(sf, e.r, e.c, v); k.yaz(sf, e.r, e.yc, e.yazi) }; k.hepsiniHesapla(); return d.size }
}
