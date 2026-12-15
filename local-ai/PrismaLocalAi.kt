package com.promptbox

import android.content.Context
import com.mdovideo.localai.LocalAi
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

object PrismaLocalAi {
    private var context: Context? = null
    fun initialize(c: Context) { context = c.applicationContext }
    fun preferred(c: Context): Boolean = c.getSharedPreferences("local-ai", Context.MODE_PRIVATE).getBoolean("preferred", true)
    fun setPreferred(c: Context, value: Boolean) { c.getSharedPreferences("local-ai",Context.MODE_PRIVATE).edit().putBoolean("preferred",value).apply() }
    fun active(): Boolean = context?.let { preferred(it) && LocalAi.ready(it) } ?: false
    suspend fun generate(system: String, turns: List<ChatTurn>, partial: ((String)->Unit)?): Result<String> = withContext(Dispatchers.IO) {
        try {
            val c=context ?: error("Apri Prisma per inizializzare il modello locale.")
            val recent=turns.takeLast(8)
            require(recent.none { it.doc != null && !it.doc.isText }) { "PDF: l'assistente locale non legge direttamente il documento. Usa il testo estratto o immagini delle pagine. Nessun invio al cloud." }
            val image=recent.lastOrNull { it.image != null }?.image
            val prompt=buildString {
                append(system.take(6000)); append("\n\nRispondi in italiano. Usa soltanto i dati disponibili; nessuna ricerca web.\n")
                for(t in recent){
                    append(if(t.fromUser) "\nUtente: " else "\nAssistente: ")
                    append(t.text.take(1200))
                    t.doc?.let { if(it.isText)append("\nAllegato: "+String(it.bytes,Charsets.UTF_8).take(2500)) }
                }
                append("\nAssistente: ")
            }
            val answer=LocalAi.ask(c,prompt,image)
            require(answer.isNotBlank()) { "Il modello non ha restituito una risposta." }
            partial?.invoke(answer)
            Result.success(answer)
        }catch(e: kotlinx.coroutines.CancellationException){throw e}
        catch(e: Exception){Result.failure(e)}
        catch(e: LinkageError){Result.failure(IllegalStateException("Motore locale non disponibile su questo dispositivo.",e))}
    }
}
