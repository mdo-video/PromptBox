# Prisma — MDO Fluid Design 1.0
Prisma (repository PromptBox) keeps its existing six named color palettes, system/dynamic themes, AMOLED option, user-defined navigation and tablet layout. The visual adapter aligns typography, shape tokens, surface roles and bottom navigation with the MDO Fluid family. No new permissions, dependencies, storage format or functional changes. The adapter runs after extraction of PromptBox.zip in CI; source archive and existing signing configuration are preserved. No runtime blur. Verify the resulting APK on physical devices before declaring visual parity.

## Fluid 1.2
Navigation panel uses the pinned canonical Compose engine from Acqua commit 616e179685d9d47cb42f95225c1f683db69587b7. Retains all original navigation callbacks, palettes and AMOLED modes. Other Prisma screens still require migration and visual review.

## Prisma — Home e identità
Il nome launcher e il logo a prisma preesistente sono confermati. Release e asset ora Prisma (tag numerico invariato), con verifica automatica dell'application ID, nome e firma della release precedente. Home, schede e pannelli di scelta usano FluidEngine.Panel; spaziature, forma delle icone e ricerca coordinate con il resto della famiglia. Le sei palette, temi dinamici, AMOLED, categorie, drag/pin e dati sono preservati. La bozza cromatica originale come immagine non è stata recuperata: vengono mantenuti i colori effettivamente presenti nel sorgente, non inventate nuove palette. Il repo storico resta PromptBox per mantenere l'updater compatibile. Le schermate di dettaglio non sono tutte migrate a Panel; verifica visiva su telefono ancora necessaria.

## Fluid — assistente, cronologia e impostazioni
Migrati i pannelli delle risposte AI, proposte, errori, suggerimenti rapidi, stato di elaborazione, cronologia e gruppi di impostazioni alla stessa FluidEngine della Home. Conservati callback, interazioni, testo, accenti delle categorie, palette, modalità AMOLED e dati. Editor avanzati, cucina, dispensa, spesa e altre funzioni specializzate non ancora migrati in questa fase. Nessuna dichiarazione di parità grafica prima delle prove su dispositivo.

## Test di regressione
La build 137 ha compilato Kotlin ma ha rilevato un'aspettativa incoerente nel test preesistente FreezerTest: 61 giorni corrispondono a circa due mesi (61 / 30,4), non uno. Corretto il valore atteso e aggiunti i casi limite 59/60 giorni; il calcolo di durata e scadenza in produzione resta invariato. La CI conserva i report dei test anche in caso di fallimento.

## Fluid — schermate specializzate
Schede Home con gradienti più evidenti ricavati dal tema attivo, sottotitoli e proporzioni coerenti con Share. Superfici di spesa, cucina, dispensa, investimenti, ricevute, routine, condivisione, aggiornamenti e compositore chat uniformate. Il nuovo adattatore PrismaSurfaces non modifica Theme.kt, i valori dei temi della build 139, le preferenze, né il modulo canonico. Conservati colori semantici, stati disabilitati, gesti, filtri e dati. Editor/dialoghi e singoli stati particolari richiedono ancora verifica visiva su dispositivo.

## Fluid — riprogettazione strutturale Spesa e Casa
La lista della spesa non usa più righe nere piatte: nuovi pannelli prodotto, intestazioni reparto con conteggio, barra di inserimento compatta, due azioni a scheda, riepilogo di prodotti e navigazione flottante più compatta. Selettore Casa con accesso esplicito a tutte le schede, mantenendo trascinamento, menu di gestione, swipe, sincronizzazione e Bring. Tema e preferenze della build 140 invariati. Verifica visiva su dispositivo non ancora eseguita.


## Fluid — accessibilità e build indipendente
Le schede Home e la barra di navigazione mantengono le dimensioni normali al font scale standard e aumentano in altezza quando l'utente usa caratteri più grandi. PrismaHeroPanel eredita il colore onSurface dal tema come FluidEngine.Panel di Share. Il motore vendorizzato è identico al blob di Share e Acqua (369541862f5ff6cff2c7daedd29226d832153b40), verificato localmente dalla CI senza richiesta a un altro repository. Temi, package, firma, dati e meccanismi OTA non modificati. Verifica visiva e build di questo intervento da confermare.
