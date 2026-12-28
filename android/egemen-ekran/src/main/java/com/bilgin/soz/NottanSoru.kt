package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/**
 * 1.0.52 — «Dolabın contası kaç santimdi», «anahtar kimde», «lastik ölçüsünü söyle»: cevabı kullanıcının kendi notunda duran soru internette aranmaz, önce nota bakılır.
 * Kolay kolay yanlış not göstermesin diye: sorudaki her ad notta geçmeli, «kaç» sorusunda notta sayı, «ne zaman» sorusunda gün ya da saat olmalıdır.
 */
object NottanSoru {
    enum class Tur { SAYI, ZAMAN, KIM, YER, GENEL }
    /** [asil]: notta mutlaka geçecek sözler · [ek]: geçerse sıralamada öne alır (ölçü, fiyat, fiiller) · [eski]: «neydi, gelecekti, koymuştum» gibi yalnız kullanıcının bileceği geçmiş; internetten önce bakılır */
    class Soru(val asil: List<String>, val ek: List<String>, val tur: Tur, val eski: Boolean)
    class Satir(val k: String, val baslik: String, val metin: String)
    private val SORU = Regex("^(?:kim(?:e|i|in|de|den|le|ler|inle)?|ne(?:yi|ye|yin|yle|ler|yden)?|nere(?:de|ye|den|si|sinde|m)?|kac(?:a|i|inci|ar|ta|tan)?|hangi(?:si|sini|sine)?|nasil|zaman|kadar|mi|mu|gun|saat|saatte|tarih|tarihte)$")
    private val SORAN = Regex("^(?:kim\\w*|ne|neyi|neye|neyin|neydi|nere\\w*|kac\\w*|hangi\\w*)$"); private val RAKAM = Regex("^(?:\\d+|bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli|altmis|yetmis|seksen|doksan|yuz|bin|yarim|bucuk)$")
    private val KOPULA = Regex("(?<=[a-z])(?:y?[dt][iu]|y?m[iu]s)$")
    private val FIIL = Regex("^(?:[a-z]{1,12}(?:iyor|uyor|ecek|acak|mis|mus|meli|mali)(?:[dt][iu]|m[iu]s)?(?:m|k|n|n[iu]z|lar|ler)?|arayan|\\w+s[iu]n|lazim|gerek|gerekiyor|var|yok|olacak|oluyor|geliyor)$")
    private val SONFIIL = Regex("^[a-z]{2,10}[dt][iu][mk]$")
    private val NITELIK = Regex("^(?:olcu\\w*|fiyat\\w*|numara\\w*|no|adres\\w*|reng?k?\\w*|renk\\w*|boy|boyu\\w*|milim\\w*|kilovat\\w*|volt\\w*|amper\\w*|litre\\w*|gram\\w*|derece\\w*|para|bitis\\w*|baslangic\\w*|kilo\\w*|santim\\w*|lira\\w*|metre\\w*|adet\\w*|tane\\w*|ucret\\w*|tutar\\w*|miktar\\w*|model\\w*|marka\\w*|adi|adini|adiydi|yer[iu]\\w*|bilgi\\w*|ozellik\\w*|en|cm|kg|tl)$")
    private val ATLA = setOf("benim", "bizim", "bana", "bize", "su", "o", "bu", "bir", "egemen", "acaba", "peki", "ya", "da", "de", "ki", "ve", "ile", "icin", "diye", "not", "notum", "notumda", "notlarimda", "notlarda", "notta", "yazmistim", "yazmisim", "almistim", "ben", "biz", "sey", "seyi", "hani", "simdi", "tam", "olarak", "en", "son", "abi", "ay", "gunde", "ya", "iste")
    private val SOYLE = Regex("(?:^| )(?:soyle\\w*|hatirlat|bul|bak|oku|goster)(?: misin| bana)?$"); private val INTERNET = Regex("(?:^| )(?:nasil|nedir|ne demek|neden|nicin|niye|nedeni|haber\\w*|hava|dolar\\w*|euro\\w*|altin\\w*|kur|mac\\w*|namaz\\w*|ezan\\w*|bugun ne|internet(?:te|ten) |masraf\\w*|harcama\\w*|harcad\\w*|pil\\w*|sarj\\w*|google|youtube)(?: |$)")
    private val GUN = Regex("(?:^|[^a-z])(?:pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar|yarin|bugun|(?:ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik)[a-z]{0,4}|hafta\\w*|ay\\w{0,4}|sabah|aksam|gece|ogle\\w*|saat|birde|ikide|ucte|dortte|beste|altida|yedide|sekizde|dokuzda|onda|\\d{1,2}[:.]\\d\\d)(?:[^a-z]|$)")
    private val YERDE = Regex("[a-z]{3,}[dt][ae](?:ki[a-z]{0,4})?(?:[^a-z]|$)|(?:koydum|biraktim|biraktik|koyduk|verdim)")
    private val SAYI = Regex("\\d|(?:^|[^a-z])(?:bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli|altmis|yetmis|seksen|doksan|yuz|bin|yarim|bucuk)(?:[^a-z]|$)")
    private fun soz(s: String) = duz(s).replace(Regex("['’][a-z]+"), " ").replace(Regex("wi[- ]fi"), "wifi").split(Regex("[^a-z\\d]+")).filter { it.isNotEmpty() }

    fun coz(m: String): Soru? {
        val s = soz(m).joinToString(" "); val l = s.split(" ").filter { it.isNotEmpty() }; if (l.size !in 2..12) return null
        val son = l.last(); val eski = l.any { it.length > 3 && KOPULA.containsMatchIn(it) && (SORU.matches(KOPULA.replace(it, "")) || NITELIK.matches(KOPULA.replace(it, "")) || it == "lazimdi") } || Regex("(?:ecek|acak|iyor|uyor|mis|mus|meli|mali)[dt][iu](?:m|k|n|n[iu]z)?$").containsMatchIn(son) || l.any { SORU.matches(it) } && Regex("^[a-z]{2,10}(?:[dt][iu]m|m[iu]s[dt][iu]m|m[iu]s[iu]m)$").matches(son)
        val soruMu = l.any { SORAN.matches(it) }; val iste = SOYLE.containsMatchIn(s) && l.any { NITELIK.matches(it) }
        if (!eski && !soruMu && !iste || !eski && INTERNET.containsMatchIn(s) || Regex("(?:^| )(?:nedir|neden|niye|nicin)(?: |$)").containsMatchIn(s)) return null
        val asil = ArrayList<String>(); val ek = ArrayList<String>()
        for (x0 in l) { val x = if (x0.length > 4) KOPULA.replace(x0, "") else x0; when { SORU.matches(x) || SORU.matches(x0) || x0 in ATLA || iste && SOYLE.containsMatchIn(x0) -> {}; NITELIK.matches(x0) || NITELIK.matches(x) -> ek.add(if (NITELIK.matches(x0)) x0 else x); FIIL.matches(x0) || FIIL.matches(x) || x0 == son && l.size > 2 && SONFIIL.matches(x0) -> ek.add(x); else -> asil.add(x0) } }
        if (asil.any { it.startsWith("alarm") || it.startsWith("hatirlatma") || it.startsWith("bildirim") }) return null; if (asil.isEmpty() || asil.size > 6 || asil.all { RAKAM.matches(it) }) return null; if (asil.size == 1 && asil[0].length < 3 && ek.isEmpty()) return null
        val tur = when { Regex("(?:^| )(?:ne zaman|hangi gun|hangi tarih|hangi ay|(?:saat )?kacta)").containsMatchIn(s) -> Tur.ZAMAN; Regex("(?:^| )(?:kac|ne kadar)").containsMatchIn(s) || ek.any { Regex("^(?:olcu|fiyat|numara|ucret|tutar|miktar)").containsMatchIn(it) } -> Tur.SAYI; Regex("(?:^| )kim").containsMatchIn(s) -> Tur.KIM; Regex("(?:^| )nere").containsMatchIn(s) -> Tur.YER; else -> Tur.GENEL }
        return Soru(asil, ek, tur, eski)
    }

    private val EK = Regex("^(?:ler|lar|[iuae]|[ynsm][iuae]|[iu]?[mn]|[iu]?m[iu]z|[iu]?n[iu]z|n[iu]n|t[ae]n?|n?[iu]?nt[ae]n?|yl[ae]|l[ae]|ki|l[iu]|l[iu]k|c[iu]|s[iu]z)*$")
    private fun yum(s: String) = s.replace('b', 'p').replace('d', 't').replace('g', 'k')
    /** Aynı sözün iki çekimi mi: «lastiği» = «lastikleri», «dolabın» = «dolap», «una» = «unu». */
    fun ayni(a0: String, b0: String): Boolean { val a = yum(a0); val b = yum(b0); if (a == b) return true; val n = a.commonPrefixWith(b).length; if (n < 2 || a.any { it.isDigit() } || b.any { it.isDigit() }) return false
        for (k in n downTo maxOf(2, n - 2)) { val x = a.substring(k); val y = b.substring(k); if (k == 2 && (x.length > 2 || y.length > 2) || k < 4 && minOf(a.length, b.length) > 4 && x.isNotEmpty() && y.isNotEmpty()) continue; if (EK.matches(x) && EK.matches(y)) return true }; return false }
    /** «rulmandı» = «rulman»: soru sözüne yapışan «-dı» da sayılmaz. */
    private fun uyar(a: String, b: String) = ayni(a, b) || KOPULA.containsMatchIn(a) && a.length > 5 && ayni(KOPULA.replace(a, ""), b)
    /** En çok üç satır, en uyanı ve en yenisi önce. [l] en yeni not önce verilir. */
    fun bul(q: Soru, l: List<Satir>): List<Satir> {
        class P(val s: Satir, val puan: Double); val o = ArrayList<P>()
        for ((sira, n) in l.withIndex()) { val pw = soz(n.metin); val bw = soz(n.baslik); val eksik = q.asil.count { a -> pw.none { uyar(a, it) } && bw.none { uyar(a, it) } }; if (eksik > 0 && (eksik > 1 || q.asil.size < (if (q.eski) 3 else 4))) continue; val d = duz(n.metin)
            if (q.tur == Tur.SAYI && !SAYI.containsMatchIn(d) || q.tur == Tur.ZAMAN && !GUN.containsMatchIn(d) || q.tur == Tur.YER && !YERDE.containsMatchIn(d)) continue
            if (q.ek.any { e -> val f = Regex("^(?:fiyat|ucret|lira)").containsMatchIn(e); (f || Regex("^(?:numara|no$|adres|telefon|marka|model)").containsMatchIn(e)) && pw.none { it.commonPrefixWith(e).length >= 4 || it == e || e.startsWith("numara") && it.length > 1 && it.all { c -> c.isDigit() } && pw.none { x -> x.startsWith("lira") || x == "tl" } || f && (it.startsWith("lira") || it == "tl") } }) continue      // «Orhan'ın numarası»: notta fiyat varsa cevap değildir
            if (pw.size <= q.asil.size && q.tur != Tur.GENEL) continue      // notta yalnız sorulanın adı var: cevap değildir
            o.add(P(n, q.asil.count { a -> pw.any { uyar(a, it) } } + q.ek.count { e -> pw.any { ayni(e, it) || e.length > 4 && it.length > 4 && e.commonPrefixWith(it).length >= 4 } } * .5 - sira * .001)) }
        val en = o.maxOfOrNull { it.puan } ?: return emptyList(); return o.filter { it.puan > en - .4 }.sortedByDescending { it.puan }.map { it.s }.distinctBy { duz(it.metin) }.take(3) }
    /** Arama kutusunda kullanıcının kendi yazışı görünsün: «firin bakimi» → «fırın bakımı». [m]: söylenen söz. */
    fun asil(m: String, aranan: String): String { val w = m.trim().split(Regex("[\\s,.!?]+")).filter { it.isNotEmpty() }; val a = aranan.trim().split(' ').filter { it.isNotEmpty() }; if (a.isEmpty()) return aranan
        for (i in 0..w.size - a.size) if (a.indices.all { val x = duz(w[i + it]); x == a[it] || it == a.size - 1 && x.startsWith(a[it]) && x.length - a[it].length <= 4 && x.contains(Regex("['’]|l[ae]$")) }) return a.indices.joinToString(" ") { k -> val x = w[i + k]; if (duz(x) == a[k]) x else x.take(a[k].length) }.lowercase(java.util.Locale("tr")); return aranan }
    /** «Vidayla ilgili notu aç»: aranan sözlerin hepsini taşıyan notlar. */
    fun notlar(aranan: String, l: List<Satir>): List<String> { val w = soz(aranan).filter { it !in ATLA && it !in setOf("ilgili", "hakkinda", "hakkindaki", "olan", "gecen") }; if (w.isEmpty()) return emptyList(); return l.filter { n -> val x = soz(n.metin) + soz(n.baslik); w.all { a -> x.any { ayni(a, it) } } }.map { it.k }.distinct() }
}
