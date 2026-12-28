package com.bilgin.egemen.ekran

import java.util.Locale

/** Söylenenin ne olduğuna karar veren kesin kurallar (model yok, anında). */
object Komut {
    /** Sürüm karşılaştırması (güncelleyici kullanır). */
    fun sayilar(s: String) = Regex("\\d+").findAll(s).map { it.value.toLong() }.take(4).toList()
    fun yeniMi(a: String, b: String): Boolean { val x = sayilar(a); val y = sayilar(b); for (i in 0 until maxOf(x.size, y.size)) { val p = x.getOrElse(i) { 0 }; val q = y.getOrElse(i) { 0 }; if (p != q) return p > q }; return false }
    sealed class K
    object Soru : K()
    object Kapat : K()
    data class Yerel(val eylem: String, val deger: String = "") : K()      // geri, ana, son, kaydir(asagi…), ac(uygulama)
    data class Ara(val yer: String, val aranan: String) : K()              // 1.0.9: YouTube / Google / Harita / Play Store'da arama; bilgisayar gerekmez, anında açılır
    data class KisiKonus(val ad: String, val istek: String) : K()         // 1.0.11: «Ahmet'i ara, yarın gelemeyeceğimi söyle» — görüşmeyi Egemen yapar
    data class KisiAra(val ad: String, val degilse: K) : K()              // 1.0.10: «Ahmet'i ara» — rehberde böyle biri yoksa [degilse] yapılır
    data class Yonet(val istek: String) : K()                              // birkaç adım isteyen iş

    private val tr = Locale("tr", "TR")
    fun kucuk(s: String) = s.trim().lowercase(tr).trimEnd('.', '!', '?', ',', ' ').replace(Regex("\\s+"), " ")
    /** Türkçe harfsiz yazılsa da anlaşılsın: «asagi in», «aşağı in» aynıdır. */
    fun duz(s: String) = kucuk(s).map { val i = "çcğgıiöoşsüu".indexOf(it); if (i >= 0 && i % 2 == 0) "çcğgıiöoşsüu"[i + 1] else it }.joinToString("")
    private val EK = Regex("['’]?(y?[iu]|n[iu])$")
    private val FIIL = Regex("\\b(ac|bas|tikla|dokun|yaz|kaydir|in|cik|git|don|gec|baslat|oynat|durdur|kapat|ara|sec|begen|buyut|kucult|gir|gonder|sil|ekle)\\b")
    private val SORU = Regex("\\b(ne|nedir|neden|niye|nasil|kim|kac|hangi|mi|mu|misin|ozetle|acikla|anlat|oner|cevir|yorumla|oku)\\b")

    /** 1.0.9: «açar mısın», «açıp», «yazıver» → «aç», «yaz»; «benim bu telefondan», «şeyi aç», «bana» gibi dolgu sözler atılır.
     *  Dolgu sözlü komut iş yerine soru sanılmıştı. */
    private val KIBAR = Regex("\\b(ac|bas|yaz|cik|sec|kapat|baslat|oynat|durdur|buyut|kucult|ekle|gonder|begen|gir|git|gid|don|gec|in|sil|ara|tikla|dokun|kaydir|bul)(y?ip|[aeiu]?r|iver(?:ir)?|[ae]bil(?:ir)?|sana)(?: m[iu]s[iu]n(?:iz)?)?\\b")
    private val DOLGU = Regex("\\bseyi? ac\\b|\\b(benim )?(bu |su )?telefon(um|umuz)?(dan|da)\\b|\\b(bana|benim icin|hemen|simdi|hadi|haydi|bakalim|tamam|olur|peki|evet|lutfen|bir zahmet)\\b|\\bm[iu]s[iu]n(iz)?\\b|^(egemen|sen)\\b")
    private val ISLER = Regex("\\b(ac|bas|tikla|dokun|yaz|kaydir|cik|git|gec|baslat|oynat|durdur|kapat|ara|sec|begen|gir|gonder|bul)\\b")
    private fun yalin(m: String) = DOLGU.replace(KIBAR.replace(duz(m).replace(Regex("[,;.!?]+"), " ")) { if (it.groupValues[1] == "gid") "git" else it.groupValues[1] }, " ").replace(Regex("\\s+"), " ").trim()

    private const val EKLER = "(?:['’]?(?:y?[iu]|[ae]|y[ae]|d[ae]n?|t[ae]n?|n[iu]n|[iu]n|n[ae]))?"
    private val ARA_BAS = Regex("^(you ?tube|yutub|yutup|haritalar|harita|google maps|maps|play ?store|play magaza|google|gugil|gogil)$EKLER (.+)$")

    /** «YouTube'u aç, oraya Orhan yaz» → YouTube'da «Orhan». Arkasında başka bir iş varsa («ilk videoyu aç») null: o adım adım yapılır. */
    fun arama(metin: String): Ara? { tekArama(metin)?.let { return it }
        // aynı istek iki kez söylenmişse («YouTube'u aç ve Orhan yaz. YouTube'da Orhan'ı ara.») sonuncusu geçer; arada başka iş varsa adım adım yapılır
        val p = metin.split(Regex("[.!?;]+\\s+")).map { it.trim() }.filter { it.isNotEmpty() }; if (p.size < 2) return null
        val l = p.map { x -> tekArama(x) ?: if (ARA_AC.containsMatchIn(yalin(x))) null else return null }; return l.last() ?: l.lastOrNull { it != null } }
    private val ARA_AC = Regex("^(you ?tube|yutub|yutup|haritalar|harita|google maps|maps|play ?store|play magaza|google|gugil|gogil)$EKLER (ac|gir)$")
    /** «Orhan'ı», «Çankırı Kalesi'ni» → aranan söz eksiz. */
    private fun eksiz(s: String) = s.trim().replace(Regex("['’](?:y?[ıiuüIİ]|n[ıiuü])$"), "")
    private fun tekArama(metin: String): Ara? {
        val h = metin.replace(Regex("[,;.!?]+"), " ").trim().split(Regex("\\s+")); val y = yalin(metin)      // y: ne istendiği, h: kullanıcının yazdığı harfler
        val m = ARA_BAS.find(y) ?: return null
        val yer = when { m.groupValues[1].let { it.startsWith("you") || it.startsWith("yut") } -> "youtube"; Regex("harita|maps").containsMatchIn(m.groupValues[1]) -> "harita"; m.groupValues[1].startsWith("play") -> "play"; else -> "google" }
        var k = m.groupValues[2].trim()
        k = k.replace(Regex("^(ac|gir|git)( (ve|sonra|da|de))?( |$)"), "").replace(Regex("^(ve |sonra |da |de )+"), "").replace(Regex("^(oraya|orada|oradan|icinde|icinden|arama( kismina| yerine| kutusuna| cubuguna)?|aramaya) "), "")
        val f = Regex("^(.+?)( diye| kelimesini| yazisini)? (yaz|ara|bul|arat)( (ve )?(ara|arat|gonder|bas))?$").find(k) ?: return null
        val a = f.groupValues[1].trim()
        if (a.isEmpty() || a.length > 80 || ISLER.containsMatchIn(a) || Regex("\\b(sonra|ve|ilk|yorum|mesaj|video|videoyu|videosunu|kanal|kanali|kanalini|not|nota|yol tarifi)$").containsMatchIn(a) || Regex("\\b(ilk|yoruma|yorumlara|mesaj|nota)\\b").containsMatchIn(a)) return null
        val ist = a.split(" "); for (i in 0..h.size - ist.size) if ((ist.indices).all { sade(h[i + it]) == sade(ist[it]) }) return Ara(yer, eksiz(h.subList(i, i + ist.size).joinToString(" ")))
        return Ara(yer, eksiz(a))
    }

    /** Arama sayfası doğrudan açılabilen uygulama: «YouTube» → youtube. */
    fun aramaYeri(ad: String): String? { val x = sade(ad).replace(" ", ""); return when { x.startsWith("youtube") && "music" !in x || x.startsWith("yutub") || x.startsWith("yutup") -> "youtube"; x == "haritalar" || x == "harita" || x == "maps" || x == "googlemaps" || x == "googleharitalar" -> "harita"; x.startsWith("playstore") || x == "googleplaystore" || x == "playmagaza" -> "play"; x == "google" || x == "chrome" || x == "krom" -> "google"; else -> null } }

    private val KISI = Regex("^(?:telefonla |rehberden )?(.{2,40}?) (?:bir )?(?:telefonla |telefondan |cepten |hoparlorden |hoparlore alip |hoparlorle )?ara$")
    private val KISI_DEGIL = Regex("\\b(google|gugil|gogil|you ?tube|yutub|yutup|harita\\w*|maps|internet\\w*|tarif\\w*|video\\w*|sarki\\w*|fiyat\\w*|haber\\w*|hava|nerede|bunu|sunu|onu|tekrar|yeniden|not\\w*|ve|sonra|ac|yaz|gir)\\b|['’]?[dt][ae]n?$")
    /** Rehberdeki kişiler: söylenen adın her sözü kişinin adında geçmeli. «annemi», «Ahmet'i», «Ayşe Hanım'ı» gibi ekler atılır; tam uyan önce gelir. */
    fun kisiBul(ad: String, l: List<Pair<String, String>>): List<Pair<String, String>> {
        val d = duz(ad).replace(Regex("['’](y?[iu]|n[iu])$"), "").replace('’', ' ').replace('\'', ' ').trim()
        val ad_ = LinkedHashSet<String>().apply { add(d); add(d.replace(Regex("(y[iu]|n[iu]|[iu])$"), "")); add(d.replace(Regex("m[iu]$"), "")); if (d.endsWith("gi")) add(d.dropLast(2) + "k"); if (' ' !in d) { add(d + "n"); add(d + "y") } }      // «Cana», «Tuncaya»: kesme işareti yokken adın son harfi ek sanılıp düşmüş olabilir
        for (a in ad_) { val w = a.split(" ").filter { it.length > 1 }; if (w.isEmpty() || a.length < 2) continue
            val u = l.filter { (n, _) -> val s = duz(n).split(Regex("[^a-z0-9]+")); w.all { x -> s.any { it == x || x.length >= 4 && it.startsWith(x) } } }
            if (u.isNotEmpty()) return u.sortedBy { if (duz(it.first) == a) 0 else duz(it.first).length }.distinctBy { it.first to it.second.filter { c -> c.isDigit() }.takeLast(10) } }
        return emptyList()
    }

    private val KONUS = Regex("^(?:telefonla |rehberden )?(.{2,40}?) (?:telefonla |telefondan )?ara(?:y[iu]p)?(?: ve| da)? (.{4,})$")
    private val KONUS_FIIL = Regex("\\b(soyle\\w*|sor\\w*|konus\\w*|iste|teyit\\w*|ogren\\w*|randevu\\w*|siparis\\w*|bildir\\w*|haber ver\\w*|ilet\\w*|de|rica\\w*|hatirlat\\w*|davet\\w*|iptal\\w*|onayla\\w*)$")
    /** Aranacak kişi ve konuşulacak konu (kullanıcının kendi harfleriyle). Google / YouTube / harita araması ya da iki ayrı iş ise null. */
    fun konusma(metin: String): KisiKonus? {
        val h = metin.replace(Regex("[,;.!?]+"), " ").trim().split(Regex("\\s+")); val y = duz(h.joinToString(" "))
        val m = KONUS.find(y) ?: return null; val ad = m.groupValues[1]
        if (KISI_DEGIL.containsMatchIn(ad) || Regex("\\b(bilgisayar\\w*|ekran\\w*)\\b").containsMatchIn(ad) || !KONUS_FIIL.containsMatchIn(m.groupValues[2])) return null
        return KisiKonus(ad, h.takeLast(m.groupValues[2].split(" ").size).joinToString(" "))
    }

    fun coz(metin: String): K {
        konusma(metin)?.let { return it }
        val s = yalin(metin); arama(metin)?.let { return it }
        // 1.0.10: bilgisayarla ilgili söz telefonda aranmaz / basılmaz; Depo hemen cevaplar («bilgisayarımın ekranını gönder», «bilgisayarın sesini kıs»)
        if (Regex("\\b(bilgisayar|asil bilgisayar|pc)\\w*").containsMatchIn(s) || Regex("\\bekran\\w*\\b.*\\b(resm|resim|goruntu|foto)\\w*.*\\b(gonder|at|yolla|goster)").containsMatchIn(s)) return Soru
        KISI.find(s)?.let { if (!KISI_DEGIL.containsMatchIn(it.groupValues[1])) return KisiAra(it.groupValues[1], Yonet(metin.trim())) }
        if (s in listOf("kapat", "cik", "cikis", "tamam kapat", "tesekkurler", "tesekkur ederim", "sus", "dur", "yeter")) return Kapat
        if (Regex("^(bir )?(geri|geri (don|git|gel|cik))$").matches(s)) return Yerel("geri")
        if (Regex("^ana (ekran|sayfa)(a|ya)?( (don|git|cik))?$").matches(s)) return Yerel("ana")
        if (Regex("^(son|acik) uygulamalar(i)?( (goster|ac))?$").matches(s)) return Yerel("son")
        Regex("^(biraz )?(daha )?(asagi|asagiya|yukari|yukariya|saga|sola)( dogru)?( (in|cik|kaydir|git|gec))?$").find(s)?.let {
            return Yerel("kaydir", mapOf("asa" to "asagi", "yuk" to "yukari", "sag" to "saga", "sol" to "sola")[it.groupValues[3].take(3)]!!)
        }
        Regex("^(.{2,40}?) (uygulamasini |programini )?ac$").find(s)?.let { m ->
            val ad = m.groupValues[1]
            if (!Regex("\\b(ve|sonra|icinde|su|bu|sunu|bunu|ilk|ikinci|ucuncu|son)\\b|['’][dt][ae]n?\\b").containsMatchIn(ad)) return Yerel("ac", if (m.groupValues[2].isNotEmpty()) ad else ad.replace(EK, "").trimEnd('\'', '’'))
        }
        if (Regex("^(?!bu|su|ekran|sayfa)[a-z0-9 ]{2,30}['’]?[dt][ae]n? .*\\bbak$").containsMatchIn(s)) return Yonet(metin.trim())      // «Instagram'da mesajlara bak»
        if (SORU.containsMatchIn(s) && !Regex("\\b(ac|tikla|bas|kaydir|yaz)$").containsMatchIn(s)) return Soru
        if (Regex("\\bnot(a|lara|uma|larima)?\\b").containsMatchIn(s)) return Soru      // «bunu not al»: Depo yapar
        if (Regex("\\b(ac|tikla|bas|dokun|kaydir|yaz|git|don|gec|baslat|oynat|durdur|ara|sec|begen|gir|kapat|gonder)$").containsMatchIn(s) || (FIIL.containsMatchIn(s) && s.contains(" ve ")) || ISLER.findAll(s).count() >= 2) return Yonet(metin.trim())
        return Soru
    }

    /** Dokunmadan önce sorulacak düğmeler (Depo da denetler; burada ikinci kilit). */
    private val RISK = Regex("(gonder|yolla|paylas|yayinla|\\bsil|kaldir|temizle|bosalt|\\bode|satin|sepet|siparis|onayla|kabul|havale|transfer|\\bpara\\b|cagri|abone|engelle|sikayet|cikis|sifirla|\\bkur$|izin|\\bsend|\\bshare|\\bpost|delete|remove|\\bpay|\\bbuy|order|confirm|accept|\\bcall|subscribe|block|log ?out|reset|install|allow)")
    private val REHBER = Regex("dialer|contacts|phone|whatsapp|telegram|messag", RegexOption.IGNORE_CASE)
    fun riskli(ad: String, paket: String = "") = ad.isBlank() || RISK.containsMatchIn(duz(ad)) || (Regex("\\b(ara|arama)\\b").containsMatchIn(duz(ad)) && REHBER.containsMatchIn(paket))
    private val YASAK = Regex("bank|garanti|ziraat|akbank|isbank|yapikredi|halkbank|vakif|enpara|papara|edevlet|enabiz|wallet|authenticator|keepass|bitwarden|1password|packageinstaller|permissioncontroller|com\\.android\\.settings", RegexOption.IGNORE_CASE)
    fun yasak(paket: String) = YASAK.containsMatchIn(paket)

    /** «youtube» → yüklü uygulamalardan en yakını. */
    fun uygulama(ad: String, liste: List<Pair<String, String>>): Pair<String, String>? = yakin(sade(ad), liste) ?: ES[sade(ad)]?.let { yakin(it, liste) }
    fun varMi(ad: String, liste: List<Pair<String, String>>) = uygulama(ad, liste) != null
    /** Okunduğu gibi yazılan ya da telefonda İngilizce adıyla duran uygulamalar. */
    private val ES = mapOf("cloud" to "claude", "klod" to "claude", "kloud" to "claude", "klaud" to "claude", "clod" to "claude", "yutub" to "youtube", "yutup" to "youtube", "vatsap" to "whatsapp", "vatsapp" to "whatsapp", "krom" to "chrome", "feysbuk" to "facebook", "cimeyil" to "gmail", "ayarlar" to "settings", "ayar" to "settings", "kamera" to "camera", "galeri" to "gallery",
        "fotograflar" to "photos", "fotograf" to "photos", "mesajlar" to "messages", "mesaj" to "messages", "rehber" to "contacts", "kisiler" to "contacts", "takvim" to "calendar", "saat" to "clock", "telefon" to "phone", "haritalar" to "maps", "harita" to "maps", "hesapmakinesi" to "calculator", "dosyalar" to "files", "dosyalarim" to "files")
    private fun yakin(a: String, liste: List<Pair<String, String>>): Pair<String, String>? {
        if (a.length < 2) return null
        return liste.map { it to sade(it.first) }.filter { (_, b) -> b == a || b.startsWith(a) || a.startsWith(b) && b.length > 3 || b.contains(a) || mesafe(a, b) <= if (a.length > 5) 2 else 1 }
            .minByOrNull { (_, b) -> (if (b == a) 0 else if (b.startsWith(a)) 1 else 5) * 100 + mesafe(a, b) }?.first
    }
    fun sade(s: String) = duz(s).filter { it.isLetterOrDigit() }
    private fun mesafe(a: String, b: String): Int {
        var o = IntArray(b.length + 1) { it }
        for (i in 1..a.length) { val y = IntArray(b.length + 1); y[0] = i; for (j in 1..b.length) y[j] = minOf(o[j] + 1, y[j - 1] + 1, o[j - 1] + if (a[i - 1] == b[j - 1]) 0 else 1); o = y }
        return o[b.length]
    }
}
