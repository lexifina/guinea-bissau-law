"""Correction: article headings split by the scan, the next law's text, and misread numerals in the Constitution of 2026.

Run from the repository root, with standard-library Python 3.10 or later and poppler's `pdftotext`:

    python -X utf8 tools/constitution/headings.py --src DIR            # write the corrected files
    python -X utf8 tools/constitution/headings.py --src DIR --commit   # ... and commit them on HEAD

constituicao/ holds the Constitution published in the Boletim Oficial of 24 February 2026 (supplement to no. 8) as
read from FAOLEX's scan of the printed gazette, with tools/constitution/diacritics.py and ocr.py applied. The scan's
text layer still has:

1. Article headings printed on two lines in the gazette, cut after the first line: the rest of the heading stands
   as the first line of the article (MERGE_LINE) or is run into its first sentence (MERGE_GLUED). Each heading
   takes its second part back. The full heading is checked against the born-digital edition of the same supplement
   (SOURCE, sha256 checked): it must appear, accents, case and spacing ignored, after that article's number,
   except where the scan's own word differs from that edition (OWN_WORD), when the second part alone must.
2. The text of the next law in the same supplement, Lei n.º 06/2026 (Comissão Nacional de Eleições), after the
   Constitution's promulgation formula: its title line at the end of art-152.md and its articles 1 and 2 in
   anexo-1/. They are removed; the Constitution ends with "Horta INTA-A." in both editions.
3. Single characters misread (REPLACE): "0)" for the alínea "o)" (between n) and p) in both articles), "|" for
   the Roman numeral "I" after TÍTULO/CAPÍTULO, and two words that lost their accents, each checked against the
   edition in the same place.

Then constituicao/README.md's table takes each file's heading as it now reads and drops the removed files, and the script
checks that the words of each file differ from before only as listed. --commit makes one commit, Kind: correction,
authored as the text's own commits were (noon UTC on 2026-02-24); committer Lexifina, dated now, never earlier
than HEAD's committer date.
"""
import argparse
import datetime as dt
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
SCAN = 'https://faolex.fao.org/docs/pdf/gbs247821.pdf'
MERGE_LINE = [6, 21, 23, 24, 28, 29, 30, 31, 32, 34, 41, 42, 46, 50, 61, 64, 77, 80, 81, 83, 84, 91, 109, 112, 122,
              130, 132, 143]
MERGE_GLUED = {13: 'conquistas do povo', 18: 'a lei', 33: 'deslocação', 37: 'e de seus agentes',
               56: 'pelo Estado', 68: 'elegibilidade', 73: 'escrutínio', 78: 'República eleito',
               102: 'Programa do Governo', 105: 'eventuais', 107: 'Governo nas sessões', 115: 'do Governo',
               126: 'Autarquias', 134: 'impostos diretos', 140: 'justiça'}
# the scan's heading has a word the edition spells otherwise ("das" / "da", "inteletual" / "intelectual")
OWN_WORD = {6, 30}
REPLACE = [('art-080.md', '\n0) Presidir', '\no) Presidir'), ('art-098.md', '\n0) Conceder', '\no) Conceder'),
           ('preambulo.md', 'TÍTULO | PRINCÍPIOS', 'TÍTULO I PRINCÍPIOS'),
           ('art-066.md', 'CAPITULO | DOS', 'CAPÍTULO I DOS'), ('art-145.md', 'CAPÍTULO | DA', 'CAPÍTULO I DA'),
           ('art-058.md', '(Saúde Publica)', '(Saúde Pública)')]
SPILL = 'Lei n.° 06/2026 LEI DA COMISSÃO NACIONAL DE ELEIÇÕES'
END = 'General de Exército Horta INTA-A.'
WORD = re.compile(r'\w+')
HEAD = re.compile(r'^# Artigo (\d+)\.º \((.*)\)$')


def flat(s: str) -> str:
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'\s+', ' ', ''.join(c for c in s if not unicodedata.combining(c))).strip()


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
    text = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(pdf), '-'], capture_output=True).stdout.decode()
    raw = re.sub(r'\s+', ' ', text)
    ed = flat(text)
    ed = ed[:ed.index('promulgado em 06 de fevereiro de 2026')]
    pos = {}
    for m in re.finditer(r'artigo ?(\d+)\. ?[º°]', ed):
        pos.setdefault(int(m.group(1)), []).append(m.end())

    d = Path('constituicao')
    before = {p: p.read_text(encoding='utf-8') for p in [d / 'preambulo.md', *sorted(d.glob('art-*.md'))]}
    after = dict(before)
    heads, expect = {}, {p: WORD.findall(t) for p, t in before.items()}
    for n in MERGE_LINE + list(MERGE_GLUED):
        p = d / f'art-{n:03d}.md'
        lines = after[p].split('\n')
        m = HEAD.match(lines[0])
        assert m and int(m.group(1)) == n and lines[1] == '', p
        if n in MERGE_GLUED:
            frag = MERGE_GLUED[n]
            assert lines[2].startswith(frag + ' ') and lines[2][len(frag) + 1].isupper(), p
            lines[2] = lines[2][len(frag) + 1:]
        else:
            frag = lines[2]
            assert frag[0].isalpha() and len(frag) < 60 and frag[-1] not in '.;:' and lines[3] == '', p
            del lines[2:4]
        head = f'{m.group(2).rstrip()} {frag}'
        win = ' | '.join(ed[k:k + 400] for k in pos[n]) if n in pos else ed
        if flat(head) not in win and not (n in OWN_WORD and flat(frag) in win):
            sys.exit(f'{p}: heading "{head}" not in the edition after its article number')
        lines[0] = f'# Artigo {n}.º ({head})'
        after[p] = '\n'.join(lines)
        heads[p.name] = f'Artigo {n}.º ({head})'
    for name, old, new in REPLACE:
        p = d / name
        assert after[p].count(old) == 1, (p, old)
        after[p] = after[p].replace(old, new)
        assert new.strip('\n()') in raw, new  # the edition reads the same, accents and case included
        old_w, new_w = WORD.findall(old), WORD.findall(new)
        e = expect[p]
        i = next(k for k in range(len(e)) if e[k:k + len(old_w)] == old_w)
        expect[p] = e[:i] + new_w + e[i + len(old_w):]
        if name.startswith('art-') and new.startswith('('):
            heads[name] = after[p].split('\n')[0][2:]
    p = d / 'art-152.md'
    t = after[p]
    i, j = t.index(END) + len(END), t.index(SPILL)
    assert t[i:j].strip() == '', 'art-152.md: text between the promulgation formula and Lei n.º 06/2026'
    after[p] = t[:i] + '\n'
    expect[p] = WORD.findall(after[p])
    assert WORD.findall(t[j:]) == WORD.findall(t)[len(expect[p]):]

    for p, t in after.items():  # gate: words change only as listed
        if WORD.findall(t) != expect[p]:
            sys.exit(f'{p}: words differ from what was listed')
        if t != before[p]:
            p.write_text(t, encoding='utf-8', newline='\n')
    gone = sorted((d / 'anexo-1').glob('*.md'))
    for p in gone:
        assert 'Comissão Nacional de Eleições' in p.read_text(encoding='utf-8') or p.name == 'art-002.md', p
        p.unlink()
    rd = d / 'README.md'
    rows = []
    for line in rd.read_text(encoding='utf-8').split('\n'):
        m = re.match(r'^\| \[(anexo-1/)?([\w.-]+)\]\(.*?\) \| .* \|$', line)
        if m and m.group(1):
            continue
        if m and m.group(2).startswith('art-'):  # every row takes its file's heading as it now reads
            line = f'| [{m.group(2)}]({m.group(2)}) | {after[d / m.group(2)].split(chr(10))[0][2:]} |'
        rows.append(line)
    rd.write_text('\n'.join(rows), encoding='utf-8', newline='\n')
    changed = sorted(p.name for p in after if after[p] != before[p])
    print(f'{len(heads)} headings; {len(REPLACE)} replacements; {len(gone)} anexo-1 files removed; '
          f'{len(changed)} files changed')

    if a.commit:
        git = lambda *x, env=None: subprocess.run(['git', *x], check=True, capture_output=True,
                                                  env=env).stdout.decode('utf-8').strip()
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        when = max(now, dt.datetime.fromisoformat(git('log', '-1', '--format=%cI')) + dt.timedelta(seconds=1))
        sup = git('rev-parse', 'HEAD')
        env = dict(os.environ, GIT_AUTHOR_NAME='Constituição da República da Guiné-Bissau',
                   GIT_AUTHOR_EMAIL='constituicao-da-republica-da-guine-bissau@guinea-bissau-law.invalid',
                   GIT_AUTHOR_DATE='2026-02-24T12:00:00+00:00', GIT_COMMITTER_DATE=when.isoformat())
        git('add', '--sparse', '-A', 'constituicao', 'tools/constitution/headings.py')
        msg = ('Correction: Constituição de 2026, split headings, text of Lei n.º 06/2026 and misread numerals\n\n'
               f'{len(MERGE_LINE) + len(MERGE_GLUED)} article headings printed on two lines had lost their second '
               'line to the\narticle text; each takes it back, checked against the born-digital edition. The title '
               'of Lei\nn.º 06/2026 (Comissão Nacional de Eleições), printed after the Constitution in the same '
               'supplement,\nis removed from art-152.md, and its articles 1 and 2 (anexo-1/) are removed. "0)" '
               'becomes the alínea\n"o)", "|" the numeral "I", and "Publica" "Pública". '
               f'{len(changed) + len(gone)} files; no other change.\n\n'
               'tools/constitution/headings.py recreates this commit.\n\n'
               'Kind: correction\nIn-force: 2026-02-24\nCorrects: constituicao 2026-02-24..\n'
               f'Supersedes: {sup}\nReason: headings split by the scan\'s text layer, the next law\'s text, '
               'misread characters\nAct-path: constituicao\n'
               f'Source: {SCAN}\nSource: {SOURCE}\n')
        git('-c', 'user.name=Lexifina', '-c', 'user.email=guinea-bissau-law@lexifina.com', 'commit', '-q', '-m', msg,
            env=env)
        print(git('log', '-1', '--format=%H'))


if __name__ == '__main__':
    main()
