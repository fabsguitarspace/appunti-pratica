# Analisi 029 — Pratica guidata nello strumento Scale

- Data: 2026-12-17
- Stato: decisa con l'autore il 18 dicembre 2026 (D1–D4, sezione «Decisioni dell'autore»; D5 secondo
  la raccomandazione); [ADR-0021 di appunti-strumenti](../../../appunti-strumenti/Docs/ADR-0021-riferimento-armonico-scale.md)
  Accettato dall'autore il 18 dicembre 2026. Fase 1 (dati e legenda) attuata e pubblicata il 18 dicembre
  2026 (Pratica: `export_atlas_data.py`, `test_atlas_export`; appunti-strumenti). Fase 2 (riferimento
  sonoro: accordo, bordone, nessuno) attuata e pubblicata il 18 dicembre 2026 in
  appunti-strumenti. Fase 3 (filtro dei gradi, ciclo delle quarte, cinque esercizi pronti nel
  capitolo 11 con rimando dal capitolo 4) attuata e pubblicata il 18 dicembre 2026. Strumento
  Arpeggi (D4: legenda e riferimento con le note guida) pubblicato il 18 dicembre 2026.
- Ambito e richiesta: l'autore chiede di analizzare la «pratica guidata» del punto C2 della revisione
  del capitolo Scale (`../../REVISIONE_CAPITOLO_SCALE.md`): gradi portanti evidenziati mentre si
  suona, un accordo o un bordone di riferimento sotto la scala, il «Come studiare» del capitolo
  trasformato in esercizi. Ambito: appunti-strumenti (strumento Scale, per estensione Arpeggi) e
  Pratica (capitolo 4, capitolo 11, dati esportati).
- Precedenti: [analisi 028](028-atlante-arpeggi-percorsi-condivisi.md) e
  [ADR-0019 di appunti-strumenti](../../../appunti-strumenti/Docs/ADR-0019-percorsi-del-volume.md)
  (percorsi del volume, legenda, `js/atlas-data.js`).

## Problema e risultato atteso

Ogni scheda del capitolo 4 associa la collezione a un **accordo di riferimento** e distingue
fondamentale, **gradi portanti**, altri gradi e note aggiunte. Il «Come studiare» chiede di
ascoltare ogni grado **contro l'accordo**:

1. suona o canta la fondamentale, poi l'arpeggio dell'accordo di riferimento;
2. aggiungi un solo grado di colore e ascolta il suo rapporto con l'accordo;
3. cerca un percorso di un'ottava, partendo da dita diverse;
4. collega due zone, cambia direzione e ritmo, poi estendi oltre l'ottava;
5. trasporta, per esempio lungo il ciclo delle quarte.

Lo strumento Scale suona la scala **da sola**: non c'è un accordo sotto, e la legenda del volume
compare solo nell'ambito «Percorso del volume». I passi 1, 2 e 5 non hanno un corrispettivo nello
strumento; i passi 3 e 4 sì (ambiti «Percorso del volume» e «Posizioni collegate»).

Risultato atteso: lo strumento rende **udibile e visibile** il rapporto fra scala e accordo, e
ogni passo del «Come studiare» ha almeno un esercizio pronto.

## Evidenze

### Fatti osservati

**Volume**
- `scripts/generate_scale_grids.py`: per le 29 collezioni del capitolo `chord` (sigla, testo
  libero), `core` (gradi portanti) e, per blues e bebop, `passing`. Casi particolari:
  - `pentatonica-maggiore-b2`: «A7(♯9), da Do», gradi portanti ♭2 3 5 6, cioè le note di A7 con
    fondamentale diversa da quella della collezione;
  - `bebop-minore-3`: «Cm7 – F7», portanti 1 ♭3 4 6, cioè le note di F7;
  - `diminuita-st`: due sigle, «C7(♭9), C7(♯9)»;
  - `frigia`: «Csus4(♭9)», portanti 1 4 5 (accordo senza settima);
  - `alterata`: portanti 1 3 ♭7 (senza quinta).
- `scripts/export_atlas_data.py` esporta in `js/atlas-data.js` solo `source`, `formula` e i
  `paths`, con il tipo di ogni nota (`root`, `core`, `other`, `passing`). L'insieme dei gradi
  portanti si ricava dai percorsi, ma la **sigla** e la **fondamentale dell'accordo** non sono
  esportate.

**Strumento Scale** (appunti-strumenti, sola lettura)
- Catalogo di 46 scale (`js/theory.js`): 29 sono del capitolo, 17 sono solo dello strumento (modi
  della minore armonica e della maggiore armonica, simmetriche aumentate, pentatoniche maggiore ♭6
  ed esatonale). Nessuna mappa da scala ad accordo nello strumento.
- `js/practice.js`: assi Cosa (preset, partenza), Come (ritmo, accenti, swing), Dove (ambiti:
  posizione, diteggiatura, tastiera, corde, posizioni collegate, percorso del volume), Opzioni
  (metronomo, battuta d'attacco, loop, trainer di velocità). L'esercizio è una sola linea
  melodica.
- `js/fretboard.js` disegna i tipi `is-other` e `is-passing` (ADR 0019), ma i tipi arrivano solo
  dalle posizioni dei percorsi del volume. Negli altri ambiti tutte le note sono uguali, tranne la
  fondamentale.
- `js/audio/engine.js` ha già quattro **parti** con bus e volume propri: `comp`, `bass`, `study`,
  `melody` (ADR 0013 punto 7, ADR 0018). Lo smorzamento per corda vale dentro la stessa parte, quindi
  un accordo sulla parte `study` non spegne le note della scala.
- **Precedente**: lo strumento Ritmi suona una linea sopra una «Base» facoltativa (progressione
  del catalogo, accordi su `study`, basso su `bass`; `js/exercises/rhythmline.js`, ADR 0016).
  Voicing e conduzione delle voci vengono da `voicings.js` e `voiceleading.js`.
- Nessun esercizio cambia tonalità durante il loop: il trainer cambia solo il tempo.

### Inferenze

- Il motore audio e le viste coprono già quasi tutto: il lavoro nuovo è nei **dati** (accordo di
  riferimento per collezione), in un **filtro dei gradi** per i passi 1 e 2 e in una **parte di
  riferimento** per l'esercizio di scala, sul modello della base di Ritmi.
- Le 17 scale dello strumento senza scheda del volume non hanno un accordo scelto dall'autore.

### Informazioni mancanti

- Se il riferimento debba essere un bordone (sola fondamentale), un accordo o entrambi a scelta.
- Che cosa fare per le 17 scale senza scheda.
- Quanto il riferimento debba essere forte rispetto alla scala: si giudica solo all'ascolto.

## Dipendenze e impatto

- **Pratica, generatore ed esportazione**: aggiungere a ogni collezione una sigla per lo strumento
  e la fondamentale dell'accordo, se diversa (`A` per la pentatonica maggiore ♭2, `F` per la bebop
  minore con terza maggiore); `test_atlas_export` controlla i campi nuovi.
- **appunti-strumenti**: `atlas-data.js` (rigenerato), `practice.js` (asse nuovo o opzione),
  `pool.js` (filtro dei gradi), un modulo puro per gli eventi di riferimento, `fretboard.js` e
  tablatura (tipo di nota in tutti gli ambiti), link (`ref`, `notes`, `cycle`), test. Un ADR nuovo
  (0021) che estende l'ADR 0019.
- **Capitolo 4**: il «Come studiare» rimanda agli esercizi pronti; nessun LilyPond nuovo.
- **Capitolo 11**: sezione Scale (assi nuovi) ed esercizi pronti per i passi 1, 2 e 5.
- **Arpeggi**: stesso riferimento, con le note guida al posto dei gradi portanti; facoltativo.
- **Note di rilascio**: Pratica e appunti-strumenti.

## Alternative e criteri di confronto

**A. Gradi portanti in tutti gli ambiti**

| Alternativa | Coerenza didattica | Costo | Esito |
|---|---|---|---|
| Stato attuale (legenda solo nel percorso del volume) | la legenda sparisce cambiando ambito | nullo | scartata |
| Tipo di nota dai dati del volume, in ogni ambito e vista | stessa legenda di griglie e percorsi | basso | **consigliata** |
| Tipo derivato dalla formula per le 46 scale (1–3–5–7) | uniforme, ma sbagliato dove l'autore ha scelto altro (alterata, frigia, bebop) | basso | scartata per le 29 del volume |

**B. Riferimento sonoro sotto la scala**

| Alternativa | Coerenza didattica | Costo | Esito |
|---|---|---|---|
| Nessuno (stato attuale) | i passi 1 e 2 restano senza ascolto | nullo | scartata |
| Bordone: la fondamentale, tenuta | semplice e neutro; non fa sentire la qualità dell'accordo | basso | possibile |
| Accordo dei gradi portanti, tenuto o una volta per battuta | è l'accordo della scheda; colora ogni grado come chiede il capitolo | medio | **consigliata** |
| Progressione (II–V–I) sotto la scala | utile, ma è già il compito di Ritmi e Progressioni | alto | scartata, rimando |

**C. Esercizi per il «Come studiare»**

| Passo | Alternativa | Esito |
|---|---|---|
| 1 | filtro **Note: gradi portanti** (la linea suona solo fondamentale e portanti, cioè l'arpeggio dell'accordo) | consigliata |
| 2 | filtro **Note: portanti + un colore** (scelta del grado di colore) | consigliata |
| 3–4 | ambiti esistenti (percorso del volume, posizioni collegate); solo esercizi pronti | nessun codice |
| 5 | opzione **Ciclo delle quarte**: a ogni giro del loop la tonica sale di una quarta | consigliata, in una fase separata |
| — | accenti automatici dei gradi portanti sui tempi forti | rimandata: cambia la generazione delle linee |

**Criteri**: coerenza con le schede, poco codice nuovo (riuso di parti audio, voicing e filtro
del pool), link stabili, nessuna regressione negli altri strumenti.

## Raccomandazione

Tre fasi, ciascuna pubblicabile da sola.

1. **Dati e legenda.** L'esportazione aggiunge a ogni collezione del volume la sigla e la
   fondamentale dell'accordo, oltre ai gradi portanti e alle note aggiunte. Lo strumento applica la
   legenda del volume in **tutti** gli ambiti e in tutte le viste: tastiera, diagrammi e
   tablatura, durante l'ascolto. Per le 17 scale senza scheda la legenda resta quella di oggi, sola
   fondamentale.
2. **Riferimento sonoro.** Nuova opzione **Riferimento**: nessuno, fondamentale (bordone) oppure
   accordo. L'accordo è quello dei gradi portanti, in un voicing stretto sotto la zona della scala,
   sulla parte `study` con volume proprio, tenuto per tutta la battuta. Le scale senza scheda hanno
   solo il bordone.
3. **Esercizi guidati.** Filtro **Note** nell'asse Cosa (tutte, gradi portanti, portanti + un
   colore) e opzione **Ciclo delle quarte**; esercizi pronti nel capitolo 11 per i cinque passi,
   con rimando dal «Come studiare» del capitolo 4.

Limiti: il riferimento è un accordo tenuto, non un accompagnamento ritmico. Le scale con due sigle
(diminuita semitono-tono) usano la prima.

### Decisioni dell'autore (18 dicembre 2026)

| | Domanda | Scelta |
|---|---|---|
| D1 | riferimento predefinito | **accordo** dei gradi portanti; si può spegnere |
| D2 | forma dell'accordo | **tenuto per la battuta**, rinnovato a ogni battuta |
| D3 | 17 scale senza scheda | **solo bordone**, nessun accordo derivato dalla formula |
| D4 | strumento Arpeggi | **dopo le Scale**, riusando lo stesso codice |
| D5 | ordine delle fasi | 1 → 2 → 3, come raccomandato (non chiesto esplicitamente) |

## Piano di verifica ed eventuale attuazione

Nessuna attuazione senza l'accettazione dell'ADR 0021 di appunti-strumenti e l'approvazione dell'autore.

1. **Fase 1.** Test Python: sigla e fondamentale presenti per le 29 collezioni, coerenti con
   `core`. Test Node: il tipo di nota è lo stesso dei percorsi del volume in ogni ambito, in 12
   tonalità. Browser: legenda nei temi chiaro e scuro, su schermo stretto.
2. **Fase 2.** Test Node: le note di riferimento sono le classi dei gradi portanti, più gravi della
   zona della scala, senza corde a vuoto, sulla parte `study`; nessun evento senza riferimento
   quando l'opzione è «nessuno». Ascolto dell'autore su maggiore, alterata, frigia, pentatonica
   maggiore ♭2 e bebop minore con terza maggiore.
3. **Fase 3.** Test Node: con il filtro «gradi portanti» la linea usa solo quelle classi; il ciclo
   delle quarte cambia tonica a ogni giro e torna al punto di partenza dopo dodici giri. Link
   verificati da `test_strumenti_links`.

Rischi: il riferimento può coprire la scala nel registro grave (mitigato da volume e registro); i
link crescono di parametri (mitigato dai valori predefiniti, omessi nel link); le collezioni con
accordo su un'altra fondamentale vanno spiegate nell'interfaccia.
