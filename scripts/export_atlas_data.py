"""Export the atlas paths (scales and arpeggios) to appunti-strumenti (ADR 0008, decision D8).

Writes ../appunti-strumenti/js/atlas-data.js: a classic script that defines the global
`AtlasData` (and `module.exports` for Node), as required by ADR 0001 and 0002 of
appunti-strumenti. The paths are the ones drawn in the volume, in C; the tools transpose them.
Run from any directory after the grid generators:

    python scripts/export_atlas_data.py [--output PATH]

The generated file is not edited manually; tests/test_atlas_export.py checks that it is current.
"""
from pathlib import Path
import argparse
import json

import generate_arpeggio_grids as arp
import generate_scale_grids as grid

TARGET = grid.ROOT.parent / 'appunti-strumenti/js/atlas-data.js'

SCALE_IDS = grid.TOOL_IDS


def paths(scale):
    """[{string, n, notes: [[string, fret, semitones, kind], …]}] with the volume's string numbers (1 = high E)."""
    out = []
    for string in grid.ROOT_FRETS:
        if not grid.per_string(scale, string):
            continue
        for n, path in enumerate(grid.positions(scale, string), 1):
            notes = [[s, f, grid.semis(d) if i < len(path) - 1 or not scale.octave else 12, kind]
                     for i, (s, f, d, kind) in enumerate(grid.markers(scale, path))]
            out.append({'string': string, 'n': n, 'notes': notes})
    return out


def entry(source, scale):
    return {'source': source, 'formula': scale.formula.split(), 'paths': paths(scale)}


# Reference chord whose root is not the collection's root (ADR 0021 of appunti-strumenti):
# volume slug -> (degree of the chord root in the formula, chord suffix).
CHORD_OVERRIDES = {
    'pentatonica-maggiore-b2': ('6', '7(♯9)'),   # «A7(♯9), da Do»: the core tones are those of A7
    'bebop-minore-3': ('4', '7'),                # «Cm7 – F7»: the core tones are those of F7
}


def reference(scale):
    """Reference chord of a card, transposable: root as a degree of the formula, then the suffix.

    The card's text (e.g. «Cm7 (anche C7 nel blues)», «C7(♭9), C7(♯9)») keeps only its first chord."""
    if scale.slug in CHORD_OVERRIDES:
        root, suffix = CHORD_OVERRIDES[scale.slug]
    else:
        first = scale.chord.split(',')[0].split(' (')[0].split(' – ')[0].strip()
        assert first.startswith('C'), (scale.slug, scale.chord)
        root, suffix = '1', first[1:]
    assert root in scale.formula.split(), (scale.slug, root)
    return {'chord': suffix, 'chordRoot': root, 'core': scale.core.split(), 'passing': scale.passing.split()}


def scale_entry(source, scale):
    return {**entry(source, scale), **reference(scale)}


def data():
    scales = [s for group in grid.GROUPS.values() for s in group]
    return {
        'scale': {SCALE_IDS[s.slug]: scale_entry(s.slug, s) for s in scales},
        'arpeggi': {s.slug: entry(s.slug, s) for group in arp.GROUPS.values() for _, _, s in group},
    }


def text():
    def block(kind, items):
        lines = []
        for key, value in items.items():
            head = json.dumps({k: v for k, v in value.items() if k != 'paths'}, ensure_ascii=False)[:-1]
            body = ',\n'.join('        ' + json.dumps(p, ensure_ascii=False) for p in value['paths'])
            lines.append(f'      {json.dumps(key)}: {head}, "paths": [\n{body},\n      ]}}')
        return f'    {kind}: {{\n' + ',\n'.join(lines) + ',\n    },\n'
    d = data()
    return ('/**\n'
            ' * Percorsi di un’ottava dell’atlante di Appunti di Pratica (capitoli Scale e Arpeggi), in Do.\n'
            ' * Generato da appunti-pratica/scripts/export_atlas_data.py (ADR 0008 di Pratica, ADR 0019):\n'
            ' * non modificare a mano. Note: [corda (1 = Mi acuto), tasto, semitoni dalla tonica, tipo];\n'
            ' * tipo: root (fondamentale), core (portante o nota guida), other, passing (nota aggiunta).\n'
            ' * Scale (ADR 0021): accordo di riferimento della scheda, `chordRoot` (grado della formula) più\n'
            ' * `chord` (sigla senza fondamentale), gradi portanti `core` e note aggiunte `passing`.\n'
            ' */\n'
            '(function (root) {\n'
            "  'use strict';\n\n"
            '  const AtlasData = {\n' + block('scale', d['scale']) + block('arpeggi', d['arpeggi']) + '  };\n\n'
            "  if (typeof module !== 'undefined' && module.exports) module.exports = AtlasData;\n"
            '  else root.AtlasData = AtlasData;\n'
            '})(globalThis);\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=TARGET)
    args = parser.parse_args()
    if not args.output.parent.is_dir():
        parser.error(f'cartella di appunti-strumenti non trovata: {args.output.parent}')
    args.output.write_text(text(), encoding='utf-8')
    print(f'{args.output}: {len(data()["scale"])} scale, {len(data()["arpeggi"])} arpeggi')


if __name__ == '__main__':
    main()
