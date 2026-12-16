"""Atlante degli arpeggi (ADR 0008, analisi 028): catalogo, griglie, schede e audio di riferimento."""
from pathlib import Path
import re
import sys
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import generate_arpeggio_grids as arp
import generate_scale_grids as grid

DOCS = ROOT / 'src/docs'
MUSIC = DOCS / '_static/music'
TUNING = (64, 59, 55, 50, 45, 40)
EXPECTED = {
    '6': (0, 4, 7, 9), '7': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11), 'm6': (0, 3, 7, 9),
    'm7': (0, 3, 7, 10), 'mmaj7': (0, 3, 7, 11), 'm7b5': (0, 3, 6, 10), '7s5': (0, 4, 8, 10),
    'dim7': (0, 3, 6, 9), '69': (0, 4, 7, 9, 14), '9': (0, 4, 7, 10, 14), 'maj9': (0, 4, 7, 11, 14),
    'm69': (0, 3, 7, 9, 14), 'm9': (0, 3, 7, 10, 14), 'mmaj9': (0, 3, 7, 11, 14),
}
ITEMS = [item for group in arp.GROUPS.values() for item in group]


class ArpeggioGridTest(unittest.TestCase):
    def test_catalog_in_chapter_order(self):
        self.assertEqual([s.slug for _, _, s in ITEMS], list(EXPECTED))
        self.assertEqual(list(map(len, arp.GROUPS.values())), [9, 6])
        for _, _, scale in ITEMS:
            with self.subTest(arpeggio=scale.slug):
                self.assertEqual(tuple(scale.degrees), EXPECTED[scale.slug])
                self.assertTrue(set(scale.core.split()) <= set(scale.formula.split()))
                self.assertNotIn('1', scale.core.split())
                self.assertEqual(scale.octave, '9' not in scale.formula.split())

    def test_guide_tones_filled_fifth_and_ninth_empty(self):
        for _, _, scale in ITEMS:
            with self.subTest(arpeggio=scale.slug):
                hollow = set(scale.formula.split()) - set(scale.core.split()) - {'1'}
                expected = set() if scale.slug == 'dim7' else ({'5', '9'} | {'b5', '#5'}) & set(scale.formula.split())
                self.assertEqual(hollow, expected)

    def test_eight_paths_with_real_pitches(self):
        for _, _, scale in ITEMS:
            top = 12 if scale.octave else 14
            panels_total = 0
            for string in (6, 5, 4, 3, 2):
                target = arp.ASSETS / f'{arp.svg_name(scale, string)}.svg'
                with self.subTest(arpeggio=scale.slug, string=string):
                    if string == 2:
                        self.assertFalse(target.exists())
                        continue
                    self.assertEqual(target.read_text(), grid.svg(scale, string))
                    self.assertTrue(target.with_suffix('.pdf').read_bytes().startswith(b'%PDF-'))
                    panels = [e for e in ET.parse(target).iter() if 'data-start-string' in e.attrib]
                    self.assertEqual(len(panels), 2)
                    panels_total += len(panels)
                    seen = set()
                    for panel in panels:
                        path = [(int(e.attrib['data-string']), int(e.attrib['data-fret']), e.attrib['data-degree'])
                                for e in panel if 'data-fret' in e.attrib]
                        pitches = [TUNING[s - 1] + f for s, f, _ in path]
                        self.assertEqual(path[0][0], string)
                        self.assertEqual(pitches[0] % 12, 0)
                        self.assertEqual([p - pitches[0] for p in pitches],
                                         list(scale.degrees) + ([12] if scale.octave else []))
                        self.assertEqual(pitches[-1] - pitches[0], top)
                        self.assertTrue(all(1 <= f <= 22 for _, f, _ in path))
                        self.assertTrue(all(a[0] - b[0] in (0, 1) for a, b in zip(path, path[1:])))
                        limit = 6 if (string == 3 and not scale.octave) else 4
                        self.assertLessEqual(grid.span(path), limit)
                        self.assertNotIn(tuple(path), seen)
                        seen.add(tuple(path))
            self.assertEqual(panels_total, 8, scale.slug)

    def test_cards_regenerable_and_included(self):
        chapter = (DOCS / '5-arpeggi.rst').read_text()
        for group, items in arp.GROUPS.items():
            name = f'arpeggi-{group}.inc'
            self.assertIn(f'.. include:: _includes/{name}', chapter)
            content = (grid.INCLUDES / name).read_text()
            self.assertEqual(content, ''.join(arp.card(*item) for item in items))
            for heading, _, scale in items:
                self.assertIn(f'.. _arpeggio-{scale.slug}:\n\n{heading}\n', content)
        # Le vecchie mappe a spartito restano nel repository ma non nella pagina.
        self.assertNotIn('_static/music/arpeggio-', chapter)

    def test_reference_audio(self):
        for heading, chord, scale in ITEMS:
            stem = arp.audio_name(scale)
            with self.subTest(arpeggio=scale.slug):
                source = (arp.LILYPOND / f'{stem}.ly').read_text()
                self.assertEqual(source, arp.lilypond(heading, chord, scale))
                for ext in ('mp3', 'midi', 'svg', 'pdf'):
                    self.assertTrue((MUSIC / f'{stem}.{ext}').is_file(), f'{stem}.{ext}')
                tab = [(int(s), n) for n, s in re.findall(r"([a-g][sf]*'*)\d\\(\d)", source)]
                frets = [(s, f) for s, f, _ in arp.reference_path(scale)]
                self.assertEqual([s for s, _ in tab[:len(frets)]], [s for s, _ in frets])


if __name__ == '__main__':
    unittest.main()
