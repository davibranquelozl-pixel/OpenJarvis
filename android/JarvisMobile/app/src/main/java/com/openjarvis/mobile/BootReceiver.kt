package com.openjarvis.mobile

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import androidx.core.content.ContextCompat

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent?) {
        if (intent?.action == Intent.ACTION_BOOT_COMPLETED) {
            // Android versions/OEMs may restrict this start; user may need to reopen Jarvis.
            ContextCompat.startForegroundService(context, Intent(context, JarvisForegroundService::class.java))
        }
    }
}
