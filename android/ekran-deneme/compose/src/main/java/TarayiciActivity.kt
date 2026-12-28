package com.bilgin.egemen.ornekc

import android.app.Activity
import android.os.Bundle
import android.widget.TextView

/** Tarayıcı seçme denemesi için: açılan adresi yazar. */
class TarayiciActivity : Activity() { override fun onCreate(b: Bundle?) { super.onCreate(b); setContentView(TextView(this).apply { textSize = 20f; setPadding(40, 200, 40, 40); text = "SAYFA: " + intent.dataString }) } }
