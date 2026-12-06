# Guiné-Bissau: a história da lei em git

<picture>
<source media="(prefers-color-scheme: dark)" srcset="data/effort-dark.svg">
<img alt="Direito guineense neste repositório" src="data/effort-light.svg" width="880">
</picture>

A lei da Guiné-Bissau como história git: um ficheiro por artigo, um commit por acto no dia em que entrou em vigor, e o acto que fez a mudança como autor do commit. Faz parte de [lexifina/global-law](https://github.com/lexifina/global-law). [English](README.md).

**O que contém agora:** o texto de 221 actos guineenses, um ficheiro por artigo (cerca de 10.200 ficheiros): a Constituição (texto de 1984 revisto em 1996, da Assembleia Nacional Popular), códigos e leis-quadro em [`codigos/`](codigos/) (entre eles o Código Civil, o Código de Processo Civil, o Código Penal e o Código do Trabalho), e leis, decretos-lei, decretos, resoluções e despachos por tipo e ano; o direito da OHADA (o Tratado, 8 Actos Uniformes nas versões de 1997 a 2010 e os regulamentos do seu Tribunal, 2.639 ficheiros de artigos) em [`ohada/`](ohada/), e 4 actos da UEMOA em [`uemoa/`](uemoa/), direito comunitário aplicável na Guiné-Bissau; [`STRUCTURE.md`](STRUCTURE.md) lista as pastas. Os actos nacionais são cópias do Boletim Oficial: de fontes oficiais (a Assembleia, a Procuradoria-Geral da República, as alfândegas, a Comissão Nacional de Eleições, o Tribunal de Contas) ou secundárias (FAOLEX, as colectâneas de legislação da Faculdade de Direito de Bissau); as cópias digitalizadas são lidas por OCR (Tesseract, português) ou da camada de texto do próprio PDF, como indica o trailer `Text-source` de cada acto. Mantêm-se os registos anteriores: tratados (ONU, WIPO Lex), catálogo WIPO Lex e factos sobre o sistema jurídico.

**De onde vem o texto.** Não há portal jurídico nem Boletim Oficial em linha. A Constituição e as leis eleitorais e da cidadania vêm da Assembleia Nacional Popular; a maior parte dos outros actos são cópias do Boletim Oficial publicadas pelo FAOLEX (FAO), por organismos públicos nos seus sítios ou nas colectâneas da Faculdade de Direito de Bissau (publicadas pela Procuradoria-Geral da República), com o seu `Source-status`. Um texto oficial prevalece sempre. Actos sem data fiável ficam retidos (ver REPRODUCE.md). Os textos da OHADA vêm do seu Jornal Oficial (ohada.org, biblio.ohada.org): em francês quando a cópia oficial tem camada de texto, senão da tradução oficial inglesa da OHADA (edição especial de 24 de Novembro de 2016), marcada `Text-language: en`; prevalece o francês (artigo 42.º do Tratado). Os actos da UEMOA vêm da Comissão da UEMOA (uemoa.int), em francês.

## Datas

Cada commit tem a data do meio-dia (Africa/Bissau) do dia de entrada em vigor, com os trailers `In-force:` e `In-force-basis:`: a data que o próprio acto fixa (publicação, dia seguinte, N dias depois) contada a partir do Boletim Oficial; sem essa indicação, o dia da publicação; sem Boletim Oficial, a data do acto registada pelo FAOLEX. Datas anteriores a 1970 ficam em 1970-01-01, com o dia real no assunto e no trailer.

## O que não contém

- O Código Civil (o Código português de 1966, tornado extensivo à Guiné em 1968, em `codigos/codigo-civil/`) e a Lei Geral do Trabalho de 1986 (`codigos/lei-geral-do-trabalho/`, substituída pelo Código do Trabalho de 2022) estão aqui, lidos por OCR (tesseract) a partir de digitalizações do Diário do Governo e do Boletim Oficial: confira a digitalização antes de confiar em qualquer redacção. O Código de Processo Civil (o Código português de 1961 com as alterações de 1967, `codigos/codigo-de-processo-civil/`) está aqui, da colectânea da Faculdade de Direito de Bissau. O Código Comercial de 1888 (`codigos/codigo-comercial/`, em vigor pela Lei n.º 1/73 onde a OHADA não o substituiu) está aqui no texto original, lido por OCR da colecção oficial de 1888; as alterações posteriores não. O Código de Processo Penal ainda não está aqui (só o Decreto-Lei 5/93 que o aprova): não se encontrou cópia utilizável.
- As versões actuais dos Actos Uniformes da OHADA sobre direito comercial geral (2010), sociedades (2014), insolvência (2015), arbitragem e mediação (2017), contabilidade (2017) e cobrança e execução (2023) não estão aqui: as cópias oficiais são digitalizações e as únicas cópias em texto (ohada.com) exigem autorização escrita.
- As alterações são actos separados; não há texto consolidado.
- O texto lido de digitalizações pode ter erros de leitura; em caso de dúvida, consulte o Boletim Oficial.

## Licença

Ver [`LICENSE`](LICENSE): os termos de cada fonte; o trabalho da Lexifina (história, mensagens, tabelas, ferramentas) em CC0 1.0.
