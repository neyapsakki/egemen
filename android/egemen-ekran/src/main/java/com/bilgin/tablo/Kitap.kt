package com.bilgin.tablo

import org.json.JSONArray
import org.json.JSONObject

/** Hücrenin görünüşü. Renkler 0xRRGGBB; -1 renksiz. [hiza]: 0 kendiliğinden, 1 sol, 2 orta, 3 sağ. */
data class Stil(val kalin: Boolean = false, val italik: Boolean = false, val alti: Boolean = false, val yaziRenk: Int = -1, val zemin: Int = -1, val hiza: Int = 0, val bicim: String = Bicim.GENEL, val kenar: Boolean = false, val punto: Int = 11, val kaydir: Boolean = false)
/** [formul]: İngilizce yazımıyla, «=» olmadan. [dis]: bizim hesaplamadığımız, dosyadan gelmiş formül; olduğu gibi saklanır, son değeri gösterilir. */
data class Hucre(val formul: String? = null, val deger: Deger = Deger.Bos, val stil: Stil = VARSAYILAN, val dis: Boolean = false) { val bosMu get() = formul == null && deger is Deger.Bos; companion object { val VARSAYILAN = Stil() } }
data class Alan4(val s1: Int, val c1: Int, val s2: Int, val c2: Int) { fun icinde(s: Int, c: Int) = s in s1..s2 && c in c1..c2; val tek get() = s1 == s2 && c1 == c2; override fun toString() = if (tek) Yer(s1, c1).toString() else "${Yer(s1, c1)}:${Yer(s2, c2)}" }

class Sayfa(var ad: String) {
    var h = HashMap<Long, Hucre>(); var en = HashMap<Int, Float>(); var boy = HashMap<Int, Float>(); var donukS = 0; var donukC = 0; var birlesik: List<Alan4> = emptyList(); var kurallar: List<RenkKural> = emptyList(); var yatay = false
    fun al(s: Int, c: Int): Hucre? = h[k(s, c)]
    fun koy(s: Int, c: Int, x: Hucre?) { if (x == null || x.bosMu && x.stil == Hucre.VARSAYILAN) h.remove(k(s, c)) else h[k(s, c)] = x }
    /** Dolu alanın satır ve sütun sayısı. */
    fun sinir(): Pair<Int, Int> { var s = 0; var c = 0; for ((x, v) in h) if (!v.bosMu) { val a = (x shr 20).toInt() + 1; val b = (x and 0xFFFFF).toInt() + 1; if (a > s) s = a; if (b > c) c = b }; return s to c }
    fun kopya() = Sayfa(ad).also { it.h = HashMap(h); it.en = HashMap(en); it.boy = HashMap(boy); it.donukS = donukS; it.donukC = donukC; it.birlesik = birlesik; it.kurallar = kurallar; it.yatay = yatay }
    companion object { const val EN = 11f; fun k(s: Int, c: Int) = (s.toLong() shl 20) or c.toLong(); fun s(k: Long) = (k shr 20).toInt(); fun c(k: Long) = (k and 0xFFFFF).toInt() }
}

/** Tablo dosyası: sayfalar, hesap, geri alma. Android'e bağlı değildir. */
class Kitap(var sayfalar: ArrayList<Sayfa> = arrayListOf(Sayfa("Sayfa1"))) {
    // ================================================================ hesap
    private val deger = HashMap<String, HashMap<Long, Deger>>(); private val agac = HashMap<String, Dugum?>(); private val yolda = HashSet<String>(); private val sinirlar = HashMap<String, Pair<Int, Int>>()
    fun sayfa(ad: String) = sayfalar.firstOrNull { it.ad.equals(ad, true) }
    private fun degisti() { deger.clear(); sinirlar.clear(); sayim.clear() }
    private val sayim = HashMap<RenkKural, Map<String, Int>>(); private fun anahtar(d: Deger) = when (d) { is Deger.Sayi -> "n" + d.v; is Deger.Yazi -> "y" + RenkKural.sade(d.v); is Deger.Mantik -> "m" + d.v; else -> "" }
    /** Hücrenin görünen zemini: uyan ilk kuralın rengi, yoksa kendi rengi; -1 renksiz. */
    fun zemin(sf: Sayfa, s: Int, c: Int): Int { for (k in sf.kurallar) if (k.alan.icinde(s, c)) { val d = deger(sf, s, c); if (k.uyar(d) { sayim.getOrPut(k) { val m = HashMap<String, Int>(); for (x in anahtarlar(sf, k.alan)) { val y = deger(sf, Sayfa.s(x), Sayfa.c(x)); if (y !is Deger.Bos) m.merge(anahtar(y), 1, Int::plus) }; m }[anahtar(d)] ?: 0 }) return k.renk }; return sf.al(s, c)?.stil?.zemin ?: -1 }
    fun kuralKoy(sf: Sayfa, k: List<RenkKural>) { anla(sf); sf.kurallar = k; degisti() }
    private fun sinir(s: Sayfa) = sinirlar.getOrPut(s.ad) { s.sinir() }
    fun deger(sf: Sayfa, s: Int, c: Int): Deger { val x = sf.al(s, c) ?: return Deger.Bos; if (x.formul == null || x.dis) return x.deger; val m = deger.getOrPut(sf.ad) { HashMap() }; val k = Sayfa.k(s, c); m[k]?.let { return it }
        val iz = sf.ad + "!" + k; if (!yolda.add(iz)) return Deger.DONGU
        val v = try { if (yolda.size > 900) derin(sf, s, c, x) else hesapla(sf, s, c, x) } finally { yolda.remove(iz) }; m[k] = v; return v }
    /** Çok uzun zincirler (A1000=A999+1 gibi) ayrı, geniş yığınlı bir işte hesaplanır. */
    private fun derin(sf: Sayfa, s: Int, c: Int, x: Hucre): Deger = hesapla(sf, s, c, x)
    private fun hesapla(sf: Sayfa, s: Int, c: Int, x: Hucre): Deger { val d = agac.getOrPut(x.formul!!) { try { Ayristir(Yazim.ayir(x.formul, false)).hepsi() } catch (_: FormulHatasi) { null } } ?: return Deger.AD
        return Hesap({ a, i, j -> val y = if (a == null) sf else sayfa(a); if (y == null) Deger.BASV else deger(y, i, j) }, { a -> (if (a == null) sf else sayfa(a))?.let { sinir(it) } }).hesapla(d, s, c) }
    /** Bütün formülleri baştan sona hesaplar; derin zincirde yığın taşmasın diye büyük yığınlı işte çalışır. */
    fun hepsiniHesapla() { degisti(); val t = Thread(null, { for (sf in sayfalar) for ((k, x) in sf.h.toMap()) if (x.formul != null) deger(sf, Sayfa.s(k), Sayfa.c(k)) }, "tablo", 256L shl 20); t.start(); t.join() }

    /** Ekranda görünen yazı. */
    fun goster(sf: Sayfa, s: Int, c: Int): String { val x = sf.al(s, c) ?: return ""; return goster(deger(sf, s, c), x.stil.bicim) }
    fun goster(v: Deger, b: String) = when (v) { is Deger.Bos -> ""; is Deger.Sayi -> Bicim.kalip(v.v, b); is Deger.Yazi -> v.v; is Deger.Mantik -> if (v.v) "DOĞRU" else "YANLIŞ"; is Deger.Hata -> Deger.TR_HATA[v.v] ?: v.v }
    /** Düzenlerken kutuda görünen: formül Türkçe yazımla, sayı ondalık virgülle, tarih gün.ay.yıl. */
    fun girdi(sf: Sayfa, s: Int, c: Int): String { val x = sf.al(s, c) ?: return ""; if (x.formul != null) return "=" + (try { Yazim.yaz(Yazim.ayir(x.formul, false), true) } catch (_: FormulHatasi) { x.formul })
        return when (val v = x.deger) { is Deger.Sayi -> if (Bicim.tarihMi(x.stil.bicim)) Bicim.kalip(v.v, if (v.v < 1) Bicim.SAAT else if (v.v != Math.floor(v.v)) Bicim.TARIH_SAAT else Bicim.TARIH) else if (x.stil.bicim.endsWith("%")) Yazim.sayi(java.math.BigDecimal(v.v.toString()).movePointRight(2).toDouble(), true) + "%" else Yazim.sayi(v.v, true); is Deger.Yazi -> if (x.stil.bicim != Bicim.METIN && oku(v.v, x.stil).deger !is Deger.Yazi || v.v.startsWith("=")) "'" + v.v else v.v; else -> goster(v, x.stil.bicim) } }

    // ================================================================ yazma
    /** Yazılanı hücreye çevirir: formül, sayı, para, yüzde, tarih, saat ya da yazı. Formül yanlışsa [FormulHatasi]. */
    fun oku(m0: String, stil: Stil): Hucre { val m = m0.trim(); if (m.isEmpty()) return Hucre(stil = stil); if (m0.startsWith("'")) return Hucre(null, Deger.Yazi(m0.substring(1)), stil)
        if (m.startsWith("=") && m.length > 1) { val j = Yazim.ayir(m.substring(1), true); Ayristir(j).hepsi(); return Hucre(Yazim.yaz(j, false), Deger.Bos, stil) }
        if (stil.bicim == Bicim.METIN) return Hucre(null, Deger.Yazi(m0), stil); val b = if (stil.bicim == Bicim.GENEL) null else stil.bicim
        when (Fonk.sade(m)) { "DOGRU", "TRUE" -> return Hucre(null, Deger.Mantik(true), stil); "YANLIS", "FALSE" -> return Hucre(null, Deger.Mantik(false), stil) }
        Gun.oku(m)?.let { (v, saat) -> return Hucre(null, Deger.Sayi(v), stil.copy(bicim = if (b != null && Bicim.tarihMi(b)) b else if (saat) Bicim.SAAT else if (v != Math.floor(v)) Bicim.TARIH_SAAT else Bicim.TARIH)) }
        // telefon, hesap, stok numarası gibi 0 ile başlayan ya da çok uzun rakamlar yazı kalır; başındaki sıfır kaybolmaz
        if (m.length > 1 && m[0] == '0' && m.all { it.isDigit() } || m.count { it.isDigit() } > 15) return Hucre(null, Deger.Yazi(m), stil)
        val v = Bicim.sayiOku(m) ?: return Hucre(null, Deger.Yazi(m0.trimEnd()), stil); val y = b ?: if (m.contains('%')) (if (m.contains(',')) Bicim.YUZDE2 else Bicim.YUZDE) else if (m.contains('₺') || m.endsWith("TL", true)) Bicim.PARA else if (Regex("\\d\\.\\d{3}").containsMatchIn(m)) (if (m.contains(',')) Bicim.SAYI2 else Bicim.SAYI) else Bicim.GENEL
        return Hucre(null, Deger.Sayi(v), stil.copy(bicim = y)) }
    fun yaz(sf: Sayfa, s: Int, c: Int, m: String) { val e = sf.al(s, c); val y = oku(m, e?.stil ?: komsuStil(sf, s, c).let { if (m.trim().startsWith("=")) it.copy(bicim = Bicim.GENEL) else it }); if (y == e) return; anla(sf); sf.koy(s, c, bicimBul(sf, y)); degisti() }
    /** Altına yazılan hücre, üstündeki iki hücrenin ortak görünüşünü alır (para sütununda her satıra ₺ dememek için). */
    private fun komsuStil(sf: Sayfa, s: Int, c: Int): Stil { val a = sf.al(s - 1, c)?.takeIf { s > 0 && !it.bosMu }?.stil; val b = sf.al(s - 2, c)?.takeIf { s > 1 && !it.bosMu }?.stil; return if (a != null && a == b) a else Hucre.VARSAYILAN }
    /** Formül hücresi biçimsizse, baktığı ilk hücrenin para / tarih / yüzde biçimini alır. */
    private fun bicimBul(sf: Sayfa, x: Hucre): Hucre { if (x.formul == null || x.stil.bicim != Bicim.GENEL) return x; val j = Yazim.ayir(x.formul, false); val f = (j.firstOrNull() as? Jeton.Fon)?.v; if (f in listOf("TODAY", "DATE", "EDATE", "EOMONTH", "WORKDAY")) return x.copy(stil = x.stil.copy(bicim = Bicim.TARIH)); if (f == "NOW") return x.copy(stil = x.stil.copy(bicim = Bicim.TARIH_SAAT)); if (f in listOf("PMT", "PV", "FV", "IPMT", "PPMT")) return x.copy(stil = x.stil.copy(bicim = Bicim.PARA))
        if (f in listOf("COUNT", "COUNTA", "COUNTIF", "COUNTIFS", "YEAR", "MONTH", "DAY", "WEEKDAY", "LEN", "ROWS", "COLUMNS", "MATCH", "DATEDIF", "NETWORKDAYS", "RANK", "COUNTBLANK") || j.any { it is Jeton.Is && it.v == "/" }) return x; val r = j.firstOrNull { it is Jeton.Ref && it.s >= 0 } as? Jeton.Ref ?: return x; val b = (if (r.sayfa == null) sf else sayfa(r.sayfa))?.al(r.s, r.c)?.stil?.bicim ?: return x
        if (Bicim.tarihMi(b) && j.count { it is Jeton.Ref } > 1) return x; return if (b == Bicim.GENEL || b == Bicim.METIN) x else x.copy(stil = x.stil.copy(bicim = b)) }
    fun sil(sf: Sayfa, a: Alan4) { anla(sf); for (k in anahtarlar(sf, a)) { val x = sf.h[k]!!; sf.koy(Sayfa.s(k), Sayfa.c(k), Hucre(stil = x.stil)) }; degisti() }
    fun stille(sf: Sayfa, a: Alan4, f: (Stil) -> Stil) { anla(sf); val (s, c) = sf.sinir(); for (i in a.s1..minOf(a.s2, maxOf(s, a.s1 + 200))) for (j in a.c1..minOf(a.c2, maxOf(c, a.c1 + 50))) { val x = sf.al(i, j) ?: Hucre(); sf.koy(i, j, x.copy(stil = f(x.stil))) }; degisti() }
    private fun anahtarlar(sf: Sayfa, a: Alan4): List<Long> = if ((a.s2 - a.s1 + 1L) * (a.c2 - a.c1 + 1L) < sf.h.size) (a.s1..a.s2).flatMap { s -> (a.c1..a.c2).map { Sayfa.k(s, it) } }.filter { it in sf.h } else sf.h.keys.filter { a.icinde(Sayfa.s(it), Sayfa.c(it)) }

    // ================================================================ satır / sütun
    private fun gezdir(sf: Sayfa, satir: Boolean, bas: Int, n: Int) { for (y in sayfalar) for ((k, x) in y.h.entries.toList()) if (x.formul != null && !x.dis) { val j = try { Yazim.ayir(x.formul, false) } catch (_: FormulHatasi) { continue }; val z = Yazim.yerlestir(j, sf.ad, y.ad, satir, bas, n); if (z != j) y.h[k] = x.copy(formul = Yazim.yaz(z, false)) }
        val m = HashMap<Long, Hucre>(); for ((k, x) in sf.h) { val s = Sayfa.s(k); val c = Sayfa.c(k); val v = if (satir) s else c; if (n < 0 && v in bas until bas - n) continue; val w = if (v >= bas) v + n else v; m[if (satir) Sayfa.k(w, c) else Sayfa.k(s, w)] = x }; sf.h = m
        val e = HashMap<Int, Float>(); for ((v, x) in if (satir) sf.boy else sf.en) { if (n < 0 && v in bas until bas - n) continue; e[if (v >= bas) v + n else v] = x }; if (satir) sf.boy = e else sf.en = e
        fun kaysin(b: Alan4): Alan4? { var x = if (satir) b.s1 else b.c1; var y = if (satir) b.s2 else b.c2; if (n > 0) { if (x >= bas) x += n; if (y >= bas) y += n } else { val son = bas - n; if (x >= bas && y < son) return null; x = if (x >= son) x + n else if (x >= bas) bas else x; y = if (y >= son) y + n else if (y >= bas) bas - 1 else y }; return if (satir) b.copy(s1 = x, s2 = y) else b.copy(c1 = x, c2 = y) }
        sf.birlesik = sf.birlesik.mapNotNull { kaysin(it) }; sf.kurallar = sf.kurallar.mapNotNull { k -> kaysin(k.alan)?.let { k.copy(alan = it) } }
        degisti() }
    fun satirEkle(sf: Sayfa, s: Int, n: Int = 1) { anla(null); gezdir(sf, true, s, n); if (s > 0) for ((k, x) in sf.h.entries.toList()) if (Sayfa.s(k) == s - 1 && s - 1 >= sf.donukS) for (i in 0 until n) sf.koy(s + i, Sayfa.c(k), Hucre(stil = x.stil)) }
    fun satirSil(sf: Sayfa, s: Int, n: Int = 1) { anla(null); gezdir(sf, true, s, -n) }
    fun sutunEkle(sf: Sayfa, c: Int, n: Int = 1) { anla(null); gezdir(sf, false, c, n) }
    fun sutunSil(sf: Sayfa, c: Int, n: Int = 1) { anla(null); gezdir(sf, false, c, -n) }

    // ================================================================ kopya, doldurma, sıralama
    data class Kesit(val alan: Alan4, val sayfa: String, val h: Map<Long, Hucre>, val kes: Boolean, val yazi: String)
    fun kopyala(sf: Sayfa, a0: Alan4, kes: Boolean = false): Kesit { val (sn, cn) = sf.sinir(); val a = Alan4(a0.s1, a0.c1, minOf(a0.s2, maxOf(sn - 1, a0.s1)), minOf(a0.c2, maxOf(cn - 1, a0.c1))); return Kesit(a, sf.ad, anahtarlar(sf, a).associateWith { sf.h[it]!! }, kes, (a.s1..a.s2).joinToString("\n") { s -> (a.c1..a.c2).joinToString("\t") { c -> goster(sf, s, c).let { if (it.contains('\n') || it.contains('\t') || it.contains('"')) "\"" + it.replace("\"", "\"\"") + "\"" else it } } }) }
    fun yapistir(sf: Sayfa, k: Kesit, s: Int, c: Int, hedef: Alan4? = null): Alan4 { anla(null); val ks = k.alan.s2 - k.alan.s1 + 1; val kc = k.alan.c2 - k.alan.c1 + 1; val ts = if (hedef != null && !k.kes && (hedef.s2 - hedef.s1 + 1) % ks == 0) (hedef.s2 - hedef.s1 + 1) / ks else 1; val tc = if (hedef != null && !k.kes && (hedef.c2 - hedef.c1 + 1) % kc == 0) (hedef.c2 - hedef.c1 + 1) / kc else 1
        if (k.kes) sayfa(k.sayfa)?.let { y -> for (x in k.h.keys) y.h.remove(x) }
        for (ti in 0 until ts) for (tj in 0 until tc) for (i in 0 until ks) for (j in 0 until kc) { val x = k.h[Sayfa.k(k.alan.s1 + i, k.alan.c1 + j)]; val hs = s + ti * ks + i; val hc = c + tj * kc + j; sf.koy(hs, hc, if (x?.formul != null && !x.dis && !k.kes) x.copy(formul = Yazim.yaz(Yazim.kaydir(Yazim.ayir(x.formul, false), hs - k.alan.s1 - i, hc - k.alan.c1 - j), false)) else x) }
        degisti(); return Alan4(s, c, s + ts * ks - 1, c + tc * kc - 1) }
    /** Başka uygulamadan yapıştırılan sekmeli yazı. */
    fun yaziYapistir(sf: Sayfa, m: String, s: Int, c: Int): Alan4 { anla(sf); val l = ayirSekme(m); var en = 1; for ((i, r) in l.withIndex()) { en = maxOf(en, r.size); for ((j, x) in r.withIndex()) { val st = sf.al(s + i, c + j)?.stil ?: Hucre.VARSAYILAN; sf.koy(s + i, c + j, try { oku(x, st) } catch (_: FormulHatasi) { Hucre(null, Deger.Yazi(x), st) }) } }; degisti(); return Alan4(s, c, s + l.size - 1, c + en - 1) }
    /** Seçimin ilk satırlarını / sütunlarını kalanına sürükler gibi doldurur: sayılar artar (1, 2 → 3, 4), günler ve aylar ilerler, formüller kayar. */
    fun doldur(sf: Sayfa, kaynak: Alan4, hedef: Alan4) { anla(sf); val dik = hedef.s2 > kaynak.s2 || hedef.s1 < kaynak.s1; val yon = if (dik) hedef.s2 > kaynak.s2 else hedef.c2 > kaynak.c2; val n = if (dik) kaynak.s2 - kaynak.s1 + 1 else kaynak.c2 - kaynak.c1 + 1
        for (d in if (dik) kaynak.c1..kaynak.c2 else kaynak.s1..kaynak.s2) { val k = (0 until n).map { if (dik) sf.al(kaynak.s1 + it, d) else sf.al(d, kaynak.c1 + it) }; val m = if (yon) (if (dik) hedef.s2 - kaynak.s2 else hedef.c2 - kaynak.c2) else (if (dik) kaynak.s1 - hedef.s1 else kaynak.c1 - hedef.c1)
            val sy = k.map { ((it?.deger as? Deger.Sayi)?.takeIf { _ -> it.formul == null })?.v }; val tarih = k.firstOrNull()?.stil?.bicim?.let { Bicim.tarihMi(it) && it != Bicim.SAAT } == true; val adim = if (sy.all { it != null }) (if (n > 1) (sy.last()!! - sy.first()!!) / (n - 1) else if (tarih) 1.0 else null) else null
            for (t in 1..m) { val i = if (yon) (t - 1) % n else n - 1 - (t - 1) % n; val x = k[i]; val kay = if (yon) n + t - 1 - i else -t - i; val hs = if (dik) (if (yon) kaynak.s2 + t else kaynak.s1 - t) else d; val hc = if (dik) d else (if (yon) kaynak.c2 + t else kaynak.c1 - t); val o = if (yon) t else -t
                sf.koy(hs, hc, if (x == null) null else if (x.formul != null && !x.dis) x.copy(formul = Yazim.yaz(Yazim.kaydir(Yazim.ayir(x.formul, false), if (dik) kay else 0, if (dik) 0 else kay), false)) else if (adim != null) x.copy(deger = Deger.Sayi(java.math.BigDecimal((if (yon) sy.last()!! else sy.first()!!) + adim * o).round(java.math.MathContext(14)).toDouble())) else if (x.deger is Deger.Yazi) x.copy(deger = Deger.Yazi(dizi(x.deger.v, if (n == 1) o else (if (yon) (t - 1) / n + 1 else -((t - 1) / n + 1)) * (if (k.map { (it?.deger as? Deger.Yazi)?.v }.toSet().size == n) n else 0)))) else x) } }
        degisti() }
    private val DIZI = listOf(listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"), listOf("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")); private val SONSAY = Regex("^(.*?)(\\d{1,9})$")
    private fun dizi(m: String, o: Int): String { for (l in DIZI) { val i = l.indexOfFirst { it.equals(m, true) }; if (i >= 0) return l[Math.floorMod(i + o, l.size)] }; val s = SONSAY.find(m); if (s != null && s.groupValues[1].isNotBlank()) { val v = s.groupValues[2].toLong() + o; if (v >= 0) return s.groupValues[1] + v.toString().padStart(s.groupValues[2].length, '0') }; return m }
    /** Satırları sütuna göre sıralar; boşlar sonda kalır. Formüller kendi satırlarıyla gider. */
    fun sirala(sf: Sayfa, a0: Alan4, c: Int, artan: Boolean) { val (sn, _) = sf.sinir(); val a = a0.copy(s2 = minOf(a0.s2, sn - 1)); if (a.s2 <= a.s1) return; anla(sf); val v = (a.s1..a.s2).map { s -> deger(sf, s, c) }; val sira = { d: Deger -> when (d) { is Deger.Sayi -> 0; is Deger.Yazi -> 1; is Deger.Mantik -> 2; is Deger.Hata -> 3; else -> 4 } }; val col = java.text.Collator.getInstance(Hesap.TR)
        val l = v.indices.sortedWith { x, y -> val p = v[x]; val q = v[y]; if (sira(p) != sira(q)) { if (p is Deger.Bos || q is Deger.Bos) sira(p) - sira(q) else (sira(p) - sira(q)) * if (artan) 1 else -1 } else (when (p) { is Deger.Sayi -> p.v.compareTo((q as Deger.Sayi).v); is Deger.Yazi -> col.compare(p.v, (q as Deger.Yazi).v); is Deger.Mantik -> p.v.compareTo((q as Deger.Mantik).v); else -> 0 }) * if (artan) 1 else -1 }
        val e = (a.s1..a.s2).map { s -> (a.c1..a.c2).map { sf.al(s, it) } }; for ((i, x) in l.withIndex()) for (j in 0..a.c2 - a.c1) { val h = e[x][j]; sf.koy(a.s1 + i, a.c1 + j, if (h?.formul != null && !h.dis) h.copy(formul = Yazim.yaz(Yazim.kaydir(Yazim.ayir(h.formul, false), i - x, 0), false)) else h) }; degisti() }

    // ================================================================ sayfalar
    fun sayfaEkle(): Sayfa { anla(null); var n = sayfalar.size + 1; while (sayfa("Sayfa$n") != null) n++; return Sayfa("Sayfa$n").also { sayfalar.add(it) } }
    fun adUygun(ad: String, ben: Sayfa) = if (ad.isBlank() || ad.length > 31 || ad.any { it in "[]:*?/\\" } || ad.startsWith("'") || ad.endsWith("'")) "Adda [ ] : * ? / \\ olmaz, en çok 31 harf" else if (sayfalar.any { it !== ben && it.ad.equals(ad, true) }) "Bu adda sayfa var" else null
    fun adDegis(sf: Sayfa, ad: String) { anla(null); val e = sf.ad; formuller { Yazim.adDegis(it, e, ad) }; sf.ad = ad; degisti() }
    fun sayfaSil(sf: Sayfa) { if (sayfalar.size < 2) return; anla(null); formuller { Yazim.adDegis(it, sf.ad, null) }; sayfalar.remove(sf); degisti() }
    private fun formuller(f: (List<Jeton>) -> List<Jeton>) { for (y in sayfalar) for ((k, x) in y.h.entries.toList()) if (x.formul != null && !x.dis) try { val j = Yazim.ayir(x.formul, false); val z = f(j); if (z != j) y.h[k] = x.copy(formul = Yazim.yaz(z, false)) } catch (_: FormulHatasi) {} }

    // ================================================================ geri al
    private val geri = ArrayList<List<Sayfa>>(); private val ileri = ArrayList<List<Sayfa>>()
    /** Değişiklikten önce çağrılır. Hücreler değişmez olduğundan yalnız harita kopyalanır; dokunulmayan sayfa kopyalanmaz. */
    fun anla(sf: Sayfa?) { geri.add(sayfalar.map { if (sf == null || it === sf) it.kopya().also { k -> sayfalar[sayfalar.indexOf(it)].let { _ -> k } } else it }); if (geri.size > 60) geri.removeAt(0); ileri.clear() }
    val geriVar get() = geri.isNotEmpty(); val ileriVar get() = ileri.isNotEmpty()
    private fun don(al: ArrayList<List<Sayfa>>, ver: ArrayList<List<Sayfa>>) { val x = al.removeAt(al.size - 1); ver.add(sayfalar.map { it.kopya() }); sayfalar = ArrayList(x.map { it.kopya() }); degisti() }
    fun geriAl() { if (geriVar) don(geri, ileri) }
    fun yinele() { if (ileriVar) don(ileri, geri) }

    // ================================================================ saklama
    fun json(): String { val st = LinkedHashMap<Stil, Int>(); val sl = JSONArray(); for (s in sayfalar) { val h = JSONArray(); for ((k, x) in s.h.entries.sortedBy { it.key }) { val o = JSONArray().put(Sayfa.s(k)).put(Sayfa.c(k)).put(st.getOrPut(x.stil) { st.size }); if (x.formul != null) o.put(if (x.dis) "d" else "f").put(x.formul); if (x.formul == null || x.dis) when (val d = x.deger) { is Deger.Sayi -> o.put("n").put(d.v); is Deger.Yazi -> o.put("s").put(d.v); is Deger.Mantik -> o.put("b").put(d.v); is Deger.Hata -> o.put("e").put(d.v); else -> {} }; h.put(o) }
            sl.put(JSONObject().put("ad", s.ad).put("h", h).put("en", JSONObject(s.en.mapKeys { it.key.toString() })).put("boy", JSONObject(s.boy.mapKeys { it.key.toString() })).put("don", JSONArray().put(s.donukS).put(s.donukC)).put("bir", JSONArray(s.birlesik.map { JSONArray(listOf(it.s1, it.c1, it.s2, it.c2)) })).put("yatay", s.yatay).also { if (s.kurallar.isNotEmpty()) it.put("kural", JSONArray(s.kurallar.map { k -> JSONArray(listOf(k.alan.s1, k.alan.c1, k.alan.s2, k.alan.c2, k.tur, k.v1, k.v2, k.renk)) })) }) }
        return JSONObject().put("v", 1).put("stiller", JSONArray(st.keys.map { JSONArray(listOf(it.kalin, it.italik, it.alti, it.yaziRenk, it.zemin, it.hiza, it.bicim, it.kenar, it.punto, it.kaydir)) })).put("sayfalar", sl).toString() }
    companion object {
        fun coz(m: String): Kitap { val o = JSONObject(m); val sa = o.getJSONArray("stiller"); val st = (0 until sa.length()).map { sa.getJSONArray(it).let { a -> Stil(a.getBoolean(0), a.getBoolean(1), a.getBoolean(2), a.getInt(3), a.getInt(4), a.getInt(5), a.getString(6), a.getBoolean(7), a.optInt(8, 11), a.optBoolean(9)) } }; val sl = o.getJSONArray("sayfalar"); val k = Kitap(ArrayList())
            for (i in 0 until sl.length()) { val x = sl.getJSONObject(i); val s = Sayfa(x.getString("ad")); val h = x.getJSONArray("h"); for (j in 0 until h.length()) { val a = h.getJSONArray(j); val t = a.optString(3); val dg = { n: Int -> when (a.optString(n)) { "n" -> Deger.Sayi(a.getDouble(n + 1)); "s" -> Deger.Yazi(a.getString(n + 1)); "b" -> Deger.Mantik(a.getBoolean(n + 1)); "e" -> Deger.Hata(a.getString(n + 1)); else -> Deger.Bos } }; s.h[Sayfa.k(a.getInt(0), a.getInt(1))] = if (t == "f" || t == "d") Hucre(a.getString(4), if (t == "d") dg(5) else Deger.Bos, st[a.getInt(2)], t == "d") else Hucre(null, dg(3), st[a.getInt(2)]) }
                x.optJSONObject("en")?.let { e -> for (n in e.keys()) s.en[n.toInt()] = e.getDouble(n).toFloat() }; x.optJSONObject("boy")?.let { e -> for (n in e.keys()) s.boy[n.toInt()] = e.getDouble(n).toFloat() }; x.optJSONArray("don")?.let { s.donukS = it.optInt(0); s.donukC = it.optInt(1) }; x.optJSONArray("bir")?.let { b -> s.birlesik = (0 until b.length()).map { b.getJSONArray(it).let { a -> Alan4(a.getInt(0), a.getInt(1), a.getInt(2), a.getInt(3)) } } }; s.yatay = x.optBoolean("yatay"); x.optJSONArray("kural")?.let { b -> s.kurallar = (0 until b.length()).map { b.getJSONArray(it).let { a -> RenkKural(Alan4(a.getInt(0), a.getInt(1), a.getInt(2), a.getInt(3)), a.getString(4), a.getString(5), a.getString(6), a.getInt(7)) } } }; k.sayfalar.add(s) }
            if (k.sayfalar.isEmpty()) k.sayfalar.add(Sayfa("Sayfa1")); return k }
        /** Sekmeli yazı (Excel panosu): tırnaklı hücre içinde satır sonu olabilir. */
        fun ayirSekme(m0: String, ayrac: Char = '\t'): List<List<String>> { val m = m0.replace("\r\n", "\n").replace('\r', '\n').removeSuffix("\n"); val l = ArrayList<List<String>>(); var r = ArrayList<String>(); val s = StringBuilder(); var i = 0; var bas = true; while (i < m.length) { val c = m[i]; if (bas && c == '"') { var j = i + 1; val t = StringBuilder(); while (j < m.length) { if (m[j] == '"') { if (j + 1 < m.length && m[j + 1] == '"') { t.append('"'); j += 2; continue }; break }; t.append(m[j++]) }; if (j < m.length && (j + 1 >= m.length || m[j + 1] == ayrac || m[j + 1] == '\n')) { s.append(t); i = j + 1; bas = false; continue } }; if (c == ayrac) { r.add(s.toString()); s.clear(); bas = true } else if (c == '\n') { r.add(s.toString()); s.clear(); l.add(r); r = ArrayList(); bas = true } else { s.append(c); bas = false }; i++ }; r.add(s.toString()); l.add(r); return l }
    }
}
