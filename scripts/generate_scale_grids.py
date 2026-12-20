"""Generate interval fretboard maps and their RST cards (SVG + PDF).
Requires rsvg-convert (librsvg) for PDF; no music engraving dependency.
Run from any directory: python scripts/generate_scale_grids.py.
The grid model (Scale, positions, svg) is shared with generate_arpeggio_grids.py (ADR 0008).
"""
from pathlib import Path
from dataclasses import dataclass
from html import escape
import argparse
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'src/docs/_diagrams/scale'
INCLUDES = ROOT / 'src/docs/_includes'
OPEN = (4, 11, 7, 2, 9, 4)  # E B G D A E, from string 1 to 6
NATURAL = (0, 2, 4, 5, 7, 9, 11)


def semis(token):
    """Semitones above the root; degrees above 7 (the 9 of extended arpeggios) exceed the octave."""
    number = int(token.lstrip('b#'))
    return NATURAL[(number - 1) % 7] + 12 * ((number - 1) // 7) + token.count('#') - token.count('b')


def pretty(text):
    return text.replace('b', '♭').replace('#', '♯')


@dataclass(frozen=True)
class Scale:
    slug: str
    name: str
    chord: str
    formula: str
    core: str
    practice: str
    passing: str = ''
    octave: bool = True          # the path ends on the upper root
    counts: tuple = ()           # paths from strings 6, 5, 4, 3, 2; empty = scale default
    span_label: str = 'ottave'   # wording of the SVG title

    @property
    def degrees(self):
        return {semis(t): t for t in self.formula.split()}


def per_string(scale, string):
    if scale.counts:
        return dict(zip((6, 5, 4, 3, 2), scale.counts))[string]
    return 1 if string == 2 else (2 if len(scale.degrees) == 5 else 3)


FUNDAMENTALS = (
    Scale('maggiore', 'Maggiore (ionica)', 'Cmaj7', '1 2 3 4 5 6 7', '1 3 5 7', 'Confronta 4 e 3: il Fa può creare attrito sul Mi; prova a risolverlo senza evitarlo sistematicamente.'),
    Scale('misolidia', 'Dominante (misolidia)', 'C7', '1 2 3 4 5 6 b7', '1 3 5 b7', 'Confrontala con la maggiore: cambia la settima. Fai sentire la risoluzione di Si♭ e Mi verso un accordo di Fa.'),
    Scale('dorica', 'Dorica', 'Cm7', '1 2 b3 4 5 6 b7', '1 b3 5 b7', 'Alterna Mi♭ e La su un Cm7 tenuto: la sesta maggiore distingue questo colore dalla minore naturale.'),
    Scale('locria', 'Locria', 'Cm7♭5', '1 b2 b3 4 b5 b6 b7', '1 b3 b5 b7', 'Suona prima il semidiminuito, poi ascolta Re♭ e Sol♭. Prova a risolvere verso F7.'),
    Scale('locria-n2', 'Locria con seconda naturale', 'Cm7♭5', '1 2 b3 4 b5 b6 b7', '1 b3 b5 b7', 'Mantieni il semidiminuito e confronta Re con Re♭ della locria: la nona cambia, l’arpeggio resta.'),
    Scale('diminuita-ts', 'Diminuita tono-semitono', 'Cdim7', '1 2 b3 4 b5 b6 bb7 7', '1 b3 b5 bb7', 'Alterna un tono e un semitono da Do. Individua Do–Mi♭–Sol♭–Si♭♭ (La) e ripeti il disegno a distanza di terza minore.'),
    Scale('lidia', 'Lidia', 'Cmaj7(♯11)', '1 2 3 #4 5 6 7', '1 3 5 7', 'Sostituisci Fa con Fa♯ rispetto alla maggiore. Ascolta questa tensione anche senza risolverla subito.'),
    Scale('lidia-aumentata', 'Lidia aumentata', 'Cmaj7(♯5)', '1 2 3 #4 #5 6 7', '1 3 #5 7', 'Confronta Sol♯ con Sol della lidia e fai sentire la triade aumentata Do–Mi–Sol♯.'),
    Scale('diminuita-st', 'Diminuita semitono-tono', 'C7(♭9), C7(♯9)', '1 b2 #2 3 #4 5 6 b7', '1 3 5 b7', 'Parti da Do per semitono. Confronta ♭9 e ♯9 e nota la tredicesima naturale; risolvi su Fmaj7 o Fm.'),
    Scale('misolidia-b6', 'Misolidia ♭6', 'C7(♭13)', '1 2 3 4 5 b6 b7', '1 3 5 b7', 'Confronta La♭ con La della misolidia: la terza resta maggiore, cambia la tredicesima.'),
    Scale('alterata', 'Alterata (superlocria)', 'C7alt', '1 b2 #2 3 b5 b6 b7', '1 3 b7', 'Le tensioni sono ♭9, ♯9, ♭5 (o ♯11) e ♭13. Prova una alla volta, poi risolvile verso Fmaj7 o Fm; la quinta giusta non appartiene alla collezione.'),
    Scale('frigia-dominante', 'Frigia dominante (misolidia ♭9 ♭13)', 'C7(♭9)', '1 b2 3 4 5 b6 b7', '1 3 5 b7', 'Deriva dalla minore armonica di Fa: è il suo quinto grado. La minore armonica non ha una scheda propria; la sua costruzione è nel volume di Teoria. Ascolta il salto Re♭–Mi e la risoluzione di Mi verso Fa.'),
    Scale('lidia-dominante', 'Lidia dominante', 'C7(♯11)', '1 2 3 #4 5 6 b7', '1 3 5 b7', 'Rispetto alla misolidia cambia solo la quarta: confronta Fa e Fa♯ sullo stesso C7.'),
    Scale('toni-interi', 'Toni interi (esatonale)', 'C7(♯5)', '1 2 3 #4 #5 b7', '1 3 #5 b7', 'Tutti i passi sono toni. Isola Do–Mi–Sol♯ e sperimenta la risoluzione di Sol♯ verso La.'),
    Scale('minore-melodica', 'Minore melodica', 'Cm(maj7)', '1 2 b3 4 5 6 7', '1 b3 5 7', 'Usa gli stessi gradi salendo e scendendo. Ascolta Mi♭ insieme a Si: è la combinazione minore con settima maggiore.'),
    Scale('minore-naturale', 'Minore naturale (eolia)', 'Cm7(♭6)', '1 2 b3 4 5 b6 b7', '1 b3 5 b7', 'Confronta La♭ con La della dorica. Verifica come suona la sesta minore su un accordo di Cm7.'),
    Scale('frigia', 'Frigia', 'Csus4(♭9)', '1 b2 b3 4 5 b6 b7', '1 4 5', 'Mantieni Fa nell’accompagnamento al posto della terza. Ascolta Re♭ e Mi♭ senza trasformare la sospensione in un obbligo di risoluzione.'),
    Scale('dorica-b2', 'Dorica ♭2', 'C13(♭9)sus4', '1 b2 b3 4 5 6 b7', '1 4 5 b7', 'Confronta la frigia: la sesta diventa maggiore. Ascolta insieme la ♭9 e la 13 sul dominante sospeso, senza terza maggiore.'),
)
PENTATONICS = (
    Scale('pentatonica-maggiore', 'Pentatonica maggiore', 'C6', '1 2 3 5 6', '1 3 5 6', 'Rispetto alla maggiore mancano 4 e 7. Puoi usarla anche su Cmaj7, lasciando la settima all’accompagnamento.'),
    Scale('pentatonica-minore', 'Pentatonica minore', 'Cm7', '1 b3 4 5 b7', '1 b3 5 b7', 'Confrontala con la pentatonica maggiore di Mi♭: le note sono le stesse, ma cambia la fondamentale percepita.'),
    Scale('pentatonica-minore-6', 'Pentatonica minore 6', 'Cm6', '1 b3 4 5 6', '1 b3 5 6', 'Sostituisci ♭7 con 6, cioè Si♭ con La. Prova lo stesso materiale anche su F7 (5, ♭7, 1, 9, 3).'),
    Scale('pentatonica-dominante', 'Pentatonica dominante', 'C7', '1 2 3 5 b7', '1 3 5 b7', 'Confronta la maggiore: sostituisci 6 con ♭7. Hai tutte le note di C7 più la nona.'),
    Scale('pentatonica-minore-7b5', 'Pentatonica minore 7♭5', 'Cm7♭5', '1 b3 4 b5 b7', '1 b3 b5 b7', 'Abbassa la quinta della pentatonica minore e ascolta il nuovo arpeggio semidiminuito.'),
    Scale('pentatonica-maggiore-b2', 'Pentatonica maggiore ♭2', 'A7(♯9), da Do', '1 b2 3 5 6', 'b2 3 5 6', 'Rispetto alla maggiore abbassa la seconda. In sovrapposizione su A7 ottieni ♯9, 3, 5, ♭7 e 1: Do (quadrato) è la ♯9, non la fondamentale dell’accordo. Re♭ equivale enarmonicamente a Do♯, la terza di A7.'),
)
BLUES = Scale('blues', 'Scala blues', 'Cm7 (anche C7 nel blues)', '1 b3 4 b5 5 b7', '1 b3 5 b7', 'Aggiungi ♭5 alla pentatonica minore. Collega Fa–Sol♭–Sol e sperimenta bending e articolazione: su C7 anche Mi♭ dialoga con Mi naturale.', 'b5')
BEBOPS = (
    Scale('bebop-dominante', 'Bebop di dominante', 'C7', '1 2 3 4 5 6 b7 7', '1 3 5 b7', 'In discesa dal Do acuto, sui quarti cadono 1, ♭7, 5, 3.', '7'),
    Scale('bebop-maggiore', 'Bebop maggiore', 'C6', '1 2 3 4 5 #5 6 7', '1 3 5 6', 'In discesa dal Do acuto cadono 1, 6, 5, 3: C6, non Cmaj7. Il passaggio ♯5 si può leggere come ♭6 in discesa.', '#5'),
    Scale('bebop-minore', 'Bebop minore (dorica con settima maggiore)', 'Cm7', '1 2 b3 4 5 6 b7 7', '1 b3 5 b7', 'In discesa dal Do acuto cadono 1, ♭7, 5, ♭3.', '7'),
    Scale('bebop-minore-3', 'Bebop minore (dorica con terza maggiore)', 'Cm7 – F7', '1 2 b3 3 4 5 6 b7', '1 b3 4 6', 'In discesa dal Do acuto cadono Do, La, Fa e Mi♭: sono i toni di F7, l’accordo d’arrivo. Per questo nelle griglie gli ovali pieni indicano i toni di F7, non quelli di Cm7. La stessa collezione è il bebop di dominante di Fa.', '3'),
)
GROUPS = {'fondamentali': FUNDAMENTALS, 'pentatoniche': PENTATONICS, 'blues': (BLUES,), 'bebop': BEBOPS}

# Volume slug -> slug of the same collection in the Scale tool (Link.slug of its name).
TOOL_IDS = {
    'maggiore': 'maggiore', 'misolidia': 'dominante', 'dorica': 'dorica', 'locria': 'locria',
    'locria-n2': 'locria-con-seconda-naturale', 'diminuita-ts': 'diminuita-tono-semitono', 'lidia': 'lidia',
    'lidia-aumentata': 'lidia-aumentata', 'diminuita-st': 'diminuita-semitono-tono',
    'misolidia-b6': 'misolidia-b6', 'alterata': 'alterata', 'frigia-dominante': 'frigia-dominante',
    'lidia-dominante': 'lidia-dominante', 'toni-interi': 'toni-interi', 'minore-melodica': 'minore-melodica',
    'minore-naturale': 'minore-naturale', 'frigia': 'frigia', 'dorica-b2': 'dorica-b2',
    'pentatonica-maggiore': 'pentatonica-maggiore', 'pentatonica-minore': 'pentatonica-minore',
    'pentatonica-minore-6': 'pentatonica-minore-6', 'pentatonica-dominante': 'pentatonica-dominante',
    'pentatonica-minore-7b5': 'pentatonica-minore-7b5', 'pentatonica-maggiore-b2': 'pentatonica-maggiore-b2',
    'blues': 'scala-blues', 'bebop-dominante': 'bebop-di-dominante', 'bebop-maggiore': 'bebop-maggiore',
    'bebop-minore': 'bebop-minore-dorica-con-settima-maggiore', 'bebop-minore-3': 'bebop-minore-dorica-con-terza-maggiore',
}


def first_path(scale):
    """Id of the first path drawn in the card (lowest starting string, path 1), as in the tools."""
    return f'{next(s for s in ROOT_FRETS if per_string(scale, s))}-1'


def tool_link(page, item, path, bpm, label):
    """Deep link to the same path in the tool (ADR 0019 of appunti-strumenti): C, up and down in eighths."""
    return (f':strumento:`{label} <{page}#v=1&{item}&root=C&preset=lin-updown&rhythm=eighths'
            f'&scope=octave&path={path}&bpm={bpm}>`')


def tool_note(link, path, extra=''):
    string, n = path.split('-')
    return (f'{link}: gli stessi percorsi in tutte le tonalità; l’esercizio parte da «Corda {string} · {n}»'
            f'{extra}.\n\n')


# Lowest C on each starting string. A path never uses open strings: when it would need them
# (e.g. a pinky start on string 5) it moves up an octave. The grids show no fret numbers.
TUNING = (64, 59, 55, 50, 45, 40)
ROOT_FRETS = {6: 8, 5: 3, 4: 10, 3: 5, 2: 1}
MAX_FRET = 22


def span(path):
    frets = [f for _, f, _ in path]
    return max(frets) - min(frets)


def candidates(scale, string):
    """Ascending octave, same or adjacent higher string, never open strings.

    Paths are searched an octave up, so the hand may start below the root freely; each path then
    moves down to the lowest octave that stays clear of the open strings."""
    root_fret = ROOT_FRETS[string] + 12
    base = TUNING[string - 1] + root_fret
    degrees = list(scale.degrees.items()) + ([(12, '1')] if scale.octave else [])
    result = []

    def walk(i, path):
        if i == len(degrees):
            result.append(tuple(path))
            return
        interval, degree = degrees[i]
        last_string = path[-1][0]
        for st in (last_string, last_string - 1):
            if st < 1:
                continue
            fret = base + interval - TUNING[st - 1]
            if 1 <= fret:
                walk(i + 1, path + [(st, fret, degree)])

    walk(1, [(string, root_fret, '1')])
    lowest = lambda p: p if min(f for _, f, _ in p) <= 12 else lowest(tuple((s, f - 12, d) for s, f, d in p))
    return [p for p in map(lowest, result) if max(f for _, f, _ in p) <= MAX_FRET]


def same_string_span(path):
    return max(span([p for p in path if p[0] == s]) for s in {p[0] for p in path})


def positions(scale, string):
    """Choose distinct compact paths; prefer varied starting locations."""
    from itertools import combinations
    paths = candidates(scale, string)
    count = per_string(scale, string)
    max_span = sorted(map(span, paths))[count - 1]
    pool = [p for p in paths if span(p) <= max(4, max_span)]
    if count == 1:
        return (min(pool, key=lambda p: (span(p), same_string_span(p),
                                         max(abs(a[1]-b[1]) for a,b in zip(p,p[1:])), p)),)
    start_offset = lambda p: p[0][1] - min(f for _,f,_ in p)
    first_notes = lambda p: sum(s == string for s,_,_ in p)
    def score(combo):
        return (-len({start_offset(p) for p in combo}),
                -len({first_notes(p) for p in combo}),
                max(map(span, combo)), sum(map(span, combo)),
                sum(map(same_string_span, combo)), combo)
    chosen = min(combinations(pool, count), key=score)
    return tuple(sorted(chosen, key=lambda p: (start_offset(p), -first_notes(p), p)))


def markers(scale, path):
    for string, fret, degree in path:
        kind = ('root' if degree == '1' else 'passing' if degree in scale.passing.split()
                else 'core' if degree in scale.core.split() else 'other')
        yield string, fret, degree, kind


def svg(scale, string):
    paths = positions(scale, string)
    panel_w = 304 if string != 2 else 394
    w, h = panel_w * len(paths), 205
    dy, top = 27, 55
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             f'<title>{escape(scale.name)} — Do, {scale.span_label} dalla corda {string}</title>',
             '<g font-family="DejaVu Sans, Arial, sans-serif" text-anchor="middle" fill="#171717">']
    for index, path in enumerate(paths, 1):
        first = min(f for _, f, _ in path)
        columns = max(5, span(path) + 1)
        panel_x = (index-1)*panel_w
        left = panel_x + 32
        dx = (panel_w - 48)/columns
        title = f'Corda {string}' + (f' · {index}' if len(paths) > 1 else '')
        if span(path) > 4:
            title += ' · spostamento'
        parts.append(f'<g data-start-string="{string}" data-variant="{index}">')
        parts.append(f'<text x="{panel_x+panel_w/2}" y="15" font-size="17" font-weight="600">{title}</text>')
        for n in range(columns+1):
            x = left+n*dx
            parts.append(f'<path d="M{x} {top}v{5*dy}" stroke="#777" stroke-width="1"/>')
        for s in range(6):
            y = top + s*dy
            parts.append(f'<text x="{panel_x+16}" y="{y+5}" font-size="15">{s+1}</text>')
            parts.append(f'<path d="M{left} {y}h{columns*dx}" stroke="#888" stroke-width="{1+s*0.13:.2f}"/>')
        for i, (st, fret, degree, kind) in enumerate(markers(scale, path)):
            x = left + (fret-first+.5)*dx
            y = top + (st-1)*dy
            attrs = f'data-string="{st}" data-fret="{fret}" data-degree="{degree}" data-kind="{kind}" data-order="{i}"'
            radius = 19 if degree.startswith('bb') else 15
            if kind == 'root':
                shape = f'<rect x="{x-12}" y="{y-12}" width="24" height="24" rx="3" fill="#171717"/>'
            elif kind == 'core':
                shape = f'<ellipse cx="{x}" cy="{y}" rx="{radius}" ry="12" fill="#171717"/>'
            else:
                dash = ' stroke-dasharray="3 2"' if kind == 'passing' else ''
                shape = f'<ellipse cx="{x}" cy="{y}" rx="{radius}" ry="12" fill="white" stroke="#171717" stroke-width="1.5"{dash}/>'
            color = 'white' if kind in ('root','core') else '#171717'
            size = 13 if degree.startswith('bb') else 15
            parts.append(f'<g {attrs}>{shape}<text x="{x}" y="{y+5}" font-size="{size}" font-weight="600" fill="{color}">{pretty(degree)}</text></g>')
        parts.append('</g>')
    parts.append('</g></svg>\n')
    return '\n'.join(parts)


# Voci dell'indice analitico (ADR 0009, B2): una o più per scheda, con i rinvii «vedi».
INDEX = {
    'maggiore': ('single: Scala maggiore', 'see: Ionica; Scala maggiore'),
    'misolidia': ('single: Scala misolidia',),
    'dorica': ('single: Scala dorica',),
    'locria': ('single: Scala locria',),
    'locria-n2': ('single: Scala locria ♮2',),
    'diminuita-ts': ('single: Scala diminuita; tono-semitono', 'see: Ottatonica; Scala diminuita'),
    'lidia': ('single: Scala lidia',),
    'lidia-aumentata': ('single: Scala lidia aumentata',),
    'diminuita-st': ('single: Scala diminuita; semitono-tono',),
    'misolidia-b6': ('single: Scala misolidia ♭6',),
    'alterata': ('single: Scala alterata', 'see: Superlocria; Scala alterata'),
    'frigia-dominante': ('single: Scala frigia dominante',),
    'lidia-dominante': ('single: Scala lidia dominante',),
    'toni-interi': ('single: Scala a toni interi', 'see: Esatonale; Scala a toni interi'),
    'minore-melodica': ('single: Minore melodica',),
    'minore-naturale': ('single: Minore naturale', 'see: Eolia; Minore naturale'),
    'frigia': ('single: Scala frigia',),
    'dorica-b2': ('single: Scala dorica ♭2',),
    'pentatonica-maggiore': ('single: Pentatonica maggiore',),
    'pentatonica-minore': ('single: Pentatonica minore',),
    'pentatonica-minore-6': ('single: Pentatonica minore 6',),
    'pentatonica-dominante': ('single: Pentatonica dominante',),
    'pentatonica-minore-7b5': ('single: Pentatonica minore 7♭5',),
    'pentatonica-maggiore-b2': ('single: Pentatonica maggiore ♭2',),
    'blues': ('single: Scala blues',),
    'bebop-dominante': ('single: Scala bebop; di dominante',),
    'bebop-maggiore': ('single: Scala bebop; maggiore',),
    'bebop-minore': ('single: Scala bebop; minore',),
    'bebop-minore-3': ('single: Scala bebop; minore',),
}


def index_block(scale):
    entries = INDEX.get(scale.slug, ())
    return ('.. index::\n' + ''.join(f'   {e}\n' for e in entries) + '\n') if entries else ''


def card(scale):
    aliases = {'maggiore': ('scala-maggiore',), 'misolidia': ('scala-dominante-misolidia',),
               'dorica': ('scala-dorica',), 'diminuita-ts': ('scala-diminuita',),
               'toni-interi': ('scala-a-toni-interi',), 'frigia-dominante': ('scala-minore-armonica',), 'minore-melodica': ('scala-minore-melodica',),
               'minore-naturale': ('scala-minore-naturale',), 'blues': ('scala-blues',)}
    # Ogni scheda ha la propria etichetta; le ancore del capitolo precedente restano come alias.
    labels = tuple(dict.fromkeys(('scala-' + scale.slug,) + aliases.get(scale.slug, ())))
    formula = ' '.join(map(pretty, scale.formula.split()))
    title = f'{scale.name} — {scale.chord}'
    return ('\n'.join(f'.. _{label}:\n' for label in labels) + '\n' +
            title + '\n' + '~'*len(title) + '\n\n' +
            index_block(scale) +
            '**Formula:** ' + ' – '.join(map(pretty, scale.formula.split())) + '.\n\n' +
            images(scale, 'scale', f'{scale.name} in Do ({formula}), percorsi di un’ottava') +
            tool_note(tool_link('scale.html', 'scale=' + TOOL_IDS[scale.slug], first_path(scale), 72,
                                'Apri nello strumento Scale'), first_path(scale)) +
            scale.practice + '\n\n')


GRID_LAYOUT = {1: ('45%', 'scale-grid-single'), 2: ('67%', 'scale-grid-pair'), 3: ('100%', 'scale-grid-row')}


def images(scale, folder, alt, prefix=''):
    """Image directives for the strings that have paths (one SVG per starting string)."""
    out = ''
    for string in ROOT_FRETS:
        count = per_string(scale, string)
        if not count:
            continue
        width, cls = GRID_LAYOUT[count]
        out += (f'.. image:: _diagrams/{folder}/{prefix}{scale.slug}-c{string}.*\n'
                f'   :alt: {alt} dalla corda {string}\n'
                f'   :width: {width}\n'
                f'   :class: scale-grid {cls}\n\n')
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--svg-only', action='store_true', help='Skip PDF conversion')
    args = parser.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    INCLUDES.mkdir(parents=True, exist_ok=True)
    for group, scales in GROUPS.items():
        (INCLUDES / f'scale-{group}.inc').write_text(''.join(map(card, scales)), encoding='utf-8')
        for scale in scales:
            for string in ROOT_FRETS:
                target = ASSETS / f'{scale.slug}-c{string}.svg'
                target.write_text(svg(scale, string), encoding='utf-8')
                if not args.svg_only:
                    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(target.with_suffix('.pdf')), str(target)], check=True)
            # Retire only the previous generated full-neck pair for this exact scale.
            if not args.svg_only:
                for extension in ('svg', 'pdf'):
                    (ASSETS / f'{scale.slug}.{extension}').unlink(missing_ok=True)


if __name__ == '__main__':
    main()
