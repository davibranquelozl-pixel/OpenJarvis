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
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.POST_NOTIFICATIONS), 100)
        }

        val status = TextView(this).apply {
            text = "Jarvis Mobile • agente em segundo plano\nAtive para manter tarefas e conexão disponíveis."
            textSize = 18f
            setPadding(32, 40, 32, 24)
        }
        val start = Button(this).apply {
            text = "Ativar Jarvis em segundo plano"
            setOnClickListener {
                ContextCompat.startForegroundService(this@MainActivity,
                    Intent(this@MainActivity, JarvisForegroundService::class.java))
                status.text = "Jarvis ativo • notificação persistente exibida"
            }
        }
        val stop = Button(this).apply {
            text = "Pausar agente"
            setOnClickListener {
                stopService(Intent(this@MainActivity, JarvisForegroundService::class.java))
                status.text = "Agente pausado"
            }
        }
        setContentView(LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            addView(status); addView(start); addView(stop)
        })
    }
}
