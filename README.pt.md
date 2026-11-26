# Guiné-Bissau: a história da lei em git

<picture>
<source media="(prefers-color-scheme: dark)" srcset="data/effort-dark.svg">
<img alt="Direito guineense neste repositório" src="data/effort-light.svg" width="880">
</picture>

A lei da Guiné-Bissau como história git: um ficheiro por artigo, um commit por acto no dia em que entrou em vigor, e o acto que fez a mudança como autor do commit. Faz parte de [lexifina/global-law](https://github.com/lexifina/global-law). [English](README.md).

**O que contém agora:** o texto de 142 actos guineenses, um ficheiro por artigo (3835 ficheiros): a Constituição (texto de 1984 revisto em 1996, da Assembleia Nacional Popular), códigos e leis-quadro em [`codigos/`](codigos/), e leis, decretos-lei, decretos e despachos por tipo e ano; [`STRUCTURE.md`](STRUCTURE.md) lista as pastas. 5 vêm de fontes oficiais e os restantes são cópias secundárias do Boletim Oficial, sobretudo do FAOLEX; 83 foram lidos da camada de texto do digitalizador no PDF publicado (`Text-source: publisher OCR`; não fazemos OCR). Mantêm-se os registos anteriores: tratados (ONU, WIPO Lex), catálogo WIPO Lex e factos sobre o sistema jurídico.

**De onde vem o texto.** Não há portal jurídico nem Boletim Oficial em linha. A Constituição e as leis eleitorais e da cidadania vêm da Assembleia Nacional Popular; a maior parte dos outros actos são cópias do Boletim Oficial publicadas pelo FAOLEX (FAO), marcadas `Source-status: secondary copy`. Um texto oficial prevalece sempre. Actos sem data fiável ficam retidos (ver REPRODUCE.md).

## Datas

Cada commit tem a data do meio-dia (Africa/Bissau) do dia de entrada em vigor, com os trailers `In-force:` e `In-force-basis:`: a data que o próprio acto fixa (publicação, dia seguinte, N dias depois) contada a partir do Boletim Oficial; sem essa indicação, o dia da publicação; sem Boletim Oficial, a data do acto registada pelo FAOLEX. Datas anteriores a 1970 ficam em 1970-01-01, com o dia real no assunto e no trailer.

## O que não contém

- O Código Civil (o Código português de 1966), o Código de Processo Penal e o Código Comercial ainda não estão aqui.
- As alterações são actos separados; não há texto consolidado.
- O texto lido de digitalizações pode ter erros de leitura; em caso de dúvida, consulte o Boletim Oficial.

## Licença

Ver [`LICENSE`](LICENSE): os termos de cada fonte; o trabalho da Lexifina (história, mensagens, tabelas, ferramentas) em CC0 1.0.
