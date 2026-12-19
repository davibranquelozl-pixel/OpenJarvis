package com.openjarvis.mobile

import android.content.Context
import android.util.Base64
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

/** Minimal direct API client. API keys are stored using Android encrypted preferences, never in source. */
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
        prefs(context).edit().putString("provider", provider).putString("model", model)
            .putString("api_key", key.trim()).apply()
    }
    fun provider(context: Context) = prefs(context).getString("provider", "OpenAI") ?: "OpenAI"
    fun model(context: Context) = prefs(context).getString("model", "gpt-4o-mini") ?: "gpt-4o-mini"
    fun hasKey(context: Context) = !prefs(context).getString("api_key", "").isNullOrBlank()

    fun reply(context: Context, history: List<Pair<String, String>>): String {
        val p = prefs(context)
        val provider = p.getString("provider", "OpenAI") ?: "OpenAI"
        val model = p.getString("model", if (provider == "Anthropic") "claude-3-5-haiku-latest" else "gpt-4o-mini") ?: "gpt-4o-mini"
        val key = p.getString("api_key", "") ?: ""
        require(key.isNotBlank()) { "Configure sua chave de API nas configurações do Jarvis." }
        require(history.isNotEmpty()) { "Escreva uma mensagem primeiro." }

        val conn = if (provider == "Anthropic") URL("https://api.anthropic.com/v1/messages").openConnection()
            as HttpURLConnection else URL("https://api.openai.com/v1/chat/completions").openConnection() as HttpURLConnection
        conn.requestMethod = "POST"
        conn.connectTimeout = 20_000
        conn.readTimeout = 90_000
        conn.doOutput = true
        conn.setRequestProperty("Content-Type", "application/json")
        if (provider == "Anthropic") {
            conn.setRequestProperty("x-api-key", key)
            conn.setRequestProperty("anthropic-version", "2023-06-01")
        } else conn.setRequestProperty("Authorization", "Bearer $key")

        val body = JSONObject().put("model", model).put("max_tokens", 1200)
        if (provider == "Anthropic") {
            body.put("system", "Você é Jarvis, um assistente pessoal prático, confiável e direto. Responda em português quando o usuário falar português. Não invente ações ou resultados.")
            val msgs = JSONArray()
            history.forEach { (role, content) ->
                if (role != "system") msgs.put(JSONObject().put("role", if (role == "assistant") "assistant" else "user").put("content", content))
            }
            body.put("messages", msgs)
        } else {
            val msgs = JSONArray().put(JSONObject().put("role", "system").put("content",
                "Você é Jarvis, um assistente pessoal prático, confiável e direto. Responda em português quando o usuário falar português. Não invente ações ou resultados."))
            history.forEach { (role, content) -> msgs.put(JSONObject().put("role", role).put("content", content)) }
            body.put("messages", msgs)
        }
        conn.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
        val code = conn.responseCode
        val stream = if (code in 200..299) conn.inputStream else conn.errorStream
        val response = stream.bufferedReader().use { it.readText() }
        if (code !in 200..299) {
            val message = try { JSONObject(response).optString("error", response) } catch (_: Exception) { response }
            throw IllegalStateException("API retornou HTTP $code: $message")
        }
        val json = JSONObject(response)
        return if (provider == "Anthropic") {
            json.getJSONArray("content").getJSONObject(0).getString("text")
        } else json.getJSONArray("choices").getJSONObject(0).getJSONObject("message").getString("content")
    }
}
