package com.openjarvis.mobile

import android.app.Activity
import android.app.AlertDialog
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.inputmethod.EditorInfo
import android.widget.*
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.Executors

class ChatActivity : Activity() {
    private val executor = Executors.newSingleThreadExecutor()
    private lateinit var transcript: TextView
    private lateinit var input: EditText
    private lateinit var send: Button
    private lateinit var scroll: ScrollView
    private val history = mutableListOf<Pair<String, String>>()
    private val store by lazy { getSharedPreferences("jarvis_chat", MODE_PRIVATE) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        title = "Jarvis • Chat"
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(18, 12, 18, 12)
        }
        val header = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        header.addView(TextView(this).apply { text = "JARVIS  •  AI"; textSize = 20f; setPadding(0, 8, 0, 8) },
            LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(Button(this).apply { text = "Configurar IA"; setOnClickListener { configure() } })
        header.addView(Button(this).apply { text = "Limpar"; setOnClickListener { history.clear(); store.edit().remove("history").apply(); render() } })
        root.addView(header)
        transcript = TextView(this).apply { textSize = 16f; setPadding(8, 12, 8, 12); textIsSelectable = true }
        scroll = ScrollView(this)
        scroll.addView(transcript)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        val bottom = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        input = EditText(this).apply {
            hint = "Pergunte algo ao Jarvis…"
            setSingleLine(false)
            maxLines = 4
            imeOptions = EditorInfo.IME_ACTION_SEND
        }
        send = Button(this).apply { text = "Enviar"; setOnClickListener { sendMessage() } }
        bottom.addView(input, LinearLayout.LayoutParams(0, -2, 1f))
        bottom.addView(send)
        root.addView(bottom)
        setContentView(root)
        loadHistory()
        render()
        if (!AIClient.hasKey(this)) configure()
    }

    private fun configure() {
        val layout = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(24, 8, 24, 0) }
        val provider = Spinner(this)
        provider.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, listOf("OpenAI", "Anthropic"))
        provider.setSelection(if (AIClient.provider(this) == "Anthropic") 1 else 0)
        val model = EditText(this).apply { hint = "Modelo (ex.: gpt-4o-mini ou claude-3-5-haiku-latest)"; setSingleLine(true); setText(AIClient.model(this@ChatActivity)) }
        val key = EditText(this).apply { hint = "Chave API (fica criptografada no aparelho)"; inputType = 129; setSingleLine(true) }
        layout.addView(TextView(this).apply { text = "Provedor" }); layout.addView(provider)
        layout.addView(TextView(this).apply { text = "Modelo" }); layout.addView(model)
        layout.addView(TextView(this).apply { text = "API key"; setPadding(0, 12, 0, 0) }); layout.addView(key)
        AlertDialog.Builder(this).setTitle("Configurar Jarvis IA").setView(layout)
            .setPositiveButton("Salvar") { _, _ ->
                val chosen = provider.selectedItem.toString()
                val chosenModel = model.text.toString().trim().ifBlank { if (chosen == "Anthropic") "claude-3-5-haiku-latest" else "gpt-4o-mini" }
                val newKey = key.text.toString().trim()
                if (newKey.isNotEmpty()) AIClient.saveConfig(this, chosen, chosenModel, newKey)
                else AIClient.saveConfig(this, chosen, chosenModel, existingKeyPlaceholder())
                Toast.makeText(this, "Configuração salva. Chave fica local e criptografada.", Toast.LENGTH_LONG).show()
            }.setNegativeButton("Cancelar", null).show()
    }

    // If key field is blank, preserve provider/model without overwriting an existing secret.
    private fun existingKeyPlaceholder(): String {
        // Secure preferences are intentionally not exposed; keep the existing config unchanged in this case.
        return ""
    }

    private fun sendMessage() {
        val prompt = input.text.toString().trim()
        if (prompt.isEmpty()) return
        input.setText("")
        history.add("user" to prompt)
        persist(); render()
        send.isEnabled = false
        history.add("assistant" to "Jarvis está pensando…")
        render()
        val requestHistory = history.dropLast(1).toList()
        executor.execute {
            try {
                val answer = AIClient.reply(this, requestHistory)
                runOnUiThread {
                    history.removeAt(history.lastIndex)
                    history.add("assistant" to answer)
                    persist(); render(); send.isEnabled = true
                }
            } catch (e: Exception) {
                runOnUiThread {
                    history.removeAt(history.lastIndex)
                    history.add("assistant" to "Falha: ${e.message ?: "erro desconhecido"}")
                    persist(); render(); send.isEnabled = true
                }
            }
        }
    }

    private fun loadHistory() {
        try {
            val arr = JSONArray(store.getString("history", "[]"))
            for (i in 0 until arr.length()) {
                val obj = arr.getJSONObject(i)
                history.add(obj.getString("role") to obj.getString("content"))
            }
        } catch (_: Exception) { history.clear() }
    }
    private fun persist() {
        val arr = JSONArray()
        history.takeLast(80).forEach { (role, content) -> arr.put(JSONObject().put("role", role).put("content", content)) }
        store.edit().putString("history", arr.toString()).apply()
    }
    private fun render() {
        transcript.text = if (history.isEmpty()) "Olá. Sou Jarvis. Configure uma chave de API e envie uma mensagem.\n\n• Chat com OpenAI ou Anthropic\n• Histórico salvo localmente\n• Chave armazenada criptografada no Android" else
            history.joinToString("\n\n") { (role, content) -> (if (role == "user") "VOCÊ" else "JARVIS") + "\n" + content }
        scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }
    }
    override fun onDestroy() { executor.shutdown(); super.onDestroy() }
}
