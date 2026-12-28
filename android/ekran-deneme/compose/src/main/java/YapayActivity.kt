package com.bilgin.egemen.ornekc

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

/** Yapay zekâ sohbetine benzer: gönderince kutu boşalır; «kapat» ise klavye de kapanır, odak gider. Gönderilenler «GİTTİ: …» diye yazar. */
class YapayActivity : ComponentActivity() {
    override fun onCreate(b: Bundle?) { super.onCreate(b); val kapat = intent.getBooleanExtra("kapat", false); val sp = getSharedPreferences("k", 0); if (intent.hasExtra("kip")) sp.edit().putString("kip", intent.getStringExtra("kip")).putString("ad", intent.getStringExtra("ad") ?: "").commit(); setContent { MaterialTheme { Column(Modifier.fillMaxSize().systemBarsPadding().imePadding(), verticalArrangement = Arrangement.Bottom) {
        var y by remember { mutableStateOf("") }; val gitti = remember { mutableStateListOf<String>() }; val f = LocalFocusManager.current; val k = LocalSoftwareKeyboardController.current
        var model by remember { mutableStateOf("4 Hızlı") }; var acik by remember { mutableStateOf(false) }; Box { TextButton({ acik = true }) { Text(model) }; DropdownMenu(acik, { acik = false }) { DropdownMenuItem({ Text("SuperGrok'a yükselt") }, { model = "YANLIŞ"; acik = false }); DropdownMenuItem({ Column { Text("4 Hızlı"); Text("Günlük işler") } }, { model = "4 Hızlı"; acik = false }); DropdownMenuItem({ Column { Text("4 Uzman"); Text("Zor sorular") } }, { model = "4 Uzman"; acik = false }) } }; Text("MODEL: $model", Modifier.padding(12.dp))
        for (x in gitti.takeLast(4)) Text("GİTTİ: $x", Modifier.padding(12.dp))
        val kip = sp.getString("kip", "") ?: ""      // «claude»: kutu üstte, düğmeler altındaki satırda; gönder yalnız yazı varken çıkar. «ad» boşsa düğmenin adı yoktur
        if (kip.isNotEmpty()) { val ad = sp.getString("ad", "") ?: ""; Card(Modifier.fillMaxWidth().padding(12.dp)) { TextField(y, { y = it }, Modifier.fillMaxWidth(), placeholder = { Text("Claude ile sohbet et") }); Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) { TextButton({}) { Text("+") }; TextButton({}) { Text("Opus 5.6") }; Spacer(Modifier.weight(1f)); IconButton({ gitti.add("SES") }, Modifier.semantics { contentDescription = "Dikte et" }) { Box(Modifier.size(20.dp).background(Color.Gray)) }; if (y.isNotBlank()) IconButton({ gitti.add(y); y = "" }, if (ad.isEmpty()) Modifier else Modifier.semantics { contentDescription = ad }) { Box(Modifier.size(24.dp).background(Color.Blue)) } } } } else
        Row(verticalAlignment = Alignment.CenterVertically) { TextField(y, { y = it }, Modifier.weight(1f), placeholder = { Text("Buraya sorun") }); Button({ if (y.isNotBlank()) { gitti.add(y); y = ""; if (kapat) { k?.hide(); f.clearFocus() } } }) { Text("Yolla") } }
    } } } }
}
