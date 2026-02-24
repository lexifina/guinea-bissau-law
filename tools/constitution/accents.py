"""Correction: three words in the Constitution of 2026 that the scan's text layer read without their accents.

Run from the repository root with standard-library Python 3.10 or later:

    python -X utf8 tools/constitution/accents.py            # write the corrected files
    python -X utf8 tools/constitution/accents.py --commit   # ... and commit them on HEAD

The born-digital edition used by tools/constitution/ocr.py and headings.py does not carry these sentences in the
same words, so they were left as read. Each is checked here against the printed gazette itself: the page images of
FAOLEX's scan (SCAN, pages 14 and 26) read again with Tesseract (Portuguese) give "sessão plenária" (art. 78) and
"litígios de carácter social, quer cíveis, quer penais" (art. 138). Each replacement must match exactly once.
--commit makes one commit, Kind: correction, authored as the text's own commits were (noon UTC on 2026-02-24);
committer Lexifina, dated now, never earlier than HEAD's committer date.
"""
import argparse
import datetime as dt
import os
import subprocess
from pathlib import Path

SCAN = 'https://faolex.fao.org/docs/pdf/gbs247821.pdf'
REPLACE = [('art-078.md', 'sessão plenaria da', 'sessão plenária da'),
           ('art-138.md', 'conhecimento de litigios de', 'conhecimento de litígios de'),
           ('art-138.md', 'quer civeis, quer', 'quer cíveis, quer')]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    for name, old, new in REPLACE:
        p = Path('constituicao') / name
        t = p.read_text(encoding='utf-8')
        assert t.count(old) == 1, (name, old)
        p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
    print(f'{len(REPLACE)} words fixed')
    if a.commit:
        git = lambda *x, env=None: subprocess.run(['git', *x], check=True, capture_output=True,
                                                  env=env).stdout.decode('utf-8').strip()
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        when = max(now, dt.datetime.fromisoformat(git('log', '-1', '--format=%cI')) + dt.timedelta(seconds=1))
        sup = git('log', '-1', '--format=%H', '--', 'constituicao')
        env = dict(os.environ, GIT_AUTHOR_NAME='Constituição da República da Guiné-Bissau',
                   GIT_AUTHOR_EMAIL='constituicao-da-republica-da-guine-bissau@guinea-bissau-law.invalid',
                   GIT_AUTHOR_DATE='2026-02-24T12:00:00+00:00', GIT_COMMITTER_DATE=when.isoformat())
        git('add', '--sparse', 'constituicao', 'tools/constitution/accents.py')
        msg = ('Correction: Constituição de 2026, three words read without their accents\n\n'
               '"plenaria" (art. 78) and "litigios", "civeis" (art. 138) read "plenária", "litígios" and "cíveis"\n'
               'on the printed gazette\'s page images. 2 files; no other change.\n\n'
               'tools/constitution/accents.py recreates this commit.\n\n'
               'Kind: correction\nIn-force: 2026-02-24\nCorrects: constituicao 2026-02-24..\n'
               f'Supersedes: {sup}\nReason: accents lost by the scan\'s text layer\nAct-path: constituicao\n'
               f'Source: {SCAN}\n')
        git('-c', 'user.name=Lexifina', '-c', 'user.email=guinea-bissau-law@lexifina.com', 'commit', '-q', '-m', msg,
            env=env)
        print(git('log', '-1', '--format=%H'))


if __name__ == '__main__':
    main()
