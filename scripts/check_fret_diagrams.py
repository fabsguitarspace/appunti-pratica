#!/usr/bin/env python3
"""Confronta ogni diagramma della tastiera con la tablatura dello stesso accordo.

Per ogni sorgente in src/lilypond che usa ``\\fret-diagram-verbose`` attaccato a un accordo
(``<...>^\\diagX``), LilyPond interpreta il file con un engraver aggiunto al TabVoice che
annota, istante per istante, i punti del diagramma (``place-fret``, ``open``) e le coppie
corda/tasto che la tablatura stampa davvero (minimumFret, restrainOpenStrings e numeri di
corda compresi). Le due liste devono coincidere.

Uso: scripts/check_fret_diagrams.py [nome.ly ...]   (esce con 1 se trova discrepanze)
"""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / 'src/lilypond'

ENGRAVER = r'''
#(define (fd-check-find m)
  (cond ((and (pair? m) (eq? (car m) fret-diagram-verbose-markup)) (cadr m))
        ((pair? m) (or (fd-check-find (car m)) (fd-check-find (cdr m))))
        (else #f)))
#(define (fd-check-fret m)
  (cond ((string? m) m)
        ((pair? m) (or (fd-check-fret (car m)) (fd-check-fret (cdr m))))
        (else #f)))
#(define FretDiagramCheck_engraver
  (lambda (context)
    (let ((tabs '()) (diags '()))
      (make-engraver
       (acknowledgers
        ((tab-note-head-interface engraver grob source)
         (set! tabs (cons (list (ly:grob-property grob 'staff-position)
                                (fd-check-fret (ly:grob-property grob 'text))) tabs)))
        ((text-script-interface engraver grob source)
         (let ((d (fd-check-find (ly:grob-property grob 'text))))
           (if d (set! diags (cons d diags))))))
       ((stop-translation-timestep engraver)
        (if (pair? diags)
            (format #t "\nFDCHECK ~a ~a ~s ~s\n"
                    (ly:moment-main (ly:context-current-moment context))
                    (length (ly:context-property context 'stringTunings '()))
                    diags tabs))
        (set! tabs '()) (set! diags '()))))))
\layout { \context { \TabVoice \consists #FretDiagramCheck_engraver } }
'''


def diagram_points(text):
    points = {(int(s), int(f)) for s, f in re.findall(r'\(place-fret (\d+) (\d+)', text)}
    points |= {(int(s), 0) for s in re.findall(r'\(open (\d+)\)', text)}
    return points


def check(path, settings, outdir):
    """Restituisce (righe esaminate, discrepanze) per un sorgente."""
    run = subprocess.run(['lilypond', f'-dinclude-settings={settings}', '-dbackend=null',
                          '-o', str(Path(outdir) / path.stem), str(path)],
                         cwd=SOURCES, capture_output=True, text=True)
    lines = [l for l in (run.stdout + run.stderr).splitlines() if l.startswith('FDCHECK ')]
    problems = []
    for line in lines:
        _, moment, strings, rest = line.split(' ', 3)
        strings = int(strings) or 6
        diag_text, _, tab_text = rest.partition(')))')
        diagram = diagram_points(diag_text + ')))')
        tab = {((strings - 1 - int(pos)) // 2 + 1, int(fret))
               for pos, fret in re.findall(r'\((-?\d+) "(\d+)"\)', tab_text)}
        if diagram != tab:
            problems.append(f'{path.name} @ battuta {float(Fraction(moment)) + 1:g}: '
                            f'diagramma {sorted(diagram)} ≠ tablatura {sorted(tab)}')
    if run.returncode and not lines:
        problems.append(f'{path.name}: LilyPond non ha compilato il file')
    return len(lines), problems


def sources(names=()):
    if names:
        return [SOURCES / (n if n.endswith('.ly') else n + '.ly') for n in names]
    return sorted(p for p in SOURCES.glob('*.ly')
                  if re.search(r'\^\s*\\diag', p.read_text(encoding='utf-8')))


def main(names=()):
    files = sources(names)
    with tempfile.TemporaryDirectory(prefix='fret-check-') as tmp:
        settings = Path(tmp) / 'check.ily'
        settings.write_text(ENGRAVER, encoding='utf-8')
        with ThreadPoolExecutor(8) as pool:
            results = list(pool.map(lambda p: (p, *check(p, settings, tmp)), files))
    problems = []
    for path, count, found in results:
        if count == 0 and not found:
            found = [f'{path.name}: nessun diagramma confrontato con la tablatura']
        problems += found
    for p in problems:
        print(p)
    print(f'{len(files)} file, {sum(c for _, c, _ in results)} diagrammi, {len(problems)} discrepanze')
    return problems


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1:]) else 0)
