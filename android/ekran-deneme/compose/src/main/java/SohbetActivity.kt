package com.bilgin.egemen.ornekc

import android.app.Activity
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.WindowInsets
import android.widget.*

/** Mesajlaşma ekranına benzer: üstte mesajlar, altta yazı kutusu ve sağında yuvarlak gönder düğmesi. */
class SohbetActivity : Activity() {
    override fun onCreate(b: Bundle?) { super.onCreate(b); val d = resources.displayMetrics.density
        fun dp(v: Int) = (v * d).toInt()
        fun yuv(r: Int, k: Int) = GradientDrawable().apply { setColor(r); cornerRadius = dp(k).toFloat() }
        val m = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.BOTTOM; for (x in listOf("Yarın kaç ekmek lazım?", "Otuz tane olsun", "Tamam, sabaha hazır")) addView(TextView(context).apply { text = x; textSize = 17f; background = yuv(0xFFFFFFFF.toInt(), 14); setPadding(dp(14), dp(12), dp(14), dp(12)); isClickable = true }, LinearLayout.LayoutParams(-1, -2).apply { setMargins(dp(8), dp(4), dp(8), dp(4)) }) }
        val s = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL; setPadding(dp(8), dp(4), dp(8), dp(4)); addView(EditText(context).apply { hint = "Mesaj"; maxLines = 5; background = yuv(0xFFFFFFFF.toInt(), 24); setPadding(dp(18), dp(12), dp(18), dp(12)); requestFocus() }, LinearLayout.LayoutParams(0, -2, 1f)); addView(View(context).apply { background = yuv(0xFF1FA855.toInt(), 24); contentDescription = "Gönder"; setOnClickListener { Toast.makeText(context, "gitti", Toast.LENGTH_SHORT).show() } }, LinearLayout.LayoutParams(dp(48), dp(48)).apply { leftMargin = dp(6) }) }
        setContentView(LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(0xFFECE5DB.toInt()); addView(m, LinearLayout.LayoutParams(-1, 0, 1f)); addView(s, LinearLayout.LayoutParams(-1, -2)); setOnApplyWindowInsetsListener { v, i -> val x = i.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.ime()); v.setPadding(x.left, x.top, x.right, x.bottom); i } }) }
}
