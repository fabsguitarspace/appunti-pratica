"""Generate the arpeggio atlas: interval grids (SVG + PDF), RST cards and reference audio sources.

Shares the grid model of generate_scale_grids.py (ADR 0008, analisi 028). Eight paths per
arpeggio, two from each of strings 6-3; extended arpeggios rise to the ninth. Requires
rsvg-convert (librsvg) for PDF. Run from any directory:

    python scripts/generate_arpeggio_grids.py
    ./build-lilypond.sh --source arpeggi-ascolto-<id> ...   (audio of the cards)

Generated files are not edited manually.
"""
from pathlib import Path
import argparse
import subprocess

import generate_scale_grids as grid

ROOT = grid.ROOT
ASSETS = ROOT / 'src/docs/_diagrams/arpeggi'
LILYPOND = ROOT / 'src/lilypond'
COUNTS = (2, 2, 2, 2, 0)  # strings 6, 5, 4, 3, 2 (decision D1)
TEMPO = 72
AUDIO_PATH = '5-1'  # the path of reference_path(), as the tools name it


def arpeggio(slug, heading, chord, formula, guide, text):
    return heading, chord, grid.Scale(
        slug, f'Arpeggio {chord}', chord, formula, guide, text,
        octave='9' not in formula.split(), counts=COUNTS, span_label='percorsi')


M7B5_TEXT = ("Parti dall'arpeggio m7 e abbassa la quinta: **Do–Mi♭–Sol♭–Si♭**. È il semidiminuito, "
             "il II del II–V–I minore (Dø7 in Do minore, nell'esercizio 10). Rispetto al diminuito "
             "completo cambia soltanto la settima: Si♭ qui, Si𝄫 nel °7. Mentre suoni, canta il Sol♭: "
             "è la nota che distingue questo accordo dal m7 e che lo fa suonare instabile.")

# heading, chord symbol, formula, guide tones (filled), listening line; chapter order (D6).
SEVENTHS = (
    arpeggio('6', '6', 'C6', '1 3 5 6', '3 6',
             'Ascolta il La sopra la triade: la sesta dà un colore stabile, adatto a concludere.'),
    arpeggio('7', '7', 'C7', '1 3 5 b7', '3 b7',
             'Il Si♭ crea attesa: prova a farlo scendere sul La di un accordo di Fa.'),
    arpeggio('maj7', 'Δ', 'Cmaj7', '1 3 5 7', '3 7',
             'Ascolta il Si sotto il Do superiore: la settima maggiore resta sospesa senza chiedere di risolvere.'),
    arpeggio('m6', 'm6', 'Cm6', '1 b3 5 6', 'b3 6',
             'Mi♭ e La formano un tritono dentro l’accordo minore: è il colore della tonica minore con sesta.'),
    arpeggio('m7', 'm7', 'Cm7', '1 b3 5 b7', 'b3 b7',
             'Confrontalo con Cm6: cambia solo l’ultima nota, Si♭ al posto di La.'),
    arpeggio('mmaj7', 'mΔ', 'Cm(maj7)', '1 b3 5 7', 'b3 7',
             'Mi♭ e Si insieme: il più teso dei minori, tonica della minore melodica.'),
    arpeggio('m7b5', 'm7♭5 (ø)', 'Cm7♭5', '1 b3 b5 b7', 'b3 b7', M7B5_TEXT),
    arpeggio('7s5', '7♯5', 'C7(♯5)', '1 3 #5 b7', '3 b7',
             'Sol♯ prende il posto di Sol: ascoltalo salire verso il La di un accordo di Fa.'),
    arpeggio('dim7', '°7', 'C°7', '1 b3 b5 bb7', 'b3 b5 bb7',
             'Quattro terze minori uguali: lo stesso disegno si ripete ogni tre tasti. Si♭♭ suona come La.'),
)
NINTHS = (
    arpeggio('69', '6/9', 'C6/9', '1 3 5 6 9', '3 6',
             'Nessuna settima: Re e La rendono il suono aperto, adatto alla tonica maggiore.'),
    arpeggio('9', '9', 'C9', '1 3 5 b7 9', '3 b7',
             'Ascolta il Re sopra il Si♭: la nona ammorbidisce il dominante senza togliergli direzione.'),
    arpeggio('maj9', 'Δ9', 'Cmaj9', '1 3 5 7 9', '3 7',
             'Re sopra Si: la nona apre la tonica maggiore senza toglierle stabilità.'),
    arpeggio('m69', 'm6/9', 'Cm6/9', '1 b3 5 6 9', 'b3 6',
             'Re e La sopra la triade minore: un colore morbido di tonica minore.'),
    arpeggio('m9', 'm9', 'Cm9', '1 b3 5 b7 9', 'b3 b7',
             'Il Re sopra il Si♭ è il colore più comune del minore settima, per esempio sul II.'),
    arpeggio('mmaj9', 'mΔ9', 'Cm(maj9)', '1 b3 5 7 9', 'b3 7',
             'La nona allarga la tensione fra Mi♭ e Si del minore con settima maggiore.'),
)
GROUPS = {'quattro-note': SEVENTHS, 'estesi': NINTHS}

# Spelling in C of every degree, as LilyPond pitch names.
NAMES = {'1': 'c', 'b3': 'ef', '3': 'e', 'b5': 'gf', '5': 'g', '#5': 'gs',
         '6': 'a', 'bb7': 'bff', 'b7': 'bf', '7': 'b', '9': 'd'}


def svg_name(scale, string):
    return f'arpeggio-{scale.slug}-c{string}'


def card(heading, chord, scale):
    formula = ' '.join(map(grid.pretty, scale.formula.split()))
    images = grid.images(scale, 'arpeggi', f'Arpeggio di {chord} ({formula}), percorsi', prefix='arpeggio-')
    return (f'.. _arpeggio-{scale.slug}:\n\n'
            f'{heading}\n' + '~' * len(heading) + '\n\n'
            '**Formula:** ' + ' – '.join(map(grid.pretty, scale.formula.split())) + '.\n\n' +
            images +
            '.. raw:: html\n\n'
            '   <audio controls class="audio-controls" preload="none">\n'
            f'      <source src="_static/music/{audio_name(scale)}.mp3" type="audio/mpeg">\n'
            '   </audio>\n\n' +
            grid.tool_note(grid.tool_link('arpeggi.html', 'chord=' + scale.slug, AUDIO_PATH, 60,
                                          'Apri nello strumento Arpeggi'), AUDIO_PATH, ', quello dell’audio') +
            scale.practice + '\n\n')


def audio_name(scale):
    return f'arpeggi-ascolto-{scale.slug}'


def reference_path(scale):
    """The first path from string 5: the TAB of the audio matches a grid of the card."""
    return grid.positions(scale, 5)[0]


def lilypond(heading, chord, scale):
    """Up and down in quarters, closing on the root: the shape of the previous maps."""
    up = reference_path(scale)
    down = list(reversed(up[:-1]))[:-1] if scale.octave else list(reversed(up))[1:-1]
    notes = []
    for string, fret, degree in up + tuple(down):
        pitch = grid.TUNING[string - 1] + fret
        natural = pitch - degree.count('#') + degree.count('b')
        name = NAMES[degree] + "'" * (natural // 12 - 4)
        notes.append(f'{name}4\\{string}')
    root = up[0]
    notes.append(f'c1\\{root[0]}')
    assert len(notes) == 9
    bars = ' '.join(notes[:4]) + ' |\n  ' + ' '.join(notes[4:8]) + ' |\n  ' + notes[8]
    return rf"""% Generated by scripts/generate_arpeggio_grids.py; edit the generator.
\version "2.26.0"
\language "english"
\header {{ tagline = ##f }}
\paper {{ page-breaking = #ly:one-page-breaking }}
melody = \absolute {{
  \time 4/4 \key c \major
  {bars}
  \bar "|."
}}
\score {{
  \new StaffGroup <<
    \new Staff {{ \clef "treble_8" \tempo 4 = {TEMPO} \melody }}
    \new TabStaff {{ \set TabStaff.stringTunings = #guitar-tuning \melody }}
  >>
  \layout {{ indent = 0 \context {{ \Score \omit StringNumber }} }}
}}
\score {{
  \new Staff {{ \tempo 4 = {TEMPO} \melody }}
  \midi {{ }}
}}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--svg-only', action='store_true', help='Skip PDF conversion')
    args = parser.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    for group, items in GROUPS.items():
        (grid.INCLUDES / f'arpeggi-{group}.inc').write_text(
            ''.join(card(*item) for item in items), encoding='utf-8')
        for heading, chord, scale in items:
            (LILYPOND / f'{audio_name(scale)}.ly').write_text(lilypond(heading, chord, scale), encoding='utf-8')
            for string in grid.ROOT_FRETS:
                if not grid.per_string(scale, string):
                    continue
                target = ASSETS / f'{svg_name(scale, string)}.svg'
                target.write_text(grid.svg(scale, string), encoding='utf-8')
                if not args.svg_only:
                    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(target.with_suffix('.pdf')),
                                    str(target)], check=True)


if __name__ == '__main__':
    main()
