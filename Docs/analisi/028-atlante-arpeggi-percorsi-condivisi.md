# Analisi 028 — Atlante degli arpeggi e percorsi condivisi con gli Strumenti

- Data: 2026-12-16
- Stato: decisa con l'autore il 16 dicembre 2026 (D1–D9, sezione «Decisioni dell'autore»), dopo il prototipo dei percorsi; [ADR 0008](../adr/0008-atlante-arpeggi-generatore-comune.md) Accettato. Fase 1 pubblicata il 16 dicembre 2026. Fasi 2 e 3 attuate il 16 dicembre 2026 e pubblicate il 17 dicembre 2026: rami `percorsi-strumenti` (Pratica: `scripts/export_atlas_data.py`, `tests/test_atlas_export.py`, D9, capitolo 11) e `percorsi-volume` (appunti-strumenti, [ADR-0019](../../../appunti-strumenti/Docs/ADR-0019-percorsi-del-volume.md)). Il trasporto negli strumenti segue D9 percorso per percorso, non con uno spostamento unico per corda (punto 7).
- Ambito e richiesta: l'autore chiede (1) se abbia senso che lo strumento Scale degli Strumenti per la pratica proponga le stesse diteggiature dell'atlante del capitolo Scale, e (2) se il capitolo Arpeggi debba seguire lo stesso schema e approccio. Ambito: Pratica, capitolo 5 (Arpeggi), capitolo 11 (Strumenti per la pratica); il capitolo 4 solo come modello e sorgente; appunti-strumenti (strumenti Scale e Arpeggi). Teoria e Repertorio esclusi.
- Precedenti: [analisi 027](027-atlante-scale-intervallari.md), [ADR 0007](../adr/0007-atlante-scale-svg.md), revisione del 16 dicembre 2026 (`../../REVISIONE_CAPITOLO_SCALE.md`, livelli B e C).

## Problema e risultato atteso

Il capitolo Scale ora presenta percorsi di un'ottava generati da Python (analisi 027). Lo strumento Scale ne resta indipendente: usa diteggiature a tre note per corda o in posizione, non evidenzia i gradi dell'accordo e non conosce i percorsi del libro. Il capitolo Arpeggi è invece rimasto alla forma precedente: spartiti scritti a mano. Risultato atteso: un modello unico, per il volume e per gli strumenti, del «percorso sulla tastiera», da applicare a scale e arpeggi, con una sola sorgente dei dati.

## Evidenze

### Fatti osservati

**Atlante delle scale (capitolo 4)**
- `scripts/generate_scale_grids.py` definisce 29 collezioni (formula, gradi portanti `core`, cromatismi `passing`). Genera:
  - percorsi ascendenti di un'ottava da Do;
  - fondamentale ai tasti fissi `ROOT_FRETS = {6: 8, 5: 3, 4: 10, 3: 5, 2: 1}`;
  - nessuna corda a vuoto, tasti da 1 a 22;
  - ogni grado sulla stessa corda o su quella adiacente più acuta;
  - la scelta dei percorsi distinti è affidata all'euristica `positions()`.

  Le uscite sono SVG, PDF e frammenti RST. Le verifiche sono in `tests/test_scale_grids.py`.
- Legenda: quadrato = fondamentale, ovale pieno = gradi portanti, ovale vuoto = altri gradi, tratteggiato = nota aggiunta. Le dita non sono indicate.

**Capitolo Arpeggi (capitolo 5)**
- 15 arpeggi in Do. A quattro note: 6, 7, Δ, m6, m7, mΔ, m7♭5, 7♯5, °7. Estesi: 6/9, 9, Δ9, m6/9, m9, mΔ9.
- Ogni arpeggio ha due mappe (`_static/music/arpeggio-<id>-1|2.*`) con audio. I 30 sorgenti `src/lilypond/arpeggio-*.ly` sono scritti a mano: non esiste un generatore.
- Ogni file contiene sei percorsi di un'ottava (`c4-1 e g b c b g e c1`), ciascuno con il **dito di partenza** (1, 2, 4 oppure 1, 3). Dai tasti si ricava che il file 1 copre le corde 6 e 5, il file 2 le corde 4 e 3. Non ci sono percorsi dalla seconda corda.
- Alcuni percorsi usano corde a vuoto, per esempio l'ultimo di `arpeggio-cmaj7-1` (tasti 0 e 1).
- Gli arpeggi estesi non si fermano all'ottava: salgono fino alla nona (`c e g b d b g e c`), senza la fondamentale acuta.
- Tutti i percorsi di una mappa suonano le stesse altezze: i sei audio di ogni file ripetono la stessa melodia.
- Testo: solo m7♭5 ha una spiegazione; le altre schede hanno solo il titolo.
- Gli esercizi 1–10 (`scripts/generate_arpeggio_exercises.py`, analisi 009) sono indipendenti dalle mappe.

**Strumenti per la pratica**
- Strumento Arpeggi: catalogo di 19 voci (quattro triadi, i 15 del capitolo); `positionPatterns`, cioè una diteggiatura entro cinque tasti per ogni nota di partenza sulla sesta corda; `start: true` (partenza dalla terza, quinta o settima); deep link `chord=<id>`.
- Strumento Scale: diteggiature a tre note per corda o in posizione, `start: false`.
- In entrambi, il manico disegnato da `fretboard.js` distingue solo la fondamentale. Gli ambiti di «Dove» sono: tastiera intera, corde, diteggiatura, posizione, collegamento delle posizioni.
- Vincoli dell'app:
  - ADR-0001: funziona da `file://`, quindi niente `fetch` di file locali;
  - ADR-0002: script classici con namespace globali, niente ES module.

  Dati condivisi possono quindi entrare solo come file `.js` che definisce un oggetto globale (con `module.exports` per i test Node).
- Precedente di dati confrontati fra i due repository: `tests/test_strumenti_links.py` verifica che le 14 griglie di `js/progressions.js` siano identiche a quelle del capitolo 7, leggendo lo strumento con Node.

### Inferenze

1. **Il capitolo Arpeggi segue già l'idea dell'atlante.** Usa percorsi di un'ottava, più varianti per corda di partenza, dalla sesta alla terza. Passare alle griglie cambia la notazione, non la didattica: l'atlante delle scale è in pratica una generalizzazione delle mappe degli arpeggi.
2. **La legenda va adattata.** In un arpeggio a quattro note ogni nota appartiene all'accordo, quindi «portante» contro «colore» non distingue più nulla. Distinzioni utili:
   - note guida (3 e 7, o 6 al posto della 7) contro quinta;
   - negli estesi, la nona come grado di colore.
3. **Gli estesi richiedono un percorso diverso.** Vanno dalla fondamentale alla nona, quindi oltre l'ottava. Il generatore deve accettare un intervallo finale diverso da 12.
4. **I percorsi distinti sono pochi.** Con quattro o cinque note per percorso le combinazioni compatte sono poche. È verosimile che tre percorsi distinti per corda non sempre esistano. Questo va verificato con un prototipo, non presunto.
5. **L'audio delle mappe è ridondante**: le altezze sono le stesse in tutti i percorsi. Un solo esempio sonoro per arpeggio, o nessuno, non toglie informazione.
6. **Per lo strumento conviene riusare i dati, non l'algoritmo.** Riscrivere `positions()` in JavaScript creerebbe due algoritmi destinati a divergere. Conviene che il generatore Python esporti i percorsi già scelti.
7. **Trasporto.** I percorsi sono calcolati in Do con fondamentali ai tasti fissi. Per un'altra tonica basta spostare tutti i tasti di k semitoni, con k ≡ (tonica − Do) mod 12, scegliendo il valore che mantiene tutte le note fra i tasti 1 e 22. Il percorso dalla seconda corda parte dal tasto 1, quindi verso il grave deve salire di un'ottava (Si = +11).

### Informazioni mancanti

- La qualità esecutiva dei percorsi scelti si valuta solo sulla chitarra.

### Risultati del prototipo (16 dicembre 2026)

Script usa e getta, fuori dal repository. Importa in sola lettura `generate_scale_grids.py` e applica ai 15 arpeggi le stesse regole e la stessa euristica dell'atlante delle scale (fondamentale ai tasti `ROOT_FRETS`, stessa corda o adiacente più acuta, tasti 1–22, nessuna corda a vuoto). Le note guida sono piene, la quinta e la nona vuote.

Percorsi possibili con estensione entro 4 tasti, per corda di partenza (gli estesi salgono fino alla nona):

| Corda di partenza | Arpeggi a 4 note | Estesi (fino alla 9) |
|---|---|---|
| 6 | 3–5 | 3–5 |
| 5 | 3–4 | 2–3 |
| 4 | 4–5 | 3–4 |
| 3 | 2 (3 solo con 5 tasti) | nessuno: minimo 5 tasti |
| 2 | nessuno: minimo 7 tasti, dal tasto 1 all'8 | nessuno: minimo 9 tasti |

- **Due percorsi per corda dalla sesta alla terza** stanno sempre entro 4 tasti negli arpeggi a quattro note. Negli estesi solo la terza corda supera il limite (5–6 tasti, «spostamento»).
- **Tre per corda** obbligano a 5–7 tasti sulla terza corda per tutti i 15 arpeggi.
- **Dalla seconda corda** il percorso parte dal tasto 1 e sale lungo due sole corde: 7 tasti negli arpeggi a quattro note, 9 negli estesi, oltre il limite di 7 che i test applicano alle scale. Didatticamente vale poco.
- **Estesi fino alla fondamentale acuta** (1 3 5 7 9 1): le soluzioni compatte diminuiscono su tutte le corde. Conviene restare alla nona, come le mappe attuali.
- **Confronto con le mappe attuali**: per Cmaj7 dalla sesta corda i due percorsi scelti coincidono con i primi due scritti a mano (8-12-10-9-10 e 8-7-10-9-10). Il terzo a mano (8-7-5-4-5) è fra i candidati entro 4 tasti.
- **Lettura**: le griglie sono leggibili; la ♭♭7 del °7 usa l'ovale largo già previsto per le scale. Nel °7, accordo simmetrico, distinguere la ♭5 come «quinta vuota» è discutibile (vedi D3).

## Dipendenze e impatto

**Volume Pratica**
- `5-arpeggi.rst`: le mappe diventano frammenti `_includes/arpeggi-*.inc`; nuova legenda e guida alla lettura, con rinvio a quelle del capitolo 4 per non duplicarle.
- `_diagrams/arpeggi/`: nuove coppie SVG/PDF. I 30 sorgenti LilyPond e le relative risorse restano nel repository ma escono dalla pagina, come le vecchie mappe delle scale. `test_materiali_aggiunti` va adattato come per `scala-*`.
- Generatore: estrarre da `generate_scale_grids.py` un modulo comune (modello `Collection`, percorsi, SVG, card) con due cataloghi. In alternativa, estendere il generatore esistente. `tests/test_arpeggio_grids.py` sul modello di `test_scale_grids`.
- `_static/custom.css`: classi `scale-grid*` riusabili; eventuale ridenominazione neutra (`fret-grid*`).
- Capitolo 11, sezione Arpeggi: la descrizione delle diteggiature e il rapporto con l'atlante, come fatto per Scale nel livello A del 16 dicembre.
- Note di rilascio, `Docs/README.md`; ADR 0008 nuovo, o estensione dell'ADR 0007.
- LilyPond (ADR 0001) resta il formato degli esercizi; la pipeline musicale non cambia.

**appunti-strumenti**
- Nuovo file dati generato, per esempio `js/atlas-data.js`, che definisce un oggetto globale; `guitar.js` (trasporto), `fretboard.js` (marcatori portanti e cromatismi), `practice.js` (ambito «Ottava»), `scale.js` e `arpeggi.js` (collegamento ai dati), `link.js` e `Docs/deep-link.md` (parametri dell'ambito), test, note di rilascio. Serve un ADR nuovo (0019).

**Test fra i repository**
- `tests/test_strumenti_links.py`: confronto fra i dati esportati e il catalogo del generatore; validazione dei nuovi parametri di link.

## Alternative e criteri di confronto

### Domanda 1 — Lo strumento deve avere le stesse diteggiature del volume?

| Alternativa | Coerenza didattica | Manutenzione | Costo | Esito proposto |
|---|---|---|---|---|
| S0. Stato attuale: forme diverse nel volume e nello strumento | bassa: chi studia un percorso nel libro non lo ritrova | nulla | nullo | scartata |
| S1. Lo strumento sostituisce le sue diteggiature con i percorsi del libro | alta sull'ottava, ma il volume resta senza forme complete né estensioni su più ottave | media | medio; rompe i link `pattern=N` | scartata |
| S2. Ambito aggiuntivo «Ottava» nello strumento, con i dati esportati dal generatore | alta: stessi percorsi in dodici tonalità, con audio e metronomo; le forme complete restano | una sola sorgente, con test di uguaglianza | medio-alto | **consigliata** |
| S3. Lo stesso algoritmo riscritto in JavaScript | alta all'inizio | due algoritmi da tenere allineati | alto | scartata |

### Domanda 2 — Il capitolo Arpeggi deve adottare l'atlante?

| Alternativa | Coerenza didattica | Manutenzione | Costo | Esito proposto |
|---|---|---|---|---|
| A0. Stato attuale (30 spartiti scritti a mano) | diverge dal capitolo 4; dita prescritte; corde a vuoto in alcuni percorsi | manuale, nessun test | nullo | scartata |
| A1. Griglie generate con lo stesso modello del capitolo 4 | alta: stessa lettura intervallare, legenda e regole | generatore e test comuni | medio | **consigliata** |
| A2. Griglie più un solo esempio audio per arpeggio | come A1, con un riferimento d'ascolto | come A1, più 15 brevi LilyPond | medio | variante di A1, da decidere |
| A3. Griglie solo per gli estesi | — | due modelli nello stesso capitolo | basso | scartata |

## Raccomandazione

1. **A1 per il capitolo Arpeggi**, con un generatore comune a scale e arpeggi. Il risultato va prima valutato sui percorsi prodotti dal prototipo.
2. **S2 per lo strumento**, dopo A1: un solo ADR in appunti-strumenti copre l'ambito «Ottava» per Scale e Arpeggi e la distinzione dei gradi sul manico. Conviene unirvi le voci del livello B della revisione del 16 dicembre: pentatonica dominante in coda al catalogo, ♭♭7 nella diminuita tono-semitono, nota di partenza nello strumento Scale, esercizi pronti bebop.
3. Ordine: prima il volume (la sorgente dei dati), poi l'esportazione, poi lo strumento.

### Decisioni dell'autore (16 dicembre 2026)

| | Decisione |
|---|---|
| D1 | 8 percorsi per arpeggio: due per corda dalla sesta alla terza, nessuno sulla seconda |
| D2 | Nessun dito indicato, come nel capitolo 4 |
| D3 | Quadrato = fondamentale; pieni = note guida (3 e 7, o 6); vuoti = quinta e nona; nel °7 tutte piene per la simmetria |
| D4 | Gli arpeggi di nona salgono fino alla nona (1 3 5 7 9), senza fondamentale acuta |
| D5 | Un audio per arpeggio, nuovo e generato (salita e discesa, Python e LilyPond come gli esercizi, ADR 0001); le vecchie mappe audio restano nel repository ma escono dalla pagina |
| D6 | Ordine attuale delle schede; una riga di ascolto per scheda, come nel capitolo 4 |
| D7 | Nuovo ADR 0008 in Pratica; ADR-0019 a parte in appunti-strumenti per la fase 3 |
| D8 | Il generatore di Pratica scrive il file dati direttamente in `../appunti-strumenti/js/`; un test verifica che sia aggiornato |
| D9 | (Aggiunta all'attuazione delle fasi 2–3.) Griglie senza numeri di tasto; percorsi non vincolati dalle corde a vuoto: se servirebbero, il percorso passa all'ottava superiore. Vale per scale e arpeggi; cambia la quinta corda, dove la fondamentale al terzo tasto impediva le partenze di mignolo |

Le voci seguenti documentano le alternative considerate.

### Alternative per ciascuna decisione

- **D1. Percorsi per arpeggio.**
  - 13 come le scale (tre per corda dalla sesta alla terza, uno sulla seconda);
  - 9 come le pentatoniche (due per corda e uno sulla seconda);
  - 12 come oggi (tre per corda dalla sesta alla terza, nessuno sulla seconda);
  - 8: due per corda dalla sesta alla terza, nessuno sulla seconda.

  **Deciso dall'autore il 16 dicembre 2026: 8 percorsi**, due per corda dalla sesta alla terza, nessuno sulla seconda. Motivazione della proposta: È l'unica scelta che resta entro 4 tasti per tutti gli arpeggi a quattro note. La seconda corda va esclusa perché richiede 7–9 tasti. Se si vuole il terzo percorso dove esiste compatto (corde 6 e 4), si avrebbe un numero diverso per corda: più completo, ma meno regolare da leggere.
- **D2. Dita.** Le mappe attuali indicano il dito di partenza, l'atlante no. Proposta: nessun dito, per coerenza con il capitolo 4. Il testo può ricordare che i percorsi corrispondono a partenze con dita diverse.
- **D3. Legenda degli arpeggi.** Proposta:
  - quadrato per la fondamentale;
  - ovale pieno per le note guida (3 e 7, oppure 6 negli accordi di sesta e ♭♭7 nel °7);
  - ovale vuoto per la quinta;
  - negli estesi, ovale vuoto anche per la nona, con il numero che la distingue.

  Alternativa: tutte piene tranne la nona. Nel °7, per la sua simmetria, conviene comunque piene tutte e tre le note diverse dalla fondamentale.
- **D4. Estensione degli estesi**: dalla fondamentale alla nona, come oggi, oppure fino alla fondamentale acuta, aggiungendo la nona come nota di colore. Il prototipo favorisce la nona: con la fondamentale acuta le soluzioni compatte diminuiscono.
- **D5. Audio delle mappe**: eliminarlo dalla pagina (A1) oppure un solo esempio per arpeggio (A2).
- **D6. Ordine e testi del capitolo**: mantenere l'ordine attuale (6, 7, Δ prima dei minori, poi semidiminuito, aumentato e diminuito, come spiega l'introduzione). Una riga di ascolto per scheda, come nel capitolo 4.
- **D7. ADR**: nuovo ADR 0008 in Pratica (atlante degli arpeggi e generatore comune) oppure aggiornamento dell'ADR 0007; ADR-0019 in appunti-strumenti per l'ambito «Ottava».
- **D8. Dove vive il file dati**: generato da Pratica direttamente in `../appunti-strumenti/js/` (scrittura fra repository, come la lettura già fatta dai test), oppure copiato a mano e verificato dal test.

## Piano di verifica ed eventuale attuazione

Nessuna attuazione senza la scelta dell'autore su D1–D8.

**Fase 1 — Volume, capitolo Arpeggi (A2: griglie più un audio per arpeggio)**
1. Modulo comune del generatore (numero di percorsi per corda configurabile, intervallo finale diverso dall'ottava) e catalogo dei 15 arpeggi con note guida; generatore dei 15 audio di riferimento.
2. Prototipo: eseguito il 16 dicembre 2026 (vedi «Risultati del prototipo»); D1 è ora decidibile.
3. Generazione di SVG, PDF e frammenti; riscrittura delle schede in `5-arpeggi.rst`; test `test_arpeggio_grids` (altezze, tasti 1–22, niente corde a vuoto, nessun percorso duplicato, estensione alla nona per gli estesi, rigenerabilità). `test_scale_grids` deve restare verde e invariato nei risultati.
4. Build HTML con `-W --keep-going`, formati da stampa, controllo a vista nei temi chiaro e scuro e su schermo stretto.
5. Capitolo 11 (sezione Arpeggi), note di rilascio, KB.

Criteri di accettazione: SVG delle scale identici byte per byte dopo il refactoring del generatore; tutte le griglie degli arpeggi verificate dai test; gli esercizi 1–10 invariati.

**Fase 2 — Esportazione dei dati**
6. Il generatore produce il file dati, per scale e arpeggi, con percorsi in Do, `core` e `passing`. Il test confronta il file con il catalogo e verifica il trasporto nelle dodici tonalità (tasti 1–22).

**Fase 3 — appunti-strumenti**
7. ADR-0019; ambito «Ottava» (corda di partenza, numero del percorso) in Scale e Arpeggi; marcatori sul manico come nella legenda del volume; deep link (`scope=octave&string=6&path=2`) e validazione in `test_strumenti_links`.
8. Livello B della revisione del 16 dicembre nello stesso rilascio.
9. Esercizi pronti nel capitolo 11 che aprono lo stesso percorso del libro in un'altra tonalità.

**Rischi**
- L'euristica `positions()` è tarata su collezioni di 5–8 note. Il prototipo mostra che con 4–5 note funziona entro 4 tasti fino a due percorsi per corda, ma non per la seconda corda né per tre percorsi sulla terza. Il generatore comune deve quindi accettare un numero di percorsi per corda configurabile e anche zero percorsi su una corda.
- Il refactoring del generatore può cambiare le griglie delle scale: lo esclude il criterio dei byte identici.
- La scrittura da un repository all'altro (D8) lega i due progetti; il test di uguaglianza deve fallire in modo chiaro se il file non è aggiornato.
- Pagina più lunga: 15 arpeggi × 3–5 immagini. La resa in PDF va controllata.
