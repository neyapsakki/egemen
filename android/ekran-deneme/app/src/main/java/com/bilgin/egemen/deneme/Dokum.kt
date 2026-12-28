package com.bilgin.egemen.deneme

import android.app.Activity
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.util.Base64
import android.widget.*
import com.bilgin.egemen.ekran.*

/** Yalnız deneme kabuğunda: kendi pencerelerimizin dökümü ve bağlantı yazısı (adb'den). */
class Dokum : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        val a = Ayar(c)
        i.getStringExtra("qr")?.let { setResultData("bagla " + a.bagla(it)); return }
        if (i.hasExtra("sozdok")) { Thread { val o = java.io.File(c.filesDir, "sozler.gec"); o.bufferedWriter().use { w -> java.io.File(c.filesDir, "sozler.txt").forEachLine { w.write(it + " → " + SozDok.coz(it).take(300) + "\n") } }; o.renameTo(java.io.File(c.filesDir, "sozler.out")) }.start(); setResultData("ok"); return }
        if (i.hasExtra("hatirlat")) { Hatirlat.dene(c); setResultData("ok"); return }
        i.getStringExtra("soz")?.let { EkranServisi.BU?.denemeSoz(String(Base64.decode(it, 0))); setResultData("ok"); return }
        i.getStringExtra("tablo")?.let { val d = com.bilgin.defter.Defter.al(c); val j = org.json.JSONArray(d.tablolar().map { x -> val kt = com.bilgin.tablo.Kitap.coz(d.tabloAl(x.k)!!.second).also { it.hepsiniHesapla() }; org.json.JSONObject().put("k", x.k).put("ad", x.ad).put("ozet", x.ozet).put("sayfalar", org.json.JSONArray(kt.sayfalar.map { sf -> org.json.JSONObject().put("ad", sf.ad).put("donukS", sf.donukS).put("h", org.json.JSONObject().also { o -> for ((k, h) in sf.h.entries.take(400)) if (!h.bosMu) { val r = com.bilgin.tablo.Sayfa.s(k); val q = com.bilgin.tablo.Sayfa.c(k); o.put(com.bilgin.tablo.Yer(r, q).toString(), org.json.JSONArray().put(kt.girdi(sf, r, q)).put(kt.goster(sf, r, q)).put(h.stil.kalin)) } }) })) }); setResultData(Base64.encodeToString(j.toString().toByteArray(), Base64.NO_WRAP)); return }
        i.getStringExtra("defter")?.let { val d = com.bilgin.defter.Defter.al(c); val j = org.json.JSONArray(d.liste(en = 60).map { n -> org.json.JSONObject().put("k", n.k).put("id", n.id).put("baslik", n.baslik).put("degisti", n.degisti).put("sabit", n.sabit).put("satirlar", org.json.JSONArray(n.satirlar.map { it.json() })) }); setResultData(Base64.encodeToString(j.toString().toByteArray(), Base64.NO_WRAP)); return }
        if (i.hasExtra("doldur")) { val n = i.getIntExtra("doldur", 0); val r = goAsync(); Thread { val d = com.bilgin.defter.Defter.al(c); val soz = "un maya tuz fırın sipariş değirmen teslim cuma salı müşteri fatura çuval ekmek simit usta bakım silikon conta fiyat sabit".split(" "); d.writableDatabase.beginTransaction(); try { for (x in 1..n) d.yeni("Deneme notu $x", List(8) { q -> com.bilgin.defter.Paragraf(List(12) { soz[(x * 7 + q * 3 + it) % soz.size] }.joinToString(" "), if (q % 3 == 0) "todo" else "p") }); d.writableDatabase.setTransactionSuccessful() } finally { d.writableDatabase.endTransaction() }; if (n == 1) d.yeni("Uzun not", List(4000) { q -> com.bilgin.defter.Paragraf("Satır $q un maya tuz fırın sipariş") }); r.resultData = "ok " + d.liste().size; r.finish() }.start(); return }
        if (i.hasExtra("boy")) { setResultData(EkranServisi.BU?.denemeBoy() ?: "YOK"); return }
        if (i.hasExtra("sabah")) { Sabah.goster(c); setResultData("ok"); return }
        if (i.hasExtra("agac")) { if (android.os.Build.VERSION.SDK_INT >= 33) EkranServisi.BU?.clearCache(); val l = org.json.JSONArray(); fun gez(n: android.view.accessibility.AccessibilityNodeInfo?) { if (n == null) return; val r = android.graphics.Rect(); n.getBoundsInScreen(r); val m = n.contentDescription?.toString() ?: ""; val y = n.text?.toString() ?: ""; if ((m.isNotEmpty() || y.isNotEmpty()) && n.isVisibleToUser) l.put(org.json.JSONObject().put("m", m).put("t", y).put("x", r.centerX()).put("y", r.centerY()).put("sol", r.left).put("ust", r.top).put("yaz", n.isEditable)); for (k in 0 until n.childCount) gez(n.getChild(k)) }
            gez(EkranServisi.BU?.rootInActiveWindow); setResultData(Base64.encodeToString(l.toString().toByteArray(), Base64.NO_WRAP)); return }
        i.getStringExtra("yayin")?.let { c.getSharedPreferences("deneme", 0).edit().putString("yayin", it).commit(); setResultData("ok"); return }
        i.getStringExtra("kopya")?.let { (c.getSystemService(android.content.Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager).setPrimaryClip(android.content.ClipData.newPlainText("deneme", it)) }
        i.getStringExtra("ayar")?.let { val v = i.getBooleanExtra("v", true); when (it) { "hemen" -> a.hemen = v; "koyu" -> a.tema = if (v) 2 else 1; "sesli" -> a.sesli = v; "yz_sormadan" -> a.yzSormadan = v; "sohbet" -> a.sohbet = v; "dugme" -> a.dugme = v; "eski_hareket" -> { a.hareketYaz(0, "asistan"); a.hareketYaz(2, "yok") }; "ayar_hepsi" -> a.ayarHepsi = v; "hareket_sil" -> a.hareketSil(); "secince" -> a.secince = v; "beyin" -> { a.beyin = v; a.beyinYok = 0 }; "harcama" -> { a.harcama = v; EkranServisi.BU?.bildirimDinle() }; "sabah" -> { a.sehir = "Ankara"; a.sabahHava = v; a.sabahHaber = if (v) "*" else ""; if (v) com.bilgin.egemen.ekran.Sabah.goster(c) }; "mobil" -> { a.mobilEsit = v; com.bilgin.defter.Esitleme.ayarDegisti(c) } }; setResultData("ok"); return }
        val s = EkranServisi.BU
        setResultData(if (s == null) "YOK" else Base64.encodeToString((if (i.hasExtra("ekran")) EkranOku(s).let { it.json().put("ogeler", it.ogelerJson()).toString() } else s.dokum()).toByteArray(), Base64.NO_WRAP))
    }
}
/** Denenecek örnek uygulama ekranı: seçilebilir yazı, kaydırma, yazı kutusu, şifre kutusu, düğmeler. */
class OrnekActivity : Activity() {
    override fun onCreate(b: Bundle?) { super.onCreate(b)
        val l = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(40, 160, 40, 700) }; val son = TextView(this).apply { text = "DURUM: bos" }; l.addView(son)
        l.addView(TextView(this).apply { text = "Ornek secilebilir yazi burada"; textSize = 22f; setTextIsSelectable(true) })
        val ku = EditText(this).apply { hint = "Ara"; maxLines = 1; inputType = 1; imeOptions = 3; setOnEditorActionListener { _, _, _ -> son.text = "DURUM: arandi $text"; true } }; l.addView(ku)
        l.addView(EditText(this).apply { hint = "Parola"; inputType = 129; setText("gizliparola") })
        for (m in listOf("Videolar", "Gonder", "Sil")) l.addView(Button(this).apply { text = m; setOnClickListener { son.text = "DURUM: $m basildi" } })
        for (i in 1..60) l.addView(TextView(this).apply { text = "Satir $i"; textSize = 20f })
        setContentView(ScrollView(this).apply { addView(l) }) }
}
