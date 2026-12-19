package com.openjarvis.mobile

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.POST_NOTIFICATIONS), 100)
        }
        val status = TextView(this).apply {
            text = "JARVIS MOBILE\nChat com IA e serviço em segundo plano. Configure sua API key no chat."
            textSize = 18f; setPadding(32, 40, 32, 24)
        }
        val chat = Button(this).apply { text = "Abrir chat Jarvis"; setOnClickListener { startActivity(Intent(this@MainActivity, ChatActivity::class.java)) } }
        val start = Button(this).apply {
            text = "Ativar serviço em segundo plano"
            setOnClickListener {
                ContextCompat.startForegroundService(this@MainActivity, Intent(this@MainActivity, JarvisForegroundService::class.java))
                status.text = "Serviço de presença ativo • notificação persistente"
            }
        }
        val stop = Button(this).apply {
            text = "Pausar serviço"
            setOnClickListener { stopService(Intent(this@MainActivity, JarvisForegroundService::class.java)); status.text = "Serviço pausado" }
        }
        setContentView(LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; addView(status); addView(chat); addView(start); addView(stop) })
    }
}
