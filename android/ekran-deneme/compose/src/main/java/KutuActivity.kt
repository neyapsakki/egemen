package com.bilgin.egemen.ornekc

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.input.rememberTextFieldState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp

/** Üç kutu, her biri 100 dp yüksek, ilki 60 dp aşağıda: eski tür, yeni tür, şifre. */
class KutuActivity : ComponentActivity() {
    override fun onCreate(b: Bundle?) { super.onCreate(b); setContent { MaterialTheme { Column(Modifier.fillMaxSize().padding(top = 60.dp)) {
        var a by remember { mutableStateOf("") }; var p by remember { mutableStateOf("") }; val m = Modifier.fillMaxWidth().height(100.dp)
        TextField(a, { a = it }, m, placeholder = { Text("Yazın") })
        BasicTextField(rememberTextFieldState(), m)
        TextField(p, { p = it }, m, visualTransformation = PasswordVisualTransformation(), keyboardOptions = androidx.compose.foundation.text.KeyboardOptions(keyboardType = androidx.compose.ui.text.input.KeyboardType.Password))
    } } } }
}
