# How this repository was made (Guinea-Bissau)

This file is written by the build on 2026-10-30, the day the source data was retrieved.

## Sources

| Source | Address | Retrieved | Licence |
| --- | --- | --- | --- |
| WIPO Lex member profile | <https://www.wipo.int/wipolex/en/members/profile/GW> | 2026-10-30 | WIPO content: CC BY 4.0 (https://www.wipo.int/web/terms-of-use); only facts copied |
| Wikidata | <https://www.wikidata.org/> | 2026-10-30 | CC0 |
| Assembleia Nacional Popular | <https://www.parlamento.gw/leis>, <https://anp.gw/> | 2026-11-26 | Official text |
| FAOLEX (FAO) | <https://faolex.fao.org/> (records listed from its public sitemaps) | 2026-11-26 | Non-commercial reuse with acknowledgement; secondary copy |
| Other official/intergovernmental hosts | named in each act's README | 2026-11-26 | Each host's terms |
| OHADA (Journal officiel; biblio.ohada.org) | <https://www.ohada.org/>, <https://biblio.ohada.org/> | 2026-11-27 | Official text |
| UEMOA Commission | <https://www.uemoa.int/les-actes> | 2026-11-27 | Official text |
| UN Treaty Collection (MTDSG status pages) | <https://treaties.un.org/> | 2026-10-29 | Facts only (treaty action, date, depositary); no text copied |

Every word of law in this repository comes from these sources. Lexifina reads them and records each act's dated versions, and the laws that made each change, in one corpus file. This repository is built from that file.

## What is in it

| Act | Title | Versions | Span |
| --- | --- | ---: | --- |
| `treaties` | Treaty actions of Guinea-Bissau recorded by WIPO Lex (facts only; no treaty text) | 32 | 1974-02-21 to 2025-06-09 |
| `catalogue` | Catalogue of laws of Guinea-Bissau recorded by WIPO Lex (title, date, link only; no law text) | 3 | 1966-04-27 to 1997-02-25 |
| `legal-system` | Legal system of Guinea-Bissau: open facts (Wikidata, WIPO Lex) | 1 | 2026-10-30 to 2026-10-30 |
| `un-treaties` | Treaty actions of Guinea-Bissau on multilateral treaties deposited with the UN Secretary-General (UN Treaty Collection; no treaty text) | 42 | 1974-07-29 to 2021-12-15 |

The build made 125 commits:

| Commits | Kind |
| ---: | --- |
| 4 | first version of an act |
| 121 | one law on its in-force day |
| 0 | changes no amendment note explains, credited to the publisher |

Other counts:
- 0 commits on the branch `future`: laws not yet in force on 2026-10-30.
- 1 commits dated 1 January 1970: in force before 1970, with the real day in their `In-force` trailer.
- 126 laws in the record.
- 201 tags.

## Dates

Each commit is dated at noon (Africa/Bissau) on the day the change took effect. The other dates, enacted and published, are trailers.

When a law gives no date of its own, the default rule applies: This repository holds metadata only, no law text. Each treaty is dated by the party's own action (ratification, accession or similar instrument; failing that its entry into force for the party, then signature); each catalogue entry by the date WIPO Lex records for the law. https://www.wipo.int/wipolex/en/members/profile/GW

## How the history is built

`tools/build.py` turns the corpus into this history in one pass: one commit per law, on the day it took effect. The same corpus always gives the same commit hashes. `tools/check_repo.py` reads every version back from git and compares it with the corpus. `tools/on.py` shows the law as it stood on any date. The corpus format is described in `tools/SCHEMA.md`.

- Corpus: sha256 `d736f3fde0c0405705dc9972d12aea7c79e462983daba9c6b5365bce6c445ee3` (621584 bytes).
- Builder blob hashes (`git hash-object`): `build.py` `a4faa25af85facb64b956b372f6b528aafdd7ec1`, `check.py` `3e59cb6f05eccb94a9ec14431a7f6781221e83ef`, `on.py` `644a6c0857fbcc72562032b58d57aa113fee0641`.
- Python 3.12.10; git version 2.46.0.windows.1.

## Checks

Not yet run for this build.

No second build of this corpus has been compared yet.

## Decisions made by hand

- Metadata only, no law text: no official online source for the constitution or statutes was found, and the copyright code that applies (Decree-Law No. 46 980 of 27 April 1966, extended to the territory by Decree 679/71) has no clause excluding laws from protection, so third-party copies of law text were not used.
- Treaty versions are dated by the party's instrument date (ratification, accession or similar), else its entry-into-force date for the party, else signature; treaties with none of these are left out.
- Catalogue entries use the date WIPO Lex records (promulgation, entry into force, commencement or adoption, in that order); WIPO Lex gives some laws only "January 1" of a year, which is a placeholder, not a known date; a law with no date is added on the retrieval date.
- No treaty or law text is included: titles, dates, administering organisation and links only.
- UN Treaty Collection: 55 multilateral treaties deposited with the UN Secretary-General, with the state's signature, ratification, accession, succession, acceptance or approval dates. Facts only; one version per action date, with the first version credited to the action. Treaties outside the 78 status pages read are not listed.

- Law text (2026-11-26): 142 acts committed after the metadata history by `scripts/guinea-bissau-law/runner/gw_build.py` (fetch: `gw_fetch.py`; ~1 request/s per host). Text comes from each PDF's own text layer (PyMuPDF), columns put in reading order from word positions; no OCR. Article headings garbled by a scanner layer are read in sequence. In-force dates: the act's own rule counted from the Boletim Oficial date (FAOLEX imprint or the PDF masthead), else the publication day, else FAOLEX's date of the act; 61 items were held (no reliable date, act not found in its issue, EU acts, duplicates); the list is in the runner's state.json. The earlier note that no third-party law text is used is superseded by Lexifina's 26 November 2026 decision to use secondary copies, labelled as such.

- Community law (2026-11-27): 12 OHADA texts by `scripts/guinea-bissau-law/runner/gw_ohada.py` and 4 UEMOA acts by `gw_uemoa.py`, from the official PDFs' own text layers (no OCR). OHADA versions whose official French copy is a scan come from OHADA's official English translation (Journal officiel, special edition of 24 November 2016) and carry `Text-language: en`. Each is dated by its own entry-into-force clause (a fixed day, 90 days after publication in the Journal officiel, or signature); texts before Guinea-Bissau's UEMOA accession (2 May 1997) are dated on that day. 22 UEMOA acts were held: no signature date or entry-into-force day could be read from the text. Not used: ohada.com (UNIDA; its terms need written permission for collections), the 1966 Civil Code (Diário do Governo scan, no text layer), courtecowas.org's one Guinea-Bissau judgment found (a scan).

- Law text (2026-12-06): acts added by `scripts/gwfleet` (gw_text.py, gw_split.py, gw_colectanea.py, gw_build.py), in a date-ordered rebuild of this history (every earlier file unchanged; force-push approved by standing rule 2026-11-28, backups in refs/backup/). Sources: FAOLEX copies of whole Boletim Oficial issues (every act in an issue is taken, not only the one FAOLEX lists), the Procuradoria-Geral da República (pgr.gw), customs (alfandegas.mef.gw), the electoral commission (cne.gw), the Court of Auditors, the telecommunications regulator (arn.gw), the Assembly, UNIOGBIS, and the Faculdade de Direito de Bissau's collections 'Código de Processo Civil e Legislação Complementar' (2007) and 'Código Civil e Legislação Complementar' (2006), read by their own index (only the law text is taken). Scanned pages are read by local OCR (Tesseract, Portuguese model), each act labelled in `Text-source`. In-force day: the act's own clause counted from the Boletim Oficial date, else the publication day; a consolidated text is dated by the last amendment it records and says so. Appointments and other individual acts are skipped. The earlier note that no OCR is run is superseded.

## What AI did and did not do

The scripts that read the sources and build this repository were written by Claude Code running Claude Opus 5.5 (`claude-opus-5-5`) under Lexifina's direction.

No model wrote, translated or corrected legal text. No model runs at build time. Every word of law in this repository comes from the official sources above.

The commit messages are written by `build.py` from the source data.

Model use at data-build time:
- none
