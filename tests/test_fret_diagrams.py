"""Ogni diagramma della tastiera coincide con la tablatura dell'accordo a cui è attaccato.

Richiede LilyPond; vedi scripts/check_fret_diagrams.py.
"""
from pathlib import Path
import importlib.util
import shutil
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('check_fret_diagrams', ROOT / 'scripts/check_fret_diagrams.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


@unittest.skipUnless(shutil.which('lilypond'), 'LilyPond non installato')
class FretDiagramsTest(unittest.TestCase):
    def test_diagrams_match_tablature(self):
        self.assertEqual(checker.main(), [])


if __name__ == '__main__':
    unittest.main()
