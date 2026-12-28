package com.bilgin.egemen.ekran

import android.app.Activity
import android.content.Intent
import android.os.Bundle

/** Her uygulamanın yazı seçme menüsündeki «Hatırlat»: seçilen yazı hatırlatma sayfasına gelir, içindeki gün ve saat kendiliğinden seçilir. */
class SecHatirlatActivity : Activity() {
    override fun onCreate(b: Bundle?) { super.onCreate(b); val m = intent.getCharSequenceExtra(Intent.EXTRA_PROCESS_TEXT)?.toString()?.replace(Regex("\\s+"), " ")?.trim()?.take(300) ?: ""
        startActivity(Kisayol.niyet(this, "hatirlat_yeni").putExtra("k", m)); finish(); @Suppress("DEPRECATION") overridePendingTransition(0, 0) }
}
