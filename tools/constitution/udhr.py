"""Adds the Universal Declaration of Human Rights to the guinea-bissau-law repository as a reference text named by
the Constitution (append-only: one new commit on top of the current branch).

Run from the repository root, with standard-library Python 3.10 or later and poppler's `pdftotext`:

    python -X utf8 tools/constitution/udhr.py --src DIR            # write the files
    python -X utf8 tools/constitution/udhr.py --src DIR --commit   # ... and commit them on HEAD

Article 23(2) of the Constitution of 2026 says that the constitutional and legal provisions on fundamental rights
are to be read in harmony with the Universal Declaration of Human Rights. The Declaration is not law of
Guinea-Bissau; it is held as the reference text the Constitution names.

1. Fetches into DIR (unless already there) the United Nations' own edition of the Declaration (SOURCE, English,
   an official language of the United Nations; Portuguese is not one) and checks its sha256. Extracts the text
   with `pdftotext`.
2. Drops the booklet's page furniture (running heads "UNITED NATIONS" and "| Universal Declaration of Human
   Rights |", page numbers, the article numbers printed as large figures, soft hyphens) and the foreword before
   the Preamble. The Preamble runs from "Whereas recognition" to the proclamation; then come the 30 articles, each
   opened by the word "Article" in the booklet, numbered in order.
3. Checks: 30 articles; every article's opening words match OPENINGS; the words written equal the booklet's
   words from the Preamble to the end, furniture removed, in order, with nothing left over or added.
4. Writes international/universal-declaration-of-human-rights/ (README.md, preamble.md, art-001.md ...
   art-030.md). --commit makes one commit authored by the General Assembly, dated 1970-01-01 noon UTC (the
   Declaration was proclaimed by resolution 217 A (III) on 1948-12-10, before 1970; the true date is in the
   trailer); committer Lexifina, dated now, never earlier than HEAD's committer date.
"""
import argparse
import datetime as dt
import hashlib
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

SOURCE = 'https://www.un.org/en/udhrbook/pdf/udhr_booklet_en_web.pdf'
SHA256 = 'a9182e4a37aaf7bbba55895945c0d374d6d9dbb15710f4f268278a8950bf2d4a'
FOLDER = Path('international/universal-declaration-of-human-rights')
FURNITURE = re.compile(r'^(UNITED NATIONS|\| Universal Declaration of Human Rights \||Universal Declaration of Human '
                       r'Rights|Preamble|\d{1,2}|[ivx]+)$')
OPENINGS = {1: 'All human beings', 2: 'Everyone is entitled to all', 3: 'Everyone has the right to life',
            4: 'No one shall be held in slavery', 5: 'No one shall be subjected to torture',
            6: 'Everyone has the right to recognition', 7: 'All are equal before the law',
            8: 'Everyone has the right to an effective', 9: 'No one shall be subjected to arbitrary arrest',
            10: 'Everyone is entitled in full equality', 11: '(1) Everyone charged', 12: 'No one shall be subjected',
            13: '(1) Everyone has the right to freedom of movement', 14: '(1) Everyone has the right to seek',
            15: '(1) Everyone has the right to a nationality', 16: '(1) Men and women of full age',
            17: '(1) Everyone has the right to own property', 18: 'Everyone has the right to freedom of thought',
            19: 'Everyone has the right to freedom of opinion', 20: '(1) Everyone has the right to freedom of peaceful',
            21: '(1) Everyone has the right to take part', 22: 'Everyone, as a member of society',
            23: '(1) Everyone has the right to work', 24: 'Everyone has the right to rest',
            25: '(1) Everyone has the right to a standard', 26: '(1) Everyone has the right to education',
            27: '(1) Everyone has the right freely to participate', 28: 'Everyone is entitled to a social',
            29: '(1) Everyone has duties', 30: 'Nothing in this Declaration'}
WORD = re.compile(r'\w+')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True, type=Path)
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    pdf = a.src / 'udhr-en.pdf'
    if not pdf.exists():
        a.src.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(SOURCE, headers={'User-Agent': 'Mozilla/5.0'})
        pdf.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != SHA256:
        sys.exit(f'{pdf}: sha256 differs from {SHA256}')
    text = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(pdf), '-'], capture_output=True).stdout.decode('utf-8')
    text = text.replace('­', '').replace('\f', '\n')
    start = text.index('Whereas recognition')
    lines = [l.strip() for l in text[start:].split('\n')]
    kept = [l for l in lines if l and not FURNITURE.match(l)]
    parts, cur = [[]], None
    for l in kept:
        if l == 'Article':
            parts.append([])
        else:
            parts[-1].append(l)
    pre, arts = parts[0], parts[1:]
    if len(arts) != 30:
        sys.exit(f'{len(arts)} articles, not 30')
    # the proclamation is printed as three short lines: join them into one paragraph
    i = pre.index('Now, therefore, The General Assembly')
    pre[i:i + 4] = [' '.join(pre[i:i + 4])]
    for n, body in enumerate(arts, 1):
        if not body[0].startswith(OPENINGS[n]):
            sys.exit(f'Article {n} opens "{body[0][:40]}"')
    files = {'preamble.md': '# Preamble\n\n' + '\n\n'.join(pre) + '\n'}
    for n, body in enumerate(arts, 1):
        files[f'art-{n:03d}.md'] = f'# Article {n}\n\n' + '\n\n'.join(body) + '\n'
    got = [w for t in files.values() for w in WORD.findall(t.split('\n', 2)[2])]  # without the '# ...' headings
    want = [w for w in WORD.findall('\n'.join(kept)) if w != 'Article']
    if got != want:
        sys.exit('the words written differ from the booklet\'s')
    readme = (
        '# Universal Declaration of Human Rights\n\n'
        'Declaração Universal dos Direitos do Homem (Declaration universelle des droits de l\'homme), proclamada pela '
        'Assembleia Geral das Nações Unidas na resolução 217 A (III) de 10 de dezembro de 1948.\n\n'
        '- Texto de referência: não é lei da Guiné-Bissau. O artigo 23.º, n.º 2, da Constituição de 2026 '
        '([`constituicao/art-023.md`](../../constituicao/art-023.md)) manda interpretar os preceitos constitucionais '
        'e legais relativos aos direitos fundamentais em harmonia com a Declaração Universal dos Direitos do Homem.\n'
        '- Língua: inglês, língua oficial das Nações Unidas (o português não o é).\n'
        f'- Fonte: edição das Nações Unidas, <{SOURCE}> (consultada em 2026-12-10); sha256 do PDF: `{SHA256}`.\n'
        '- Preâmbulo e 30 artigos, um ficheiro por artigo; o texto é o da edição, sem as cabeças e números de página.\n'
        '- Data do commit: 1970-01-01 (data anterior a 1970); a data verdadeira, 1948-12-10, está no commit.\n'
        '- Reproduzir: `python -X utf8 tools/constitution/udhr.py --src DIR --commit` (ver o docstring).\n')
    files['README.md'] = readme
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, t in files.items():
        (FOLDER / name).write_text(t, encoding='utf-8', newline='\n')
    print(f'preamble + {len(arts)} articles; {len(got)}/{len(want)} words match the booklet')

    if a.commit:
        git = lambda *x, env=None: subprocess.run(['git', *x], check=True, capture_output=True,
                                                  env=env).stdout.decode('utf-8').strip()
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        when = max(now, dt.datetime.fromisoformat(git('log', '-1', '--format=%cI')) + dt.timedelta(seconds=1))
        env = dict(os.environ, GIT_AUTHOR_NAME='United Nations General Assembly',
                   GIT_AUTHOR_EMAIL='resolution-217-a-iii-1948-12-10@un-org.invalid',
                   GIT_AUTHOR_DATE='1970-01-01T12:00:00+00:00', GIT_COMMITTER_DATE=when.isoformat())
        git('add', '--sparse', str(FOLDER), 'tools/constitution/udhr.py')
        msg = ('Universal Declaration of Human Rights: reference text named by Article 23 of the Constitution\n\n'
               'Article 23(2) of the Constitution of 2026 requires the provisions on fundamental rights to be read\n'
               'in harmony with the Universal Declaration of Human Rights, proclaimed by the United Nations\n'
               'General Assembly in resolution 217 A (III) of 10 December 1948. The Preamble and 30 articles,\n'
               'one file each, from the United Nations\' English edition, under\n'
               'international/universal-declaration-of-human-rights/. Dated 1970-01-01: proclaimed before 1970.\n\n'
               'tools/constitution/udhr.py recreates this commit.\n\n'
               'Kind: reference\nIn-force: 1948-12-10\nAdopted: 1948-12-10\n'
               'Named-by: constituicao/art-023.md\n'
               f'Source: {SOURCE}\n')
        git('-c', 'user.name=Lexifina', '-c', 'user.email=guinea-bissau-law@lexifina.com', 'commit', '-q', '-m', msg,
            env=env)
        print(git('log', '-1', '--format=%H'))


if __name__ == '__main__':
    main()
