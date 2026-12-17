"""Percorsi esportati verso appunti-strumenti (ADR 0008, D8): file aggiornato e coerente con gli strumenti."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import export_atlas_data as export
import generate_arpeggio_grids as arp
import generate_scale_grids as grid
import re

TOOLS = ROOT.parent / 'appunti-strumenti'

CHECK = r"""
const tools = process.argv[1];
const T = require(tools + '/js/theory.js'); globalThis.Theory = T;
const L = require(tools + '/js/link.js');
const C = require(tools + '/js/chords.js');
const A = require(tools + '/js/atlas-data.js');
const scales = new Map(T.catalog().map((s) => [L.slug(s.name), T.semitones(s)]));
const chords = new Map(C.catalog().map((q) => [q.id, C.semitones(q)]));
const problems = [];
for (const [kind, items, catalog] of [['scale', A.scale, scales], ['arpeggi', A.arpeggi, chords]]) {
  for (const [id, entry] of Object.entries(items)) {
    const semis = catalog.get(id);
    if (!semis) { problems.push(`${kind}: ${id} non è nel catalogo dello strumento`); continue; }
    const want = [...new Set(semis.map((s) => s % 12))].sort((a, b) => a - b).join(',');
    for (const p of entry.paths) {
      const got = [...new Set(p.notes.map((n) => n[2] % 12))].sort((a, b) => a - b).join(',');
      if (got !== want) problems.push(`${kind}: ${id} corda ${p.string}.${p.n}: ${got} invece di ${want}`);
    }
  }
}
process.stdout.write(JSON.stringify(problems));
"""


@unittest.skipUnless(TOOLS.is_dir(), 'appunti-strumenti non presente accanto al volume')
class AtlasExportTest(unittest.TestCase):
    def test_file_is_current(self):
        self.assertEqual(export.TARGET.read_text(encoding='utf-8'), export.text(),
                         'atlas-data.js non aggiornato: esegui python scripts/export_atlas_data.py')

    def test_every_volume_collection_exported(self):
        d = export.data()
        self.assertEqual(len(d['scale']), 29)
        self.assertEqual(len(d['arpeggi']), 15)
        self.assertEqual(sorted(v['source'] for v in d['scale'].values()), sorted(export.SCALE_IDS))

    def test_reference_chord(self):
        """ADR 0021: accordo di riferimento, gradi portanti e note aggiunte di ogni scheda."""
        for tool_id, e in export.data()['scale'].items():
            formula = e['formula']
            self.assertIn(e['chordRoot'], formula, tool_id)
            self.assertTrue(e['chord'], tool_id)
            self.assertTrue(e['core'] and set(e['core']) <= set(formula), tool_id)
            self.assertLessEqual(set(e['passing']), set(formula), tool_id)
            for p in e['paths']:
                for _, _, semis, kind in p['notes']:
                    degree = formula[[grid.semis(d) for d in formula].index(semis % 12)]
                    want = ('root' if degree == '1' else 'passing' if degree in e['passing']
                            else 'core' if degree in e['core'] else 'other')
                    self.assertEqual(kind, want, (tool_id, degree))
        d = export.data()['scale']
        self.assertEqual((d['pentatonica-maggiore-b2']['chordRoot'], d['pentatonica-maggiore-b2']['chord']), ('6', '7(♯9)'))
        self.assertEqual((d['alterata']['chordRoot'], d['alterata']['chord']), ('1', '7alt'))

    def test_paths_match_tool_catalogs(self):
        node = shutil.which('node')
        if not node:
            self.skipTest('node non disponibile')
        result = subprocess.run([node, '-e', CHECK, str(TOOLS)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [])


class CardLinkTest(unittest.TestCase):
    """Ogni scheda apre lo strumento sul proprio percorso (link emessi dai generatori)."""
    LINK = re.compile(r':strumento:`Apri nello strumento \w+ <(\w+)\.html#v=1&(?:scale|chord)=([\w-]+)&root=C&[^>]*&path=([2-6]-[1-3])&')

    def links(self, prefix):
        return [m for f in sorted(grid.INCLUDES.glob(prefix + '-*.inc'))
                for m in self.LINK.findall(f.read_text(encoding='utf-8'))]

    def test_scale_cards(self):
        scales = [s for group in grid.GROUPS.values() for s in group]
        got = sorted(self.links('scale'))
        want = sorted(('scale', export.SCALE_IDS[s.slug], grid.first_path(s)) for s in scales)
        self.assertEqual(got, want)

    def test_arpeggio_cards_open_the_audio_path(self):
        items = [s for group in arp.GROUPS.values() for _, _, s in group]
        self.assertEqual(sorted(self.links('arpeggi')), sorted(('arpeggi', s.slug, arp.AUDIO_PATH) for s in items))
        string, n = map(int, arp.AUDIO_PATH.split('-'))
        for s in items:
            path = next(p for p in export.paths(s) if (p['string'], p['n']) == (string, n))
            self.assertEqual([(x[0], x[1]) for x in path['notes']], [(x[0], x[1]) for x in arp.reference_path(s)], s.slug)

    def test_paths_exist_in_export(self):
        d = export.data()
        for page, item, path in self.links('scale') + self.links('arpeggi'):
            entry = d['scale' if page == 'scale' else 'arpeggi'][item]
            self.assertIn(path, {f"{p['string']}-{p['n']}" for p in entry['paths']}, (item, path))


if __name__ == '__main__':
    unittest.main()
