package com.promptbox

import android.content.Intent
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.mdovideo.localai.LocalAi
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Composable
fun PrismaLocalAiSettings() {
    val context=LocalContext.current
    val scope=rememberCoroutineScope()
    var ready by remember { mutableStateOf(LocalAi.ready(context)) }
    var preferred by remember { mutableStateOf(PrismaLocalAi.preferred(context)) }
    var busy by remember { mutableStateOf(false) }
    var message by remember { mutableStateOf("") }
    val supported=LocalAi.supported(context)
    var shared by remember{mutableStateOf(SharedMdoAi.State.UNAVAILABLE)}
    var advanced by remember{mutableStateOf(false)}
    LaunchedEffect(Unit){
        while(true){
            shared=withContext(Dispatchers.IO){SharedMdoAi.state(context)}
            kotlinx.coroutines.delay(2000)
        }
    }
    val picker=rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()){uri->
        if(uri!=null&&!busy){
            busy=true;message="Importazione in corso…"
            scope.launch {
                val result=withContext(Dispatchers.IO){runCatching{LocalAi.importModel(context,uri){}}}
                ready=LocalAi.ready(context);busy=false
                message=if(result.isSuccess)"Modello pronto. Ora puoi usare la chat senza chiave API." else result.exceptionOrNull()?.message?:"Importazione non riuscita"
            }
        }
    }
    Column(verticalArrangement=Arrangement.spacedBy(10.dp)) {
        Text("MDO AI · Gemma 3",style=MaterialTheme.typography.titleMedium)
        Text(SharedMdoAi.explanation(shared),style=MaterialTheme.typography.bodyMedium,color=MaterialTheme.colorScheme.primary)
        Text("Usa lo stesso modello già scaricato per Acqua e Rifornimento. Nessun download aggiuntivo per Prisma.",style=MaterialTheme.typography.bodySmall)
        Button(onClick={SharedMdoAi.open(context)},modifier=Modifier.fillMaxWidth()){Text(if(shared==SharedMdoAi.State.MISSING)"Apri MDO App Store" else "Apri MDO AI")}
        Row(modifier=Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){
            Text("Preferisci AI locale",modifier=Modifier.weight(1f))
            Switch(checked=preferred,onCheckedChange={preferred=it;PrismaLocalAi.setPreferred(context,it)},enabled=!busy)
        }
        Text("Per usare Gemini online, disattiva l'AI locale. Nessun passaggio automatico al cloud.",style=MaterialTheme.typography.bodySmall)
        HorizontalDivider(color=MaterialTheme.colorScheme.outlineVariant)
        TextButton(onClick={advanced=!advanced},modifier=Modifier.fillMaxWidth()){Text(if(advanced)"Nascondi opzioni Vision" else "Vision locale · Opzioni avanzate")}
        if(advanced){
        Text("Gemma 4 E2B · AI Vision",style=MaterialTheme.typography.titleMedium)
        Text(if(!supported)"Dispositivo non compatibile: ARM64 e circa 8 GB RAM." else if(ready)"Modello installato · Offline" else "Modello separato dall'APK · circa 2,6 GB",style=MaterialTheme.typography.bodyMedium)
        Text("Chat e foto elaborate sul dispositivo. I dati non vengono inviati a Gemini quando il motore locale è attivo.",style=MaterialTheme.typography.bodySmall)
        OutlinedButton(onClick={context.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse(LocalAi.MODEL_URL)))},enabled=supported&&!busy,modifier=Modifier.fillMaxWidth()){Text("Scarica modello")}
        Button(onClick={picker.launch(arrayOf("*/*"))},enabled=supported&&!busy,modifier=Modifier.fillMaxWidth()){Text("Importa file modello")}
        if(ready)OutlinedButton(onClick={busy=true;scope.launch{withContext(Dispatchers.IO){LocalAi.remove(context)};ready=false;busy=false;message="Modello rimosso"}},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("Rimuovi modello")}
        if(busy)LinearProgressIndicator(modifier=Modifier.fillMaxWidth())
        if(message.isNotBlank())Text(message,style=MaterialTheme.typography.bodySmall)
        Text("Opzionale: Gemma 4 serve per le immagini. Il modello condiviso è solo testuale.",style=MaterialTheme.typography.bodySmall)
        }
    }
}
