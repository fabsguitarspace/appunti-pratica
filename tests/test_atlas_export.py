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

    def test_paths_match_tool_catalogs(self):
        node = shutil.which('node')
        if not node:
            self.skipTest('node non disponibile')
        result = subprocess.run([node, '-e', CHECK, str(TOOLS)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [])


if __name__ == '__main__':
    unittest.main()
