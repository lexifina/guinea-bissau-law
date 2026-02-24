"""Correction: restore the accents the scan's text layer misread in the Constitution of 2026 (constituicao/).

Run from the repository root, with standard-library Python 3.10 or later and poppler's `pdftotext`:

    python -X utf8 tools/constitution/diacritics.py --src DIR            # write the corrected files
    python -X utf8 tools/constitution/diacritics.py --src DIR --commit   # ... and commit them on HEAD

constituicao/ holds the Constitution published in the Boletim Oficial of 24 February 2026 as read from FAOLEX's
scan of the printed gazette (commit 5bb8994). The scan's text layer misreads accented vowels: "ã" as "ä",
"á" as "é", and accents dropped ("Republica", "democratica", "unitéria" for "República", "democrática",
"unitária").

What it does:

1. Fetches into DIR (unless already there) the born-digital edition of the Constitution published as a
   supplement to the Boletim Oficial (SOURCE; sha256 checked) and extracts its text with `pdftotext`.
2. Aligns each file of constituicao/ (preambulo.md, art-NNN.md, anexo-1/) with the edition's words (difflib,
   on the words with accents removed, then every vowel alike inside differing runs), within a window around
   the file's longest exact match, so no word is matched with another Article.
3. Changes a word only where the two editions say the same thing: an aligned word that differs from the
   edition's word only in accented vowels or c/ç (same length, every other letter equal, and at each differing
   place one of the two letters accented) takes the edition's accents, keeping its own upper/lower case;
   one- and two-letter words ("e"/"é", "a"/"à") only inside a run of three or more aligned words. Any "ä" left
   (never Portuguese; the scan's reading of "ã") becomes "ã". Nothing else changes: no word is added, removed
   or reordered, and where the editions differ in wording (arts 88, 100, 136-146, 153) words outside the
   aligned runs keep their reading. A few misreadings with no aligned word stay (e.g. "sé" for "só").
4. Reports the count of changed words and files and checks that every file is as before but for vowels.
5. --commit: one commit, Kind: correction, authored as commit 5bb8994 was (noon UTC on 2026-02-24); committer
   Lexifina, dated now, never earlier than HEAD's committer date.
"""
import argparse
import datetime as dt
import difflib
import hashlib
import os
import re
import subprocess
import sys
import unicodedata
import urllib.request
from pathlib import Path

SOURCE = 'https://constitutionnet.org/sites/default/files/2026-08/SUP%20B.O%2008_26.pdf'
SHA256 = 'eebbd3322d83c220f21170b80ca65a7df4e29bdb098555f9bf6953d9f9e1f884'
SUPERSEDES = '5bb8994'
WORD = re.compile(r'\w+')
VOWELS = set('aeiouc')


def base(c: str) -> str:
    return unicodedata.normalize('NFD', c)[0].lower()


def strip(w: str) -> str:
    return ''.join(base(c) for c in w)


def accented(c: str) -> bool:
    return len(unicodedata.normalize('NFD', c)) > 1


def merge(ours: str, theirs: str):
    """`ours` with the accents of `theirs`, or None if they differ in more than accents."""
    if len(ours) != len(theirs) or ours == theirs:
        return None
    out = []
    for o, t in zip(ours, theirs):
        if o == t or base(o) == base(t) and not accented(o) and not accented(t):
            out.append(o)
            continue
        if not (accented(o) or accented(t)) or base(o) not in VOWELS or base(t) not in VOWELS:
            return None
        if base(o) != base(t) and not accented(o):
            return None  # a plain letter replaced by another letter is not an accent misread
        out.append(t.upper() if o.isupper() else t.lower())
    return ''.join(out)


def files(root: Path) -> list:
    d = root / 'constituicao'
    names = ['preambulo.md'] + sorted(p.name for p in d.glob('art-*.md'))
    return [d / n for n in names] + sorted((d / 'anexo-1').glob('*.md'))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True, type=Path)
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    pdf = a.src / 'bo-sup-08-2026.pdf'
    if not pdf.exists():
        a.src.mkdir(parents=True, exist_ok=True)
        pdf.write_bytes(urllib.request.urlopen(SOURCE, timeout=300).read())
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != SHA256:
        sys.exit(f'{pdf}: sha256 differs from {SHA256}')
    ref = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(pdf), '-'], capture_output=True).stdout.decode('utf-8')
    theirs = WORD.findall(ref)
    paths = files(Path('.'))
    texts = [p.read_text(encoding='utf-8') for p in paths]
    edits = {}
    loose = lambda w: re.sub('[aeiou]', 'a', strip(w))  # an "é" read for an "á" changes the unaccented word
    sm = difflib.SequenceMatcher(None, autojunk=False)
    sm.set_seq2([strip(w) for w in theirs])
    for fi, t in enumerate(texts):  # file by file: the edition's text layer does not keep the page order
        ours = list(WORD.finditer(t))

        def take(i1, i2, j1):
            for k in range(i2 - i1):
                if len(ours[i1 + k].group()) < 3 and i2 - i1 < 3:
                    continue  # "e"/"é", "a"/"à": only inside a run of three or more aligned words
                new = merge(ours[i1 + k].group(), theirs[j1 + k])
                if new:
                    edits.setdefault(fi, []).append((ours[i1 + k].start(), ours[i1 + k].end(), new))

        keys = [strip(m.group()) for m in ours]
        sm.set_seq1(keys)
        anchor = sm.find_longest_match(0, len(keys), 0, len(theirs))
        if anchor.size < 5:
            continue
        # align only with the edition's text around the anchor, so no word is matched with another Article
        lo = max(0, anchor.b - anchor.a - 50 - len(keys) // 2)
        hi = min(len(theirs), anchor.b + len(keys) - anchor.a + 50 + len(keys) // 2)
        win = difflib.SequenceMatcher(None, keys, [strip(w) for w in theirs[lo:hi]], autojunk=False)
        for tag, i1, i2, j1, j2 in ((t, a1, a2, b1 + lo, b2 + lo) for t, a1, a2, b1, b2 in win.get_opcodes()):
            if tag == 'equal':
                take(i1, i2, j1)
            elif tag == 'replace':  # realign the differing run with every vowel alike
                sub = difflib.SequenceMatcher(None, [loose(m.group()) for m in ours[i1:i2]],
                                              [loose(w) for w in theirs[j1:j2]], autojunk=False)
                for t2, a1, a2, b1, b2 in sub.get_opcodes():
                    if t2 == 'equal':
                        take(i1 + a1, i1 + a2, j1 + b1)
    changed = umlaut = 0
    for fi in range(len(paths)):
        t = texts[fi]
        for s, e, new in sorted(edits.get(fi, []), reverse=True):
            t = t[:s] + new + t[e:]
            changed += 1
        umlaut += t.count('ä') + t.count('Ä')  # never Portuguese: the scan's reading of "ã" where unaligned
        t = t.replace('ä', 'ã').replace('Ä', 'Ã')
        if t == texts[fi]:
            continue
        edits.setdefault(fi, [])
        old, now = re.sub(r'\s', '', texts[fi]), re.sub(r'\s', '', t)
        if len(old) != len(now) or any(x != y and not (base(x) in VOWELS and base(y) in VOWELS)
                                       for x, y in zip(old, now)):
            sys.exit(f'{paths[fi]}: letters changed beyond accented vowels')
        paths[fi].write_text(t, encoding='utf-8', newline='\n')
    print(f'{changed} words in {len(edits)} of {len(paths)} files given the edition\'s accents; {umlaut} other "ä" read as "ã"')
    if a.commit:
        git = lambda *x, env=None: subprocess.run(['git', *x], check=True, capture_output=True,
                                                  env=env).stdout.decode('utf-8').strip()
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        when = max(now, dt.datetime.fromisoformat(git('log', '-1', '--format=%cI')) + dt.timedelta(seconds=1))
        sup = git('rev-parse', SUPERSEDES)
        env = dict(os.environ, GIT_AUTHOR_NAME='Constituição da República da Guiné-Bissau',
                   GIT_AUTHOR_EMAIL='constituicao-da-republica-da-guine-bissau@guinea-bissau-law.invalid',
                   GIT_AUTHOR_DATE='2026-02-24T12:00:00+00:00', GIT_COMMITTER_DATE=when.isoformat())
        git('add', '--sparse', 'constituicao', 'tools/constitution/diacritics.py')
        msg = ('Correction: Constituição de 2026, accents misread by the scan restored\n\n'
               f'The text read from the scan of the Boletim Oficial (commit {sup[:7]}) had "ä" for "ã", "é" for\n'
               '"á" and dropped accents. Each such word now takes the accents of the born-digital edition of\n'
               'the Constitution (supplement to the Boletim Oficial), only where the two editions say the same\n'
               f'thing ({changed} words); {umlaut} other "ä" become "ã". {len(edits)} files; no other change.\n\n'
               'tools/constitution/diacritics.py recreates this commit.\n\n'
               'Kind: correction\nIn-force: 2026-02-24\nCorrects: constituicao 2026-02-24..\n'
               f'Supersedes: {sup}\nReason: accented vowels misread by the scan\'s text layer\n'
               'Act-path: constituicao\n'
               f'Source: {SOURCE}\nSource: https://faolex.fao.org/docs/pdf/gbs247821.pdf\n')
        git('-c', 'user.name=Lexifina', '-c', 'user.email=guinea-bissau-law@lexifina.com', 'commit', '-q', '-m', msg,
            env=env)
        print(git('log', '-1', '--format=%H'))


if __name__ == '__main__':
    main()
