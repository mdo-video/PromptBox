from pathlib import Path
import re, shutil, sys
root=Path(sys.argv[1])
repo=Path(__file__).resolve().parents[1]
src=root/"app/src/main/java/com/promptbox"
def edit(path, old, new):
    s=path.read_text()
    if old not in s: raise RuntimeError(f"Missing anchor {old[:100]} in {path}")
    path.write_text(s.replace(old,new,1))
for f in ["PrismaLocalAi.kt","PrismaLocalAiScreen.kt","SharedMdoAi.kt"]:
    shutil.copyfile(repo/"local-ai"/f,src/f)
engine=src.parent/"mdovideo/localai/LocalAi.kt"
engine.parent.mkdir(parents=True,exist_ok=True)
shutil.copyfile(repo/"local-ai/LocalAi.kt",engine)
g=root/"build.gradle.kts"
edit(g,'version "8.6.1"','version "8.13.2"')
g.write_text(g.read_text().replace('version "2.0.20"','version "2.3.21"'))
edit(root/"app/build.gradle.kts",'dependencies {','dependencies {\n    implementation("com.google.ai.edge.litertlm:litertlm-android:0.16.1")\n    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.10.2")')
# Kotlin 2.3 removed kotlinOptions.jvmTarget; configure the new compiler DSL.
app_gradle=root/"app/build.gradle.kts"
edit(app_gradle, '    kotlinOptions {\n        jvmTarget = "17"\n    }\n', '')
edit(app_gradle, 'dependencies {', 'kotlin {\n    compilerOptions { jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17) }\n}\ndependencies {')
manifest=root/"app/src/main/AndroidManifest.xml"
# Preserve existing queries; add package visibility for the shared provider.
manifest_text=manifest.read_text()
queries='<package android:name="it.mdovideo.ai"/><package android:name="it.mdovideo.store"/><provider android:authorities="it.mdovideo.ai.inference"/>'
if '</queries>' in manifest_text:
    manifest.write_text(manifest_text.replace('</queries>',queries+'</queries>',1))
else:
    manifest.write_text(manifest_text.replace('</manifest>','<queries>'+queries+'</queries></manifest>',1))
edit(manifest, '</application>', '<uses-native-library android:name="libvndksupport.so" android:required="false" />\n        <uses-native-library android:name="libOpenCL.so" android:required="false" />\n    </application>')
# Avoid R8 stripping native JNI classes and reflected runtime metadata.
with (root/"app/proguard-rules.pro").open("a") as out:
    out.write("\n-keep class com.google.ai.edge.litertlm.** { *; }\n")
edit(src/"MainActivity.kt",'val store = Store(applicationContext)','PrismaLocalAi.initialize(applicationContext)\n        val store = Store(applicationContext)')
edit(src/"MainActivity.kt",'val hasKey = remember(screen) { store.apiKey.isNotBlank() }','val hasKey = remember(screen, resumeTick) { store.apiKey.isNotBlank() || PrismaLocalAi.selected() }')
# All calls funnel through generate; preserve cloud as explicit alternative.
edit(src/"GeminiClient.kt",'val live = LiveCall()','if (PrismaLocalAi.selected()) return@withContext PrismaLocalAi.generate(systemPrompt, turns, onPartial)\n        val live = LiveCall()')
edit(src/"SettingsScreen.kt",'val entries = listOf(','val entries = listOf(\n        SettingsEntry(id = "local_ai", section = "AI", icon = Icons.Filled.AutoAwesome, title = "AI locale", description = "MDO AI · Modello condiviso · Offline", keywords = "gemma modello locale foto visione", content = { PrismaLocalAiSettings() }),')
# Broaden feature guards without changing API key storage/backup or UI reporting.
for path in src.glob("*.kt"):
    if path.name in {"Store.kt","SettingsScreen.kt","PrismaLocalAi.kt","PrismaLocalAiScreen.kt","GeminiClient.kt"}: continue
    s=path.read_text()
    s=s.replace("if (store.apiKey.isBlank())", "if (store.apiKey.isBlank() && !PrismaLocalAi.selected())")
    path.write_text(s)
