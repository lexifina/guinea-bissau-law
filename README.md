# Guinea-Bissau: law history in git

<picture>
<source media="(prefers-color-scheme: dark)" srcset="data/effort-dark.svg">
<img alt="Bissau-Guinean law in this repository: what it holds, changes by the year they took effect, completeness against the official sources, and the correctness of what is held" src="data/effort-light.svg" width="880">
</picture>

Guinea-Bissau's law as a git history, on the design every country here shares: one file per unit, one commit per version on the day recorded for it, and the record that made each change as the commit's author. It holds the text of the Constitution and of Bissau-Guinean laws and decrees, besides treaty actions and facts about the legal system. `git blame` names the record behind every line; `git log` lists every action on a treaty; picking a date gives the record as it stood that day.

Part of [lexifina/global-law](https://github.com/lexifina/global-law), one git history for every country's law: this is Guinea-Bissau's national law, which global-law reads at `guinea-bissau/national/acts/`.

**What is in it now:** the text of 221 Bissau-Guinean acts, one file per article (about 10,200 files), each on the day it took effect: the Constitution (the 1984 text as revised in 1996, from the National People's Assembly), codes and framework laws in [`codigos/`](codigos/) (among them the Civil Code, the Code of Civil Procedure, the Penal Code and the Labour Code), and laws, decree-laws, decrees, resolutions and orders by type and year; the business law of OHADA (its Treaty, 8 Uniform Acts in their 1997-2010 versions and the rules of its Court, 2,639 article files) in [`ohada/`](ohada/), and 4 UEMOA acts in [`uemoa/`](uemoa/), both community law that applies in Guinea-Bissau; [`STRUCTURE.md`](STRUCTURE.md) lists the folders. The national acts are copies of the Boletim Oficial: from official hosts (the Assembly, the Procuradoria-Geral da República, customs, the electoral commission, the Court of Auditors) or secondary (FAOLEX, the Faculdade de Direito de Bissau's legislation collections); scanned copies are read by OCR (Tesseract, Portuguese) or from the publisher's own text layer, as each act's `Text-source` trailer says. The earlier records stay: UN and WIPO Lex treaty actions in [`un-treaties/`](un-treaties/README.md) and [`treaties/`](treaties/README.md), a WIPO Lex [`catalogue/`](catalogue/README.md) and [`legal-system/`](legal-system/README.md) facts. [`REPRODUCE.md`](REPRODUCE.md) says how the files were made.

**Where the text comes from.** Guinea-Bissau has no online legal portal and no online Boletim Oficial. The Constitution and the electoral and citizenship laws come from the National People's Assembly (parlamento.gw, anp.gw). Most other acts are copies of Boletim Oficial issues published by FAOLEX (FAO), by public bodies on their own sites, or in the Faculdade de Direito de Bissau's collections (published by the Procuradoria-Geral da República), tagged with their `Source-status`; an official copy wins wherever one exists. Acts with no reliable date are held, not guessed; see REPRODUCE.md. OHADA texts come from OHADA's own Journal officiel (ohada.org, biblio.ohada.org): in French where the official copy has a text layer, else from OHADA's official English translation (Journal officiel, special edition of 24 November 2016), marked `Text-language: en`; French prevails (Treaty, article 42). UEMOA acts come from the UEMOA Commission (uemoa.int), in French.

Each UN treaty is one file named from its number in the UN Treaty Collection: `un-treaties/untc-iv-11.md` is the Convention on the Rights of the Child (IV-11). WIPO Lex records are named from its ids: `treaties/treaty-19793.md` is the Paris Agreement, `catalogue/law-07611.md` the Constitution of the Republic of Guinea-Bissau.

The records are in English, with names as Wikidata, the UN Treaty Collection and WIPO Lex give them. The laws themselves are in Portuguese, the official language.

## Questions as git commands

| Question | Command |
| --- | --- |
| Every action Guinea-Bissau took on the Convention on the Rights of the Child | `git log -p --word-diff -- un-treaties/untc-iv-11.md` |
| Which treaty action wrote each line? | `git blame un-treaties/untc-iv-11.md` |
| Every version of the Convention's record, with the day of each | `git log --format="%h %(trailers:key=In-force,valueonly,separator=) %an" -- un-treaties/untc-iv-11.md` |
| The record as it stood on 1 March 1990 | `python tools/on.py 1990-03-01 un-treaties untc-iv-11` |

**Outside git**, we also host this record publicly, for free:

- **[Ask Claude about Guinea-Bissau](https://global-law.lexifina.com/v1/try_claude?country=guinea-bissau)**: opens Claude with a first question ready.
- **[Ask ChatGPT](https://global-law.lexifina.com/v1/try_chatgpt?country=guinea-bissau)**: the same question in ChatGPT.
- **[Search Guinea-Bissau's record on our site](https://lexifina.com/law?country=guinea-bissau&q=Rights+of+the+Child)**: a search for "Rights of the Child" in its catalogue of titles, no account needed.
- **[Developer REST API](https://global-law.lexifina.com/v1/search_law?query=Rights+of+the+Child&jurisdiction=guinea-bissau)**: the same search as JSON, with no key. See the [documentation here](https://lexifina.com/api/global-law).

Both assistants read the record through the free Global law connector (MCP, `https://global-law.lexifina.com/mcp`); the first time, the chat gives you the link that adds it. Ask in English or in Portuguese.

**Host it yourself easily.** All it takes is git and Python, and the tools run on your machine:

```sh
git clone --depth 1 https://github.com/lexifina/global-law && cd global-law
python3 tools/countries.py add guinea-bissau/national/acts
python3 tools/law.py show 2026-01-01 guinea-bissau/national/acts/un-treaties/untc-iv-11.md
```

Opened in Claude Code, Cursor, VS Code or Codex, the clone also starts a local MCP server with the same tools ([MCP.md](https://github.com/lexifina/global-law/blob/main/MCP.md)).

## Dates

Each commit is dated at noon, Africa/Bissau, on the day recorded for the entry, and carries it in its `In-force:` trailer:

- a UN treaty action, by the day the UN Treaty Collection records for it (signature, ratification, accession or acceptance); it is the day of the action, not the day the treaty came into force for Guinea-Bissau;
- a WIPO Lex treaty, by Guinea-Bissau's ratification, accession or similar instrument (36 of 42), else its entry into force for Guinea-Bissau, else its signature;
- a catalogue law, by the date WIPO Lex records (promulgation, entry into force, commencement or adoption, in that order); WIPO Lex gives Decree-Law No. 6/96 "of March 3, 1996" as promulgated on 25 February 1997, and that day is used;
- git cannot store dates before 1970, so the one earlier commit (the Copyright Code, promulgated on 27 April 1966) is dated 1970-01-01, with the real day in `In-force:`. Ask for a date with `tools/on.py`, not `git log --before`.

Each UN treaty action is credited to the action (`Ratification: Convention on the Rights of the Child ...`), each WIPO Lex treaty to the treaty (`treaty-19793@wipo-int.invalid`), and catalogue entries to their day (`Catalogue entries of 1984-05-16`), each with an e-mail address that cannot exist; these are records, not laws. The first version of the UN list, and the legal-system facts (one version, dated 30 October 2026, the day they were read), are credited to the publisher, `World Intellectual Property Organization (WIPO Lex) and Wikidata` (`Kind: publisher`). The committer is Lexifina.

## How it is checked

- `tools/check_repo.py` reads every version back from git on the day it took effect and on the day before, and both must match the corpus the history was built from, whose hash is in [`data/corpus.sha256`](data/corpus.sha256); it also checks that every commit's trailers parse, that `main` has no merge commits and that no commit is dated in the future.
- `tools/build.py` writes the history from that one corpus file, and the same corpus gives the same commit hashes. [`REPRODUCE.md`](REPRODUCE.md), written at the build on 2026-10-30, records the checks as not yet run for that build and no second build compared.
- Only facts are taken from the sources: each file holds a name, dates and the page they came from, and no text of any law or treaty.
- [vulnerabilities/](vulnerabilities/): possible drafting mistakes in this law, found by global-law's detectors and checked by hand. Not run yet.

## What it does not show

- **Most of the law.** There is no online Boletim Oficial: what is here is what the Assembly, public bodies, the law faculty's collections and FAOLEX publish (strong on environment, fisheries, land, forests, mining, tax and the courts). The Civil Code (the Portuguese Code of 1966 as extended to Guinea in 1968, `codigos/codigo-civil/`) and the Lei Geral do Trabalho of 1986 (`codigos/lei-geral-do-trabalho/`, replaced by the Labour Code of 2022) are here, read by OCR (tesseract) from scans of the Diário do Governo and of the Boletim Oficial: check the scan before relying on any wording. The Code of Civil Procedure (the Portuguese Code of 1961 with its 1967 amendments, `codigos/codigo-de-processo-civil/`) is here, from the Faculdade de Direito de Bissau's collection. The Commercial Code of 1888 (`codigos/codigo-comercial/`, in force through Lei n.º 1/73 where OHADA has not replaced it) is here as enacted, read by OCR from the official 1888 collection; later amendments are not. The Code of Criminal Procedure is not here yet (only the Decreto-Lei 5/93 that approves it): no usable copy was found. OHADA's current versions of the Uniform Acts on general commercial law (2010), companies (2014), insolvency (2015), arbitration and mediation (2017), accounting (2017) and enforcement (2023) are not here: the official copies are scans, and the only text copies (ohada.com) need written permission. Amendments are separate acts; no consolidated text is made.
- **Most treaty actions.** The UN list covers the 78 status pages read, and WIPO Lex lists only the treaties it tracks; bilateral treaties are not here.
- **Reservations and declarations.** The treaty files give names and dates only.
- **A dated history of the facts.** Wikidata keeps none, and it can be incomplete or wrong.

## Sources

| Source | Kind | Past versions | Notes |
| --- | --- | --- | --- |
| [United Nations Treaty Collection](https://treaties.un.org/) | Status pages of multilateral treaties deposited with the UN Secretary-General | yes, each action on its day | Facts only: treaty names and the dates of Guinea-Bissau's actions; read on 29 October 2026 |
| [WIPO Lex](https://www.wipo.int/wipolex/en/members/profile/GW) (World Intellectual Property Organization) | Member profile: catalogue of laws, treaty actions | no, one record per law or treaty | Titles, subjects, dates and links; no text; read on 30 October 2026 |
| [Wikidata](https://www.wikidata.org/) | Facts about the state (CC0), not law | no, one reading | Read on 30 October 2026 |
| [Assembleia Nacional Popular](https://www.parlamento.gw/leis) (parlamento.gw, anp.gw) | Official: Constitution, electoral and citizenship laws, Regimento | one version each | Read on 26 November 2026 |
| [OHADA](https://www.ohada.org/) (Journal officiel de l'OHADA, biblio.ohada.org) | Official: Treaty, Uniform Acts, CCJA rules | one version each so far | Read on 27 November 2026 |
| [UEMOA](https://www.uemoa.int/les-actes) (Commission) | Official: community acts | one version each | Read on 27 November 2026 |
| [FAOLEX](https://www.fao.org/faolex/) (FAO) | Secondary copies of Boletim Oficial issues, many with the scanner's text layer (`Text-source: publisher OCR`) | one version per act | Read on 26 November 2026; FAO terms: reuse with acknowledgement |
| Other hosts named in each folder's README (Alfândegas, WHO, PGR Portugal/DCJRI, UNIOGBIS) | Boletim Oficial copies | one version per act | Read on 26 November 2026 |

## Licence

See [`LICENSE`](LICENSE). WIPO Lex content is published under CC BY 4.0, and only facts are copied from it, credited to WIPO, which does not endorse this repository; the Wikidata facts are CC0 1.0; from the UN Treaty Collection only facts are taken, the treaty names and the dates of treaty actions. Lexifina's history, commit messages, tables and tools are CC0 1.0.

No AI model wrote, translated or corrected legal text; the scripts were written by an AI model, and no model runs when the history is built (see [`REPRODUCE.md`](REPRODUCE.md)).

## Visualisations

- [visualisations/](visualisations/): charts drawn from this repository. Not drawn yet.

## More

From [lexifina/global-law](https://github.com/lexifina/global-law):

- [FEATURES.md](https://github.com/lexifina/global-law/blob/main/FEATURES.md): every feature, and what every corpus must support (`git blame`, `law.py`, the MCP tools)
- [FAQ.md](https://github.com/lexifina/global-law/blob/main/FAQ.md): questions and answers · [CONTRIBUTING.md](https://github.com/lexifina/global-law/blob/main/CONTRIBUTING.md): proposing changes · [MCP.md](https://github.com/lexifina/global-law/blob/main/MCP.md): the MCP server · [REPRODUCE.md](https://github.com/lexifina/global-law/blob/main/REPRODUCE.md): how it was built · [CHANGELOG.md](https://github.com/lexifina/global-law/blob/main/CHANGELOG.md)
- [FRESHNESS.md](https://github.com/lexifina/global-law/blob/main/FRESHNESS.md): how current each corpus is · [Monitoring](https://github.com/lexifina/global-law/tree/main/monitoring): whether updates are running · [WATCHING.md](https://github.com/lexifina/global-law/blob/main/WATCHING.md): how each official source is watched for changes
- [performance/](https://github.com/lexifina/global-law/tree/main/performance): how fast the tools are, measured
- [visualisations/](https://github.com/lexifina/global-law/tree/main/visualisations): charts and bridges across the world's law
- [Vulnerabilities](https://github.com/lexifina/global-law/tree/main/vulnerabilities): mistakes in legislation as published
