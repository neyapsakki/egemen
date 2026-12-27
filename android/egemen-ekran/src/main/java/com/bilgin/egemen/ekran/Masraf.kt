package com.bilgin.egemen.ekran

import android.content.Context
import android.widget.EditText
import android.widget.LinearLayout
import com.bilgin.defter.Defter
import com.bilgin.tablo.Kitap
import com.bilgin.tablo.SatirKoy

/** Masraf tablosuna satır yazma: konuşmadan çıkarılan, fişten okunan ve bildirimden gelen harcamalar aynı yerden geçer. Kullanıcı onaylamadan çağrılmaz. */
object Masraf {
    private val AD = Regex("(?:masraf|gider|harcama)(?:lar|ler)?(?:im|imiz)?")
    fun tablo(c: Context): Defter.Tablo? = Defter.al(c).tablolar().firstOrNull { AD.matches(com.bilgin.defter.Metin.sade(it.ad).replace(Regex("\\s*tablosu$"), "").trim()) }
    fun kayit(ad: String, tutar: String, gun: Int = 0): SatirKoy.Kayit? = SatirKoy.coz("$ad $tutar TL")?.let { SatirKoy.Kayit(it.ne, it.sayilar, gun) }
    /** Tablo yoksa «Masraf» açılır. Döner: (tablonun anahtarı, ne yazıldığı, geri alma) ya da null. */
    fun yaz(c: Context, l: List<SatirKoy.Kayit>): Triple<String, String, () -> Unit>? { if (l.isEmpty()) return null; val d = Defter.al(c); val t = tablo(c); val ad = t?.ad ?: "Masraf"; val eski = t?.let { d.tabloAl(it.k)?.second }
        return try { val kt = if (eski != null) Kitap.coz(eski) else Kitap(); val gun = Math.floor(com.bilgin.tablo.Gun.simdi()); val ne = l.joinToString("; ") { SatirKoy.ekle(kt, it, gun) }; val k = d.tabloYaz(t?.k, ad, kt.json(), TabloEkrani.ozetle(kt), TabloEkrani.icerik(kt))
            Triple(k, ne) { val z = if (eski != null) Kitap.coz(eski) else Kitap(); if (eski != null) d.tabloYaz(k, ad, eski, TabloEkrani.ozetle(z), TabloEkrani.icerik(z)) else d.tabloSil(k) } } catch (_: Exception) { null } }

    // ---- 1.0.37: banka bildiriminden öneri. Bildirimin yazısı saklanmaz; yalnız tutar, yer, saat ve hangi uygulamadan geldiği, onaylanana ya da kapatılana kadar durur.
    class Bekleyen(val an: Long, val ad: String, val tutar: String, val pak: String)
    private fun bp(c: Context) = c.applicationContext.getSharedPreferences("egemen_harcama", Context.MODE_PRIVATE)
    fun bekleyenler(c: Context): List<Bekleyen> = try { val a = org.json.JSONArray(bp(c).getString("l", "[]")); (0 until a.length()).map { val o = a.getJSONObject(it); Bekleyen(o.getLong("an"), o.getString("ad"), o.getString("t"), o.optString("p")) } } catch (_: Exception) { emptyList() }
    private fun bekleyenYaz(c: Context, l: List<Bekleyen>) = bp(c).edit().putString("l", org.json.JSONArray(l.takeLast(20).map { org.json.JSONObject().put("an", it.an).put("ad", it.ad).put("t", it.tutar).put("p", it.pak) }).toString()).commit()
    /** Aynı harcamayı hem bankanın uygulaması hem mesajı söyler: on dakika içinde aynı tutar bir kez sorulur. */
    fun geldi(c: Context, h: com.bilgin.soz.Harcama.Sey, pak: String, an: Long): Boolean { val z = bp(c); val son = z.getString("son", "")!!; if (son.substringBefore('|') == h.tutar && an - (son.substringAfter('|').toLongOrNull() ?: 0) in 0..600000) { if (h.yer.isNotEmpty()) bekleyenler(c).let { l -> if (l.lastOrNull()?.let { it.tutar == h.tutar && it.ad.isEmpty() } == true) bekleyenYaz(c, l.dropLast(1) + Bekleyen(l.last().an, h.yer, h.tutar, l.last().pak)) }; return false }
        z.edit().putString("son", h.tutar + "|" + an).commit(); bekleyenYaz(c, bekleyenler(c) + Bekleyen(an, h.yer, h.tutar, pak)); return true }
    fun birak(c: Context, b: Bekleyen) = bekleyenYaz(c, bekleyenler(c).filterNot { it.an == b.an && it.tutar == b.tutar })
    fun onayla(c: Context, b: Bekleyen): Triple<String, String, () -> Unit>? { val gun = com.bilgin.soz.An.ms(b.an).gun - com.bilgin.soz.An.simdi().gun; val k = kayit(b.ad.replace(Regex("\\d+"), " ").trim().ifBlank { "Kart harcaması" }, b.tutar, gun)?.takeIf { it.sayilar.isNotEmpty() } ?: return null; val y = yaz(c, listOf(k)) ?: return null; birak(c, b); return y }

    /** Fişten okunanı gösterir; ad ve tutar düzeltilebilir, onaylanınca tabloya yazılır. */
    fun fisSor(e: EvActivity, f: com.bilgin.soz.Fis.Sonuc) { val t = e.t; val s = t.sutun().apply { setPadding(t.dp(22), t.dp(20), t.dp(22), t.dp(22)) }; s.addView(t.metin("Masrafa yazılsın mı?", 22f, tip = t.baslikYazi))
        val gun = f.gun?.let { com.bilgin.soz.An.gunNo(it.first, it.second, it.third) - com.bilgin.soz.An.simdi().gun }?.takeIf { it <= 0 && it > -3650 }; s.addView(t.metin(if (gun != null) "Fişin tarihi: %d.%02d.%d".format(f.gun!!.third, f.gun.second, f.gun.first) else "Fişte tarih okunamadı, bugün yazılır", 14f, t.soluk).apply { setPadding(0, t.dp(6), 0, t.dp(10)) })
        fun kutu(m: String, ipucu: String, tur: Int) = EditText(e).apply { setText(m); hint = ipucu; textSize = 18f; setTextColor(t.yazi); setHintTextColor(t.soluk); background = t.kutu(t.girinti, 14); setPadding(t.dp(14), t.dp(12), t.dp(14), t.dp(12)); inputType = tur; maxLines = 1; contentDescription = ipucu }
        val ad = kutu(f.ad, "Nereye", android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_FLAG_CAP_WORDS); val tu = kutu(f.tutar, "Tutar", android.text.InputType.TYPE_CLASS_PHONE)
        s.addView(ad, LinearLayout.LayoutParams(-1, -2)); s.addView(tu, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(10) })
        s.addView(t.satir().apply { setPadding(0, t.dp(18), 0, 0); addView(t.dugme("Vazgeç") { e.sayfaKapat() }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = t.dp(10) }); addView(t.dugme("Masrafa yaz", true) { val y = kayit(ad.text.toString().trim().replace(Regex("\\d+"), " ").ifBlank { "Fiş" }, tu.text.toString().trim(), gun ?: 0)?.takeIf { it.sayilar.isNotEmpty() }?.let { yaz(e, listOf(it)) }; if (y == null) e.bilgi("Tutarı rakamla yazın, örneğin 204,90.") else { e.sayfaKapat(); e.bilgi("Yazıldı: ${y.second}.", "Geri al", 7000) { y.third(); e.bilgi("Geri alındı.", ms = 1800) } } }, LinearLayout.LayoutParams(0, -2, 1.4f)) }); e.sayfaAc(s) }
}
