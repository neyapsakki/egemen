package com.bilgin.tablo

import com.bilgin.soz.trDesen

import com.bilgin.soz.trR

/** Söylenen kaydı tablonun altına yeni satır olarak ekler: «450 TL benzin» → tarih, ne, tutar. Sütunların ne olduğuna başlıktan, yoksa üstteki satırlardan bakılır. */
object SatirKoy {
    class Kayit(val ne: String, val sayilar: List<Pair<Double, String>>, val gun: Int, /** «850 liradan»: söylenen, tanesinin fiyatı */ val tane: Boolean = false)      // gun: 0 bugün, -1 dün
    private val SAYI = Regex(trDesen("(?<![\\p{L}\\d.,])(\\d{1,3}(?:\\.\\d{3})+(?:,\\d+)?|\\d+(?:,\\d+)?)\\s*(tl|lira(?:lık|dan|ya)?|₺|adet|tane|kg|kilo(?:gram)?|çuval|litre|lt|metre|koli|paket|gram|gr)?(?!\\p{L}|\\d)"), RegexOption.IGNORE_CASE)
    fun coz(m: String): Kayit? { var s = m.trim().trimEnd('.', '!'); var g = 0; s = s.replace(trR("(?iu)(?<!\\p{L})(dünkü|dün|bugünkü|bugün)(?!\\p{L})")) { if (it.value.lowercase(Hesap.TR).startsWith("dün")) g = -1; " " }
        val l = SAYI.findAll(s).map { (Bicim.sayiOku(it.groupValues[1]) ?: 0.0) to birim(it.groupValues[2]) }.toList(); val ne = SAYI.replace(s, " ").replace(trR("(?iu)(?<!\\p{L})(?:için|olarak|diye|ve|ile|tutarında|bir de)(?!\\p{L})"), " ").replace(Regex("[,;:]+"), " ").replace(Regex("\\s+"), " ").trim()
        if (l.size > 4 || l.isEmpty() && ne.isEmpty() || ne.length > 120) return null; return Kayit(ne.replaceFirstChar { it.titlecase(Hesap.TR) }, l, g, trR("(?iu)\\d\\s*(?:liradan|tl['’]?den)(?!\\p{L})").containsMatchIn(s)) }
    private fun birim(b: String) = b.lowercase(Hesap.TR).let { if (it.startsWith("lira") || it == "tl" || it == "₺") "TL" else it }
    private fun s(m: String) = Fonk.sade(m)
    private enum class Rol { TARIH, PARA, ADET, YAZI, FORMUL }
    /** (başlık satırı ya da -1, ilk «Toplam» satırı ya da null, en alttaki dolu kayıt) */
    fun yerler(sf: Sayfa): Triple<Int, Int?, Int> {
        val (n, cn) = sf.sinir(); val yaziMi = { r: Int, c: Int -> sf.al(r, c)?.let { it.formul == null && it.deger is Deger.Yazi } == true }; val sayiMi = { r: Int, c: Int -> sf.al(r, c)?.let { it.formul != null || it.deger is Deger.Sayi } == true }
        val bas = (0 until minOf(n, 6)).firstOrNull { r -> (0 until cn).count { yaziMi(r, it) } >= 2 && (0 until cn).none { sayiMi(r, it) } } ?: -1
        // «Toplam» satırı: yeni kayıt onun üstüne girer
        val topMu = { r: Int -> r > bas && ((0 until cn).any { yaziMi(r, it) && s((sf.al(r, it)!!.deger as Deger.Yazi).v).let { m -> m.startsWith("TOPLAM") || m.startsWith("GENEL TOPLAM") || m == "KALAN" } } || (0 until cn).any { sf.al(r, it)?.formul?.uppercase()?.let { f -> f.startsWith("SUM(") || f.startsWith("SUBTOTAL(") } == true }) }
        val toplam = (bas + 1 until n).firstOrNull { topMu(it) }; var son = (toplam ?: n) - 1; while (son > bas && (0 until cn).all { sf.al(son, it)?.bosMu != false }) son--      // en alttaki dolu kayıt
        return Triple(bas, toplam, son) }
    /** Elle yeni kayıt için boş satır: «Toplam» varsa onun üstünde açılır. */
    fun bosSatir(k: Kitap, sf: Sayfa): Int { val (_, toplam, son) = yerler(sf); if (toplam != null && son + 1 >= toplam) { k.anla(null); satirAc(k, sf, toplam); k.hepsiniHesapla() }; return son + 1 }
    /** Döner: eklenen satırın kısa anlatımı. */
    fun ekle(k: Kitap, x0: Kayit, bugun: Double): String { var x = x0; val sf = k.sayfalar[0]; k.hepsiniHesapla(); if (sf.h.values.all { it.bosMu }) { listOf("Tarih", "Açıklama", "Tutar").forEachIndexed { c, m -> sf.koy(0, c, Hucre(null, Deger.Yazi(m), Stil(kalin = true, kenar = true))) }; for ((c, e) in listOf(12f, 24f, 14f).withIndex()) if (sf.en[c] == null) sf.en[c] = e }
        val (n, cn) = sf.sinir(); val (bas, toplam, son) = yerler(sf)
        val r = son + 1; val rol = arrayOfNulls<Rol>(cn); val ornek = son.takeIf { it > bas }
        for (c in 0 until cn) { val h = if (bas >= 0) s((sf.al(bas, c)?.deger as? Deger.Yazi)?.v ?: "") else ""; val o = ornek?.let { sf.al(it, c) }
            rol[c] = if (o?.formul != null && !o.dis) Rol.FORMUL else if (Regex("TARIH|^GUN$").containsMatchIn(h)) Rol.TARIH else if (Regex("TUTAR|FIYAT|UCRET|LIRA|(^| )TL|ODE|BORC|ALACAK|GIDER|MASRAF|GELIR|MALIYET|PARA|₺").containsMatchIn(h) && o?.deger !is Deger.Yazi) Rol.PARA else if (Regex("ADET|MIKTAR|KILO|(^| )KG|CUVAL|SAYI|LITRE|KOLI").containsMatchIn(h) && o?.deger !is Deger.Yazi) Rol.ADET
                else if (o != null && o.deger is Deger.Sayi) (if (Bicim.tarihMi(o.stil.bicim)) Rol.TARIH else if (o.stil.bicim == Bicim.PARA) Rol.PARA else Rol.ADET) else Rol.YAZI }
        // «elli çuval un 850 liradan»: adet sütunu yoksa adet yazıya girer, tutar çarpılarak bulunur; adet hiçbir zaman tutar sütununa yazılmaz
        if (bas >= 0) { val pr = x.sayilar.filter { it.second == "TL" }; val br = x.sayilar.filter { it.second != "TL" && (it.second.isNotEmpty() || pr.isNotEmpty() && x.ne.isNotEmpty()) }; val adetVar = (0 until cn).any { rol[it] == Rol.ADET }; val ps = (0 until cn).filter { rol[it] == Rol.PARA }; val tekTutar = ps.size == 1 && Regex("TUTAR|TOPLAM").containsMatchIn(s((sf.al(bas, ps[0])?.deger as? Deger.Yazi)?.v ?: ""))
            val carp = x.tane && br.size == 1 && pr.size == 1 && tekTutar; val ys = { v: Pair<Double, String> -> (Yazim.sayi(v.first, true) + " " + v.second).trim() }
            if (br.isNotEmpty() && !adetVar && (0 until cn).any { rol[it] == Rol.YAZI }) x = Kayit((br.joinToString(", ") { ys(it) } + " " + x.ne.replaceFirstChar { it.lowercase(Hesap.TR) }).trim() + (if (carp) ", ${Yazim.sayi(pr[0].first, true)} liradan" else ""), x.sayilar - br.toSet(), x.gun, x.tane)
            if (carp) x = Kayit(x.ne, x.sayilar.map { if (it.second == "TL") it.first * br[0].first to "TL" else it }, x.gun) }
        k.anla(null); if (toplam != null && r >= toplam) { satirAc(k, sf, toplam) }
        val stil = { c: Int, b: String? -> val u = (ornek?.let { sf.al(it, c) } ?: (if (r > 0) null else null))?.stil ?: (if (ornek == null && bas >= 0) Stil(kenar = sf.al(bas, c)?.stil?.kenar == true) else Hucre.VARSAYILAN); if (b != null && u.bicim == Bicim.GENEL) u.copy(bicim = b) else u }
        val dolu = HashSet<Int>(); val yer = { q: Rol -> (0 until cn).firstOrNull { it !in dolu && rol[it] == q } }
        yer(Rol.TARIH)?.let { sf.koy(r, it, Hucre(null, Deger.Sayi(bugun + x.gun), stil(it, Bicim.TARIH))); dolu.add(it) }
        val para = x.sayilar.filter { it.second == "TL" }; val obur = x.sayilar.filter { it.second != "TL" }; var bosSutun = cn; val anlat = ArrayList<String>(); if (x.ne.isNotEmpty()) anlat.add(x.ne)
        fun sayi(v: Pair<Double, String>, ilk: Rol, sonra: Rol) { val c = yer(ilk) ?: yer(sonra) ?: (if (ornek == null && bas < 0) maxOf(1, bosSutun).also { bosSutun = it + 1 } else null); if (c != null) { sf.koy(r, c, Hucre(null, Deger.Sayi(v.first), stil(c, if (v.second == "TL") Bicim.PARA else null))); dolu.add(c); anlat.add((if (v.second == "TL") String.format(Hesap.TR, if (v.first == Math.floor(v.first)) "%,.0f" else "%,.2f", v.first) else Yazim.sayi(v.first, true)) + (if (v.second.isEmpty()) "" else " " + v.second)) } }
        for (v in para) sayi(v, Rol.PARA, Rol.ADET); for (v in obur) if (v.second.isEmpty() && para.isEmpty() && obur.size == 1) sayi(v, Rol.PARA, Rol.ADET) else sayi(v, Rol.ADET, Rol.PARA)
        if (x.ne.isNotEmpty()) (yer(Rol.YAZI) ?: (if (cn == 0) 0 else null))?.let { c -> sf.koy(r, c, Hucre(null, Deger.Yazi(x.ne), stil(c, null))); dolu.add(c); if (sf.en[c] == null && x.ne.length + 2 > Sayfa.EN) sf.en[c] = minOf(x.ne.length + 2f, 32f) }      // yazı yandaki kutunun altında kalmasın; kullanıcının verdiği ene dokunulmaz
        if (ornek != null) for (c in 0 until cn) if (rol[c] == Rol.FORMUL) sf.al(ornek, c)?.let { h -> sf.koy(r, c, h.copy(formul = Yazim.yaz(Yazim.kaydir(Yazim.ayir(h.formul!!, false), r - ornek, 0), false))) }
        k.hepsiniHesapla(); return anlat.joinToString(", ") }
    /** Toplam satırının üstüne satır açar; hemen üstüne kadar toplayan formüller yeni satırı da kapsar. */
    private fun satirAc(k: Kitap, sf: Sayfa, t: Int) { k.satirEkle(sf, t); val eski = Regex("(\\$?[A-Z]{1,3}\\$?\\d+:\\$?[A-Z]{1,3}\\$?)(\\d+)"); for ((a, h) in sf.h.entries.toList()) if (Sayfa.s(a) == t + 1 && h.formul != null && !h.dis) { val f = eski.replace(h.formul) { m -> if (m.groupValues[2].toInt() == t) m.groupValues[1] + (t + 1) else m.value }; if (f != h.formul) sf.h[a] = h.copy(formul = f) } }
}
