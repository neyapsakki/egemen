package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * 1.0.39 — Dağınık sözü sohbet beyni tek satırlık açık bir söze çevirir; iş yine telefonun kendi kurallarıyla yapılır.
 * Beyin uydurabilir: çıkan sözdeki her sayı, ad ve ürün kullanıcının sözünde de geçmelidir, yoksa kabul edilmez. Android'e bağımlı değildir.
 */
object Yorum {
    private val DOLGU = Regex(trDesen("(?<!\\p{L})(?:şey\\p{L}*|sen|bana|sana|burada|hepsi|yani|ya|işte|hani|falan|filan|en güzeli|en iyisi|dur|yok|ara|bul|bakalım|sonra)(?!\\p{L})"), RegexOption.IGNORE_CASE)
    /** Aranacak söz, konuşma dolgusuyla karışmış mı? */
    fun dolgulu(aranan: String): Boolean { val w = Komut.duz(aranan).split(Regex("\\s+")).filter { it.isNotEmpty() }; return DOLGU.containsMatchIn(aranan) || w.size > 7 || w.filter { it.length > 3 }.let { it.toSet().size < it.size } }
    /** Kurallar bir şey anladı ama sonuç şüpheli: beyne sorulmaya değer. */
    fun supheli(l: List<Zincir.Adim>): Boolean = l.any { a -> when (a) { is Zincir.Adim.Adres -> if (a.fiyat.isNotEmpty()) dolgulu(a.fiyat) else Regex("«(.+)»").find(a.soz)?.let { dolgulu(it.groupValues[1]) } == true
        is Zincir.Adim.Yerel -> (a.k as? Komut.Ara)?.let { dolgulu(it.aranan) } == true; is Zincir.Adim.Yaz -> a.ara && dolgulu(a.metin); is Zincir.Adim.Cal -> dolgulu(a.aranan); is Zincir.Adim.Bilinmez -> true; is Zincir.Adim.Haber -> a.konu.split(' ').size > 3; else -> false } }

    /** Söz bir iş istiyor olabilir mi? Değilse beyin doğrudan sohbet eder, beklenmez. */
    private val ISTEK = Regex("(?<!\\w)(?:ara|bul|ac|bak|yaz|not|ekle|kaydet|koy|cal|kur|haber|hatirla|unut|aklimda|goster|kaldir|uyandir|uyar|kalk|lazim|gerek|de ki|soyle|yak|sondur|satil|gidi|giderim|gonder|mesaj|al|alalim|alacak|bitmis|kalmamis|verdim|odedim|hava|yagmur|nerede|nerde|yol|patlat|cek|isle|at|listele|en ucuz|satan|moda|trend)(?!r?mi\\w)\\w{0,8}(?!\\w)")
    fun istek(soz: String) = ISTEK.containsMatchIn(Komut.duz(soz)) && soz.length <= 300
    /** Beyne verilen kısa talimat; 40 dağınık sözle ölçüldü. */
    const val TALIMAT = """Kullanıcının dağınık sözünü tek satır açık komuta çevir. Yalnız komutu yaz, başka bir şey yazma. Dolgu sözleri at. Kendini düzelttiyse son söylediğini al. Söylenmeyen saati, sayıyı, adı ekleme; söylenen şeylerin hepsini yaz.
Kalıplar:
<uygulama>'da <aranan> ara
<mağaza>'da en ucuz <ürün> ara
<mağaza>'da çok satan <ürün> ara
<uygulama>'da <şarkı ya da sanatçı> çal
en yakın <yer> nerede
<yer> yol tarifi
<uygulama> aç
<gün> <saat> <iş> hatırlat
<süre> sonra <iş> hatırlat
<gün> <saat> beni uyandır
alışveriş listesine <şeyler> ekle
not al: <yazı>
<kişi> ara
<kişi> kişisine <mesaj> yaz
<yer> <tutar> lira masraf yaz
<yer> <gün> hava nasıl
Hiçbirine uymuyorsa, soru ya da sohbetse yalnız SOHBET yaz.
Örnekler:
«n11 de şey ara dur en iyisi sen n11 de en ucuz matkabı bul bana» → n11'de en ucuz matkap ara
«amazona gir bak neler çok satılıyor» → Amazon'da çok satan ürünler ara
«spotifydan bi müslüm gürses koy» → Spotify'da Müslüm Gürses çal
«ya yarın sabah dokuz gibi şey vardı ya fatura onu unutturma bana» → yarın 09:00 fatura hatırlat
«cuma beşte yok altıda servise gideceğim aklında olsun» → cuma 18:00 servise git hatırlat
«yirmi dakikaya makarnaya bak de» → 20 dakika sonra makarnaya bak hatırlat
«ayşeye de ki akşam geç kalacağım» → Ayşe kişisine akşam geç kalacağım yaz
«markete iki yüz lira verdim bi kenara yaz» → market 200 lira masraf yaz
«yarın yedi buçukta kalkmam lazım» → yarın 07:30 beni uyandır
«süt bitmiş ekmek de yok» → alışveriş listesine süt, ekmek ekle
«izmirde yarın yağmur var mı» → İzmir yarın hava nasıl
«kombinin garantisi marta kadarmış bi kenara yaz» → not al: kombinin garantisi marta kadar
«karadelik nedir» → SOHBET
«sence hangisi daha iyi» → SOHBET"""

    // 1.0.40'ta denendi, konmadı: beyni kalıba zorlamak (ResponseFormat.regex) hiç görülmemiş 40 sözün 39'unda sonucu değiştirmedi, birinde bozdu.
    private val NOT_SOZU = rx("[\\s,.]*(?:(?:onu|bunu|şunu|bi|bir)\\s+)*(?:(?:bi|bir)\\s+)?(?:yere|kenara|köşeye|nota|notlara|notlarıma)?\\s*(?:not\\s+(?:al|et|düş)|yaz|kaydet)(?:\\p{L}{0,6})?(?:\\s+bakalım)?[\\s.!]*$", true); private val NE_ZAMAN = Regex("\\b(?:yarin|bugun|dun|obur gun|haftaya|hafta sonu|ay sonu|ay basi|yil sonu|yilbasi|pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar|ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik)")
    /** Beyin notu kısaltırken günü düşürdüyse («ay sonunda sigorta bitiyor» → «sigorta bitiyor») kullanıcının kendi sözü yazılır. */
    fun tamamla(soz: String, k: String): String { if (!k.startsWith("not al:", true)) return k; val a = NE_ZAMAN.findAll(Komut.duz(soz)).map { it.value }.toSet(); val b = Komut.duz(k); if (a.all { it in b }) return k; val y = NOT_SOZU.replace(Duzelt.coz(soz).trim(), "").trim().trim(',', '.', ' '); return if (y.length < 4) k else "not al: $y" }
    /** Beynin cevabından açık söz; «SOHBET» ya da birden çok satırsa null. */
    fun coz(cevap: String): String? { val s = cevap.trim().trim('«', '»', '"', '*', ' ').removePrefix("→").trim(); if (s.isEmpty() || s.contains("SOHBET", true) || s.lines().count { it.isNotBlank() } > 1) return null; return s.trim('«', '»', '"', '*', '.', ' ').takeIf { it.length in 3..300 } }

    private val BILINEN = Regex("^(?:ara|bul|ac|hatirlat|uyandir|beni|sonra|ekle|al|not|yaz|kisisine|lira|tl|masraf|hava|nasil|en|ucuz|cok|satan|urun\\w*|alisveris|listesine|listesi|da|de|dan|den|ve|bugun|sabah|aksam|ogle\\w*|gece|saat|dakika|bir|sirala|icin|ile|goster|liste|haber\\w*|yol|tarifi|en|yakin|yakinda|nerede|uygun|cal|trend\\w*)$")
    private fun kok(w: String) = if (w.length <= 4) w.take(3) else w.take(maxOf(3, minOf(5, w.length - 2)))
    /** Uydurma var mı? Boşsa yok; doluysa sözde geçmeyen sözcükler. */
    /** Söylenen «sabah», «öğlen» beynin seçtiği saati karşılıyor mu; saat onayda zaten gösterilir. */
    private fun vakit(asil: String, w: String): Boolean { val s = w.substringBefore(':').toIntOrNull() ?: return false; if (!w.endsWith(":00")) return false; return "sabah" in asil && s in 7..9 || Regex("\\bogle").containsMatchIn(asil) && s in 12..13 || "aksam" in asil && s in 18..20 || "gece" in asil && s in 21..23 }
    /** Beynin kalıbı telefonun işine çevrilir; hazır kuralların başka türlü okuyacağı iki kalıp: mesaj ve masraf. */
    fun dogrudan(k: String): List<Zincir.Adim>? { MESAJ.find(k.trim())?.let { g -> return listOf(Zincir.Adim.Yap(Is.Mesaj(ZamanSoz.buyut(g[1]!!.trim()), ZamanSoz.buyut(g[2]!!.trim()), false))) }
        MASRAF.find(k.trim())?.let { g -> val y = trR("(?iu)(?<=\\p{L}{3})(?:y[ae]|(?<=[bcçdfgğhjklmnprsştvyz])[ae])$").replace(g[1]!!.trim(), ""); return listOf(Zincir.Adim.TabloSatir("masraf", "$y ${g[2]} lira")) }; return null }
    private val MESAJ = rx("^(.{2,30}?)\\s+kişisine\\s+(.{1,300}?)\\s+(?:yaz|gönder|söyle|de)[.]?$", true); private val MASRAF = rx("^(.{2,40}?)\\s+(\\d[\\d.,]*)\\s*(?:lira|tl)\\s+masraf(?:a)?\\s+(?:yaz|ekle|işle)[.]?$", true)
    fun uydurma(soz: String, komut: String): List<String> { val asil = Komut.duz(Gundelik.magazalar(soz)); val bitisik = asil.replace(Regex("[^a-z0-9]"), ""); val sayilar = sayi(soz)
        return Komut.duz(komut).replace(Regex("['’]\\w{1,4}"), " ").split(Regex("[^a-z0-9:.]+")).map { it.trim('.', ':') }.filter { it.isNotEmpty() }.filter { w -> if (w[0].isDigit()) !(vakit(asil, w) || w in asil || w.split(':', '.').map { it.trimStart('0') }.filter { it.isNotEmpty() }.all { it in sayilar }) else !BILINEN.matches(w) && kok(w) !in bitisik } }
    private val AD = mapOf("bir" to 1, "iki" to 2, "uc" to 3, "dort" to 4, "dord" to 4, "bes" to 5, "alti" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9, "on" to 10, "yirmi" to 20, "otuz" to 30, "kirk" to 40, "elli" to 50, "altmis" to 60, "yetmis" to 70, "seksen" to 80, "doksan" to 90, "yuz" to 100, "bin" to 1000, "bucuk" to 30, "ceyrek" to 15, "yarim" to 30)
    /** Sözde geçen bütün sayılar: yazıyla söylenenler, birleşikleri ve öğleden sonraki karşılıkları. */
    private fun sayi(soz: String): Set<String> { val o = HashSet<String>(); var t = 0; var acik = false; fun koy(n: Int) { o.add("$n"); if (n in 1..11) o.add("${n + 12}") }; fun bitir() { if (acik) koy(t); t = 0; acik = false }
        for (w in Komut.duz(soz).split(Regex("[^a-z0-9]+")).filter { it.isNotEmpty() }) { val r = Regex("^\\d+").find(w); if (r != null) { bitir(); r.value.take(8).toIntOrNull()?.let { koy(it) }; continue }
            val n = AD.entries.filter { (a, _) -> w == a || w.startsWith(a) && w.length - a.length <= 3 }.maxByOrNull { it.key.length }?.value; if (n == null) { bitir(); continue }; koy(n); if (n == 1000) t = maxOf(1, t) * 1000 else if (n == 100) t = t / 1000 * 1000 + maxOf(1, t % 1000) * 100 else t += n; acik = true; o.add("$t") }
        bitir(); return o }
}
