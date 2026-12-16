# ADR 0007 — Griglie intervallari dell'atlante delle scale

- Stato: Accettato
- Data: 2026-12-16
- Decisore: autore del progetto, approvazione alla pubblicazione
- Ambito: Pratica, capitolo Scale
- Analisi: [027 — Atlante delle scale](../analisi/027-atlante-scale-intervallari.md)

## Contesto

L'autore ha chiesto di distinguere 18 scale/accordo fondamentali, sei pentatoniche e scale bebop e di sostituire le rappresentazioni a spartito delle scale con griglie.

## Decisione

Una definizione Python per collezione (formula, accordo, note portanti, eventuale cromatismo) genera cinque gruppi SVG di percorsi a un’ottava (13 in totale per fondamentali, blues e bebop: 3 dalla sesta, quinta, quarta e terza corda, 1 dalla seconda; 9 per le pentatoniche, 2 dalle corde 6–3 e 1 dalla seconda), i corrispondenti PDF vettoriali mediante librsvg e il frammento RST della scheda. Usare simboli monocromatici e gradi relativi, non vincolare le diteggiature. La precedente proposta di due griglie estese è stata sostituita su richiesta dell'autore da percorsi effettivi di un’ottava. Le varianti sono distinte e compatte ove possibile; gli spostamenti di mano sono segnalati.

## Alternative

- Griglia unica di dodici tasti: confronto spaziale più immediato, ma etichette più piccole su schermi stretti.
- Diagrammi di singole posizioni: compatti, ma favoriscono la memorizzazione di forme e non mostrano tutta la regione.
- Pentagramma e TAB: indispensabili nelle frasi con ritmo, non necessari per l'atlante di intervalli.

## Conseguenze

Il generatore produce coppie SVG/PDF già utilizzabili dalla build Sphinx, nel rispetto della convenzione delle immagini alternative. Il comando di rigenerazione richiede `rsvg-convert` (librsvg). Nessuna nuova dipendenza di build del sito. LilyPond resta il formato delle partiture e delle risorse audio (ADR 0001). I file generati non vanno corretti manualmente.

## Verifica

Test del catalogo, delle altezze su tutte le corde, dei file generati e della struttura del capitolo. Build HTML e formati da stampa; valutazione visiva prima della pubblicazione.
