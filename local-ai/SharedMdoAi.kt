package com.promptbox

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Bundle

/** The single shared MDO AI model. The provider checks the caller and user consent. */
object SharedMdoAi {
    private const val PKG="it.mdovideo.ai"
    private val uri=Uri.parse("content://it.mdovideo.ai.inference")
    enum class State { MISSING, NOT_AUTHORIZED, MODEL_MISSING, READY, UNAVAILABLE }
    fun state(c:Context):State{
        if(runCatching{c.packageManager.getPackageInfo(PKG,0)}.isFailure)return State.MISSING
        return try{
            val result=c.contentResolver.call(uri,"status",null,null)
            if(result==null)State.UNAVAILABLE else if(result.getBoolean("ready"))State.READY else State.MODEL_MISSING
        }catch(e:SecurityException){State.NOT_AUTHORIZED}
        catch(e:Exception){State.UNAVAILABLE}
    }
    fun open(c:Context){
        val intent=c.packageManager.getLaunchIntentForPackage(PKG)
            ?:c.packageManager.getLaunchIntentForPackage("it.mdovideo.store")
            ?:Intent(Intent.ACTION_VIEW,Uri.parse("https://github.com/mdo-video/MDO-App-Store/releases/latest"))
        c.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    }
    fun ask(c:Context,prompt:String):String{
        require(prompt.isNotBlank()&&prompt.length<=4000){"Richiesta non valida"}
        val result=c.contentResolver.call(uri,"generate",null,Bundle().apply{putString("prompt",prompt)})?:error("MDO AI non disponibile")
        result.getString("error")?.let{error(it)}
        return result.getString("text")?.takeIf{it.isNotBlank()}?:error("Risposta MDO AI vuota")
    }
    fun explanation(state:State)=when(state){
        State.MISSING->"Installa MDO AI dallo store."
        State.NOT_AUTHORIZED->"Apri MDO AI, vai in Modello e autorizza Prisma."
        State.MODEL_MISSING->"Apri MDO AI e attiva Gemma 3."
        State.READY->"Collegata · Gemma 3 pronto"
        State.UNAVAILABLE->"Collegamento non disponibile. Aggiorna MDO AI."
    }
}
