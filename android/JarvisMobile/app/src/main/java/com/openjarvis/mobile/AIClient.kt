package com.openjarvis.mobile

import android.content.Context
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

/** API keys are stored in Android encrypted preferences, never in source code. */
object AIClient {
    private const val PREFS = "jarvis_secure_settings"
    private fun prefs(context: Context) = EncryptedSharedPreferences.create(
        PREFS,
        MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build(),
        context,
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
    )

    fun saveConfig(context: Context, provider: String, model: String, key: String) {
        val editor = prefs(context).edit().putString("provider", provider).putString("model", model)
        if (key.isNotBlank()) editor.putString("api_key", key.trim())
        editor.apply()
    }
    fun provider(context: Context) = prefs(context).getString("provider", "OpenAI") ?: "OpenAI"
    fun model(context: Context) = prefs(context).getString("model", "gpt-4o-mini") ?: "gpt-4o-mini"
    fun hasKey(context: Context) = !prefs(context).getString("api_key", "").isNullOrBlank()

    fun reply(context: Context, history: List<Pair<String, String>>): String {
        val p = prefs(context)
        val provider = p.getString("provider", "OpenAI") ?: "OpenAI"
        val model = p.getString("model", "gpt-4o-mini") ?: "gpt-4o-mini"
        val key = p.getString("api_key", "") ?: ""
        require(key.isNotBlank()) { "Configure sua chave de API nas configurações do Jarvis." }
        require(history.isNotEmpty()) { "Escreva uma mensagem primeiro." }
        val anthropic = provider == "Anthropic"
        val conn = (URL(if (anthropic) "https://api.anthropic.com/v1/messages" else "https://api.openai.com/v1/chat/completions").openConnection() as HttpURLConnection)
        conn.requestMethod = "POST"; conn.connectTimeout = 20_000; conn.readTimeout = 90_000; conn.doOutput = true
        conn.setRequestProperty("Content-Type", "application/json")
        if (anthropic) { conn.setRequestProperty("x-api-key", key); conn.setRequestProperty("anthropic-version", "2023-06-01") }
        else conn.setRequestProperty("Authorization", "Bearer $key")
        val body = JSONObject().put("model", model).put("max_tokens", 1200)
        if (anthropic) {
            body.put("system", "Você é Jarvis, assistente pessoal prático, confiável e direto. Responda em português se o usuário falar português. Não invente ações.")
            val msgs = JSONArray()
            history.filter { it.first != "system" }.forEach { (role, content) ->
                msgs.put(JSONObject().put("role", if (role == "assistant") "assistant" else "user").put("content", content))
            }
            body.put("messages", msgs)
        } else {
            val msgs = JSONArray().put(JSONObject().put("role", "system").put("content",
                "Você é Jarvis, assistente pessoal prático, confiável e direto. Responda em português se o usuário falar português. Não invente ações."))
            history.forEach { (role, content) -> msgs.put(JSONObject().put("role", role).put("content", content)) }
            body.put("messages", msgs)
        }
        conn.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
        val code = conn.responseCode
        val response = (if (code in 200..299) conn.inputStream else conn.errorStream).bufferedReader().use { it.readText() }
        if (code !in 200..299) {
            val msg = try { JSONObject(response).optJSONObject("error")?.optString("message") ?: response } catch (_: Exception) { response }
            throw IllegalStateException("API HTTP $code: $msg")
        }
        val json = JSONObject(response)
        return if (anthropic) json.getJSONArray("content").getJSONObject(0).getString("text")
        else json.getJSONArray("choices").getJSONObject(0).getJSONObject("message").getString("content")
    }
}
