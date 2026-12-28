package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * Uygulamanın içinde yapılan işler: «YouTube'da Orhan'ı ara, ilk videoyu aç», «Spotify'da Tarkan çal», «en yakın eczaneye yol tarifi ver», «WhatsApp'ta kardeşimi aç».
 * Düğme düğme gidilmez; uygulamanın herkese açık adresi varsa doğrudan o açılır. Hiçbir şey göndermez, satın almaz, aramaz.
 * Model yoktur; tanımadığı söze null der. Android'e bağımlı değildir.
 */
object Uygulamada {
    /** [ara]: %s yerine aranan söz konur. [cal]: «çal» denince müzik uygulamasının kendi aramasıyla başlatılır. */
    class Uyg(val ad: String, val soz: String, val paket: List<String>, val ara: String, val cal: Boolean = false, val ne: String = "sonuc", val yer: String = "", /** «en ucuz» denince adresin sonuna eklenen sıralama */ val ucuz: String = "", /** «çok satan» denince eklenen sıralama */ val cok: String = "", /** ürün söylenmediyse açılan çok satanlar sayfası */ val cokSayfa: String = "")
    private val L = listOf(
        Uyg("YouTube Music", "(?:you ?tube|yutub|yutup) (?:music|muzik)", listOf("com.google.android.apps.youtube.music"), "https://music.youtube.com/search?q=%s", true, "sarki"),
        Uyg("YouTube", "you ?tube|yutub|yutup", listOf("com.google.android.youtube"), "https://www.youtube.com/results?search_query=%s", ne = "video", yer = "youtube"),
        Uyg("Spotify", "spotify|sipotifay|spotifay", listOf("com.spotify.music"), "spotify:search:%s", true, "sarki"),
        Uyg("Haritalar", "(?:google )?(?:harita(?:lar)?|maps)", listOf("com.google.android.apps.maps"), "geo:0,0?q=%s", yer = "harita"),
        Uyg("Play Store", "(?:google )?play ?(?:store|magaza(?:si)?)", listOf("com.android.vending"), "market://search?q=%s", yer = "play"),
        Uyg("Trendyol", "trendyol", listOf("trendyol.com"), "https://www.trendyol.com/sr?q=%s", ucuz = "&sst=PRICE_BY_ASC", cok = "&sst=BEST_SELLER", cokSayfa = "https://www.trendyol.com/cok-satanlar"),
        Uyg("Hepsiburada", "hepsi ?burada", listOf("com.pozitron.hepsiburada"), "https://www.hepsiburada.com/ara?q=%s", ucuz = "&siralama=artanfiyat", cok = "&siralama=coksatan"),
        Uyg("Amazon", "amazon", listOf("com.amazon.mShop.android.shopping"), "https://www.amazon.com.tr/s?k=%s", ucuz = "&s=price-asc-rank", cok = "&s=exact-aware-popularity-rank", cokSayfa = "https://www.amazon.com.tr/gp/bestsellers"),
        Uyg("n11", "n ?11|en on bir", listOf("com.dmall.mfandroid"), "https://www.n11.com/arama?q=%s", ucuz = "&srt=PRICE_LOW", cok = "&srt=SALES_VOLUME"),
        Uyg("sahibinden", "sahibinden", listOf("com.sahibinden"), "https://www.sahibinden.com/arama?query_text_mf=%s", ucuz = "&sorting=price_asc"),
        Uyg("X", "twitter|tivitir|x", listOf("com.twitter.android"), "https://x.com/search?q=%s"),
        Uyg("TikTok", "tik ?tok", listOf("com.zhiliaoapp.musically", "com.ss.android.ugc.trill"), "https://www.tiktok.com/search?q=%s", ne = "video"),
        Uyg("Netflix", "netflix", listOf("com.netflix.mediaclient"), "https://www.netflix.com/search?q=%s"),
        Uyg("Vikipedi", "vikipedi|wikipedia", listOf("org.wikipedia"), "https://tr.wikipedia.org/w/index.php?search=%s"),
        Uyg("Google", "google|gugil|gogil|internet|chrome|krom", emptyList(), "https://www.google.com/search?q=%s", yer = "google"))
    fun bul(ad: String): Uyg? { val x = Komut.duz(ad).replace(Regex("['’].*$"), "").trim(); return L.firstOrNull { Regex("^(?:${it.soz})$").matches(x) } }

    private const val KIP = "(?:ar mısın|er misin|ır mısın|ir misin|ur musun|ür müsün|r mısın|r misin|abilir misin|ebilir misin|sana|sene|ıver|iver|uver|üver|ayım|eyim|alım|elim|ın|in|un|ün)?"
    private const val SONRA = "(?:[\\s,.;:!?]+(?:ve|sonra|ondan sonra|ardından|da|de|bir de|oradan|oradaki|orada|içinden|içindeki|şimdi|bana))*[\\s,.;:!?]+"
    private const val SAYI = "ilk|birinci|ikinci|üçüncü|dördüncü|beşinci|altıncı|sonuncu|son|en üstteki|en üst|en alttaki|en baştaki|baştaki|\\d{1,2}\\."
    private const val NE = "video|şarkı|parça|sonuç|sonuc|ürün|urun|haber|site|link|sayfa|kanal|film|dizi|bölüm|resim|fotoğraf|kişi|sohbet|mesaj|seçenek|başlık|satır|sıradaki|sıra|olan"
    /** «ilk videoyu aç», «ikinciye bas», «3. sonuca gir» */
    private val SIRA = rx("^(?:(?:şu|oradaki|ekrandaki|çıkan|gelen|karşıma çıkan|bana)\\s+)*($SAYI)(?:\\s+(?:çıkan|gelen|sıradaki))?(?:n?[ıiuü]|y[ıiuü]|y?[ae]|n[ae]|s[ıi]n[ıiae])?(?:\\s+($NE)\\p{L}{0,6})?\\s+(?:aç|bas|tıkla|dokun|gir|oynat|başlat|izle|izlet|çal|dinlet|seç|göster)$KIP(?:\\s+(?:bakalım|lütfen|hadi))?[\\s.!?]*$", true)
    private val NO = mapOf("ilk" to 1, "birinci" to 1, "en üstteki" to 1, "en üst" to 1, "en baştaki" to 1, "baştaki" to 1, "ikinci" to 2, "üçüncü" to 3, "dördüncü" to 4, "beşinci" to 5, "altıncı" to 6, "son" to -1, "sonuncu" to -1, "en alttaki" to -1)
    fun sira(m: String): Zincir.Adim.Sira? { val x = SIRA.find(m.trim()) ?: return null; val a = ZamanSoz.kucuk(x[1]!!); val n = NO[a] ?: a.trimEnd('.').toIntOrNull() ?: return null; if (n == 0 || n > 20) return null; val ne = x[2]?.let { Komut.duz(it) } ?: ""; return Zincir.Adim.Sira(n, when { ne.startsWith("video") || ne.startsWith("film") || ne.startsWith("dizi") || ne.startsWith("bolum") -> "video"; ne.startsWith("sark") || ne.startsWith("parc") -> "sarki"; else -> "sonuc" }) }

    /** Sondaki sıra sözünü ayırır: (kalan söz, sıra). */
    private fun ayir(m: String): Pair<String, Zincir.Adim.Sira?> { for (g in Regex(trDesen(SONRA), RegexOption.IGNORE_CASE).findAll(m).toList().reversed()) { val s = sira(m.substring(g.range.last + 1)) ?: continue; return m.substring(0, g.range.first).trim() to s }; return m to null }

    private const val UE = "['’]?(?:den|dan|ten|tan|de|da|te|ta|nden|ndan|nde|nda|un|ün|ın|in|u|ü|ı|i|yu|yü|yı|yi|ya|ye|a|e)?"
    private val ACIP = rx("^(?:bana |hemen |şu |benim |telefondan |telefonumdan )*(.{1,24}?)$UE\\s+(?:uygulamasını\\s+|uygulamasına\\s+)?(?:aç$KIP|açıp|gir$KIP|girip|git|gidip|geç|geçip)$SONRA(?:(?:oraya|orada|oradan|içinde|arama kısmına|arama yerine|aramaya)\\s+)?(.{2,120})$", true)
    private val ICINDE = rx("^(?:bana |hemen |şu |benim |telefondan |telefonumdan )*(.{1,24}?)['’]?(?:nden|ndan|nde|nda|den|dan|ten|tan|de|da|te|ta)\\s+(.{2,120})$", true)
    private val FIIL = rx("^(?:(?:bana|bir|şunu|şu|hemen|biraz)\\s+)*(.{1,90}?)(?:\\s+(?:diye|kelimesini|yazısını))?\\s+(ara|arat|aratır|bul|bak|yaz|aç|çal|dinlet|dinle|oynat|başlat|izlet|izle|göster|koy)$KIP(?:\\s+(?:bakalım|bakayım|lütfen|hadi|ve ara|ara))?[\\s.!?]*$", true)
    private val TUR = Regex(trDesen("\\s+(?:(?:adlı|isimli|diye)\\s+)?(?:şarkısını|şarkısı|şarkılarını|şarkıları|parçasını|parçası|albümünü|türküsünü|ilahisini|müziğini|müzikleri|videosunu|videolarını|videoları|kanalını|filmini|dizisini|klibini)$"), RegexOption.IGNORE_CASE)
    private val BOS = Regex(trDesen("^(?:müzik|şarkı|bir şey|bişey|video|şey|bunu|şunu|onu|arama|sesi?|uygulama\\p{L}*|ayarlar\\p{L}*|abonelikler\\p{L}*|geçmiş\\p{L}*|ilk.*|son.*|yeni.*|mesaj\\p{L}*|yorum\\p{L}*|bildirim\\p{L}*|sepet\\p{L}*|hesab\\p{L}*)$"), RegexOption.IGNORE_CASE)
    private val KARISIK = Regex(trDesen("(?<!\\p{L})(?:mesaj at|yorum|gönder|sil|satın|öde|sepete|abone|beğen|paylaş|hatırlat|not al|aç ve|sonra)(?!\\p{L})"), RegexOption.IGNORE_CASE)
    /** «hava durumunu», «kek tariflerini» → «hava durumu», «kek tarifleri» */
    private val BELIRTILI = Regex(trDesen("\\s\\p{L}*(?:durumu|tarifi|fiyatı|fiyatları|tarifleri|haberleri|sonuçları|yolu|videoları|listesi|makinesi|kursu|dersi|maçı|programı)n[ıiuü]$"), RegexOption.IGNORE_CASE)
    private fun aranan(s: String): String? { var x = s.trim().trim('"', '«', '»', '“', '”', ',').trim(); x = TUR.replace(x, ""); x = x.replace(Regex("['’](?:y?[ıiuü]|n[ıiuü]|n?[ıiuü]n)$"), "").trim(); if (BELIRTILI.containsMatchIn(x)) x = x.dropLast(2); return x.takeIf { it.length in 2..90 && !BOS.matches(it) && !Regex("[.!?]\\s").containsMatchIn(it) && !KARISIK.containsMatchIn(it) } }

    private fun ara(u: Uyg, s: String): Zincir.Adim = if (u.yer.isNotEmpty()) Zincir.Adim.Yerel(Komut.Ara(u.yer, s)) else Zincir.Adim.Adres(u.ad, u.paket, u.ara.replace("%s", kod(s)), "${u.ad}'${yerEki(u.ad)} «$s» arandı.")
    private fun kod(s: String) = java.net.URLEncoder.encode(s, "UTF-8").replace("+", "%20")
    private fun yerEki(a: String): String { val h = Komut.duz(a).trimEnd(); val sesli = a.lowercase(java.util.Locale("tr")).lastOrNull { it in "aeıioöuü" } ?: 'e'; return (if (h.last() in "fstkcph") "t" else "d") + if (sesli in "aıou") "a" else "e" }

    // ---- alışverişte «en ucuz»
    private val UCUZ = Regex(trDesen("(?<!\\p{L})(?:en ucuz\\p{L}*|en uygun(?:u|unu| fiyatlı\\p{L}*)?|en düşük fiyat\\p{L}*|ucuzdan pahalıya|fiyata göre)(?!\\p{L})"), RegexOption.IGNORE_CASE)
    private val FIYAT_FAZLA = Regex(trDesen("(?<!\\p{L})(?:nerede|nerde|ne kadar|kaç para|kaç lira|kaça|fiyat\\p{L}*|bul\\p{L}*|ara\\p{L}{0,8}|bak\\p{L}*|göster\\p{L}*|sırala\\p{L}*|listele\\p{L}*|hangisi|neymiş|nedir|bana|bir|var mı|olanı|olan)(?!\\p{L})"), RegexOption.IGNORE_CASE)
    /** «Trendyol'da en ucuz powerbank ne kadar» → Trendyol'da fiyata göre sıralı; mağaza söylenmezse fiyat karşılaştırma sayfası. */
    private fun ucuz(k: String): Zincir.Adim? { if (!UCUZ.containsMatchIn(k)) return null; val g = ACIP.find(k) ?: ICINDE.find(k); val u = g?.let { bul(it[1]!!) }?.takeIf { it.ucuz.isNotEmpty() }; if (g != null && u == null && bul(g[1]!!) != null) return null
        val s = FIYAT_FAZLA.replace(UCUZ.replace(if (u != null) g!![2]!! else k, " "), " ").replace(Regex("['’]\\p{L}{1,3}(?=\\s|$)|[.,!?]"), " ").replace(Regex("\\s+"), " ").trim().replace(Regex("(?<=\\p{L}{2}s[ıiuü])n[ıiuü]$"), ""); if (s.length !in 2..80 || KARISIK.containsMatchIn(s)) return null
        return if (u != null) Zincir.Adim.Adres(u.ad, u.paket, u.ara.replace("%s", kod(s)) + u.ucuz, "${u.ad}'${yerEki(u.ad)} «$s», ucuzdan pahalıya.", s) else Zincir.Adim.Adres("Akakçe", emptyList(), "https://www.akakce.com/arama/?q=" + kod(s), "«$s» için mağaza fiyatları açıldı.", s) }

    // ---- alışverişte «çok satan», «trend»
    private val COK = Regex(trDesen("(?<!\\p{L})(?:(?:en )?çok satan\\p{L}*|en çok satıl\\p{L}*|(?:en )?(?:trend|popüler|gözde)(?: olan)?|trendler\\p{L}*|en çok tercih edilen\\p{L}*|(?:en )?moda olan)(?!\\p{L})"), RegexOption.IGNORE_CASE)
    private val COK_FAZLA = Regex(trDesen("(?<!\\p{L})(?:şu an(?:da|ki)?|şimdi|bugün(?:kü)?|bu ara(?:lar)?|son zamanlarda|günün|haftanın|ürün\\p{L}*|şey\\p{L}*|neler|ne|liste\\p{L}*|sayfa\\p{L}*)(?!\\p{L})"), RegexOption.IGNORE_CASE)
    /** «Trendyol'da popüler ürünleri göster» arama sözü değil, çok satanlar sayfasıdır; ürün de söylendiyse o ürünün çok satanları. */
    private fun cokSatan(k: String): Zincir.Adim? { if (!COK.containsMatchIn(k)) return null; val g = listOfNotNull(ACIP.find(k), ICINDE.find(k)).firstOrNull { x -> bul(x[1]!!)?.cok?.isNotEmpty() == true } ?: return null; val u = bul(g[1]!!)!!; val r = g[2]!!; if (!COK.containsMatchIn(r)) return null
        val s = FIYAT_FAZLA.replace(COK_FAZLA.replace(COK.replace(r, " "), " "), " ").replace(Regex("['’]\\p{L}{1,3}(?=\\s|$)|[.,!?]"), " ").replace(Regex("\\s+"), " ").trim(); if (KARISIK.containsMatchIn(s) || s.length > 80) return null
        return if (s.length >= 2) Zincir.Adim.Adres(u.ad, u.paket, u.ara.replace("%s", kod(s)) + u.cok, "${u.ad}'${yerEki(u.ad)} çok satan «$s» açıldı.") else Zincir.Adim.Adres(u.ad, u.paket, u.cokSayfa.ifEmpty { u.ara.replace("%s", kod("çok satanlar")) }, "${u.ad}'${yerEki(u.ad)} çok satanlar açıldı.") }

    // ---- tablo, haber, kısa bilgi
    private val TABLO_EKLE = rx("^(?:bana |şu |benim )*(.{2,40}?)\\s+(?:tablosuna|tablosunun altına|tabloya|excel(?:in)?e)\\s+(?:şunu\\s+|bunu\\s+)?(.{2,140}?)\\s+(?:ekle|yaz|işle|gir|kaydet|not et)$KIP[\\s.!?]*$", true)
    private val YAPILACAK = rx("^(?:benim )?(?:notlar[ıi]mdaki |b[üu]t[üu]n |t[üu]m )?(?:yap[ıi]lacaklar[ıi]m|yap[ıi]lacaklar(?: listem| listesi)?|a[çc][ıi]k i[şs]lerim|yap[ıi]lmam[ıi][şs] i[şs]ler(?:im)?|yap(?:acakl|mam gerekenl)[ae]r(?:[ıi]m)?)(?: ne(?:ler)?(?: var| kald[ıi])?| var m[ıi]| g[öo]ster| a[çc]| listele)?\\s*[?.!]*$", true)
    private val TABLO_AC = rx("^(?:bana |şu |benim )*(.{2,40}?)\\s+(?:tablosunu|tablosuna|excelini)\\s+(?:aç|göster|bak|gir|getir)$KIP[\\s.!?]*$", true)
    private val HABER = rx("^(?:(?:bana|google'da|google’da|internette|internetten|hemen|şu|bir)\\s+)*(?:(?:bugünkü|bugünün|günün|son dakika|son|güncel|bugün|gündem|sıcak)\\s+)*(?:(.{2,40}?)\\s+)??(?:son dakika\\s+)?haber(?:ler|leri|lerini|lerine|lerinde|lerde|lere|i|e|de)?(?:\\s+(?:neler|ne var|ne|var mı|bak|oku|göster|getir|ver|söyle|özetle|aç|ara|bul|anlat|neymiş|nedir)$KIP)*[\\s.!?]*$", true)
    private val HABER_DEGIL = Regex(trDesen("(?<!\\p{L})(?:ver(?:elim|eyim)?|beni|bana|ona|annem|kardeşim|olunca|gelince|bitince|iyi|kötü|ne|bir)(?!\\p{L})"), RegexOption.IGNORE_CASE)
    private val BILGI = rx("^(?:(?:bana|şu)\\s+)*(.{2,60}?)\\s+(?:nedir|kimdir|ne demek(?:tir)?|hakkında (?:kısaca )?bilgi ver$KIP|hakkında bilgi|kim(?:di)?)[\\s.!?]*$", true)
    private val BILGI_DEGIL = Regex(trDesen("(?<!\\p{L})(?:bu|şu|o|bunu\\p{L}*|benim|senin|saat\\p{L}*|hava\\p{L}*|fiyat\\p{L}*|kaç|pilim\\p{L}*|pilin|şarjım\\p{L}*|notum\\p{L}*|numara\\p{L}*|adın|adım|şifre\\p{L}*|hatırlat\\p{L}*|bugün\\p{L}*|yarın\\p{L}*|arayan|mesaj\\p{L}*|sorun|durum\\p{L}*|ekran\\p{L}*|anlamı)(?!\\p{L})"), RegexOption.IGNORE_CASE)

    // ---- müzik: uygulama adı söylenmese de
    private val CAL = rx("^(?:(?:bana|bir|biraz|hadi|şu)\\s+)*(.{2,80}?)\\s+(?:çal|dinlet|çalar mısın|dinletir misin|dinleyelim|çalsana|dinletsene)(?:\\s+(?:bakalım|lütfen|hadi|bana))?[\\s.!?]*$", true)
    private val CAL_DEGIL = Regex(trDesen("(?<!\\p{L})(?:müziği|müzik|şarkıyı|şarkı|sonraki|önceki|(?:alarm|zil|kapı|telefon|korna|melodi)\\p{L}{0,4}|sesi|kaldığı|devam|neden|niye|ne zaman|kim|saat)(?!\\p{L})"), RegexOption.IGNORE_CASE)

    // ---- yol
    private val MESAJSIZ = rx("^([^\\s'’]{2,20}(?:\\s[^\\s'’]{2,20})?)['’]?[yn]?[ea]\\s+(?:whatsapp['’]?(?:tan|ten|dan|den)?\\s+)?(?:bir\\s+)?mesaj\\s+(?:at|yaz|gönder|yolla)(?:ar mısın|er misin|acağım|eceğim|sana|sene)?[.!]*$", true); private val WARA = rx("^([^\\s'’]{2,20}(?:\\s[^\\s'’]{2,20})?)['’]?[yn]?[ıiuü]\\s+(?:whatsapp['’]?(?:tan|ten|dan|den)?\\s+(?:görüntülü\\s+|sesli\\s+)?|görüntülü\\s+)ara(?:r mısın|sana)?[.!]*$", true)
    private val YOL = rx("^(?:(?:bana|beni|bizi|hadi|şimdi|haritada|haritadan|haritalarda|navigasyonda|google haritalarda)\\s+)*(.{2,70}?)\\s+(?:(?:kadar|giden|doğru|için)\\s+)?(?:yol tarifi(?:ni)?(?:\\s+(?:ver|al|aç|göster|çiz|bul|lazım|istiyorum)$KIP)?|nasıl (?:giderim|gidilir|gidebilirim|gideriz|gidiyorum)|navigasyon(?:u)?(?:\\s+(?:aç|başlat)$KIP)?|rota (?:çiz|oluştur|aç)$KIP|götür(?:sene|ür müsün|ür misin)?|(?:yolu|yolunu) (?:göster|tarif et|bul)$KIP)[\\s.!?]*$", true)
    private val YAKIN = rx("^(?:(?:bana|şu|buraya|haritada|haritadan)\\s+)*(?:en yakın(?:ımdaki|daki)?|yakınımdaki|yakındaki|yakınlardaki|yakınımda|yakında|buralarda|çevremdeki|etrafımdaki)\\s+(.{3,40}?)(?:\\s+(?:nerede|neresi|var mı|nerde|bul|ara|göster|hangisi|nerededir)$KIP)?[\\s.!?]*$", true)
    private val YERINE = Regex(trDesen("^(?:bura|ora|şura|nere|bunun|onun|ev sahibi)"), RegexOption.IGNORE_CASE)
    private val SESLI_BITEN = Regex("^(?:ankara|antalya|adana|bursa|konya|malatya|amasya|kutahya|sakarya|manisa|isparta|edirne|canakkale|sanliurfa|urfa|rize|nigde|osmaniye|bandirma|alanya|fethiye|sile|kale|almanya|avrupa|istasyon caddesi|.*(?:caddesi|mahallesi|sokagi|hastanesi|kalesi|fabrikasi|lokantasi|camisi|universitesi|eczane|hastane|postane|belediye|lokanta|kafe|okul|banka|adliye|pastane|kutuphane|benzinlik|otopark))$")
    /** «Korgun'a», «otogara», «hastanesine» → yalın hâli; «Ankara» olduğu gibi kalır. */
    private fun yalin(s: String): String { val x = s.trim(); if (x.contains(Regex("['’]"))) return x.replace(Regex("['’]\\p{L}{1,5}$"), ""); if (SESLI_BITEN.matches(Komut.duz(x))) return x
        return x.replace(Regex("(?<=s[ıiuü])n[ae]$|(?<=[aeıioöuü])y[ae]$|(?<=\\p{L}{2}[bcçdfgğhjklmnprsştvyz])[ae]$"), "") }

    // ---- ayar sayfaları (içlerinde bir şey değiştirilmez)
    private val SAYFA = listOf("Pil" to "pil|batarya|sarj" to "android.intent.action.POWER_USAGE_SUMMARY", "Ses" to "ses|zil sesi|titresim" to "android.settings.SOUND_SETTINGS", "Bildirimler" to "bildirim(?:ler)?" to "android.settings.NOTIFICATION_SETTINGS",
        "Ekran" to "ekran|goruntu|karanlik (?:mod|kip|tema)|yazi (?:boyutu|tipi)" to "android.settings.DISPLAY_SETTINGS", "Depolama" to "depolama|hafiza|bellek|yer" to "android.settings.INTERNAL_STORAGE_SETTINGS", "Uygulamalar" to "uygulama(?:lar)?(?!sini)" to "android.settings.APPLICATION_SETTINGS",
        "Tarih ve saat" to "tarih|saat|tarih ve saat|saat dilimi" to "android.settings.DATE_SETTINGS", "Dil" to "dil" to "android.settings.LOCALE_SETTINGS", "Klavye" to "klavye" to "android.settings.INPUT_METHOD_SETTINGS", "Güvenlik" to "guvenlik|parmak izi|ekran kilidi|kilit" to "android.settings.SECURITY_SETTINGS",
        "Erişilebilirlik" to "erisilebilirlik" to "android.settings.ACCESSIBILITY_SETTINGS", "Hesaplar" to "hesap(?:lar)?|eslesme|senkron" to "android.settings.SYNC_SETTINGS", "Telefon hakkında" to "telefon hakkinda|telefon bilgisi|surum" to "android.settings.DEVICE_INFO_SETTINGS",
        "Yazıcı" to "yazici|yazdirma" to "android.settings.ACTION_PRINT_SETTINGS", "Varsayılan uygulamalar" to "varsayilan uygulamalar?" to "android.settings.MANAGE_DEFAULT_APPS_SETTINGS", "Wi-Fi" to "wi ?-?fi|kablosuz|internet" to "android.settings.WIFI_SETTINGS", "Bluetooth" to "bluetooth|blutut" to "android.settings.BLUETOOTH_SETTINGS", "Konum" to "konum|gps" to "android.settings.LOCATION_SOURCE_SETTINGS")
    private const val AF = "(?:ac|goster|gir|bul|ara|bak|git)(?:ar misin|er misin|ir misin|abilir misin|sana|sene|iver|elim|alim)?"
    private fun ayarSayfa(k: String): Zincir.Adim? { val s = Komut.duz(k).replace(Regex("[,.!?]"), "").replace(Regex("^(?:bana |telefonun |telefonda |su )+"), "")
        for ((a, uri) in SAYFA) if (Regex("^(?:(?:${a.second})\\p{L}{0,4} ayar\\p{L}*(?: $AF)?|ayarlar['’]?\\p{L}{0,4} (?:(?:ac|gir|girip|acip) )?(?:oradan |ve )?(?:${a.second})\\p{L}{0,4}(?: (?:kismi|bolumu|sayfasi|ayar)\\p{L}*)?(?: $AF))$").matches(s)) return Zincir.Adim.Sayfa(a.first, uri); return null }

    // ---- kişiyle sohbet, kamera, yapay zekâya sorma
    private val SOHBET = rx("^(?:bana |benim )*(?:whatsapp|vatsap|watsap)['’]?(?:tan|dan|ta|da|ı aç|ı)?[\\s,]+(?:(?:oradan|orada|ve)\\s+)?(.{2,40}?)(?:['’]?(?:n?[ıiuü]n|yl[ae]|l[ae]|y?[ıiuü]|y?[ae]))?(?:\\s+(?:ile|olan))?\\s*(?:sohbetini|sohbetine|sohbeti|mesajlarını|mesajlarına|mesajlaşmasını|konuşmasını|konuşmamızı|yazışmasını|yazışmamızı|kısmını|grubunu)?\\s+(?:aç|gir|göster|bul|bak)$KIP[\\s.!?]*$", true)
    private val KAMERA = Regex("^(?:bana |hadi |bir |kamerayi ac |kamera ac )*(?:(fotograf|foto|resim|selfie|oz cekim)|(video))(?:imi|umu|mi|i|u|yu)?(?: kaydi)? (?:cek|kaydet|al|baslat)(?:er misin|elim|eyim|sene|iver)?$")
    private val SOR = rx("^(?:şunu\\s+)?(claude|klod|cloud|chat ?gpt|çet ?cipiti|gemini|cemini|copilot|deepseek|perplexity|grok)['’]?(?:yı|yi|ya|ye|a|e|den|dan)?\\s+(?:şunu\\s+|bunu\\s+|bir\\s+)?(?:sor$KIP|danış|de ki|söyle)\\s*[:,.]?\\s+(.{4,1500}?)[\\s.]*$", true)
    private val SOR2 = rx("^(claude|klod|cloud|chat ?gpt|çet ?cipiti|gemini|cemini|copilot|deepseek|perplexity|grok)['’]?(?:yı|yi|ya|ye|a|e)\\s+(.{4,1500}?)\\s+(?:diye\\s+)?(?:sor$KIP|danış)[\\s.!?]*$", true)
    private val AC_SOR = rx("^(claude|klod|cloud|chat ?gpt|çet ?cipiti|gemini|cemini|copilot|deepseek|perplexity|grok)$UE\\s+(?:uygulamasını\\s+|uygulamasına\\s+)?(?:aç$KIP|açıp|gir$KIP|girip|git|gidip)$SONRA(?:(?:(?:ona|oraya|orada|şunu|şuna|bunu)\\s+)*(?:sor|danış)$KIP\\s*[:,.]?\\s+(.{4,1500}?)|(.{4,1500}?)\\s+diye\\s+sor$KIP)[\\s.]*$", true)
    private val SOHBETCI = mapOf("klod" to "Claude", "cloud" to "Claude", "cetcipiti" to "ChatGPT", "cemini" to "Gemini")

    /** Tanınan söz için adımlar; tanınmıyorsa null. [var_]: bu adda uygulama kurulu mu. Birkaç cümle söylendiyse hepsi tanınmalıdır; aynı istek iki kez söylendiyse bir kez yapılır. */
    fun coz(metin: String, var_: (String) -> Boolean): List<Zincir.Adim>? {
        if (Genis.postaMi(metin)) listOf("Gmail", "Outlook", "E-posta").firstOrNull(var_)?.let { return listOf(Zincir.Adim.Ac(it)) }
        val m = Zincir.temizle(metin).trim(); bastan(m)?.let { s -> tek(s, var_)?.let { return it } }; tek(m, var_)?.let { return it }
        val p = m.split(Regex("(?<=[.!?])\\s+")).filter { it.isNotBlank() }; if (p.size !in 2..6) return null; val l = ArrayList<Zincir.Adim>(); var i = 0
        while (i < p.size) { val j = (p.size downTo i + 1).firstOrNull { tek(p.subList(i, it).joinToString(" "), var_) != null } ?: return null; for (a in tek(p.subList(i, j).joinToString(" "), var_)!!) if (l.lastOrNull() != a) l.add(a); i = j }
        return l
    }
    private val YERDE = L.filter { it.ucuz.isNotEmpty() || it.yer.isNotEmpty() || it.cal }.map { it to Regex("(?<!\\p{L})(?:${it.soz})['’]?(?:nden|ndan|nde|nda|den|dan|ten|tan|de|da|te|ta)(?!\\p{L})") }
    /** «Hepsiburada'da şey bak, iyisi mi sen bana Hepsiburada'da en ucuz tableti ara»: yarım kalan ilk söz atılır, son söylenen geçerlidir. İlk parça da tam bir işse dokunulmaz. */
    fun bastan(m: String): String? { val d = Komut.duz(m); if (d.length != m.length) return null
        for ((_, r) in YERDE) { val g = r.findAll(d).toList(); if (g.size < 2) continue; val i = g.last().range.first; val once = m.substring(0, i).trim().trimEnd(',', '.', ';'); val sonra = m.substring(i).trim(); if (sonra.split(' ').size < 3) return null
            val yarim = tek(once) { true }.let { l -> l == null || l.any { a -> a is Zincir.Adim.Adres && Yorum.dolgulu(java.net.URLDecoder.decode(a.uri.substringAfter("=").substringBefore("&"), "UTF-8")) } }
            return if (yarim) sonra else null }
        return null }
    /** «WhatsApp'ı aç Selim'i ara»: aramayı WhatsApp'tan yapar */
    private val WP_ARA = trR("(?iu)^whatsapp['’]?[ıiuü]? aç(?:[,.]| ve| sonra| bir de| da| ıp)? (?:sonra )?(\\p{L}+(?: \\p{L}+)?['’][yn]?[ıiuü]) ara[.!]*$")
    /** «WhatsApp'a gir», «Chrome'u başlat» */ private val GIR = trR("(?iu)^(?:bana )?(.{1,25}?)(?:['’](?:[yn]?[aeıiuü])|[yn]?[aeıiuü])? (?:gir|gir bakalım|başlat|çalıştır)$")
    private fun tek(m: String, var_: (String) -> Boolean): List<Zincir.Adim>? {
        if (m.length !in 4..400) return null
        sira(m)?.let { return listOf(it) }
        modelli(m)?.let { (x, ne) -> val l = tek(x, var_); if (l != null && l.size == 2 && l[0] is Zincir.Adim.Ac && l[1] is Zincir.Adim.Yaz) return listOf(l[0], Zincir.Adim.Model(ne), l[1]); val g = MODEL_AC.find(x.trim().trimEnd('.', '!', '?', ',')); if (g != null) return listOf(Zincir.Adim.Ac(SOHBETCI[Komut.sade(g.groupValues[1])] ?: g.groupValues[1]), Zincir.Adim.Model(ne)) }
        ARASTIR.firstNotNullOfOrNull { it.find(m.trim()) }?.let { g -> val s = g.groupValues[1].trim().trim(',', '.', ':', '"', '«', '»', ' ').replace(trR("(?iu)^(?:bana |şunu |bir )+"), ""); if (s.length in 3..200 && !trR("(?iu)^(?:bunu|şunu|onu|bu|şu|biraz|iyice|güzelce)$").matches(s)) return listOf(Zincir.Adim.Arastir(s)) }
        val (govde, sonra) = ayir(m); val k = govde.trimEnd('.', '!', '?', ',', ' '); fun son(l: List<Zincir.Adim>) = if (sonra == null) l else l + sonra
        WP_ARA.find(m.trim())?.let { return tek("${it.groupValues[1]} WhatsApp'tan ara", var_) }
        ayarSayfa(k)?.let { return listOf(it) }
        GIR.find(k)?.let { g -> val x = g.groupValues[1].trim(); if (!trR("(?iu)^(?:bu|şu|o|son|yeni|ilk)(?!\\p{L})").containsMatchIn(x) && var_(x)) return son(listOf(Zincir.Adim.Ac(x))) }
        AC_SOR.find(m)?.let { return sor(it[1]!!, (it[2] ?: it[3])!!) }
        SOR.find(m)?.let { return sor(it[1]!!, it[2]!!) }; SOR2.find(m)?.let { return sor(it[1]!!, it[2]!!) }
        KAMERA.find(Komut.duz(k).replace(Regex("[,.!?]"), ""))?.let { return listOf(Zincir.Adim.Kamera(it.groupValues[2].isNotEmpty())) }
        MESAJSIZ.find(k)?.let { g -> val x = g[1]!!.trim(); if (!trR("(?iu)^(?:bana|sana|ona|gruba|birine|bunlar|şunlar|(?:bu|şu|o)n?)(?!\\p{L})").containsMatchIn(x)) return listOf(Zincir.Adim.Sohbet(x)) }
        WARA.find(k)?.let { g -> return listOf(Zincir.Adim.Sohbet(g[1]!!.trim(), true)) }
        SOHBET.find(k)?.let { g -> val kim = g[1]!!.trim(); if (!Regex(trDesen("(?<!\\p{L})(?:ara|yaz|gönder|mesaj|sor|uygulama\\p{L}*|ayarlar\\p{L}*|durum\\p{L}*|kamera\\p{L}*|web|yeni|ilk|son)(?!\\p{L})"), RegexOption.IGNORE_CASE).containsMatchIn(kim)) return son(listOf(Zincir.Adim.Sohbet(kim))) }
        TABLO_EKLE.find(k)?.let { g -> val ad = g[1]!!.trim(); if (com.bilgin.tablo.SatirKoy.coz(g[2]!!) != null) return listOf(Zincir.Adim.TabloSatir(ad, g[2]!!.trim())) }
        Gundelik.masrafa(k)?.let { (ad, x) -> if (com.bilgin.tablo.SatirKoy.coz(x) != null) return listOf(Zincir.Adim.TabloSatir(ad, x)) }
        if (YAPILACAK.containsMatchIn(k)) return listOf(Zincir.Adim.Yapilacak)
        TABLO_AC.find(k)?.let { g -> return listOf(Zincir.Adim.TabloAc(g[1]!!.trim())) }
        Gundelik.chromeda(k)?.let { x -> Gundelik.haber(x)?.let { ko -> return listOf(Zincir.Adim.Adres("Chrome", listOf("com.android.chrome"), "https://www.google.com/search?q=" + kod(AramaYeri.haberAranan(ko)), if (ko.isEmpty()) "Haberler açıldı." else "«$ko» haberleri açıldı.")) } }
        HABER.find(k)?.let { g -> val ko = Gundelik.konu((g[1] ?: "").trim()); if (!HABER_DEGIL.containsMatchIn(ko) && !trR("(?iu)haber (?:ver|et|gönder)(?!\\p{L}*\\s)").containsMatchIn(k)) return listOf(Zincir.Adim.Haber(ko)) }
        ucuz(k)?.let { return son(listOf(it)) }; cokSatan(k)?.let { return son(listOf(it)) }
        for (g in listOfNotNull(ACIP.find(k), ICINDE.find(k))) { val u = bul(g[1]!!) ?: continue; if (u.ad == "X" && Komut.duz(g[1]!!) == "x" && !var_("X")) continue
            val f = FIIL.find(g[2]!!.trim()) ?: continue; val s = aranan(f[1]!!) ?: continue; val fiil = Komut.duz(f[2]!!)
            if (fiil == "ac" && u.yer == "google") continue      // «Chrome'da yeni sekme aç» arama değildir
            if (u.cal && fiil in listOf("cal", "dinlet", "dinle", "oynat", "baslat", "ac", "koy")) return son(listOf(Zincir.Adim.Cal(u.ad, u.paket[0], s)))
            val l = arrayListOf(ara(u, s)); if (sonra == null && u.ne == "video" && fiil in listOf("ac", "oynat", "izlet", "izle", "cal", "dinlet", "baslat", "dinle", "koy")) l.add(Zincir.Adim.Sira(1, "video")); return son(l) }
        YAKIN.find(k)?.let { g -> val s = aranan(g[1]!!); if (s != null && !YOL.containsMatchIn(k) && !KARISIK.containsMatchIn(s)) return son(listOf(Zincir.Adim.Yerel(Komut.Ara("harita", s)))) }
        YOL.find(k)?.let { g -> val y = yakini(g[1]!!.trim().replace(rx("\\s+(?:git|gideceğim|gidelim|gidiyorum|varmak)$", true), "").replace(rx("^eve$", true), "Ev")); if (y.length in 2..70 && !YERINE.containsMatchIn(y) && !KARISIK.containsMatchIn(y)) return listOf(Zincir.Adim.Adres("Haritalar", listOf("com.google.android.apps.maps"), "https://www.google.com/maps/dir/?api=1&travelmode=driving&destination=" + kod(y), "«$y» için yol tarifi açıldı.")) }
        Gundelik.haber(k)?.let { return listOf(Zincir.Adim.Haber(it)) }
        Gundelik.uzaklik(k)?.let { (x, y) -> return listOf(Zincir.Adim.Adres("Haritalar", listOf("com.google.android.apps.maps"), "https://www.google.com/maps/dir/?api=1&travelmode=driving&origin=" + kod(x) + "&destination=" + kod(y), "$x – $y yolu haritada açıldı.")) }
        BILGI.find(k)?.let { g -> val s = g[1]!!.trim(); if (!BILGI_DEGIL.containsMatchIn(s) && s.split(" ").size <= 6) return listOf(Zincir.Adim.Bilgi(s.replace(Regex("['’]\\p{L}{1,4}$"), ""))) }
        Muzik.coz(k)?.let { x -> if (x.isEmpty()) return if (k.trim().split(" ").size <= 2) null else listOf(Zincir.Adim.Yap(Is.Medya("cal"))); if (bul(x) == null && ICINDE.find(k)?.let { bul(it[1]!!) } == null) return listOf(Zincir.Adim.Cal("", "", x)) }
        CAL.find(k)?.let { g -> val s = aranan(g[1]!!); if (s != null && !CAL_DEGIL.containsMatchIn(s) && bul(s) == null) return listOf(Zincir.Adim.Cal("", "", s)) }
        return null
    }
    private fun yakini(s: String) = yalin(s.trim().replace(Regex(trDesen("^(?:en yakın|yakındaki|yakınımdaki|en yakındaki)\\s+"), RegexOption.IGNORE_CASE), ""))
    private fun sor(ad: String, ne: String): List<Zincir.Adim>? { val a = SOHBETCI[Komut.sade(ad)] ?: ad; return listOf(Zincir.Adim.Ac(a), Zincir.Adim.Yaz(ZamanSoz.buyut(ne.trim().trim('"', '«', '»')), true)) }

    // ---- «Gemini'yi aç, yüksek modelde şunu sor»
    private val MODEL = trR("(?iu)[\\s,]*(?:(?:en|daha)\\s+)?(?<!\\p{L})(yüksek|güçlü|iyi|akıllı|büyük|üst|gelişmiş|pahalı|pro|düşünen|thinking|ultra|opus|sonnet|haiku|hızlı|küçük|flash|fast)(?:\\s+olan)?\\s+(?:model|mod)(?:de|le|i|a|e|ini|inde|una|unda|una|u|da|la)?(?!\\p{L})(?:\\s+(?:seçip|seçerek|seçin|seç|geçip|geçerek|geç|kullanarak|kullanıp|kullan|alıp|al|açıp|aç|ile))?(?:\\s+(?:ve|sonra|orada|oradan))*[\\s,.;:]*")
    private val MODEL_AC = trR("(?iu)^(claude|klod|cloud|chat ?gpt|çet ?cipiti|gemini|cemini|copilot|deepseek|perplexity|grok)['’]?(?:yı|yi|ya|ye|a|e|u|ü|ı|i)?(?:\\s+(?:uygulamasını\\s+)?aç)?(?:\\s+(?:ve|sonra))?$")
    private fun modelli(m: String): Pair<String, String>? { if (!trR("(?iu)(?<!\\p{L})(?:claude|klod|cloud|chat ?gpt|çet ?cipiti|gemini|cemini|copilot|deepseek|perplexity|grok)").containsMatchIn(m.take(60))) return null; val g = MODEL.find(m.take(140)) ?: return null; val b = m.substring(0, g.range.first).trimEnd(' ', ','); val s = m.substring(g.range.last + 1).trim(); val x = Komut.duz(g.groupValues[1])
        return (if (b.isEmpty()) s else if (s.isEmpty()) b else if (trR("(?iu)(?:aç|açıp|gir|girip)$").containsMatchIn(b)) "$b, $s" else "$b $s") to (if (x in listOf("hizli", "kucuk", "flash", "fast", "haiku")) (if (x == "haiku") "haiku" else "hizli") else if (x in listOf("opus", "sonnet", "ultra")) x else "yuksek") }
    private val MODEL_AD = Regex("(?:gemini|gpt|chatgpt|claude|grok|deepseek)?[ -]?(?:\\d(?:\\.\\d)?o?)?[ -]*(?:flash|pro|ultra|opus|sonnet|haiku|fable|thinking|dusunen|hizli|fast|instant|otomatik|auto|uzman|expert)\\b|^(?:gemini|gpt|chatgpt|claude|grok)[ -]?\\d|^model")
    private val MODEL_DEGIL = Regex("yukselt|upgrade|abone|satin|dene\\b|premium|plan|fiyat|gonder|resim|goruntu|video|projeler|profil|profile")
    private fun modelPuan(s: String, ne: String): Int = if (ne == "hizli") (if (Regex("lite|instant").containsMatchIn(s)) 5 else if (Regex("flash|hizli|fast|haiku").containsMatchIn(s)) 4 else 0) else if (ne != "yuksek") (if (ne in s) 5 else 0) else if (Regex("ultra|opus").containsMatchIn(s)) 6 else if (Regex("\\bpro\\b|expert|uzman").containsMatchIn(s)) 5 else if (Regex("thinking|dusunen").containsMatchIn(s)) 4 else if (Regex("sonnet").containsMatchIn(s)) 3 else 0
    /** Ekrandaki öğelerden model düğmesi; [menu]: açılmış listeden istenen model. Bulunmazsa -1. [secili]: düğmenin yazısı zaten isteneni söylüyorsa -2. */
    fun modelSec(l: List<String>, ne: String, menu: Boolean): Int { val s = l.map { Komut.duz(it).trim() }; val a = s.indices.filter { s[it].length in 2..(if (menu) 140 else 48) && MODEL_AD.containsMatchIn(s[it]) && !MODEL_DEGIL.containsMatchIn(s[it].take(60)) }
        if (!menu) return a.firstOrNull()?.let { if (modelPuan(s[it], ne) >= 4) -2 else it } ?: -1
        return a.filter { modelPuan(s[it].take(60), ne) > 0 }.maxByOrNull { modelPuan(s[it].take(60), ne) * 100 - it } ?: -1 }

    // ---- «şunu araştır»
    private val ARASTIR = listOf(trR("(?iu)^(?:(?:bana|benim için|internette|internetten|google'da|google’da|nette|şunu|hadi|bir)\\s+)*(?:şunu\\s+)?araştır(?:\\s+(?:bakalım|bakayım|lütfen))?\\s*[:,.]\\s*(.{3,200}?)[\\s.!?]*$"),
        trR("(?iu)^(?:(?:bana|benim için|internette|internetten|google'da|google’da|nette|hadi|bir)\\s+)*(.{3,200}?)[,.?]?\\s+(?:(?:hakkında|konusunda|ile ilgili|konusunu|diye|bunu|internette|internetten|google'da|nette|biraz|bana|bir|detaylı|iyice|güzelce)\\s+)*(?:araştır(?:ma yap|ıp (?:özetle|anlat|söyle|yaz)|ır mısın|sana|ıver|ın)?|araştırma yap(?:ar mısın|sana)?)(?:\\s+(?:bakalım|bakayım|lütfen|özetle|bana|anlat|söyle))*[\\s.!?]*$"))

    // ================================================================ ekrandaki sıra
    class Oge(val yazi: String, val sol: Int, val ust: Int, val sag: Int, val alt: Int) { val en get() = sag - sol; val boy get() = alt - ust }
    private val REKLAM = Regex(trDesen("(?:^|[\\s·,-])(?:reklam|sponsorlu|sponsored|sponsor|promoted|tanıtım|ad)(?:$|[\\s·,:-])"), RegexOption.IGNORE_CASE)
    private val VIDEO = Regex(trDesen("\\d+\\s*(?:saniye|dakika|saat|sn|dk|second|minute|hour)|\\b\\d{1,2}:\\d\\d\\b|görüntüleme|izlenme|views|videoyu oynat|play video"), RegexOption.IGNORE_CASE); private val KISA_VIDEO = Regex(trDesen("shorts|kısa video"), RegexOption.IGNORE_CASE)
    /** Ekrandaki listenin [n]. öğesi (-1: sonuncusu); bulunamazsa -1 döner. Üst ve alt çubuk, küçük düğmeler, reklamlar sayılmaz. [kesin]: video denince yalnız videoya benzeyen. */
    fun sec(l: List<Oge>, n: Int, ne: String, gen: Int, yuk: Int, dp: Float, kesin: Boolean): Int {
        val a = l.withIndex().filter { (_, o) -> o.yazi.trim().length >= 3 && o.ust >= yuk * .07 && o.ust < yuk * .92 && !REKLAM.containsMatchIn(o.yazi) && (o.en >= gen * .45 && o.boy >= 52 * dp || o.en >= gen * .28 && o.boy >= 96 * dp) && o.boy < yuk * .85 }
        val v = if (ne == "video") a.filter { VIDEO.containsMatchIn(it.value.yazi) && !KISA_VIDEO.containsMatchIn(it.value.yazi) } else emptyList(); if (ne == "video" && v.isEmpty() && kesin) return -1
        val b = v.ifEmpty { a }.filter { (_, o) -> o.boy >= (if (ne == "video") 80 else 52) * dp }.ifEmpty { v.ifEmpty { a } }
        val dis = b.filter { x -> b.none { y -> y.index != x.index && y.value.sol <= x.value.sol && y.value.ust <= x.value.ust && y.value.sag >= x.value.sag && y.value.alt >= x.value.alt && (y.value.en * y.value.boy > x.value.en * x.value.boy || y.index < x.index) } }      // iç içe olanların dıştakisi
        val s = dis.sortedWith(compareBy({ (it.value.ust / (40 * dp)).toInt() }, { it.value.sol })); return (if (n < 0) s.lastOrNull() else s.getOrNull(n - 1))?.index ?: -1
    }
}
