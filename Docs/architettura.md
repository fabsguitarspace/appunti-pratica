# Architettura e punti di attenzione

## Fonti e flusso

- `README.md`: identità e indirizzo pubblico dichiarato.
- `src/docs/index.rst`: ordine del percorso e toctree con profondità 3; in fondo `genindex` (indice analitico) e la voce esterna «Glossario (in Teoria)», poi le note di rilascio (dal 20 dicembre 2026, ADR 0009). I marcatori `.. index::` stanno dopo i titoli di sezione; quelli delle schede delle scale si aggiornano nel dizionario `INDEX` di `scripts/generate_scale_grids.py`, non nei `.inc` generati.
- `src/docs/*.rst`: contenuti didattici reStructuredText.
- `src/docs/conf.py`: Sphinx, lingua italiana, versione 1.1 più patch automatica (`versione_git.py`), tema Shibuya, CSS personalizzato, navigazione tra i progetti e LuaLaTeX; `strumenti_url` (indirizzo base degli Strumenti per la pratica su GitHub Pages) con il ruolo `extlinks` `:strumento:` e lo script `strumenti.js` (ADR 0005).
- `src/docs/_static/custom.css`: presentazione; `_static/music`: risorse musicali utilizzate dalle pagine; `_static/strumenti.js`: aggiunge ai link verso gli strumenti il tema chiaro/scuro di Shibuya (`data-color-mode` → `theme=`) e li apre in una nuova scheda. In modalità scura `custom.css` inverte i colori degli spartiti (SVG di LilyPond, inchiostro nero su sfondo trasparente). `_static/menu-laterale.js` (caricato senza `defer`, identico nei quattro volumi) aggiunge nell'intestazione il pulsante che chiude e riapre la barra di navigazione a sinistra da 768px in su; la scelta è in `localStorage` (`appunti-menu-laterale`) e lo stile in `custom.css`. `_static/link-youtube.js` (caricato con `defer`, identico nei quattro volumi) apre in una nuova scheda (`target="_blank"`, `rel="noopener noreferrer"`) ogni link a youtube.com o youtu.be: ascolti, canale nell'intestazione e link nel testo. Richiesto dall'utente il 26 novembre 2026; reStructuredText non permette di indicare il target dei link.
- `src/docs/11-strumenti-per-la-pratica.rst`: link agli strumenti esterni ed esercizi pronti come deep link (`:strumento:`testo <scale.html#v=1&…>``, `arpeggi.html#v=1&…`, `accordi.html#v=1&…`, `progressioni.html#v=1&…`, `ritmi.html#v=1&…`), una sezione per strumento; schema in `appunti-strumenti/Docs/deep-link.md`. `tests/test_strumenti_links.py` li verifica con il codice dello strumento (`../appunti-strumenti`, Node) e controlla che le griglie dello strumento Progressioni coincidano con quelle del capitolo 7 e che le sezioni di `ritmo-melodico.rst` citate dallo strumento Ritmi esistano.
- `src/lilypond/*.ly`: sorgenti delle partiture; `include/`: macro condivise nel singolo repository; `sf/AppuntiEPiano.sf2`: soundfont predefinito, piano elettrico originale generato dalla libreria appunti-musica (ADR 0006, dal 24 novembre 2026; prima `sf/Jazzernaut.sf2`, chitarra, rimosso lo stesso giorno).
- `scripts/check_fret_diagrams.py` (test `tests/test_fret_diagrams.py`, saltato senza LilyPond): per ogni accordo con diagramma (`<…>^\diagX`) fa annotare a LilyPond, con un engraver aggiunto al `TabVoice`, i punti di `\fret-diagram-verbose` e le coppie corda/tasto stampate davvero nella tablatura (dopo `minimumFret`, `restrainOpenStrings` e numeri di corda), e segnala ogni differenza. Aggiunto l'11 dicembre 2026 dopo due errori trovati dall'utente nei diagrammi. Non copre i diagrammi di scala isolati (`include/my-scales.ly`), che non hanno tablatura.
- `build-lilypond.sh`: LilyPond → PDF → ritaglio con pdfcrop → SVG con pdf2svg; MIDI → WAV con FluidSynth → MP3 con LAME, eliminando il WAV intermedio.
- `build.sh`: `sphinx-build -b html src/docs out`; `out` è output, non fonte editoriale.
- `requirements.txt`: sphinx e shibuya senza versioni bloccate.
- `.readthedocs.yaml`: Ubuntu 24.04, Python 3.12, configurazione Sphinx e formati PDF/ePub.

Le pagine campionate usano immagini `_static/music/nome.*` e audio HTML con file MP3 omonimi. Il nome base collega RST, partitura e risorse: rinominarlo richiede analisi di tutti i riferimenti. Gli include LilyPond sono dipendenze trasversali interne.

## Vincoli osservati e rischi da analizzare

1. La build musicale controlla timestamp dei soli `.ly` al primo livello rispetto a PDF/SVG. Una modifica agli include non invalida automaticamente gli output; gli MP3 dipendono dal timestamp MIDI, non dal soundfont. Definire una strategia di invalidazione prima di intervenire sulla pipeline.
2. Lo script verifica esplicitamente solo LilyPond; servono anche pdfcrop, pdf2svg, fluidsynth e lame. Gli argomenti del ramo audio non sono quotati. Valutare riproducibilità e gestione degli errori.
3. La configurazione Read the Docs non richiama lo script musicale: verificare disponibilità e aggiornamento delle risorse prima della pubblicazione.
4. `source_suffix` dichiara Markdown, ma nelle estensioni non compare un parser Markdown. Non assumere che aggiungere `.md` sotto `src/docs` sia supportato.
5. Audio tramite `raw:: html`: verificare separatamente resa e alternative nei formati PDF/ePub. La presenza di `imgconverter` non dimostra che tutti i convertitori esterni siano installati.
6. I due repository hanno copie degli script e delle macro; le macro `my-scales.ly` differiscono. Non dedurre equivalenza dal nome, né centralizzare senza confronto e ADR. **Aggiornamento 2026-11-11:** l'ADR 0004 decide la centralizzazione in una libreria comune (sottomodulo `tools/appunti-musica`). Il confronto delle differenze e il piano di migrazione sono nell'analisi 002 di appunti-repertorio. Fino alla migrazione restano valide le copie attuali.
7. Dipendenze Python non fissate: una build futura potrebbe usare versioni diverse. La riproducibilità è un tema proposto, non un difetto dimostrato da esecuzione.
8. I link del capitolo 11 dipendono da un sito esterno che evolve indipendentemente dal volume: lo schema `v=1` è un'interfaccia pubblica, ma prima di ogni rilascio eseguire `tests/test_strumenti_links.py` con `appunti-strumenti` aggiornato.

## Verifiche per future proposte

Per una sola analisi controllare fonti, riferimenti e coerenza delle conclusioni. Per modifiche implementative autorizzate, eseguire dalla radice la build pertinente, conservare avvisi ed errori e ispezionare pagine, immagini e audio interessati. Una build HTML non valida PDF/ePub né la correttezza musicale. Non rigenerare tutto per aggiornare questa KB.

## Limiti della rilevazione

Esaminati configurazioni, indici, script, inventario dei sorgenti e campioni del capitolo scale e delle macro. Non eseguite build, verifica dei siti remoti o revisione musicologica completa. Completezza dei media, riferimenti mancanti e compatibilità dei tool restano da verificare con analisi dedicate.
