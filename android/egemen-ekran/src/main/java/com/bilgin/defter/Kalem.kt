package com.bilgin.defter

/** Listeye söylenen birkaç şeyi ayırır. Konuşurken virgül olmaz: «iki ekmek bir süt yarım kilo peynir», «süt ekmek yumurta». */
object Kalem {
    private const val SAYI = "bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli|yarim|ceyrek|\\d+(?:[.,]\\d+)?"
    private val SAYI_R = Regex("^(?:$SAYI)$"); private val OLCU = Regex("^(?:kilo|kg|gram|gr|litre|lt|paket|tane|adet|kutu|sise|kasa|koli|cuval|demet|bag|poset|torba|kavanoz|teneke|bardak|kase|dilim|bucuk|metre|top|rulo)$")
    private val AD = ("sut ekmek yumurta peynir yogurt tereyagi margarin zeytin bal recel seker tuz un pirinc bulgur makarna mercimek nohut fasulye salca domates biber patlican salatalik sogan sarimsak patates havuc kabak ispanak marul maydanoz dereotu nane limon portakal mandalina elma armut muz uzum karpuz kavun cilek kiraz visne seftali kayisi erik incir nar ceviz findik fistik badem cekirdek " +
        "kiyma et tavuk balik sucuk salam sosis pastirma cay kahve su soda kola ayran gazoz meyvesuyu maya kabartma vanilya kakao cikolata biskuvi cips dondurma sirke ketcap mayonez karabiber kimyon pulbiber kekik sumak yag aycicekyagi zeytinyagi irmik nisasta galeta krema kaymak lor kasar labne corba konserve turşu tursu pekmez tahin helva lokum " +
        "deterjan sabun sampuan peçete pecete havlu sunger bez kolonya krem tras jilet diş dis pamuk mendil camasirsuyu yumusatici ciriş kibrit cakmak mum pil ampul kablo priz fis bant yapistirici civi vida matkap tornavida boya firca rulo eldiven maske kalem defter silgi kagit makas zimba dosya kitap canta corap ayakkabi mont cadir fener ip bicak termos uyku mangal komur odun kurek tava tencere tabak catal kasik bardak " +
        "mama kum lastik antifriz silecek ilac vitamin agrikesici bant sargi termometre simit pogaca borek pide lahmacun baklava").split(" ").toSet()
    private val IKILI = setOf("dis macunu", "dis fircasi", "dis ipi", "tuvalet kagidi", "kagit havlu", "islak mendil", "camasir suyu", "bulasik deterjani", "camasir deterjani", "bulasik sungeri", "cop poseti", "cop torbasi", "domates salcasi", "biber salcasi", "zeytin yagi", "aycicek yagi", "sivi yag", "tereyagi", "kedi mamasi", "kedi kumu", "kopek mamasi", "kasar peyniri", "beyaz peynir", "lor peyniri", "toz seker", "kup seker", "pul biber", "kara biber", "maden suyu", "meyve suyu", "icme suyu", "damacana su", "kuru fasulye", "yesil biber", "kirmizi biber", "dolmalik biber", "taze sogan", "yesil sogan", "kuru sogan", "kuru uzum", "streç film", "strec film", "aluminyum folyo", "pisirme kagidi", "firin kagidi", "tras kopugu", "tras bicagi", "el sabunu", "sivi sabun", "dus jeli", "bebek bezi", "yara bandi", "uyku tulumu", "tavuk gogsu", "tavuk but", "dana kiyma", "kuzu eti", "kabartma tozu", "kuru maya", "yas maya", "turk kahvesi", "misir gevregi", "yer bezi", "cam suyu")
    private fun d(s: String) = Metin.sade(s)
    private fun kok(w: String) = w in AD
    /** Bağlaçla ayrılanlar kesindir; miktarla ya da bilinen adlarla ayrılanlar yalnız bütün sözcükler açıklanıyorsa bölünür. */
    fun ayir(m0: String): List<String> { val m = m0.trim().trimEnd('.'); val l = m.split(Regex("\\s*,\\s*|\\s+(?:ve|bir de|ile|artı)\\s+")).map { it.trim() }.filter { it.isNotEmpty() }.flatMap { p -> yleli(p).flatMap { bol(it) } }
        return if (l.size > 1 && l.all { it.split(' ').size <= 5 }) l else listOf(m) }
    /** «peçeteyle deterjan» */
    private fun yleli(p: String): List<String> { val w = p.split(' '); if (w.size != 2) return listOf(p); val x = d(w[0]); val a = listOf("yla", "yle", "la", "le").firstNotNullOfOrNull { e -> x.removeSuffix(e).takeIf { it != x && kok(it) } } ?: return listOf(p); return if (kok(d(w[1]).removeSuffix("i").let { if (kok(it)) it else d(w[1]) })) listOf(w[0].take(a.length), w[1]) else listOf(p) }
    private fun bol(p: String): List<String> { val w = p.split(Regex("\\s+")); if (w.size < 2) return listOf(p); val s = w.map { d(it) }
        // miktarla: her miktar yeni kalem başlatır («yarım kilo», «on beş yumurta» bölünmez)
        val bas = s.indices.filter { i -> SAYI_R.matches(s[i]) && (i == 0 || !SAYI_R.matches(s[i - 1])) }
        if (bas.size > 1 && bas[0] == 0) { val l = bas.mapIndexed { k, i -> w.subList(i, bas.getOrElse(k + 1) { w.size }) }; if (l.all { x -> x.count { !SAYI_R.matches(d(it)) && !OLCU.matches(d(it)) } in 1..3 }) return l.map { it.joinToString(" ") } }
        // bilinen adlarla
        val l = ArrayList<String>(); var i = 0; while (i < w.size) { var j = i; while (j < w.size && (SAYI_R.matches(s[j]) || OLCU.matches(s[j]))) j++; if (j >= w.size) return listOf(p); val n = if (j + 1 < w.size && s[j] + " " + s[j + 1] in IKILI) 2 else if (kok(s[j])) 1 else return listOf(p); l.add(w.subList(i, j + n).joinToString(" ")); i = j + n }
        return if (l.size > 1) l else listOf(p) }

    // ---- «sütü aldım», «ekmekle sütü aldık»: listede karşılığı olan yapılmamış satırlar
    private val ALDIM = Regex("^(.{2,50}?) (?:aldim|aldik|almisim|tamam|tamamdir|hallettim|hallettik|bitirdim|buldum)$"); private fun es(a: String, b: String): Boolean { var n = 0; while (n < a.length && n < b.length && a[n] == b[n]) n++; return n >= 2 && n >= minOf(a.length, b.length) - 1 && maxOf(a.length, b.length) - n <= 3 && n >= minOf(3, b.length) }
    /** Döner: işaretlenecek satırların sırası; söz bunu söylemiyorsa ya da bir parçası listede yoksa boş. */
    fun alinan(m: String, satirlar: List<Pair<String, Boolean>>): List<Int> { val g = ALDIM.find(d(m).trim(' ', '.', '!').replace(Regex("[,.]"), " ").replace(Regex("\\s+"), " "))?.groupValues?.get(1) ?: return emptyList(); val p = g.split(Regex(" (?:ve|ile|da|de) | (?=\\S+$)")).flatMap { x -> if (Regex("^\\S{3,}l[ae]$").matches(x)) listOf(x.dropLast(2).removeSuffix("y")) else listOf(x) }.map { it.trim() }.filter { it.isNotEmpty() && it !in listOf("ben", "biz", "de", "da", "simdi", "bugun") }; if (p.isEmpty()) return emptyList()
        fun bul(q: String): Int { val w = q.split(' ').filter { it.length > 1 }; return satirlar.indices.firstOrNull { i -> !satirlar[i].second && d(satirlar[i].first).split(Regex("[^\\p{L}\\d]+")).let { k -> w.isNotEmpty() && w.all { a -> k.any { es(a, it) } } } } ?: -1 }
        val butun = bul(g); if (butun >= 0) return listOf(butun); val r = p.map { bul(it) }; return if (r.any { it < 0 }) emptyList() else r.distinct() }
}
