package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/** Sayfadan yazı ayıklama ve sorulana uyan cümleleri seçme. Cümleler sayfada yazdığı gibidir, uydurulmaz. */
object Ozetle {
    private val BOS_ETIKET = Regex("(?is)<(script|style|noscript|svg|form|nav|footer|header|aside|button|iframe|select|figure)\\b.*?</\\1>|<!--.*?-->")
    /** Uzun cevabın ilk cümlesi. */
    fun kisa(m: String): String { val s = m.lines().first { it.isNotBlank() }.trim(); val x = Regex("^(.{12,}?[.!?])(?:\\s|$)").find(s)?.groupValues?.get(1) ?: s; return if (x.endsWith(":")) m.lines().filter { it.isNotBlank() }.take(2).joinToString(" ").replace("• ", "") else x }
    /** 1.0.47: uzun yazının kendi cümlelerinden en önemli [n] tanesi, yazıdaki sırasıyla. Dil modeli kullanmaz, cümle uydurmaz. */
    fun ozet(parcalar: List<String>, n: Int = 4): List<String> { val c = parcalar.flatMap { it.replace(Regex("\\s+"), " ").trim().split(Regex("(?<=[.!?…])\\s+(?=[\\p{Lu}«\"0-9])")) }.map { it.trim() }.filter { it.length in 35..320 && it.split(' ').size >= 6 && it.last() in ".!?…»\"" }.distinct().take(220).let { h -> h.filter { x -> h.count { y -> y !== x && benzer(x, y) } < 2 } }; if (c.size <= n) return c      // aynı kalıptan üç ve üstü cümle menü ya da liste satırıdır
        fun s(x: String) = com.bilgin.egemen.ekran.Komut.duz(x).split(Regex("[^a-z0-9]+")).filter { it.length > 3 && it !in DURAK }.map { it.take(6) }
        val say = HashMap<String, Int>(); c.forEach { x -> s(x).toSet().forEach { say[it] = (say[it] ?: 0) + 1 } }
        val p = c.mapIndexed { i, x -> val w = s(x).toSet(); i to (if (w.isEmpty()) 0.0 else w.sumOf { (say[it]!! - 1).toDouble() } / Math.sqrt(w.size + 3.0)) * (if (i == 0) 1.5 else if (i < 3) 1.2 else 1.0) }
        val al = ArrayList<Int>(); for ((i, _) in p.sortedByDescending { it.second }) { if (al.none { benzer(c[it], c[i]) }) al.add(i); if (al.size == n) break }; return al.sorted().map { c[it] } }
    private val BLOK = Regex("(?is)<(p|li|h2|h3|td|dd)\\b[^>]*>(.*?)</\\1>")
    private val AD = mapOf("nbsp" to " ", "amp" to "&", "quot" to "\"", "lt" to "<", "gt" to ">", "apos" to "'", "rsquo" to "’", "lsquo" to "‘", "ldquo" to "“", "rdquo" to "”", "ndash" to "–", "mdash" to "—", "hellip" to "…", "deg" to "°", "uuml" to "ü", "Uuml" to "Ü", "ouml" to "ö", "Ouml" to "Ö", "ccedil" to "ç", "Ccedil" to "Ç", "times" to "×", "euro" to "€", "bull" to "•", "acirc" to "â", "icirc" to "î", "laquo" to "«", "raquo" to "»")
    fun coz(s: String) = Regex("&(#x?[0-9a-fA-F]{1,6}|[a-zA-Z]{2,8});").replace(s) { val x = it.groupValues[1]; if (x[0] == '#') (if (x.getOrNull(1) in listOf('x', 'X')) x.drop(2).toIntOrNull(16) else x.drop(1).toIntOrNull())?.takeIf { n -> n in 1..0x10FFFF }?.let { n -> String(Character.toChars(n)) } ?: " " else AD[x] ?: it.value }
    fun duzYazi(h: String) = coz(h.replace(Regex("(?i)<br\\s*/?>"), " ").replace(Regex("<[^>]+>"), "")).replace(Regex("[\\s\\u00a0\\u200b]+"), " ").replace(Regex("\\s*\\[\\d+\\]"), "").trim()
    /** Sayfanın okunacak parçaları. */
    fun parcalar(html: String): List<String> { val g = BOS_ETIKET.replace(html.take(900_000), " "); return BLOK.findAll(g).map { duzYazi(it.groupValues[2]) }.filter { it.length in 40..1800 && it.count { c -> c.isLetter() } > it.length * .55 }.distinct().take(400).toList() }

    private val DURAK = "ve ile bir bu su o da de mi mu ne nasil neden nicin nedir kac kadar icin en cok daha gibi olarak olan var yok hangi hangisi bana hakkinda ilgili arastir bul bak internette internetten google bilgi acaba olur oluyor".split(" ").toSet()
    fun sozler(soru: String) = Komut.duz(soru).split(Regex("[^a-z0-9]+")).filter { (it.length > 2 || it.any { c -> c.isDigit() }) && it !in DURAK }.distinct()
    private fun kok(w: String) = if (w.length <= 4) w else w.take(maxOf(4, (w.length * 3 + 3) / 4))
    private val COP = Regex("çerez|cookie|gizlilik|abone ol|üye ol|giriş yap|tıklayın|tıklayınız|sepete|kampanya|hemen al|copyright|tüm hakları|bizi takip|iletişime geç|whatsapp hattı|javascript|yorum yap|reklam|bu yazı(?:da|mızda)|bu içerik|okumaya devam|devamını oku|göz at(?:abilir|ın)|inceleyebilir|inceleyin|(?<!\\p{L})öğrenin(?!\\p{L})|(?:açıkla|anlat|incele|paylaş)(?:nıyor|ılıyor|niyor|iliyor|dık|tık|yoruz)|(?:bu )?videoda .{0,30}(?:an|bölüm) var|önemli an var|ilgili diğer tartışmalar|(?:yazı|makale|rehber|içeriğ)\\p{L}*(?:mız|miz)(?!\\p{L})|anlamak için .{0,60}yöntemler\\.$", RegexOption.IGNORE_CASE)
    private val ON = Regex("(?iu)^(?:.{0,90}?\\d+\\s+(?:yıl|ay|hafta|gün|saat|dakika) önce|\\d{1,2}\\s+\\p{L}{3,8}\\s+20\\d{2})\\s*[—–·-]*\\s*")
    /** Ekrandaki sayfanın paragrafları: satır içinde bölünmüş yazılar (koyu, bağlantı) birleştirilir. */
    fun bloklar(k: Fiyat.Dal): List<String> { val l = ArrayList<String>(); gez(k, l); return l.distinct() }
    private fun duz(d: Fiyat.Dal): String = (listOf(if (d.cocuk.isEmpty()) d.yazi else "") + d.cocuk.map { duz(it) }).filter { it.isNotBlank() }.joinToString(" ").replace(Regex("\\s+"), " ").trim()
    private fun gez(d: Fiyat.Dal, l: ArrayList<String>) { val y = if (d.cocuk.isEmpty()) d.yazi.trim() else duz(d); if (y.length <= 700 || d.cocuk.isEmpty()) { if (y.length >= 35) l.add(y) } else d.cocuk.forEach { gez(it, l) } }
    // Arama sayfasında cümleye yapışan başlık, adres ve etiketler
    private val VURGU = Regex("(?iu)\\s*\\[Vurgu (?:başlangıcı|sonu)\\]\\s*"); private val BASLIKLI = Regex("(?iu)^.*(?:Bu sonuç hakkında|Web sonuçları|(?<!\\p{L})(?:AI|Yapay Zek[aâ]) (?:Bakışı|Genel Bakış))\\s*"); private val VIDEO = Regex("(?iu)yükleyen:|platform:|youtube|https?://|^\\d{1,2}:\\d\\d\\s|^(?:Resimler|Görseller|Videolar)\\s")
    /** Yarım kalan, başı kesik ya da büyük harfle bağıran cümle: yerine sağlamı varsa alınmaz. */
    private fun kesik(c: String) = c.endsWith("...") || c.endsWith("…") || c.first().isLowerCase() || c.startsWith("#") || c.count { it.isLetter() }.let { h -> h > 0 && c.count { it.isUpperCase() } * 2 > h }
    fun sadelestir(p: String) = BASLIKLI.replace(VURGU.replace(p, " "), "").replace(Regex("\\s+([.,;:!?])"), "$1").trim()
    fun cumleler(p0: String): List<String> = sadelestir(p0).let { p -> p.split(Regex("(?<=[.!?…])\\s+(?=[\\p{Lu}\\d\"“«])")).map { ON.replaceFirst(it.trim(), "").trim() }.filter { it.length in 35..340 && it.last() in ".!?…”\"" && !VIDEO.containsMatchIn(it) } }
    /** «Neden» sorusunda sebep söyleyen cümle öne geçer. */
    private val SEBEP = Regex("(?iu)çünkü|nedeni|sebebi|sayesinde|nedeniyle|dolayı|yüzünden|kaynaklan|(?:dığı|diği|duğu|düğü|tığı|tiği|tuğu|tüğü|ması|mesi) için(?!\\p{L})|(?:oluştur|engelle|önle|sağla)\\p{L}*[.]")
    /** Bir sayfadan sorulana en çok uyan en fazla [en] cümle; hiçbiri yeterince uymuyorsa boş. */
    fun sec(parca: List<String>, soru: String, en: Int = 2, gevsek: Boolean = false): List<String> { val s = sozler(soru).map { kok(it) }; if (s.isEmpty()) return emptyList(); val sayi = Regex("(?iu)(?<!\\p{L})(?:kaç|ne kadar|kaça|yüzde kaç|fiyat\\p{L}*|ömrü|süre\\p{L}*|ne zaman|hangi yıl)").containsMatchIn(soru); val neden = Regex("(?iu)(?<!\\p{L})(?:neden|niye|niçin|sebebi|nedeni)(?!\\p{L})").containsMatchIn(soru)
        val l = parca.take(200).flatMapIndexed { i, p -> cumleler(p).map { it to i } }.distinctBy { it.first }.filter { !COP.containsMatchIn(it.first) && !it.first.endsWith("?") }.map { (c, i) -> val d = Komut.duz(c).split(Regex("[^a-z0-9]+")); val u = s.count { w -> d.any { it.startsWith(w) } }; Triple(c, i, u * 10.0 / s.size + (if (sayi && c.any { it.isDigit() }) 3.0 else 0.0) + (if (i < 4) 1.0 else 0.0) - (if (kesik(c)) 6.0 else 0.0) + (if (neden && SEBEP.containsMatchIn(c)) 3.0 else 0.0) - (if (c.length > 240) 1.0 else 0.0) - (if (c.count { it == ',' } > 6) 1.5 else 0.0)) }
        val esik = if (s.size == 1) 10.0 else if (s.size == 2) 10.0 else if (gevsek) 5.0 else 6.0
        val iyi = l.filter { x -> val d = Komut.duz(x.first).split(Regex("[^a-z0-9]+")); s.count { w -> d.any { it.startsWith(w) } } * 10.0 / s.size >= esik - .01 }.sortedByDescending { it.third }; val c = ArrayList<Triple<String, Int, Double>>(); for (x in iyi) { if (c.size >= en) break; if (c.none { benzer(it.first, x.first) }) c.add(x) }; val sag = c.filter { !kesik(it.first) }; return (if (sag.size >= 2) sag else c).sortedBy { it.second }.map { it.first } }
    /** Sayfanın başındaki sağlam cümleler, sorudaki sözlerin yarısı geçmese de: kısa cevabı yazan beyin bunlardan seçer. */
    fun bastan(parca: List<String>, soru: String, en: Int = 8): List<String> { val s = sozler(soru).map { kok(it) }; if (s.isEmpty()) return emptyList(); return parca.take(24).flatMap { cumleler(it) }.distinct().filter { c -> !COP.containsMatchIn(c) && !kesik(c) && !c.endsWith("?") && Komut.duz(c).split(Regex("[^a-z0-9]+")).let { d -> s.any { w -> d.any { it.startsWith(w) } } } }.take(en) }
    /** Aynı bilginin başka sayfadaki tekrarı */
    fun benzer(a: String, b: String): Boolean { val x = Komut.duz(a).split(Regex("[^a-z0-9]+")).filter { it.length > 3 }.toSet(); val y = Komut.duz(b).split(Regex("[^a-z0-9]+")).filter { it.length > 3 }.toSet(); return minOf(x.size, y.size).let { n -> n > 0 && x.count { it in y } * 10 >= n * 7 } }
}
