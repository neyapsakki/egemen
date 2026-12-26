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
        if (i.hasExtra("hatirlat")) { Hatirlat.dene(c); setResultData("ok"); return }
        i.getStringExtra("soz")?.let { EkranServisi.BU?.denemeSoz(String(Base64.decode(it, 0))); setResultData("ok"); return }
        if (i.hasExtra("boy")) { setResultData(EkranServisi.BU?.denemeBoy() ?: "YOK"); return }
        i.getStringExtra("yayin")?.let { c.getSharedPreferences("deneme", 0).edit().putString("yayin", it).commit(); setResultData("ok"); return }
        i.getStringExtra("ayar")?.let { val v = i.getBooleanExtra("v", true); when (it) { "hemen" -> a.hemen = v; "sesli" -> a.sesli = v; "sohbet" -> a.sohbet = v; "dugme" -> a.dugme = v; "secince" -> a.secince = v }; setResultData("ok"); return }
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
