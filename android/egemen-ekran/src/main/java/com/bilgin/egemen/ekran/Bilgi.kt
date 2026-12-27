package com.bilgin.egemen.ekran

import android.os.Handler
import android.os.Looper
import org.json.JSONObject
import org.xmlpull.v1.XmlPullParser
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.util.concurrent.Executors

/** İnternetten kısa bilgi: haber başlıkları (Google Haberler'in herkese açık yayını) ve Vikipedi özeti. Ücretsizdir, hesap istemez; yalnız sorulan söz gider. */
object Bilgi {
    class Haber(val baslik: String, val kaynak: String, val an: Long, val adres: String, /** haberin kendi bir iki cümlelik açıklaması */ val ozet: String = "")
    class Bulgu(val yazi: String, val kaynak: String, val adres: String, /** gösterilmez, yalnız kısa cevabı yazan beyne verilir */ val ek: Boolean = false)
    class Ozet(val ad: String, val yazi: String, val adres: String)
    private val hv = Executors.newFixedThreadPool(2); private val ana = Handler(Looper.getMainLooper())
    private fun kod(m: String) = URLEncoder.encode(m, "UTF-8")
    private fun <T> al(adres: String, coz: (java.io.InputStream) -> T, sonra: (T?) -> Unit) = hv.execute { val r = bir(adres, coz) ?: run { Thread.sleep(700); bir(adres, coz) }; ana.post { sonra(r) } }
    private fun <T> bir(adres: String, coz: (java.io.InputStream) -> T): T? = try { val h = (URL(adres).openConnection() as HttpURLConnection).apply { connectTimeout = 8000; readTimeout = 10000; setRequestProperty("User-Agent", "Egemen/1.0 (Android; kisisel kullanim)"); setRequestProperty("Accept-Language", "tr") }; try { if (h.responseCode == 200) h.inputStream.use(coz) else { android.util.Log.w("EgemenAg", URL(adres).host + " " + h.responseCode); null } } finally { h.disconnect() } } catch (e: Exception) { android.util.Log.w("EgemenAg", URL(adres).host + " " + e.javaClass.simpleName); null }

    /** Günün haberleri: üç ayrı kaynağın kendi yayınından, sırayla birer tane; her birinin açıklaması da gelir. Konu söylenirse Google Haberler'in başlıkları. */
    private val KAYNAK = listOf("AA" to "https://www.aa.com.tr/tr/rss/default?cat=guncel", "NTV" to "https://www.ntv.com.tr/gundem.rss", "TRT Haber" to "https://www.trthaber.com/manset_articles.rss")
    fun haber(konu: String, sonra: (List<Haber>?) -> Unit) { if (konu.isNotBlank()) return haberAra(konu, sonra)
        val g = arrayOfNulls<List<Haber>>(KAYNAK.size); var kalan = KAYNAK.size; for ((i, k) in KAYNAK.withIndex()) hv.execute { val l = bir(k.second) { yayinCoz(it, k.first) }; ana.post { g[i] = l; if (--kalan == 0) { val h = sirala(g.map { it ?: emptyList() }); if (h.size >= 3) sonra(h) else haberAra("", sonra) } } } }
    /** Kaynaklardan sırayla birer haber; aynı olay iki kaynakta varsa bir kez. */
    fun sirala(g: List<List<Haber>>, en: Int = 6): List<Haber> { val l = ArrayList<Haber>(); for (i in 0 until (g.maxOfOrNull { it.size } ?: 0)) for (k in g) { val h = k.getOrNull(i) ?: continue; if (l.size < en && l.none { com.bilgin.soz.Ozetle.benzer(it.baslik, h.baslik) }) l.add(h) }; return l }
    /** Haber kaynağının kendi yayını (RSS ya da Atom): başlık, açıklama, saat, adres. Yayın yalnız özet verir. */
    fun yayinCoz(i: java.io.InputStream, kaynak: String, en: Int = 12): List<Haber> { val x = org.xmlpull.v1.XmlPullParserFactory.newInstance().newPullParser(); x.setInput(i, null); val l = ArrayList<Haber>(); var ic = false; var b = ""; var o = ""; var t = ""; var a = ""
        while (x.next() != XmlPullParser.END_DOCUMENT && l.size < en) when (x.eventType) { XmlPullParser.START_TAG -> { val n = x.name; if (n == "item" || n == "entry") { ic = true; b = ""; o = ""; t = ""; a = "" } else if (ic) when (n) { "title" -> if (b.isEmpty()) b = x.nextText(); "description", "summary" -> o = x.nextText(); "pubDate", "published" -> t = x.nextText(); "link" -> { val h = x.getAttributeValue(null, "href"); if (h != null) a = h else a = x.nextText() } } }
            XmlPullParser.END_TAG -> if (x.name == "item" || x.name == "entry") { ic = false; val bb = com.bilgin.soz.Ozetle.duzYazi(b); val oo = com.bilgin.soz.Ozetle.duzYazi(o.replace(Regex("(?s)<!--.*?-->"), "")); if (bb.length > 8 && a.trim().startsWith("http")) l.add(Haber(bb, kaynak, zaman(t), a.trim(), if (oo.length > 260) oo.take(260).substringBeforeLast(' ') + "…" else oo)) } }
        return l }
    private fun zaman(t: String): Long { for (f in listOf("EEE, dd MMM yyyy HH:mm:ss Z", "EEE, dd MMM yyyy HH:mm:ss zzz", "yyyy-MM-dd'T'HH:mm:ssXXX")) try { return java.text.SimpleDateFormat(f, java.util.Locale.US).parse(t.trim())!!.time } catch (_: Exception) {}; return 0 }

    // ---- «şunu araştır»: Vikipedi'nin tamamında aranır, bulunan sayfaların içinden sorulana uyan cümleler yazıldığı gibi alınır. Yetmezse Google sayfası telefonda açılıp ekrandan okunur (EkranServisi.arastir).
    /** Birkaç sayfanın bütün yazısı okunur, en çok [en] madde. null: ulaşılamadı. */
    fun arastir(ne: String, en: Int = 5, sonra: (List<Bulgu>?) -> Unit) = hv.execute { val s = com.bilgin.soz.Ozetle.sozler(ne).joinToString(" "); val l = bir("https://tr.wikipedia.org/w/api.php?action=query&list=search&srsearch=" + kod(s) + "&srlimit=5&srprop=&format=json&formatversion=2") { i -> JSONObject(i.bufferedReader().readText()).optJSONObject("query")?.optJSONArray("search")?.let { a -> (0 until a.length()).map { a.getJSONObject(it).getString("title") } } ?: emptyList() }
        if (l == null) { ana.post { sonra(null) }; return@execute }; val y = l.map { ad -> bir("https://tr.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&redirects=1&titles=" + kod(ad) + "&format=json&formatversion=2") { i -> JSONObject(i.bufferedReader().readText()).getJSONObject("query").getJSONArray("pages").getJSONObject(0).optString("extract") } ?: "" }
        val m = y.map { com.bilgin.soz.Ozetle.sec(it.lines().filter { p -> p.length > 40 && !p.startsWith("=") }, ne, 3) }; val c = ArrayList<Bulgu>(); for (kez in 0..2) for ((i, ad) in l.withIndex()) { val x = m[i].getOrNull(kez) ?: continue; if (c.size < en && c.none { com.bilgin.soz.Ozetle.benzer(it.yazi, x) }) c.add(Bulgu(x, "Vikipedi: $ad", "https://tr.wikipedia.org/wiki/" + kod(ad.replace(' ', '_')))) }
        ana.post { sonra(c) } }

    private fun haberAra(konu: String, sonra: (List<Haber>?) -> Unit) = al("https://news.google.com/rss" + (if (konu.isBlank()) "?" else "/search?q=" + kod("$konu when:3d") + "&") + "hl=tr&gl=TR&ceid=TR:tr", { haberCoz(it) }) { l -> sonra(l) }
    /** Aynı haberin tekrarı ve boş başlık atılır; başlığın sonundaki kaynak adı ayrılır. */
    fun haberCoz(i: java.io.InputStream, en: Int = 6): List<Haber> { val x = org.xmlpull.v1.XmlPullParserFactory.newInstance().newPullParser(); x.setInput(i, null); val l = ArrayList<Haber>(); val gor = ArrayList<Set<String>>(); var ic = false; var b = ""; var k = ""; var t = ""; var a = ""
        while (x.next() != XmlPullParser.END_DOCUMENT && l.size < en) when (x.eventType) { XmlPullParser.START_TAG -> when (x.name) { "item" -> { ic = true; b = ""; k = ""; t = ""; a = "" }; "title" -> if (ic) b = x.nextText(); "link" -> if (ic) a = x.nextText(); "pubDate" -> if (ic) t = x.nextText(); "source", "News:Source" -> if (ic) k = x.nextText() }
            XmlPullParser.END_TAG -> if (x.name == "item") { ic = false; b = b.trim(); if (k.isNotBlank() && b.endsWith(" - $k")) b = b.removeSuffix(" - $k").trim() else if (k.isBlank() && " - " in b) { k = b.substringAfterLast(" - "); b = b.substringBeforeLast(" - ").trim() }
                val s = Komut.duz(b).split(Regex("[^a-z0-9]+")).filter { it.length > 3 }.toSet(); if (b.length > 8 && a.startsWith("http") && gor.none { g -> s.isNotEmpty() && s.count { it in g } * 10 >= s.size * 7 }) { gor.add(s); l.add(Haber(b, k.trim(), try { java.text.SimpleDateFormat("EEE, dd MMM yyyy HH:mm:ss zzz", java.util.Locale.US).parse(t)!!.time } catch (_: Exception) { 0 }, a.trim())) } } }
        return l }
    fun once(an: Long): String { if (an <= 0) return ""; val d = (System.currentTimeMillis() - an) / 60000; return if (d < 1) "şimdi" else if (d < 60) "$d dakika önce" else if (d < 1440) "${d / 60} saat önce" else if (d < 2880) "dün" else "${d / 1440} gün önce" }

    fun ozet(ne: String, sonra: (Ozet?, Boolean) -> Unit) = al("https://tr.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch=" + kod(ne) + "&gsrlimit=3&prop=extracts%7Cinfo&exintro=1&explaintext=1&exsentences=3&exlimit=max&inprop=url&redirects=1&format=json&formatversion=2", { it.bufferedReader().readText() }) { m -> if (m == null) sonra(null, false) else sonra(try { ozetCoz(m, ne) } catch (_: Exception) { null }, true) }
    /** Sorulan sözün sayfası bulunduysa özeti; yalnız sözü geçen başka bir sayfaysa null. */
    fun ozetCoz(m: String, ne: String): Ozet? { val p = JSONObject(m).optJSONObject("query")?.optJSONArray("pages") ?: return null; val s = Komut.duz(ne).split(Regex("[^a-z0-9]+")).filter { it.length > 1 }
        val l = (0 until p.length()).map { p.getJSONObject(it) }.sortedBy { it.optInt("index", 9) }; val uy = { o: JSONObject -> val ad = Komut.duz(o.optString("title")).split(Regex("[^a-z0-9]+")); s.isNotEmpty() && s.all { w -> ad.any { it == w || w.length >= 4 && (it.startsWith(w) || w.startsWith(it) && it.length >= 4) } } }
        val o = l.firstOrNull { uy(it) && it.optString("extract").length > 40 } ?: return null; val y = o.getString("extract").replace(Regex("\\s*\\([^()]{0,120}\\)"), "").replace(Regex("\\s+"), " ").trim(); return Ozet(o.getString("title"), if (y.length > 600) y.take(600).substringBeforeLast(' ') + "…" else y, o.optString("fullurl")) }

    /** Kısa bilgi sorusu: sayfanın girişinden sorulanı içeren cümle, yazıldığı gibi. */
    fun soru(q: com.bilgin.soz.Soru, sonra: (Ozet?, Boolean) -> Unit) = al("https://tr.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch=" + kod(q.ara) + "&gsrlimit=5&prop=extracts%7Cinfo&exintro=1&explaintext=1&exlimit=max&inprop=url&redirects=1&format=json&formatversion=2", { it.bufferedReader().readText() }) { m -> if (m == null) sonra(null, false) else sonra(try { soruCoz(m, q) } catch (_: Exception) { null }, true) }
    fun soruCoz(m: String, q: com.bilgin.soz.Soru): Ozet? { val p = JSONObject(m).optJSONObject("query")?.optJSONArray("pages") ?: return null
        return (0 until p.length()).map { p.getJSONObject(it) }.sortedBy { it.optInt("index", 9) + if (it.optString("title") == q.ozne) -10 else 0 }.also { l -> android.util.Log.i("EgemenAg", "sayfa " + l.joinToString("|") { it.optString("title") + ":" + it.optString("extract").length }.take(200)) }.filter { q.uyar(it.optString("title")) || it.optInt("index", 9) == 1 && q.takma(it.optString("extract")) }.firstNotNullOfOrNull { o -> q.cumle(o.optString("extract"))?.let { Ozet(o.getString("title"), it, o.optString("fullurl")) } } }

    // ---- döviz: Merkez Bankası'nın herkese açık günlük kuru
    class Kur(val alis: java.math.BigDecimal, val satis: java.math.BigDecimal, val gun: String)
    fun doviz(kod: String, sonra: (Kur?) -> Unit) = al("https://www.tcmb.gov.tr/kurlar/today.xml", { kurCoz(it, kod) }, sonra)
    fun kurCoz(i: java.io.InputStream, kod: String): Kur? { val x = org.xmlpull.v1.XmlPullParserFactory.newInstance().newPullParser(); x.setInput(i, null); var ic = false; var gun = ""; var birim = "1"; var a = ""; var s = ""
        while (x.next() != XmlPullParser.END_DOCUMENT) when (x.eventType) { XmlPullParser.START_TAG -> when (x.name) { "Tarih_Date" -> gun = x.getAttributeValue(null, "Tarih") ?: ""; "Currency" -> ic = x.getAttributeValue(null, "CurrencyCode") == kod || x.getAttributeValue(null, "Kod") == kod; "Unit" -> if (ic) birim = x.nextText(); "ForexBuying" -> if (ic) a = x.nextText(); "ForexSelling" -> if (ic) s = x.nextText() }
            XmlPullParser.END_TAG -> if (x.name == "Currency" && ic) { val b = birim.trim().toBigDecimalOrNull() ?: return null; val c = java.math.MathContext(12); return Kur((a.trim().toBigDecimalOrNull() ?: return null).divide(b, c), (s.trim().ifEmpty { a.trim() }.toBigDecimalOrNull() ?: return null).divide(b, c), gun) } }
        return null }

    // ---- deprem: AFAD'ın herkese açık listesi (son 24 saat, 1,5 ve üstü). Konum gönderilmez, uzaklık telefonda hesaplanır.
    fun deprem(sonra: (List<com.bilgin.soz.Deprem.D>?) -> Unit) { val f = java.text.SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", java.util.Locale.US).apply { timeZone = java.util.TimeZone.getTimeZone("UTC") }; val s = System.currentTimeMillis()
        al("https://deprem.afad.gov.tr/apiv2/event/filter?start=" + kod(f.format(java.util.Date(s - 86_400_000L))) + "&end=" + kod(f.format(java.util.Date(s + 14_400_000L))) + "&minmag=1.5&limit=400&orderby=timedesc&format=json", { depremCoz(it.bufferedReader().readText()) }) { l -> l?.firstOrNull()?.let { android.util.Log.i("EgemenAg", "deprem ${l.size} en yeni ${(System.currentTimeMillis() - it.ms) / 60000} dk once") }; sonra(l) } }
    fun depremCoz(m: String): List<com.bilgin.soz.Deprem.D> { val a = org.json.JSONArray(m); val f = java.text.SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", java.util.Locale.US).apply { timeZone = java.util.TimeZone.getTimeZone("UTC") }
        return (0 until a.length()).mapNotNull { try { val o = a.getJSONObject(it); com.bilgin.soz.Deprem.D(f.parse(o.getString("date").take(19).replace(' ', 'T'))!!.time, o.getString("magnitude").toDouble(), o.getString("location").trim(), o.getString("latitude").toDouble(), o.getString("longitude").toDouble()) } catch (_: Exception) { null } }.sortedByDescending { it.ms } }

    // ---- hava: Open-Meteo (ücretsiz, hesapsız). Konum alınmaz, yalnız söylenen şehrin adı gider.
    class Yer(val ad: String, val en: Double, val boy: Double)
    class HavaGun(val kod: Int, val cok: Int, val az: Int, val yagis: Int); class Hava(val yer: String, val simdi: Int, val gunler: List<HavaGun>)
    fun yer(ad: String, sonra: (Yer?, Boolean) -> Unit) { val u = "https://geocoding-api.open-meteo.com/v1/search?count=1&language=tr&format=json&name=" + kod(ad); al("$u&countryCode=TR", { it.bufferedReader().readText() }) { m -> val y = m?.let { yerCoz(it) }; if (y != null || m == null) sonra(y, m != null) else al(u, { it.bufferedReader().readText() }) { n -> sonra(n?.let { yerCoz(it) }, n != null) } } }
    fun yerCoz(m: String): Yer? = try { JSONObject(m).optJSONArray("results")?.optJSONObject(0)?.let { Yer(it.getString("name"), it.getDouble("latitude"), it.getDouble("longitude")) } } catch (_: Exception) { null }
    fun hava(y: Yer, sonra: (Hava?) -> Unit) = al("https://api.open-meteo.com/v1/forecast?latitude=${y.en}&longitude=${y.boy}&current=temperature_2m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto&forecast_days=8", { havaCoz(it.bufferedReader().readText(), y.ad) }, sonra)
    fun havaCoz(m: String, ad: String): Hava? { try { val o = JSONObject(m); val d = o.getJSONObject("daily"); val l = { k: String -> d.getJSONArray(k) }; val g = ArrayList<HavaGun>()
        for (i in 0 until l("weather_code").length()) g.add(HavaGun(l("weather_code").optInt(i), Math.round(l("temperature_2m_max").getDouble(i)).toInt(), Math.round(l("temperature_2m_min").getDouble(i)).toInt(), l("precipitation_probability_max").optInt(i))); return Hava(ad, Math.round(o.getJSONObject("current").getDouble("temperature_2m")).toInt(), g) } catch (_: Exception) { return null } }
    fun havaAdi(k: Int) = when (k) { 0 -> "açık"; 1 -> "çoğunlukla açık"; 2 -> "parçalı bulutlu"; 3 -> "kapalı"; 45, 48 -> "sisli"; 51, 53, 55 -> "çiseli"; 56, 57, 66, 67 -> "buzlanma yapan yağmurlu"; 61 -> "hafif yağmurlu"; 63 -> "yağmurlu"; 65 -> "kuvvetli yağmurlu"; 71 -> "hafif karlı"; 73 -> "karlı"; 75 -> "yoğun karlı"; 77 -> "kar taneli"; 80, 81 -> "sağanak yağışlı"; 82 -> "kuvvetli sağanaklı"; 85, 86 -> "kar sağanaklı"; in 95..99 -> "gök gürültülü"; else -> "belirsiz" }
    private fun derece(n: Int) = if (n < 0) "eksi ${-n}" else "$n"
    /** «Çankırı, yarın: hafif yağmurlu, en çok 6, en az eksi 2 derece. Yağış ihtimali yüzde 70.» [gun] -1: yedi gün. */
    fun havaSoz(h: Hava, gun: Int, bugun: Int): String { val ad = { i: Int -> when (i) { 0 -> "bugün"; 1 -> "yarın"; else -> com.bilgin.soz.Tekrar.GUN_AD[Math.floorMod(bugun + i + 3, 7)] } }; if (gun < 0) return h.yer + ":\n" + h.gunler.take(7).mapIndexed { i, g -> "• ${ad(i).replaceFirstChar { it.titlecase(java.util.Locale("tr")) }}: ${havaAdi(g.kod)}, ${derece(g.cok)} / ${derece(g.az)}, yağış yüzde ${g.yagis}" }.joinToString("\n")
        val g = h.gunler.getOrNull(gun) ?: return "${h.yer} için o günün tahmini yok."; return "${h.yer}, ${ad(gun)}: " + (if (gun == 0) "şu an ${derece(h.simdi)} derece. Gün içinde " else "") + "${havaAdi(g.kod)}, en çok ${derece(g.cok)}, en az ${derece(g.az)} derece. Yağış ihtimali yüzde ${g.yagis}." }
}
