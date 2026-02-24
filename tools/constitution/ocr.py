"""Correction: remove the scan's masthead and watermarks and fix misread words in the Constitution of 2026.

Run from the repository root, with standard-library Python 3.10 or later and poppler's `pdftotext`:

    python -X utf8 tools/constitution/ocr.py --src DIR            # write the corrected files
    python -X utf8 tools/constitution/ocr.py --src DIR --commit   # ... and commit them on HEAD

constituicao/ holds the Constitution published in the Boletim Oficial of 24 February 2026 as read from FAOLEX's
scan of the printed gazette, with the accents restored by tools/constitution/diacritics.py. The scan's text
layer still carries things that are not the law's text, and words misread letter by letter.

What it does:

1. Fetches into DIR (unless already there) the born-digital edition of the Constitution published as a
   supplement to the Boletim Oficial (SOURCE; sha256 checked) and extracts its words with `pdftotext`.
2. preambulo.md: drops the gazette's masthead, summary and the law's own title (everything before the
   Preamble's first words, "O Estado da Guiné-Bissau"), checking that those words open the edition's Preamble.
3. Every file: drops the scanning app's watermark ("CamScanner", with the page's date line where it follows;
   a line holding nothing else goes with it), then fixes the phrases in PHRASES ("Pode Loca").
4. Every word that is not in the edition (case ignored) and is not in KEEP, a heading word with one letter in
   lower case ("TíTULO") and a "0" before a word get a candidate: the scan's misreadings in FIXED ("só" for
   "sé", "sû", "sd", "s6"; "lhe" for "Ihe"; "não" for "ndo"; ...), else an edition word of the same letters
   with other accents, else one of about the same letters (difflib ratio >= 0.7, never singular for plural),
   or, for a word glued to a leading "A", the two words. A candidate is used if the edition has the same three
   words in a row (the word before, the candidate, the word after; case ignored) and no other candidate does;
   if none does, if the edition has it next to the same word on one side and no other candidate does.
   Everything else is left as read and listed. For "I" read as "l" and "0" as "O" (LOWER) the case follows
   the sentence.
5. Checks that each file's words differ from before only in the changes listed, and reports them.
6. --commit: one commit, Kind: correction, authored as the text's own commit was (noon UTC on 2026-02-24);
   committer Lexifina, dated now, never earlier than HEAD's committer date.
"""
import argparse
import collections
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
WORD = re.compile(r'\w+')
WATERMARK = re.compile(r"[ \t]*(?:@[ \t]*)?CamScanner'?(?:[ \t]+\d{1,2} DE FEVEREIRO DE 2026)?(?=\s)")
WATERMARK_LINE = re.compile(r"^[ \t]*(?:@[ \t]*)?CamScanner'?(?:[ \t]+\d{1,2} DE FEVEREIRO DE 2026)?[ \t]*\n", re.M)
PREAMBLE = 'O Estado da Guiné-Bissau'
FIXED = {'sé': ['só'], 'sû': ['só'], 'sd': ['só'], 's6': ['só'], 'il': ['II'], 'iil': ['III'], 'ni': ['III'],
         'ihe': ['lhe'], 'ihes': ['lhes'], 'iho': ['lho'], 'ndo': ['não'], '0s': ['os'], '6rgao': ['órgão'],
         'ôérgão': ['órgão'], 'ôérgãos': ['órgãos'], 'üûltimo': ['último'], 'coagéo': ['coação'],
         'paraa': ['para', 'a'], 'alindependéncia': ['a', 'independência'], 'loca': ['local'], '0': ['o']}
LOWER = {'ihe', 'ihes', 'iho', '0s', '0'}
PHRASES = {'Pode Loca': 'Poder Local'}
# Portuguese words where the edition has another word or spelling: the scan's wording stands
KEEP = {'habilitação', 'exceptuam', 'criados', 'quer', 'penais'}


def strip(w: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if not unicodedata.combining(c))


def files(root: Path) -> list:
    d = root / 'constituicao'
    names = ['preambulo.md'] + sorted(p.name for p in d.glob('art-*.md'))
    return [d / n for n in names] + sorted((d / 'anexo-1').glob('*.md'))


def cased(model: str, w: str) -> str:
    if w.isupper():
        return w
    if model.isupper() and sum(ch.isalpha() for ch in model) > 1:
        return w.upper()
    return w[0].upper() + w[1:] if model[0].isupper() else w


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
    theirs = [w.lower() for w in WORD.findall(ref)]
    vocab = collections.Counter(theirs)
    by_strip = collections.defaultdict(set)
    for w in vocab:
        by_strip[strip(w)].add(w)
    tri = set(zip(theirs, theirs[1:], theirs[2:]))
    bi = set(zip(theirs, theirs[1:]))
    if WORD.findall(PREAMBLE.lower()) != theirs[theirs.index('preâmbulo') + 1:][:5]:
        sys.exit('the edition\'s Preamble does not open with ' + PREAMBLE)

    def candidates(w: str) -> list:
        lw = w.lower()
        if lw in FIXED:
            return [FIXED[lw]]
        if lw in vocab:  # a heading word with one letter misread in lower case ("TíTULO")
            return [[w.upper()]]
        out = [[c] for c in by_strip.get(strip(w), ())]
        if not out and len(w) >= 3:
            sw = strip(w)
            out = [[c] for c in vocab if abs(len(c) - len(w)) <= 1 and c[0] == sw[0]
                   and sw.rstrip('s') != strip(c).rstrip('s')  # never singular for plural or back
                   and difflib.SequenceMatcher(None, sw, strip(c)).ratio() >= 0.7]
        if w[0] == 'A' and len(w) > 2:
            out += [['a', c] for c in by_strip.get(strip(w[1:]), ())]
        return out

    changes, left = [], collections.Counter()
    for p in files(Path('.')):
        old = p.read_text(encoding='utf-8')
        t = old
        if p.name == 'preambulo.md':
            head, body = t.split('\n', 1)
            i = body.index(PREAMBLE)
            dropped = body[:i]
            if 'Boletim Oficial' not in dropped or len(dropped) > 2000:
                sys.exit('preambulo.md: masthead not where expected')
            t = head + '\n\n' + body[i:]
            changes.append((p.name, 'masthead', f'{len(WORD.findall(dropped))} words'))
        n = len(WATERMARK.findall(t))
        if n:
            t = WATERMARK.sub('', WATERMARK_LINE.sub('', t))
            changes.append((p.name, 'watermark', str(n)))
        for wrong, right in PHRASES.items():  # gate: the edition has the phrase, with the words around it
            for m in list(re.finditer(rf'(?<!\w){wrong}(?!\w)', t))[::-1]:
                around = WORD.findall(t[:m.start()])[-1:] + right.split() + WORD.findall(t[m.end():])[:1]
                seq = [x.lower() for x in around]
                if all((seq[j], seq[j + 1], seq[j + 2]) in tri for j in range(len(seq) - 2)):
                    t = t[:m.start()] + right + t[m.end():]
                    changes.append((p.name, wrong, right))
        toks = list(WORD.finditer(t))
        out, pos, fixed = [], 0, {}
        for k, m in enumerate(toks):
            w = m.group()
            mixed = len(w) >= 3 and w[0].isupper() and not w.isupper() and sum(map(str.isupper, w)) >= len(w) - 1
            prev = toks[k - 1].group().lower() if k else None
            nxt = toks[k + 1].group().lower() if k + 1 < len(toks) else None
            zero = w == '0' and nxt is not None and nxt.isalpha() and t[m.end():m.end() + 1] == ' '
            if not mixed and not zero and (w.lower() in vocab or w.lower() in KEEP or w.isdigit()):
                continue
            cands = candidates(w)
            ok = []
            for c in cands:  # first gate: the edition has the same three words in a row
                seq = [prev, *(x.lower() for x in c), nxt]
                if None not in seq and all((seq[j], seq[j + 1], seq[j + 2]) in tri for j in range(len(seq) - 2)):
                    ok.append(c)
            if not ok:  # second gate: the edition has the word next to the same word, on one side
                ok = [c for c in cands if (prev, c[0].lower()) in bi or (c[-1].lower(), nxt) in bi]
            if len(ok) != 1:
                left[w] += 1
                continue
            c = ok[0]
            if len(c) == 2 and c[0] == 'a' and w[0] == 'A' and strip(w[1:]) == strip(c[1]):
                new = 'A ' + cased(w[1:], c[1])
            else:
                new = ' '.join([cased(w, c[0])] + c[1:])
            if w.lower() in LOWER:  # "I" read for "l", "0" for "O": the case follows the sentence
                start = re.search(r'(^|\n|[.:;]\s|\d\.\s*|\w\)\s)\s*$', t[max(0, m.start() - 6):m.start()])
                new = new[0].upper() + new[1:] if start else new.lower()
            out.append(t[pos:m.start()] + new)
            pos = m.end()
            fixed[k] = new
            changes.append((p.name, w, new))
        before, t = t, ''.join(out) + t[pos:]
        want = [x for k, m in enumerate(toks) for x in WORD.findall(fixed.get(k, m.group()))]
        if WORD.findall(t) != want:  # gate: only the listed words changed
            sys.exit(f'{p.name}: words changed beyond the list')
        if before.replace(' ', '').count('\n') != t.replace(' ', '').count('\n'):
            sys.exit(f'{p.name}: line count changed')
        if t != old:
            p.write_text(t, encoding='utf-8', newline='\n')
    words = [c for c in changes if c[1] not in ('masthead', 'watermark')]
    print(f'{len(words)} words fixed; watermarks in {sum(1 for c in changes if c[1] == "watermark")} files; '
          f'masthead dropped')
    for c in words:
        print(f'  {c[0]}: {c[1]} -> {c[2]}')
    print('left as read: ' + ' '.join(f'{w}({n})' for w, n in sorted(left.items())))
    if a.commit:
        git = lambda *x, env=None: subprocess.run(['git', *x], check=True, capture_output=True,
                                                  env=env).stdout.decode('utf-8').strip()
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        when = max(now, dt.datetime.fromisoformat(git('log', '-1', '--format=%cI')) + dt.timedelta(seconds=1))
        sup = git('rev-parse', 'HEAD')
        env = dict(os.environ, GIT_AUTHOR_NAME='Constituição da República da Guiné-Bissau',
                   GIT_AUTHOR_EMAIL='constituicao-da-republica-da-guine-bissau@guinea-bissau-law.invalid',
                   GIT_AUTHOR_DATE='2026-02-24T12:00:00+00:00', GIT_COMMITTER_DATE=when.isoformat())
        git('add', '--sparse', 'constituicao', 'tools/constitution/ocr.py')
        nfiles = len({c[0] for c in changes})
        msg = ('Correction: Constituição de 2026, gazette masthead, scanner watermarks and misread words\n\n'
               'preambulo.md printed the Boletim Oficial\'s masthead, summary and the law\'s title before the\n'
               'Preamble; the scanning app\'s watermark ("CamScanner", with the page date) sat inside Articles.\n'
               f'Both are removed. {len(words)} words misread letter by letter take the born-digital edition\'s\n'
               'reading, each only where that edition has the same words around it. '
               f'{nfiles} files; no other change.\n\n'
               'tools/constitution/ocr.py recreates this commit.\n\n'
               'Kind: correction\nIn-force: 2026-02-24\nCorrects: constituicao 2026-02-24..\n'
               f'Supersedes: {sup}\nReason: masthead, watermarks and words misread by the scan\'s text layer\n'
               'Act-path: constituicao\n'
               f'Source: {SOURCE}\nSource: https://faolex.fao.org/docs/pdf/gbs247821.pdf\n')
        git('-c', 'user.name=Lexifina', '-c', 'user.email=guinea-bissau-law@lexifina.com', 'commit', '-q', '-m', msg,
            env=env)
        print(git('log', '-1', '--format=%H'))


if __name__ == '__main__':
    main()
