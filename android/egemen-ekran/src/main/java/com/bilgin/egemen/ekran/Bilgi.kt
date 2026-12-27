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
    private fun <T> al(adres: String, coz: (java.io.InputStream) -> T, sonra: (T?) -> Unit) = hv.execute { val r = try { val h = (URL(adres).openConnection() as HttpURLConnection).apply { connectTimeout = 8000; readTimeout = 10000; setRequestProperty("User-Agent", "Egemen/1.0 (Android; kisisel kullanim)"); setRequestProperty("Accept-Language", "tr") }; try { if (h.responseCode == 200) h.inputStream.use(coz) else { android.util.Log.w("EgemenAg", URL(adres).host + " " + h.responseCode); null } } finally { h.disconnect() } } catch (e: Exception) { android.util.Log.w("EgemenAg", URL(adres).host + " " + e.javaClass.simpleName); null }; ana.post { sonra(r) } }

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
}
