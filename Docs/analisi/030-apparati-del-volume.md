# Analisi — Apparati del volume

- Data: 2026-12-20
- Stato: decisione accettata ([ADR 0009](../adr/0009-apparati-del-volume.md)) il 2026-12-20, con tutte le raccomandazioni; attuazione in corso (D2, A2, A3 e B2 il 2026-12-20)
- Ambito e richiesta: valutare quali apparati di consultazione servono a Pratica, dopo la chiusura del volume di Storia (ADR 0002 di `appunti-storia`) e gli apparati di Teoria (ADR 0007 di `appunti-teoria`), entrambi del 20 dicembre 2026. Sono compresi i collegamenti con Teoria e con Storia. Repertorio è fuori ambito.

## Problema e risultato atteso

Pratica è il volume più grande dei tre (28 file, circa 75.500 parole, 209 etichette) e si consulta più di quanto si legga. Chi lo apre cerca un materiale preciso: una famiglia di voicing, una progressione, un lick, un esercizio d'autore. Oggi lo aiutano il sommario, la pagina «Da dove comincio» e le tabelle interne di alcuni capitoli. Il risultato atteso è decidere quali apparati aggiungere senza duplicare quelli di Teoria.

## Evidenze

**Struttura.**

- 17 pagine nel toctree, più le 10 pagine dei percorsi d'autore in `autori/`.
- I capitoli più grandi: Accordi (circa 12.400 parole e 103 sezioni), Le basi (circa 9.100), Scale e Strumenti per la pratica (circa 5.300 ciascuno).
- Licks ha 68 sezioni e 140 `:ref:`: 50 licks originali con un'etichetta ciascuno, e una tabella iniziale «Da Progressioni a Licks».

**Orientamento.** `da-dove-comincio.rst` (analisi 023) propone tre percorsi: costruire una frase, accompagnare una progressione, sostenere una melodia con gli accordi. Ognuno ha un criterio «Basta quando» e un «Poi». È già una guida, e non va duplicata.

**Glossario.**

- Pratica non ha un glossario proprio. L'introduzione rimanda al «Glossario comune ai due volumi» di Teoria (`1-introduzione.rst`, riga 124), citando come esempi «shell, drop 2, backdoor, nota al canto».
- Il glossario di Teoria (71 voci dal 20 dicembre 2026) ha voci che Teoria non spiega e Pratica sì, oggi senza alcun rimando a Pratica. Tra queste:
  - Drop 2, Drop 3, Drop 2 e 4 e Nota al canto: spiegati in Accordi e nei voicing chord melody, e citati decine di volte;
  - Shell voicing (etichetta `shell-voicings`), Cluster (`voicing-cluster`) e Senza fondamentale (`voicing-senza-fondamentale`);
  - Lick (capitolo Licks), Enclosure ed Escape.
- *Scala bebop* e *Voice leading* non compaiono in Pratica con queste parole. La voce «Emiolia» del glossario rimanda al capitolo 12 di Teoria, che non usa la parola (ADR 0007 di Teoria); in Pratica compare una volta.

**Indice.** Nessun marcatore `.. index::` e nessun `genindex` nel toctree.

**Fonti.** Ogni pagina d'autore ha due ascolti guidati e una riga «Fonti e accesso agli ascolti», con 2–3 collegamenti a etichette, Library of Congress e simili. Altrove le fonti esterne sono poche (1–7 per file). Non ci sono libri di riferimento citati come in Teoria.

**Collegamenti con gli altri volumi.**

- Pratica rimanda a Teoria 29 volte, escluse le note di rilascio: ogni pagina d'autore rimanda al suo percorso in Teoria, e così fanno i capitoli Scale, Accordi, Progressioni e Strutture melodiche.
- Pratica non rimanda mai a Storia, salvo una voce delle note di rilascio. Storia rimanda alle pagine d'autore di Pratica.
- Gli ascolti guidati di Pratica sono diversi da quelli di Storia, per esempio *Four on Six* contro *West Coast Blues* per Wes Montgomery. I due volumi si completano senza sovrapporsi.
- La tabella autore → ascolto in Storia è la stessa usata per Teoria il 20 dicembre 2026, con tutte e 13 le ancore verificate:

| Autore | Ascolto in Storia |
|---|---|
| Django Reinhardt | *Nuages* (capitolo 3); *Anouman* (capitolo 4) |
| Charlie Christian | *Seven Come Eleven* e *Solo Flight* (capitolo 3) |
| Wes Montgomery | *West Coast Blues* (capitolo 5) |
| Jim Hall | *Without a Song* (capitolo 5); *Alone Together* (capitolo 8) |
| Pat Metheny | *Are You Going with Me?* (capitolo 6) |
| Joe Pass | *Cherokee* (capitolo 8) |
| George Benson | *The Sweet Alice Blues* (capitolo 5) |
| Pat Martino | *Impressions* (capitolo 8) |
| John Scofield | *Decoy* (capitolo 6) |
| John McLaughlin | *Emergency!* (capitolo 6) |

**Stato del repository al 20 dicembre 2026.** Su `main` c'è un commit locale non pubblicato del 19 dicembre (`a83e6cd`, «Allinea la pratica delle scale ai ruoli armonici degli strumenti»), più una cartella `.claude/` non tracciata. Non riguardano questa analisi. Un futuro push pubblicherebbe anche quel commit, quindi prima di attuare va deciso che cosa farne.

## Dipendenze e impatto

- **Teoria.** Il glossario è comune ai due volumi e vive in Teoria. Aggiungere rimandi a Pratica nelle sue voci tocca il repository di Teoria, non questo. I rimandi sono URL assoluti verso le etichette di Pratica, e si rompono se un'etichetta viene rinominata.
- **Storia.** Valgono gli stessi vincoli dei rimandi di Teoria: URL assoluti alle etichette `ascolto-*`, senza un controllo automatico.
- **Indice.** I marcatori sono invisibili nell'HTML; vale lo stesso metodo di Storia e di Teoria, cioè l'output `text` identico prima e dopo, e la stessa regola sui blocchi rientrati, che una direttiva assorbirebbe. Pratica ha molti spartiti, audio e tabelle (89 immagini nel solo capitolo Accordi), quindi l'ancoraggio va scelto con cura.
- **Strumenti interattivi.** Il capitolo 11 dipende da `appunti-strumenti` (ADR 0005 e ADR 0021 di quel repository). Gli apparati non lo toccano.
- **Note di rilascio.** Una voce per ogni passo pubblicato, sotto la data del push.

## Alternative e criteri di confronto

Criteri: utilità per chi studia sullo strumento, nessuna duplicazione con Teoria, testo dei capitoli invariato e costo di manutenzione.

**A — Glossario**

1. Lasciare il solo rimando dall'introduzione.
2. Rendere il glossario comune raggiungibile dal sommario di Pratica, con una voce esterna nel toctree, per esempio «Glossario (in Teoria)», accanto alle note di rilascio.
3. Come 2, più, nel glossario di Teoria, un rimando a Pratica per le voci che Pratica spiega e Teoria no: Drop 2, Drop 3, Drop 2 e 4, Nota al canto, Shell voicing, Cluster, Senza fondamentale, Lick, Enclosure ed Escape. È una modifica a Teoria.
4. Un glossario proprio di Pratica: da scartare, perché duplica le definizioni e prima o poi le fa divergere.

**B — Indice**

1. Nessun indice.
2. Indice analitico con marcatori, come in Teoria, ma sugli argomenti di pratica: famiglie di voicing, progressioni, tipi di scala e di arpeggio, tecniche (ottave, chord melody), categorie di licks, percorsi d'autore. Sono da 80 a 120 voci, con gli stessi nomi usati nel glossario e nell'indice di Teoria, così lo stesso termine si ritrova nei due volumi.
3. Una pagina scritta a mano, «Indice degli argomenti», con una tabella argomento → sezione. È più leggibile di `genindex`, ma va mantenuta a mano e non entra nel PDF come indice con i numeri di pagina.

**C — Fonti**

1. Lasciarle nelle pagine d'autore.
2. Una pagina che raccolga le fonti degli ascolti dei dieci autori. Il guadagno è modesto: sono soprattutto pagine di etichette, utili solo accanto all'ascolto che documentano.

**D — Collegamenti con Storia**

1. Nessuno.
2. In ogni pagina d'autore, nella sezione «Ascolti guidati», una riga che rimanda agli ascolti dello stesso musicista in Storia (tabella sopra). È la stessa forma dei rimandi del capitolo 13 di Teoria, e chiude il triangolo fra i tre volumi.

**E — Orientamento**

1. Lasciare «Da dove comincio» com'è.
2. Rivederla alla luce degli apparati nuovi: una riga che indichi glossario e indice per chi cerca un termine o un materiale preciso.

**Esclusi:** linea del tempo, guida d'ascolto e sintesi per temi, che sono apparati di un racconto storico; una pagina di ascolti, perché ogni autore ha già i suoi ascolti guidati.

## Raccomandazione

- **D2:** rimandi a Storia nelle dieci pagine d'autore. È il passo più piccolo e indipendente.
- **A2 + A3:** glossario comune raggiungibile dal sommario e rimandi a Pratica nelle voci che Pratica spiega. A3 si attua nel repository di Teoria.
- **B2:** indice analitico sugli argomenti di pratica, con nomi allineati a Teoria. Prima si approva la lista, come per Teoria.
- **C1:** nessuna pagina di fonti.
- **E2:** una riga in «Da dove comincio», dopo l'indice.

Decisioni da prendere:

- le alternative A–E;
- il destino del commit locale `a83e6cd`, prima del primo push.

Accettate le scelte, si registrano in un ADR di Pratica, il primo numero libero, 0009. In Teoria va aggiornato l'ADR 0007 per la parte A3.

## Piano di verifica ed eventuale attuazione

Ordine proposto, un passo alla volta: proposta, approvazione, applicazione su un branch, pubblicazione su richiesta.

1. **D2:** rimandi a Storia. Ogni URL deve puntare a un'ancora esistente.
2. **A2:** voce del glossario nel sommario di Pratica.
3. **A3:** rimandi a Pratica nel glossario di Teoria, nel repository di Teoria. Ogni etichetta di Pratica citata deve esistere.
4. **B2:** indice. Prima la lista con i punti di trattazione, poi i marcatori; l'output `text` deve restare identico.
5. **E2:** riga in «Da dove comincio».

Ogni passo deve superare la build HTML con `-W` e i test del repository.

Rischi:

- rimandi fra volumi che si rompono quando cambia un'etichetta, mitigato da un controllo delle ancore a ogni pubblicazione;
- indice troppo minuto in un volume così grande, mitigato da un criterio dichiarato: si indicizza l'argomento, non il singolo esercizio o il singolo lick;
- un commit locale pubblicato senza volerlo insieme agli apparati, mitigato dalla decisione preliminare richiesta sopra.
