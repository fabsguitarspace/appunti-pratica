"""Contract for the 18 + 6 + 4 catalog, including the supplemental blues map."""
from pathlib import Path
import sys
import re
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import generate_scale_grids as gen

EXPECTED = (
    (0,2,4,5,7,9,11), (0,2,4,5,7,9,10), (0,2,3,5,7,9,10),
    (0,1,3,5,6,8,10), (0,2,3,5,6,8,10), (0,2,3,5,6,8,9,11),
    (0,2,4,6,7,9,11), (0,2,4,6,8,9,11), (0,1,3,4,6,7,9,10),
    (0,2,4,5,7,8,10), (0,1,3,4,6,8,10), (0,1,4,5,7,8,10),
    (0,2,4,6,7,9,10), (0,2,4,6,8,10), (0,2,3,5,7,9,11),
    (0,2,3,5,7,8,10), (0,1,3,5,7,8,10), (0,1,3,5,7,9,10),
    (0,2,4,7,9), (0,3,5,7,10), (0,3,5,7,9), (0,2,4,7,10),
    (0,3,5,6,10), (0,1,4,7,9), (0,3,5,6,7,10),
    (0,2,4,5,7,9,10,11), (0,2,4,5,7,8,9,11),
    (0,2,3,5,7,9,10,11), (0,2,3,4,5,7,9,10),
)


class GridTest(unittest.TestCase):
    def test_exact_catalog(self):
        scales = [s for group in gen.GROUPS.values() for s in group]
        self.assertEqual(list(map(len, gen.GROUPS.values())), [18,6,1,4])
        self.assertEqual(len(set(s.slug for s in scales)), 29)
        self.assertEqual([tuple(s.degrees) for s in scales], list(EXPECTED))
        for s in scales:
            self.assertEqual(len(s.degrees), len(s.formula.split()))
            self.assertTrue(set(s.core.split() + s.passing.split()) <= set(s.formula.split()))

    def test_all_markers_match_real_frets_and_rendered_labels(self):
        tuning = (64,59,55,50,45,40)
        for name, group in gen.GROUPS.items():
            for scale in group:
                diagram_count = 0
                n = 2 if name == "pentatoniche" else 3
                for string, count in ((6,n),(5,n),(4,n),(3,n),(2,1)):
                    with self.subTest(scale=scale.slug, string=string):
                        target = gen.ASSETS / f'{scale.slug}-c{string}.svg'
                        self.assertEqual(target.read_text(), gen.svg(scale, string))
                        self.assertTrue(target.with_suffix('.pdf').read_bytes().startswith(b'%PDF-'))
                        tree = ET.parse(target)
                        panels = [e for e in tree.iter() if 'data-start-string' in e.attrib]
                        self.assertEqual(len(panels), count)
                        diagram_count += len(panels)
                        paths = set()
                        for panel in panels:
                            actual = []
                            pitches = []
                            for element in panel:
                                if 'data-fret' not in element.attrib:
                                    continue
                                s, f = (int(element.attrib[k]) for k in ('data-string','data-fret'))
                                d = element.attrib['data-degree']
                                self.assertEqual(int(element.attrib['data-order']), len(actual))
                                self.assertGreaterEqual(f, 1)
                                self.assertLessEqual(f, 22)
                                self.assertEqual(list(element)[1].text, gen.pretty(d))
                                actual.append((s,f,d))
                                pitches.append(tuning[s-1]+f)
                            self.assertEqual(actual[0][0], string)
                            self.assertEqual(pitches[0]%12, 0)
                            self.assertEqual(pitches[-1]-pitches[0], 12)
                            self.assertEqual([p-pitches[0] for p in pitches], list(scale.degrees)+[12])
                            self.assertEqual([p[2] for p in actual], list(scale.degrees.values())+['1'])
                            self.assertEqual(len(set((s,f) for s,f,d in actual)), len(actual))
                            self.assertTrue(all(a[0]-b[0] in (0,1) for a,b in zip(actual,actual[1:])))
                            self.assertLessEqual(gen.span(actual), {6:4,5:4,4:4,3:5,2:7}[string])
                            self.assertNotIn(tuple(actual), paths)
                            paths.add(tuple(actual))
                self.assertEqual(diagram_count, 9 if name == "pentatoniche" else 13)

    def test_catalog_included_and_three_sections(self):
        chapter = (ROOT / 'src/docs/4-scale.rst').read_text()
        self.assertEqual(re.findall(r'^([^\n]+)\n-{4,}$', chapter, re.M),
                         ['18 scale/accordo fondamentali', 'Scale pentatoniche', 'Scale bebop'])
        for group, scales in gen.GROUPS.items():
            name = f'scale-{group}.inc'
            self.assertIn(f'.. include:: _includes/{name}', chapter)
            content = (gen.INCLUDES / name).read_text()
            self.assertEqual(content, ''.join(map(gen.card, scales)))
            for scale in scales:
                for string in (6,5,4,3,2):
                    self.assertIn(f'_diagrams/scale/{scale.slug}-c{string}.*', content)

    def test_bebop_downbeats(self):
        for scale, expected in zip(gen.BEBOPS, ({0,4,7,10},{0,4,7,9},{0,3,7,10},{0,3,5,9})):
            descent = [12] + sorted(set(scale.degrees)-{0}, reverse=True)
            self.assertEqual({p%12 for p in descent[::2]}, expected)


if __name__ == '__main__':
    unittest.main()
