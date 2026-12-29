"""Appends the Carta Política de Transição of 2025 to the guinea-bissau-law repository (append-only: one new commit on
top of the current branch, made with git plumbing, so no checkout is needed).

    python -X utf8 tools/constitution/append.py --repo DIR [--source FILE] [--dry-run]

1. Reads the official text of the Carta Política de Transição that the Alto Comando Militar para a Restauração da
   Segurança Nacional e Ordem Pública adopted after the rupture of the constitutional order of 26 November 2025. The
   Gabinete de Comunicação e Relações Públicas da Presidência da República de Transição sent it to the national news
   agency, ANG (Agência de Notícias da Guiné), which published it in full on 8 December 2025 (SOURCE). With --source
   the script reads a saved copy of that page instead of fetching it. It prints the sha256 of the page and of the
   extracted text and writes both to the folder README.
2. Parses the page: the preamble, the 29 articles (Art.º 1 to Art.º 29) and the title, chapter and section headings.
   ANG's two lead paragraphs and its sign-off (ANG/...) are not part of the Charter and are left out. The page is a
   word-processor paste: lines broken mid-sentence are joined, alíneas run together on one line (`...; c) ...`) are
   put on lines of their own, and list items carry the marker the page displays (`1.`, `a.` for its numbered lists,
   `-` for its bullets). No missing number or letter is restored.
3. Checks the parse: articles 1 to 29 each once and in order, and the pieces written (title, headings, article labels
   and headings as printed, texts) cover the whole published text, in order, with nothing left over or added (all
   whitespace ignored). Each file is then read back from git and compared with what was rendered.
4. Writes textos-constitucionais/carta-de-transicao-2025/ (README.md, preambulo.md, art-001.md ... art-029.md) into a temporary index on
   top of HEAD and commits it, authored by the Charter and dated noon Africa/Bissau (UTC) on 2025-12-08, the day the
   text was made public: under art. 27 the Charter enters into force on its signature by the Parties, and the
   signature date is not printed in the published text. The committer is Lexifina, dated now (never before the
   parent's committer date). The current branch is moved to the new commit; nothing is pushed. --dry-run stops
   after step 3.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from html.parser import HTMLParser

SOURCE = 'https://ang.gw/comando-militar-divulga-carta-politica-de-transicao/'
FOLDER = 'textos-constitucionais/carta-de-transicao-2025'
IN_FORCE = '2025-12-08'
AUTHOR = ('Carta Política de Transição de 8 de dezembro de 2025', 'carta-transicao-2025@gb.invalid')
COMMITTER = ('Lexifina', 'guinea-bissau-law@lexifina.com')
ARTICLES = 29
EDITION_153 = 'https://constitutionnet.org/sites/default/files/2026-08/SUP%20B.O%2008_26.pdf'

LABEL = re.compile(r'^(?:Art\.º|Artigo)\s*(\d+)\s*\.?\s*º?$')
STRUCT = re.compile(r'^(T[ií]tulo|Cap[ií]tulo|Sec[çc][ãa]o)\s+([IVX]+|\d+)$')
INLINE_ALINEA = re.compile(r'(?<=;)\s*(?=[a-z]\)\s)')
END = ('.', ';', ':', '!', '?', '”', '»', '"')
NOWS = re.compile(r'\s+')


def norm(s):
    return NOWS.sub(' ', s.replace('\xa0', ' ')).strip()


class Blocks(HTMLParser):
    """Paragraphs and list items in page order, each with the list marker the page displays ('' for paragraphs).
    Text outside any paragraph or item (e.g. after a nested list) becomes a block of its own, so nothing is lost."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.lists, self.cur = [], [], None

    def flush(self):
        if self.cur and norm(self.cur[1]):
            self.blocks.append((self.cur[0], norm(self.cur[1])))
        self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('ol', 'ul'):
            self.flush()
            alpha = 'lower-alpha' in (a.get('style') or '') or a.get('type') == 'a'
            self.lists.append([tag, alpha, 0])
        elif tag in ('p', 'li'):
            self.flush()
            mark = ''
            if tag == 'li' and self.lists:
                lst = self.lists[-1]
                lst[2] += 1
                mark = '-' if lst[0] == 'ul' else (chr(96 + lst[2]) + '.' if lst[1] else f'{lst[2]}.')
            self.cur = [mark, '']
        elif tag == 'br' and self.cur is not None:
            self.cur[1] += ' '

    def handle_endtag(self, tag):
        if tag in ('p', 'li'):
            self.flush()
        elif tag in ('ol', 'ul'):
            self.flush()
            if self.lists:
                self.lists.pop()

    def handle_data(self, d):
        if self.cur is None:
            if not d.strip():
                return
            self.cur = ['', '']
        self.cur[1] += d


def region(page):
    """The article body of the ANG page, up to the agency's sign-off."""
    i = page.find('<div class="post-content entry-content"')
    j = page.find('ANG/', i)
    if i < 0 or j < 0:
        sys.exit('page layout changed: article body or sign-off not found')
    return page[i:j]


def parse(page):
    p = Blocks()
    p.feed(region(page))
    p.close()
    p.flush()
    blocks = p.blocks
    t = next(k for k, (_, x) in enumerate(blocks) if x.upper().startswith('CARTA POLITICA DE TRANSIÇÃO'))
    title = blocks[t][1]
    pieces = [title]                      # every piece of printed text, in order, for the coverage check
    pre, arts, struct = [], [], []        # struct: (printed heading, name or '', first article number)
    cur, k = None, t + 1
    while k < len(blocks):
        mark, x = blocks[k]
        m, s = LABEL.match(x), STRUCT.match(x)
        if x == 'Preâmbulo:' and cur is None:
            pieces.append(x)
            cur = pre
        elif m:
            head = blocks[k + 1][1]
            pieces += [x, head]
            arts.append({'n': int(m.group(1)), 'label': x, 'head': head.strip('()').strip(), 'body': []})
            cur = arts[-1]['body']
            k += 1
        elif s:
            nxt = blocks[k + 1][1] if k + 1 < len(blocks) else ''
            name = '' if LABEL.match(nxt) or STRUCT.match(nxt) else nxt
            pieces += [x] + ([name] if name else [])
            struct.append((x, name.strip('()').strip(), len(arts) + 1))
            k += 1 if name else 0
            cur = None
        else:
            if cur is None:
                sys.exit(f'text outside any article: {x[:60]}')
            pieces.append(x)
            if not mark and cur and not cur[-1][1].endswith(END):
                cur[-1] = (cur[-1][0], cur[-1][1] + ' ' + x)   # a line broken by the paste
            else:
                cur.append((mark, x))
        k += 1
    return title, pre, arts, struct, pieces


def nows(s):
    return NOWS.sub('', s.replace('\xa0', ' '))


def plain(page):
    """The published text, independently of the parser: tags stripped, entities decoded."""
    import html as H
    r = region(page)
    i = r.upper().find('CARTA POLITICA DE TRANSIÇÃO')
    return H.unescape(re.sub(r'<[^>]+>', ' ', r[i:]))


def paras(body):
    out = []
    for mark, x in body:
        parts = INLINE_ALINEA.split(x)
        out.append((mark + ' ' if mark else '') + parts[0].strip())
        out += [y.strip() for y in parts[1:]]
    return out


def render(title, pre, arts, struct, sha_page, sha_text, retrieved):
    files = {'preambulo.md': '# Preâmbulo\n\n' + '\n\n'.join(paras(pre)) + '\n'}
    for a in arts:
        files[f"art-{a['n']:03d}.md"] = f"# Artigo {a['n']}.º ({a['head']})\n\n" + '\n\n'.join(paras(a['body'])) + '\n'
    rows = ['| [preambulo.md](preambulo.md) | Preâmbulo |']
    for a in arts:
        for h, name, first in struct:
            if first == a['n']:
                rows.append(f"| | **{h}{' — ' + name if name else ''}** |")
        rows.append(f"| [art-{a['n']:03d}.md](art-{a['n']:03d}.md) | Artigo {a['n']}.º ({a['head']}) |")
    files['README.md'] = f"""# Carta Política de Transição (2025)

Carta Política de Transição adotada pelo Alto Comando Militar para a Restauração da Segurança Nacional e Ordem Pública depois da rutura da ordem constitucional de 26 de novembro de 2025. Transition Charter of Guinea-Bissau, 2025.

- Texto: o texto oficial enviado pelo Gabinete de Comunicação e Relações Públicas da Presidência da República de Transição à Agência de Notícias da Guiné (ANG), que o publicou na íntegra em 2025-12-08.
- Fonte: <{SOURCE}> (consultada em {retrieved})
- sha256 da página: `{sha_page}`; sha256 do texto da Carta (sem espaços): `{sha_text}`
- Data do commit: {IN_FORCE}, dia em que o texto foi tornado público. Nos termos do artigo 27.º, a Carta entra em vigor na data da sua assinatura pelas Partes; a data da assinatura não consta do texto publicado.
- {len(arts)} artigos e preâmbulo, um ficheiro por artigo. O texto publicado escreve "Art.º N" ou "Artigo Nº"; aqui "Artigo N.º", com a epígrafe entre parênteses. Os títulos, capítulos e secções estão na tabela abaixo.
- A cópia da ANG vem de um processador de texto e perdeu parte da numeração de números e alíneas. Os itens de lista têm o marcador que a página mostra (`1.`, `a.`, `-`); linhas partidas foram unidas e alíneas seguidas na mesma linha foram separadas. Não se repôs nenhum número ou letra em falta. Ficam de fora os dois parágrafos de abertura da ANG e a assinatura da agência.
- Reproduzir: `python -X utf8 tools/constitution/append.py --repo .` (ver o docstring).

## Relação com a Constituição

- Artigo 1.º: a Carta mantém em vigor a Constituição da República em tudo o que não a contrarie, nomeadamente nos títulos e capítulos dos direitos, liberdades e garantias, deveres fundamentais e poder judicial.
- Artigo 28.º, n.º 2: em caso de contradição entre a parte da Constituição em vigor e a Carta, prevalece a Carta.
- A Constituição aprovada pelo Conselho Nacional de Transição em 13 de janeiro de 2026 (Lei Constitucional n.º 5/2026, Boletim Oficial n.º 8, suplemento, de 24 de fevereiro de 2026; em [`constituicao/`](../constituicao/)) mantém em funções os órgãos de poder político instituídos pela Carta até à tomada de posse dos titulares dos órgãos de soberania eleitos. No texto de 152 artigos em `constituicao/` (artigos 151.º e 152.º), a Constituição entra em vigor na data da publicação. Numa edição de 153 artigos com o mesmo cabeçalho do Boletim Oficial (<{EDITION_153}>), o artigo 153.º diz que a Constituição passa a vigorar plenamente com o termo do período de transição e a realização das eleições gerais, considerando-se então automaticamente revogada a Carta.
- Artigo 19.º: transição de 12 meses, que termina com a tomada de posse do Presidente da República eleito e o início da nova legislatura. Até {retrieved} não houve eleições; segundo a imprensa, um decreto presidencial de 26 de novembro de 2026 adiou as eleições presidenciais e legislativas para 26 de novembro de 2028.

## Em aberto

- Segundo a imprensa, o Conselho Nacional de Transição aprovou por unanimidade, no fim de novembro de 2026, uma revisão pontual da Carta (artigo 26.º) que permite ao Presidente e ao Primeiro-Ministro de Transição candidatarem-se às eleições (cf. artigo 23.º). O texto revisto não foi encontrado numa fonte oficial; o artigo 23.º aqui é o da versão de 2025.

| Ficheiro | Disposição |
| --- | --- |
""" + '\n'.join(rows) + '\n'
    return files


def git(repo, *args, inp=None, env=None):
    r = subprocess.run(['git', '-C', repo, *args], input=inp, capture_output=True, env=env)
    if r.returncode:
        sys.exit(f"git {' '.join(args)}: {r.stderr.decode(errors='replace')}")
    return r.stdout.decode().strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--repo', required=True)
    ap.add_argument('--source', help='saved copy of the ANG page (default: fetch it)')
    ap.add_argument('--dry-run', action='store_true')
    o = ap.parse_args()
    if o.source:
        raw = open(o.source, 'rb').read()
    else:
        req = urllib.request.Request(SOURCE, headers={'User-Agent': 'Mozilla/5.0 (law-repo builder)'})
        raw = urllib.request.urlopen(req, timeout=60).read()
    page = raw.decode('utf-8')
    title, pre, arts, struct, pieces = parse(page)

    # Checks.
    nums = [a['n'] for a in arts]
    if nums != list(range(1, ARTICLES + 1)):
        sys.exit(f'articles found: {nums}')
    src = nows(plain(page))
    got = ''.join(nows(x) for x in pieces)
    if src != got:
        i = next((i for i, (a, b) in enumerate(zip(src, got)) if a != b), min(len(src), len(got)))
        sys.exit(f'coverage check failed at {i}: source {src[i:i + 60]!r} / parsed {got[i:i + 60]!r}')
    sha_page, sha_text = hashlib.sha256(raw).hexdigest(), hashlib.sha256(src.encode()).hexdigest()
    print(f'{len(arts)}/{ARTICLES} articles, preamble {len(pre)} paragraphs, {len(struct)} headings; '
          f'coverage {len(src)}/{len(src)} characters (whitespace ignored)')
    print(f'sha256 page {sha_page}\nsha256 text {sha_text}')
    if o.dry_run:
        return

    files = render(title, pre, arts, struct, sha_page, sha_text, time.strftime('%Y-%m-%d', time.gmtime()))
    parent = git(o.repo, 'rev-parse', 'HEAD')
    branch = git(o.repo, 'symbolic-ref', '-q', 'HEAD')
    fd, index = tempfile.mkstemp(prefix='carta-index-')
    os.close(fd)
    env = dict(os.environ, GIT_INDEX_FILE=index)
    try:
        git(o.repo, 'read-tree', parent, env=env)
        for name, text in files.items():
            blob = git(o.repo, 'hash-object', '-w', '--stdin', inp=text.encode('utf-8'))
            git(o.repo, 'update-index', '--add', '--cacheinfo', f'100644,{blob},{FOLDER}/{name}', env=env)
        tree = git(o.repo, 'write-tree', env=env)
    finally:
        os.unlink(index)
    parent_ct = int(git(o.repo, 'log', '-1', '--format=%ct', parent))
    now = max(int(time.time()), parent_ct)
    msg = f"""Carta Política de Transição: the Transition Charter of 2025

{FOLDER}, one file per article ({len(arts)} articles, preamble, README). Adopted by the Alto Comando Militar after the rupture of the constitutional order of 26 November 2025. It keeps the Constitution in force where it does not conflict with the Charter, and prevails where it does (articles 1 and 28). Dated {IN_FORCE}: the day the Presidency of the Transition made the text public through the national news agency ANG (article 27: in force on signature; the signature date is not printed).

Law: Carta Política de Transição
Kind: constitution
In-force: {IN_FORCE}
In-force-basis: made public on {IN_FORCE} by the Presidency of the Transition (article 27: in force on signature by the Parties)
Published: {IN_FORCE}
Source: {SOURCE}
Source-status: official text sent by the Gabinete de Comunicação e Relações Públicas da Presidência da República de Transição to ANG (Agência de Notícias da Guiné), published in full
Text-source: publisher HTML
"""
    cenv = dict(os.environ, GIT_AUTHOR_NAME=AUTHOR[0], GIT_AUTHOR_EMAIL=AUTHOR[1],
                GIT_AUTHOR_DATE=f'{IN_FORCE}T12:00:00+0000', GIT_COMMITTER_NAME=COMMITTER[0],
                GIT_COMMITTER_EMAIL=COMMITTER[1], GIT_COMMITTER_DATE=f'@{now} +0000')
    commit = git(o.repo, 'commit-tree', tree, '-p', parent, inp=msg.encode('utf-8'), env=cenv)
    for name, text in files.items():
        if git(o.repo, 'cat-file', 'blob', f'{commit}:{FOLDER}/{name}') + '\n' != text:
            sys.exit(f'read-back mismatch: {name}')
    print(f'{len(files)}/{len(files)} files read back from {commit}')
    if branch:
        git(o.repo, 'update-ref', '-m', 'carta-de-transicao-2025', branch, commit, parent)
    print(commit)


if __name__ == '__main__':
    main()
