# ADR 0008 — Atlante degli arpeggi e generatore comune delle griglie

- Stato: Accettato
- Data: 2026-12-16
- Decisore: autore del progetto. Scelte D1–D8 prese il 2026-12-16; attuazione approvata e ADR accettato il 2026-12-16.
- Ambito: Pratica, capitolo 5 (Arpeggi), con riflessi sul capitolo 4 (generatore) e sul capitolo 11; appunti-strumenti solo per i dati esportati (fase 2).
- Analisi collegata: [028 — Atlante degli arpeggi e percorsi condivisi](../analisi/028-atlante-arpeggi-percorsi-condivisi.md)

## Contesto ed evidenze

Il capitolo Scale usa griglie intervallari generate ([ADR 0007](0007-atlante-scale-svg.md)). Il capitolo Arpeggi presenta 15 arpeggi in Do con 30 mappe LilyPond scritte a mano. Le mappe contengono già percorsi di un'ottava (della nona negli arpeggi estesi), tre per corda dalla sesta alla terza, con il dito di partenza; ogni mappa ha un audio, e tutti i percorsi di una mappa suonano le stesse altezze.

Il prototipo del 16 dicembre 2026, che applica le regole dell'atlante delle scale, mostra che:
- due percorsi per corda dalla sesta alla terza restano entro 4 tasti per tutti gli arpeggi a quattro note;
- negli arpeggi di nona la terza corda arriva a 5–6 tasti;
- dalla seconda corda servono 7–9 tasti.

## Opzioni considerate

- Mantenere gli spartiti scritti a mano: incoerenti con il capitolo 4, senza test, dita prescritte, alcune corde a vuoto.
- Griglie generate senza audio.
- Griglie generate più un audio di riferimento per arpeggio: **scelta**.
- Griglie solo per gli estesi: due modelli nello stesso capitolo, scartata.

## Decisione proposta

1. **Generatore comune.** Il modello delle griglie di `scripts/generate_scale_grids.py` diventa comune a scale e arpeggi:
   - collezione con formula, note portanti e cromatismi;
   - percorsi per corda configurabili, anche zero;
   - intervallo finale diverso dall'ottava;
   - SVG, PDF con librsvg e frammenti RST.

   Le griglie delle scale non devono cambiare.
2. **Catalogo degli arpeggi.** 15 arpeggi in Do, nell'ordine attuale del capitolo.
   - Percorsi: **8 per arpeggio**, due per corda dalla sesta alla terza, nessuno sulla seconda.
   - Gli arpeggi di nona salgono fino alla nona.
   - Nessuna corda a vuoto, tasti da 1 a 22, nessun dito indicato.
   - D9 (2026-12-16, per scale e arpeggi): nessun numero di tasto nelle griglie, perché la fondamentale definisce la posizione. I percorsi non dipendono dalla posizione della fondamentale sul manico: un percorso che richiederebbe corde a vuoto (per esempio una partenza di mignolo sulla quinta corda) si sposta all'ottava superiore. Cambiano così 40 dei 205 gruppi di percorsi, tutti dalla quinta corda; le altre griglie perdono solo i numeri dei tasti.
3. **Legenda.** Quadrato = fondamentale; ovale pieno = note guida (3 e 7, oppure 6); ovale vuoto = quinta e nona. Nel °7 tutte le note sono piene, per la simmetria.
4. **Audio.** Un esempio per arpeggio (salita e discesa), generato da Python in LilyPond secondo l'[ADR 0001](0001-lilypond-diretto-e-generazione-python.md).
5. **Schede.** Formula, griglie, audio e una riga di ascolto, come nel capitolo 4.
6. **Risorse precedenti.** I 30 sorgenti `arpeggio-*.ly` e le loro risorse restano nel repository ma escono dalla pagina.
7. **Dati per gli strumenti (fase 2).** Il generatore esporta i percorsi di scale e arpeggi in un file `.js` scritto direttamente in `../appunti-strumenti/js/`: un oggetto globale, con `module.exports` per i test, in rispetto degli ADR 0001 e 0002 di appunti-strumenti. Il suo uso nello strumento è materia dell'ADR-0019 di appunti-strumenti.

## Conseguenze

- **Attuazione della fase 1 (16 dicembre 2026, ramo `atlante-arpeggi`):** il modello comune resta in `scripts/generate_scale_grids.py` (`semis`, `per_string`, `images`, campi `octave`, `counts`, `span_label`), importato da `scripts/generate_arpeggio_grids.py`; le griglie delle scale sono rimaste identiche byte per byte. Uscite: `_diagrams/arpeggi/`, `_includes/arpeggi-quattro-note.inc` e `arpeggi-estesi.inc`, `src/lilypond/arpeggi-ascolto-*.ly` (audio a 72 BPM sul primo percorso dalla quinta corda). Test: `tests/test_arpeggio_grids.py`.

- **Capitolo 5:**
  - le mappe diventano frammenti generati;
  - aggiunte legenda e lettura, con rinvio a quelle del capitolo 4;
  - nessuna modifica agli esercizi 1–10.
- **Capitolo 11, sezione Arpeggi:** va aggiornato il rapporto fra le griglie e le diteggiature in posizione dello strumento.
- **Test:** nuovo `tests/test_arpeggio_grids.py`; `test_materiali_aggiunti` va adattato per le vecchie mappe `arpeggio-*`, come già fatto per `scala-*`.
- **Fase 2 e dipendenza fra repository:** il generatore di Pratica scrive in appunti-strumenti, quindi il percorso relativo `../appunti-strumenti` diventa una dipendenza del comando di generazione, non della build Sphinx.
- **Link dalle schede (pubblicati il 17 dicembre 2026; punto C3 della revisione del capitolo Scale):** i generatori emettono in ogni scheda un link «Apri nello strumento» (`tool_link` e `tool_note` in `generate_scale_grids.py`, che contiene anche `TOOL_IDS`, la corrispondenza fra nomi del volume e dello strumento). Il link porta lo strumento in Do, con `scope=octave` sul primo percorso della scheda per le scale e su `5-1`, il percorso dell'audio, per gli arpeggi. `test_strumenti_links` legge anche gli include; `CardLinkTest` in `test_atlas_export` controlla che ogni scheda abbia il suo link e che il percorso esista.
- **Reversibilità:** le vecchie risorse restano disponibili; tornare indietro vuol dire ripristinare le direttive `image` nel capitolo.

## Verifica

- SVG delle scale identici byte per byte prima e dopo il refactoring.
- Test degli arpeggi:
  - altezze e tasti reali;
  - 8 percorsi distinti per arpeggio;
  - estensione entro 4 tasti sulle corde 6–4 ed entro 6 sulla terza;
  - fine sulla nona per gli estesi;
  - frammenti RST rigenerabili.
- Build HTML con `-W --keep-going`, formati da stampa, controllo a vista nei temi chiaro e scuro e su schermo stretto; ascolto dei 15 audio.
- Fase 2: test di uguaglianza fra il file dati e il catalogo, con trasporto nelle dodici tonalità entro i tasti 1–22.

## Collegamenti

- [ADR 0007](0007-atlante-scale-svg.md): atlante delle scale. Questo ADR ne estende il modello e non lo supera.
- [ADR 0001](0001-lilypond-diretto-e-generazione-python.md): audio e partiture.
- [ADR 0005](0005-strumenti-interattivi-nel-volume.md): strumenti nel volume.
- [ADR-0019 di appunti-strumenti](../../../appunti-strumenti/Docs/ADR-0019-percorsi-del-volume.md): percorsi del volume e ambito «Percorso del volume» negli strumenti Scale e Arpeggi.
