# Analisi — Atlante delle scale a griglia intervallare

- Data: 2026-12-16
- Stato: implementazione approvata dall’autore
- Ambito: capitolo Scale di Pratica, su richiesta dell'autore; tre sezioni e cataloghi indicati dall'autore.

## Problema e risultato atteso

Il capitolo presentava otto scale di riferimento attraverso ripetute partiture di diteggiature. Il nuovo capitolo deve facilitare il confronto diretto fra diciotto relazioni scala–accordo, sei pentatoniche e scale bebop, senza suggerire che a ogni accordo corrisponda una sola scala.

## Evidenze e decisioni

- Il set di 18 comprende entrambe le diminuite, alterata, toni interi, e le sonorità sospese frigia e dorica ♭2. La minore armonica non è una voce autonoma del set richiesto: resta citata come origine della frigia dominante.
- L'ordine delle 18 schede è voluto: segue un'esplorazione progressiva degli intervalli, non la scala madre né la qualità dell'accordo (conferma dell'autore, 16 dicembre 2026). Non va riordinato per famiglia.
- Le sei pentatoniche seguono esattamente le formule richieste. La maggiore ♭2 viene contestualizzata in sovrapposizione su A7(♯9); la scala blues resta un complemento esatonico della minore, non una settima pentatonica.
- Il catalogo bebop conserva le quattro varianti già trattate, compresa la dorica con terza maggiore in relazione al II–V. L'allineamento degli accordi sui movimenti è condizionato dalla fase e dalla scelta della nota di partenza.
- Un solo modello genera tredici percorsi di un’ottava per fondamentali, blues e bebop (tre ciascuno dalle corde 6, 5, 4 e 3, uno dalla corda 2); per le pentatoniche, su richiesta dell’autore, ne genera nove (due per corda dalle corde 6–3, uno dalla 2); accordatura standard e fondamentale Do per ogni collezione. Questa richiesta dell’autore sostituisce le precedenti due griglie estese ai dodici tasti. Le diverse forme del marcatore distinguono fondamentale, gradi portanti, colore e passaggio senza dipendere dal colore. Sono percorsi distinti, senza dita prescritte; gli spostamenti di mano sono segnalati.
- La partitura, la TAB e l'audio restano negli esercizi. Le vecchie risorse di diteggiatura e i loro sorgenti non sono eliminati; non sono più le figure principali del catalogo. Gli esercizi generali sono sotto il primo blocco, quelli blues/bebop nelle sezioni pertinenti.

## Dipendenze e impatto

- Teoria e Strumenti non sono modificati. Lo strumento Scale contiene già le sonorità fondamentali e le quattro bebop; il suo catalogo pentatonico comprende anche altre collezioni ma non una voce autonoma «Pentatonica dominante». Eventuale allineamento dello strumento da decidere separatamente, senza rimuovere materiale preesistente.
- La pagina Pentatoniche continua a essere dedicata al fraseggio, non all'atlante.
- Le griglie non sono partiture e non sostituiscono LilyPond nella pipeline musicale (ADR 0001). Il generatore Python usa SVG e librsvg per produrre il PDF associato; non serve rigenerarlo nella build Sphinx ordinaria. Vedi ADR 0007 (accettato).

## Verifica e attuazione

- Generare con `python scripts/generate_scale_grids.py` (comando `rsvg-convert` di librsvg disponibile).
- Test automatici: catalogo, classi d'altezza indipendenti, accordatura e tasti, integrità SVG/PDF, rigenerabilità SVG/RST, tre sezioni, fase ritmica bebop.
- Compilare HTML ed esportazioni Sphinx; verificare la leggibilità delle griglie e il comportamento nei temi. Nessuna pubblicazione implicita.
