package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * 1.0.48 — Bir solukta ya da art arda söylenen işler bütün olarak ele alınır: söz, olası bütün sınırlarından bölünür; hangi bölünüşte en çok iş anlaşılıyorsa o seçilir ve işler söylendiği sırayla yapılır.
 * İş olmayan ayrı cümle («Bugün kimler var?») öteki işin adına karışmaz, atlananlarda döner. Android'e bağımlı değildir.
 */
object Plan {
    private val ISTEK = Regex("(?iu)(?<!\\p{L})(\\p{L}{2,}?)(?:manız[ıi]|meniz[ıi]|man[ıi]|men[ıi])\\s+(?:istiyorum|isterim|istiyom|istiyoruz|rica ediyorum|rica ederim|istedim)(?!\\p{L})")
    private val SAYI_AD = "BİR|İKİ|ÜÇ|DÖRT|DÖRD|BEŞ|ALTI|YEDİ|SEKİZ|DOKUZ|ON|YİRMİ|OTUZ|KIRK|ELLİ|BUÇUK|BUÇUĞ"; private val BUYUK = Regex("(?<!\\p{L})(?:$SAYI_AD)\\p{Lu}{0,5}(?!\\p{L})|(?<=\\d['’])\\p{Lu}+(?!\\p{L})")
    /** Ses tanımanın büyük yazdığı ekler: «saat ALTIYA», «5.35'E» → «saat altıya», «5.35'e». */
    fun harf(m: String) = SONFIIL.replace(BUYUK.replace(m) { it.value.lowercase(java.util.Locale("tr", "TR")) }) { it.value.lowercase(java.util.Locale("tr", "TR")) }
    /** Cümle sonundaki kısa buyruk ad sanılıp büyük yazılmasın: «bana Sun.» → «bana sun.» */
    private val SONFIIL = Regex("(?<=\\p{Ll}[ ,])(?:Sun|Al|Ver|Gel|Git|Yap|Koy|Bak|At|Tut|Kur|Aç|Yaz|Sor|Kal|Dur|Çık|Gir|İn|Bul|Say|Oku|Söyle|Getir|Götür)(?=[.!?…]*$)")
    /** «Alarm kurmanı istiyorum» → «alarm kur» */
    fun sade(m: String) = ISTEK.replace(simdiki(kopuk(harf(m))), "$1")
    private val SIMDIKI = Regex("(?iu)(?<!\\p{L})(?<!(?:ne|niye|neden|niçin|nasıl|kimi|kime|neyi|hangisini|kaçta)\\s)(kur|aç|kapat|sil|çal|hatırlat|uyandır|gönder|kıs|yaz|ek|başlat|durdur)(?:[ıiuü]yor|l[ıi]yor|[ae]cak|l?eyecek|ayacak)s[ıiuü]n(?:[ıiuü]z)?(?!\\p{L})(?! (?:m[ıiuü]|de|diye))")
    /** «Alarm kuruyorsun», «listeye ekleyeceksin» → «alarm kur», «listeye ekle» */
    fun simdiki(m: String) = SIMDIKI.replace(m) { g -> when (g.groupValues[1].lowercase()) { "ek" -> "ekle"; else -> g.groupValues[1] } }
    private val AMA_ONCE = Regex("(?iu)^(.{6,200}?)[\\s,.]+(?:ama|fakat|yalnız) (?:ondan |bundan )?önce (.{4,200}?)[.!]*$"); private val DUSEN = Regex("(?iu)(?<!alarm )(?<!alarmı )(?<!sayaç )(?<!sayacı )(?<!hatırlatma )(?<!hatırlatıcı )(?<=[ea]) kur(?=[.!]*$)"); private val YENI_AL = Regex("(?iu)(?<!\\p{L})yeni (?:bir )?(?=alarm|hatırlatma|sayaç)")
    /** «… bir de dokuza kur»: düşen «alarm» sözü yerine konur. */
    private fun tam(x: String) = DUSEN.replace(DEKINI.replace(YENI_AL.replace(x, ""), "$1 alarmı"), " alarm kur"); private val DEKINI = Regex("(?iu)([dt][ae]ki)n[ıi](?=\\s+(?:sil|kapat|iptal))")
    private const val KISA = "kur|aç|kapat|ekle|sil|çal|hatırlat|uyandır|ara|gönder|kıs|yaz|oku|bul|göster|durdur|başlat|ertele"
    private val KOPUK = Regex("(?iu)(?<=(?:^|\\s))(?!(?:$KISA|yap|al|et|geç|gir|git|dön|dur|in|çık|bak|ver|koy|say|söyle|tamam|evet|hayır|peki|lütfen|hadi|haydi|merhaba|selam|egemen|yok|olur|olmaz|sus)[.])([\\p{L}\\d:.'’]+)(?<!(?:d[ıiuü]m|r[ıi]m|yorum|ler|lar|yor|cek|cak))[.]\\s+($KISA)(?!\\p{L})")
    /** Ses tanıma duraksamaya nokta koyar: «beşe alarm. Kur feneri aç» → «beşe alarm kur feneri aç». Yarım kalan cümle fiiliyle birleşir. */
    fun kopuk(m: String) = KOPUK.replace(m) { it.groupValues[1] + " " + it.groupValues[2].lowercase(java.util.Locale("tr", "TR")) }
    class P(val isler: List<String>, val atlanan: List<String>)
    private enum class S { CUMLE, ACIK, VE, VIRGUL, YUMUSAK }
    private class Atom(val yazi: String, /** kendinden önceki sınır */ val once: S?, val bag: String)
    private const val B = "(?iu)"; private const val SURE = "saat|dakika|dk|saniye|gün|hafta|ay|yıl|öğleden|den|dan|ten|tan"
    private val SINIR = Regex("$B(?<=[.!?…])(?<!(?:^|\\s)\\p{L}\\.)\\s+(?=[\\p{L}\\d])|\\s*[,;]\\s+(?:(?:ve |hem )?(?:bir de|bi de|bide|ayrıca|(?:on|bun)dan sonra(?: da)?|daha sonra|sonra da|sonra|ardından|arkasından)\\s+)?|\\s+(?:ve |hem )?(?:bir de|bi de|bide|ayrıca|(?:on|bun)dan sonra(?: da)?|daha sonra|ardından|arkasından|hem de)\\s+|(?<!$SURE)\\s+(?:ve )?sonra(?: da)?\\s+|\\s+ve\\s+(?!(?:bir de|bi de|sonra))")
    private val ACIK = Regex("${B}bir de|bi de|bide|ayrıca|sonra|ardından|arkasından|hem de")
    private val EMIR = Regex("$B(?<=(?:^|\\s)(?:aç|kapat|kur|sil|ekle|çal|göster|hatırlat|uyandır|gönder|durdur|kıs|yükselt|azalt|artır|kaydet|çıkar|başlat|sustur|ertele|ara|yaz|bul|iptal et|not al|not et|oku|kapa|yap|geç))\\s+(?=\\p{L}|\\d)")
    private fun atomlar(m: String): List<Atom> { val l = ArrayList<Atom>(); var i = 0; var once: S? = null; var bag = ""
        fun koy(p: String, s: S?, b: String) { var j = 0; var q = s; var c = b; for (e in EMIR.findAll(p)) { val y = p.substring(j, e.range.first).trim(); if (y.isNotEmpty()) { l.add(Atom(y, q, c)); q = S.YUMUSAK; c = " " }; j = e.range.last + 1 }; val y = p.substring(j).trim(); if (y.isNotEmpty()) l.add(Atom(y, q, c)) }
        for (g in SINIR.findAll(m)) { koy(m.substring(i, g.range.first), once, bag); bag = g.value; once = if (ACIK.containsMatchIn(g.value)) S.ACIK else if (g.value.isBlank()) S.CUMLE else if (',' in g.value || ';' in g.value) S.VIRGUL else S.VE; i = g.range.last + 1 }
        koy(m.substring(i), once, bag); return l }
    private val BAS = Regex("$B^(?:(?:ve|hem|bir de|bi de|bide|ayrıca|(?:on|bun)dan sonra(?: da)?|daha sonra|sonra da|sonra|ardından|arkasından|en son|önce|ilk önce)[ ,]+)+(?=\\p{L}|\\d)")
    /** Cümle başındaki «sonra», «bir de», «önce» işin parçası değildir. */
    fun bassiz(x: String) = BAS.replace(x, "").replaceFirstChar { if (it == 'i') 'İ' else it.uppercaseChar() }
    /** 0 anlaşılmadı, 1 kuşkulu, 2 anlaşıldı, 3 içinde söz taşıyan iş (not, mesaj, yapay zekâya soru). */
    fun puan(x0: String, simdi: An, var_: (String) -> Boolean): Int { val x = tam(bassiz(x0.trim().trim(',', ' '))); if (x.length < 2 || Isler.onay(x) != null) return 0
        if (YapayaSoz.coz(x, var_) != null) return 3; if (AramaYeri.sec(x) != null || AramaYeri.coz(x) != null || AramaYeri.haber(x) != null || TarayiciSoz.coz(x) != null) return 2
        Gunluk.coz(x)?.let { return if (it is Gunluk.G.Tut) 3 else if (it is Gunluk.G.Cevap && x.split(' ').size < 3) 0 else 2 }
        val t = Zincir.temizle(x); when (val i = Isler.coz(t, simdi)) { null -> {}; is Is.NeZaman, is Is.NotYeni, is Is.Bas -> return 0; is Is.Kur -> return if (i.suphe.isEmpty()) 2 else 1; is Is.Not, is Is.Mesaj -> return 3; else -> return 2 }
        val z = Uygulamada.coz(x, var_) ?: Zincir.coz(x, simdi, var_); if (z != null && z.none { it is Zincir.Adim.Bilinmez }) return if (z.any { it is Zincir.Adim.Yaz }) 3 else 2
        return when (val k = Komut.coz(t)) { is Komut.Yerel -> if (k.eylem != "ac" || var_(k.deger)) 2 else 0; is Komut.KisiAra -> if (KISI_ARA.containsMatchIn(x)) 2 else 1; is Komut.Ara -> 2; else -> if (AraSoz.coz(x) != null) 1 else 0 } }
    private val BAGLI = Regex("$B^(?:oraya|orada|ona|onda|burada)(?!\\p{L})|(?<!\\p{L})(?:yaz|ara|çal|bul|izle|oynat|gönder|sor|çek|paylaş)[.!?…]*$"); private val UYG_AC = Regex("$B(?<!\\p{L})(?:aç|gir|geç)[.!?…]*$")
    private val VAZ = Regex("$B(?<!\\p{L})(?:pardon|yani|yok yok|daha doğrusu|düzeltiyorum)(?!\\p{L})")      // sözünü düzeltiyor: iki iş değil (Duzelt)
    private val KISI_ARA = Regex("(?iu)['’][yn]?[ıiuü]\\s+ara[.!]*$")
    private val FIIL_SON = Regex("$B(?:^|\\s)((?:not |iptal )?\\S+)[.!?…]*$")
    fun coz(m0: String, simdi: An, var_: (String) -> Boolean): P? { val m = simdiki(kopuk(harf(m0.trim()))).let { y -> AMA_ONCE.find(y)?.let { "${it.groupValues[2]}, sonra ${it.groupValues[1]}" } ?: y }; if (m.length !in 8..600 || VAZ.containsMatchIn(m)) return null; val a = atomlar(m); if (a.size !in 2..12) return null; val n = a.size
        val son = HashMap<String, Int>(); fun p(x: String) = son.getOrPut(x) { try { puan(x, simdi, var_) } catch (_: Exception) { 0 } }
        val zn = HashMap<String, Boolean>(); fun zincir(x: String) = zn.getOrPut(x) { try { (Uygulamada.coz(x, var_) ?: Zincir.coz(x, simdi, var_))?.let { z -> z.size > 1 && z.none { it is Zincir.Adim.Bilinmez || it is Zincir.Adim.Yap && it.i !is Is.Ses && it.i !is Is.Fener && it.i !is Is.Medya && it.i !is Is.Pil } } ?: false } catch (_: Exception) { false } }
        fun birles(i: Int, j: Int): String { val s = StringBuilder(a[i].yazi); for (k in i + 1..j) s.append(a[k].bag).append(a[k].yazi); return s.toString() }
        // en ucuz bölünüş: [mal] ilk k parçanın en düşük bedeli
        class D(val bedel: Double, val onceki: Int, val soz: String?, val tasiyan: Boolean); val d = arrayOfNulls<D>(n + 1); d[0] = D(.0, -1, null, false)
        for (j in 1..n) for (i in 0 until j) { val e = d[i] ?: continue; val sinir = a[i].once; val x = birles(i, j - 1)
            if (e.tasiyan && sinir != null && sinir != S.CUMLE && sinir != S.ACIK) continue      // mesajın, notun içindeki virgül iş sınırı değildir
            fun dene(b: Double, soz: String?, t: Boolean) { val y = e.bedel + b + (if (sinir == S.YUMUSAK) .5 else .0); if (d[j] == null || y < d[j]!!.bedel - 1e-9) d[j] = D(y, i, soz, t) }
            val q = p(x); if (q > 0 && j - i > 1 && zincir(x)) dene(-(j - i) - .3, x, q == 3)      // «WhatsApp'ı aç, Orhan'a geliyorum yaz»: adımlar birbirine bağlı, bölünmez
            if (q > 0) { val icCumle = (i + 1 until j).count { a[it].once == S.CUMLE }; dene((if (q == 1) 3.0 else .0) - 1 + (if (q == 3) .0 else icCumle * 6.0) + (if (q == 3 && icCumle > 0) 1.0 else .0), x, q == 3) }
            if (j == i + 1) { if (q == 0 && j < n && a[j].once != S.CUMLE) FIIL_SON.find(birles(j, minOf(n - 1, (j until n).firstOrNull { it + 1 >= n || a[it + 1].once == S.CUMLE || a[it + 1].once == S.YUMUSAK } ?: j)))?.groupValues?.get(1)?.let { f -> val y = Bol.yalin("$x ") .trim() + " " + f; if (p(y) == 2) dene(2.5, y, false) }
                dene(if ((sinir == null || sinir == S.CUMLE) && (j == n || a[j].once == S.CUMLE)) 2.0 else 10.0, null, false) } }
        if (d[n] == null) return null; val isler = ArrayList<String>(); val atla = ArrayList<Pair<String, Boolean>>(); var k = n; while (k > 0) { val e = d[k]!!; if (e.soz != null) isler.add(0, tam(bassiz(e.soz.trim().trim(',', ';', ' ')))) else atla.add(0, a[e.onceki].yazi to ((a[e.onceki].once == null || a[e.onceki].once == S.CUMLE) && (k == n || a[k].once == S.CUMLE))); k = e.onceki }
        // «YouTube'u aç. Orhan Gencebay ara»: ikinci söz açılan uygulamaya bağlı; bölünürse nerede aranacağı kaybolur, bütün hâliyle eski yoldan gider
        for (q in 1 until isler.size) if (BAGLI.containsMatchIn(isler[q]) && UYG_AC.containsMatchIn(isler[q - 1]) && (Komut.coz(isler[q - 1]) as? Komut.Yerel)?.let { it.eylem == "ac" && var_(it.deger) } == true) return null
        if (isler.isEmpty() || isler.size == 1 && (atla.isEmpty() || atla.any { !it.second })) return null; if (atla.size > isler.size + 1) return null
        return P(Duzelt.gunTasi(isler), atla.map { it.first }) }
}
