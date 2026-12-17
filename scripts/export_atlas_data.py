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

# Volume slug -> slug of the same collection in the Scale tool (Link.slug of its name).
SCALE_IDS = {
    'maggiore': 'ionica', 'misolidia': 'misolidia', 'dorica': 'dorica', 'locria': 'locria',
    'locria-n2': 'eolia-b5', 'diminuita-ts': 'diminuita-tono-semitono', 'lidia': 'lidia',
    'lidia-aumentata': 'lidia-s5', 'diminuita-st': 'diminuita-semitono-tono',
    'misolidia-b6': 'misolidia-b13', 'alterata': 'superlocria', 'frigia-dominante': 'frigia-dominante',
    'lidia-dominante': 'lidia-b7', 'toni-interi': 'esatonale', 'minore-melodica': 'minore-melodica',
    'minore-naturale': 'eolia', 'frigia': 'frigia', 'dorica-b2': 'dorica-b2',
    'pentatonica-maggiore': 'pentatonica-maggiore', 'pentatonica-minore': 'pentatonica-minore',
    'pentatonica-minore-6': 'pentatonica-minore-6', 'pentatonica-dominante': 'pentatonica-dominante',
    'pentatonica-minore-7b5': 'pentatonica-minore-7b5', 'pentatonica-maggiore-b2': 'pentatonica-maggiore-b2',
    'blues': 'scala-blues', 'bebop-dominante': 'bebop-di-dominante', 'bebop-maggiore': 'bebop-maggiore',
    'bebop-minore': 'bebop-minore', 'bebop-minore-3': 'bebop-minore-3',
}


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


def data():
    scales = [s for group in grid.GROUPS.values() for s in group]
    return {
        'scale': {SCALE_IDS[s.slug]: entry(s.slug, s) for s in scales},
        'arpeggi': {s.slug: entry(s.slug, s) for group in arp.GROUPS.values() for _, _, s in group},
    }


def text():
    def block(kind, items):
        lines = []
        for key, value in items.items():
            head = json.dumps({'source': value['source'], 'formula': value['formula']}, ensure_ascii=False)[:-1]
            body = ',\n'.join('        ' + json.dumps(p, ensure_ascii=False) for p in value['paths'])
            lines.append(f'      {json.dumps(key)}: {head}, "paths": [\n{body},\n      ]}}')
        return f'    {kind}: {{\n' + ',\n'.join(lines) + ',\n    },\n'
    d = data()
    return ('/**\n'
            ' * Percorsi di un’ottava dell’atlante di Appunti di Pratica (capitoli Scale e Arpeggi), in Do.\n'
            ' * Generato da appunti-pratica/scripts/export_atlas_data.py (ADR 0008 di Pratica, ADR 0019):\n'
            ' * non modificare a mano. Note: [corda (1 = Mi acuto), tasto, semitoni dalla tonica, tipo];\n'
            ' * tipo: root (fondamentale), core (portante o nota guida), other, passing (nota aggiunta).\n'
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
