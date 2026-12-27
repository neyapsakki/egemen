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
    class Haber(val baslik: String, val kaynak: String, val an: Long, val adres: String)
    class Ozet(val ad: String, val yazi: String, val adres: String)
    private val hv = Executors.newFixedThreadPool(2); private val ana = Handler(Looper.getMainLooper())
    private fun kod(m: String) = URLEncoder.encode(m, "UTF-8")
    private fun <T> al(adres: String, coz: (java.io.InputStream) -> T, sonra: (T?) -> Unit) = hv.execute { val r = bir(adres, coz) ?: run { Thread.sleep(700); bir(adres, coz) }; ana.post { sonra(r) } }
    private fun <T> bir(adres: String, coz: (java.io.InputStream) -> T): T? = try { val h = (URL(adres).openConnection() as HttpURLConnection).apply { connectTimeout = 8000; readTimeout = 10000; setRequestProperty("User-Agent", "Egemen/1.0 (Android; kisisel kullanim)"); setRequestProperty("Accept-Language", "tr") }; try { if (h.responseCode == 200) h.inputStream.use(coz) else { android.util.Log.w("EgemenAg", URL(adres).host + " " + h.responseCode); null } } finally { h.disconnect() } } catch (e: Exception) { android.util.Log.w("EgemenAg", URL(adres).host + " " + e.javaClass.simpleName); null }

    fun haber(konu: String, sonra: (List<Haber>?) -> Unit) = al("https://news.google.com/rss" + (if (konu.isBlank()) "?" else "/search?q=" + kod("$konu when:3d") + "&") + "hl=tr&gl=TR&ceid=TR:tr", { haberCoz(it) }) { l -> if (l != null || konu.isBlank()) sonra(l) else al("https://www.bing.com/news/search?q=" + kod(konu) + "&format=rss&setlang=tr&cc=TR", { haberCoz(it) }, sonra) }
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
