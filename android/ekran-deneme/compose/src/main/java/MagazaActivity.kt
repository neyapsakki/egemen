package com.bilgin.egemen.ornekc

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.background
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp

/** Alışveriş uygulaması gibi: açılınca önde adı olmayan ✕'li «bildirimleri aç» sayfası, altında arama yerine dokununca açılan kutu. */
class MagazaActivity : ComponentActivity() {
    override fun onCreate(b: Bundle?) { super.onCreate(b); val pr = getSharedPreferences("a", 0); intent.getStringExtra("onde")?.let { pr.edit().putString("onde", it).commit() }; val tuhaf = pr.getString("onde", "") == "tuhaf"; setContent { MaterialTheme { Surface(Modifier.fillMaxSize()) {
        var onde by remember { mutableStateOf(true) }; var kutu by remember { mutableStateOf(false) }; var y by remember { mutableStateOf("") }; var son by remember { mutableStateOf("") }; var izin by remember { mutableStateOf(false) }
        if (onde && tuhaf) Column(Modifier.padding(top = 60.dp, start = 16.dp, end = 16.dp)) { Text("Yılın kampanyası başladı"); Button({ izin = true; onde = false }) { Text("Kuponu kap") }
            for (i in 1..9) Text("Kampanya $i", Modifier.fillMaxWidth().clickable { izin = true; onde = false }.padding(12.dp)); Text("Alışverişe dön", Modifier.clickable { onde = false }.padding(16.dp)) }
        else if (onde) Box(Modifier.fillMaxSize().padding(top = 48.dp)) {
            Box(Modifier.align(Alignment.TopEnd).padding(12.dp).size(36.dp).background(Color.LightGray, CircleShape).clickable { onde = false })
            Column(Modifier.align(Alignment.Center).padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally) { Text("Ürünlerdeki indirimler ve özel kuponlarla güncel kalın"); Spacer(Modifier.height(24.dp)); Button({ izin = true; onde = false }) { Text("Bildirimlere izin ver") } } }
        else Column(Modifier.padding(top = 60.dp, start = 16.dp, end = 16.dp)) {
            if (!kutu) Text("Marka, ürün veya kategori arayın", Modifier.fillMaxWidth().clickable { kutu = true }.padding(16.dp)) else TextField(y, { y = it }, Modifier.fillMaxWidth(), singleLine = true, keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search), keyboardActions = KeyboardActions(onSearch = { son = y }))
            Text(if (son.isEmpty()) "Vitrin" else "Sonuç: $son"); if (izin) Text("İZİN VERİLDİ")
            for (i in 1..12) Text("Örnek ürün $i", Modifier.fillMaxWidth().clickable { }.padding(12.dp)) }
    } } } }
}
