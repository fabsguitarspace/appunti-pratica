# ADR 0009 — Apparati del volume

- Stato: Accettato il 2026-12-20; attuato per intero il 2026-12-20
- Data: 2026-12-20
- Decisore: utente responsabile dei progetti, nella conversazione di lavoro
- Ambito: questo progetto; il punto A3 si attua nel repository di Teoria (`appunti-teoria`), mentre i rimandi a Storia non cambiano `appunti-storia`
- Analisi collegata: [Apparati del volume](../analisi/030-apparati-del-volume.md)

## Contesto ed evidenze

Pratica è il volume più grande dei tre: circa 75.500 parole e 209 etichette. Si consulta per materiali precisi: famiglie di voicing, progressioni, licks, percorsi d'autore. Oggi orientano il lettore il sommario, «Da dove comincio» (tre percorsi, analisi 023) e alcune tabelle interne, come «Da Progressioni a Licks».

- **Glossario.** Pratica non ne ha uno proprio: rimanda dall'introduzione al glossario comune che vive in Teoria. Alcune voci di quel glossario sono spiegate solo in Pratica, ma non vi rimandano: Drop 2, Drop 3, Drop 2 e 4, Nota al canto, Shell voicing, Cluster, Senza fondamentale, Lick, Enclosure ed Escape.
- **Indice.** Nessun indice.
- **Collegamenti.** Pratica rimanda a Teoria 29 volte e a Storia mai. Nove pagine d'autore su dieci hanno ascolti guidati diversi da quelli di Storia.

Le evidenze complete, con la tabella autore → ascolto in Storia, sono nell'analisi 030.

## Opzioni considerate

Le alternative complete sono nell'analisi 030. In sintesi:

- **A, glossario:** solo rimando dall'introduzione; voce nel sommario; voce nel sommario più rimandi a Pratica nel glossario di Teoria; glossario proprio.
- **B, indice:** nessuno; indice analitico con marcatori; pagina «Indice degli argomenti» scritta a mano.
- **C, fonti:** nelle pagine d'autore; pagina che le raccoglie.
- **D, collegamenti con Storia:** nessuno; un rimando per autore.
- **E, orientamento:** «Da dove comincio» invariata; una riga sugli apparati nuovi.

Linea del tempo, guida d'ascolto, sintesi per temi e pagina degli ascolti sono esclusi.

## Decisione

**D2 — Collegamenti con Storia.** In ogni pagina d'autore, nella sezione «Ascolti guidati», una riga che rimanda agli ascolti dello stesso musicista nel volume di Storia, secondo la tabella dell'analisi 030. Sono URL assoluti con l'ancora dell'ascolto, nella forma già usata nel capitolo 13 di Teoria. *Attuato il 2026-12-20:* un paragrafo dopo «Fonti e accesso agli ascolti» in ognuna delle dieci pagine, 13 link con ancore verificate sul sito di Storia; per Charlie Christian la frase segnala che *Seven Come Eleven* è anche fra gli ascolti guidati di Pratica.

**A2 — Glossario nel sommario.** Il glossario comune entra nel toctree di Pratica come voce esterna, «Glossario (in Teoria)», prima delle note di rilascio. Pratica non avrà un glossario proprio. *Attuato il 2026-12-20:* voce tra `11-strumenti-per-la-pratica` e `note-di-rilascio`; nel PDF non compare, perché Sphinx ignora le voci esterne del toctree, e resta il link nell'introduzione.

**A3 — Rimandi a Pratica nel glossario comune.** Nel glossario di Teoria, le voci che Pratica spiega e Teoria no ricevono un rimando alla sezione di Pratica: Drop 2, Drop 3, Drop 2 e 4, Nota al canto, Shell voicing, Cluster, Senza fondamentale, Lick, Enclosure ed Escape. L'elenco definitivo, con le etichette di destinazione, si approva con la proposta. La modifica si fa nel repository di Teoria e si registra anche nel suo ADR 0007. *Attuato il 2026-12-20:* quattordici voci, con la frase «In Pratica:» e il link alla sezione. Aggiunte all'elenco Arpeggio, Scala bebop, Turnaround e Voicing; esclusa Note guida, che non ha una sezione dedicata; escluse Struttura superiore, Triadi strette e late e Voicing per quarte, spiegate anche in Teoria. Lo stesso giorno, con la correzione dei loro rimandi ai capitoli di Teoria, anche queste tre ricevono «In Pratica:» (diciassette voci in tutto).

**B2 — Indice analitico.** Marcatori `.. index::` sugli argomenti di pratica: famiglie di voicing, progressioni, tipi di scala e di arpeggio, tecniche, categorie di licks, percorsi d'autore. Il `genindex` entra nel toctree. *Attuato il 2026-12-20:* 151 marcatori con 175 voci (154 voci in 160 punti, 14 rinvii, più la seconda scheda «Bebop minore»); `genindex` nel toctree prima di «Glossario (in Teoria)». Le schede delle scale sono generate e verificate da `test_scale_grids`: le loro voci stanno nel dizionario `INDEX` di `scripts/generate_scale_grids.py`, che scrive il marcatore dopo il titolo di ogni scheda; non si scrivono a mano nei `.inc`.

Il criterio è indicizzare l'argomento, non il singolo esercizio o il singolo lick. I nomi delle voci seguono il glossario e l'indice di Teoria. Prima dei marcatori si approva la lista.

Le regole di inserimento sono quelle di Teoria (ADR 0007):

- marcatore a margine dopo il titolo, e dopo un eventuale blocco rientrato;
- per una frase, marcatore prima del suo paragrafo o dell'intero elenco;
- sottovoci con `voce; sottovoce`;
- output `text` identico prima e dopo.

**C1 — Fonti.** Restano nelle pagine d'autore, accanto agli ascolti che documentano. Nessuna pagina dedicata.

**E2 — Orientamento.** Dopo l'indice, una riga in «Da dove comincio» indica glossario e indice a chi cerca un termine o un materiale preciso. *Attuato il 2026-12-20:* un paragrafo in fondo alla sezione «Dopo il primo giro», con un `:ref:` a `genindex` e il link al glossario comune.

**Ordine di attuazione.** D2, A2, A3, B2, E2. Ogni passo è proposto, applicato su un branch e approvato separatamente. Commit, push e unione a `main` avvengono solo su richiesta dell'utente.

**Decisione preliminare, ancora aperta.** Su `main` c'è un commit locale non pubblicato del 19 dicembre 2026 (`a83e6cd`, «Allinea la pratica delle scale ai ruoli armonici degli strumenti»), più una cartella `.claude/` non tracciata. Il primo push di questo ADR pubblicherebbe anche quel commit. L'utente decide se pubblicarlo insieme o separarlo prima.

## Conseguenze

- **Editoriali.** Il testo visibile cambia per i rimandi a Storia nelle pagine d'autore, per la voce del glossario nel sommario e per la riga in «Da dove comincio». I marcatori d'indice sono invisibili nell'HTML.
- **Teoria.** Il glossario comune riceve rimandi a Pratica: è una modifica al repository di Teoria, con le sue note di rilascio.
- **Storia.** Non cambia. I rimandi dipendono dalle etichette `ascolto-*` di Storia, senza un controllo automatico.
- **PDF ed ePub.** L'indice compare in fondo al PDF. La voce esterna del toctree compare nell'HTML; nel PDF va verificato come viene resa.
- **Note di rilascio.** Ogni passo pubblicato ha la sua voce, sotto la data del push.
- **Reversibilità.** Ogni passo è indipendente.

## Verifica

1. Build HTML con `-W` riuscita e test del repository superati dopo ogni passo.
2. D2: ogni URL verso Storia punta a un'ancora esistente nella build pubblicata di Storia.
3. A3: ogni etichetta di Pratica citata nel glossario di Teoria esiste.
4. B2: output `text` identico prima e dopo; ogni voce della lista approvata ha un marcatore; controllo del PDF su Read the Docs.
5. E2: la riga rimanda a pagine esistenti.

## Collegamenti

- Analisi collegata: [Apparati del volume](../analisi/030-apparati-del-volume.md).
- Corrispondenti negli altri volumi: ADR 0007 di `appunti-teoria` e ADR 0002 di `appunti-storia`.
- La pagina di orientamento esistente viene dall'[analisi 023](../analisi/023-pagina-da-dove-comincio.md).
