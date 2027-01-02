# EPIC 210423938.01: a statistically validated planet, 2.0 Earth radii, 19.8606 days (TIC 242994397)

EPIC 210423938.01 is a statistically validated planet around EPIC 210423938 (TIC 242994397), 149 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 210423938.01 | 19.86061 | 1.97 | 4.3 % | 1.3 % | 1.1 % | validated |

![Folded light and single transits of EPIC 210423938.01, period 19.86061 days](EPIC-210423938.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 210423938.01 was first listed by Mayo and co-authors on 2018-02-14 (UTC); newly validated here. Also listed by Dattilo et al. 2019, 2019-03-25 (UTC); Kruse et al. 2019, 2019-07-25 (UTC); Zink et al. 2021, 2021-09-06 (UTC).

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS and K2 light curves show 4 repeating dips of EPIC 210423938.01 every 19.86061 days. I left out 1 K2 measurement because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Mayo et al. (March 2018, K2 campaigns 0 to 10) gave EPIC 210423938.01 a false-positive probability of 0.0845 (limit 0.015) from the same 15 transits. My public model alone also exceeds 0.015 (0.0433); Gaia companion limits bring it to 0.0107.
- EPIC 210423938.01, [Zenodo record 23751525](<https://zenodo.org/records/23751525>): chance of another cause 0.0845, above my limit of 0.015. ([source](record/finding_sources.json))
- EPIC 210423938.01, [Planets orbiting bright stars in K2 campaigns 0-10 (Mayo+, 2018)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/155/136/Planets>): chance of another cause 0.0845, above my limit of 0.015. ([source](record/finding_sources.json))
- EPIC 210423938.01, [275 candidates and 149 validated planets orbiting bright stars in K2 campaigns 0-10](<https://ui.adsabs.harvard.edu/abs/2018AJ....155..136M>): chance of another cause 0.0845, above my limit of 0.015. ([source](record/finding_sources.json))
- EPIC 210423938.01, [Mayo et al. (2018)](<https://ui.adsabs.harvard.edu/abs/2018AJ....155..136M>): chance of another cause 0.0845, above my limit of 0.015. ([source](record/finding_sources.json))
- EPIC 210423938.01, [work](<https://ui.adsabs.harvard.edu/abs/2021AJ....162..259Z>): `VFlag` = `LPPC` (The planet candidate (PC) flag identifies an unconfirmed candidate and the low priority planet candidate (LPPC) flag designates a weak or more difficult to validate candidate). ([source](record/finding_sources.json)) ([definition](record/doubts.json))
- What I measure for EPIC 210423938.01: chance of another cause 1.068%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

EPIC 210423938.01 — 2 more findings (1 work) could count against it: the shape of the dip. My own measurements answer each one. Difference between odd and even dips 0.4398 sigma, below my limit of 3 sigma. Strongest second dip 3.748 sigma. 16 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-210423938_TIC-242994397.json](EPIC-210423938_TIC-242994397.json).
- Public light-curve file list: [EPIC-210423938_TIC-242994397_light-curve-files.csv](EPIC-210423938_TIC-242994397_light-curve-files.csv).
- Folded light and transit tables: [EPIC-210423938.01_transit_folded_light.csv](EPIC-210423938.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-210423938.01_folded-light.csv](EPIC-210423938.01_folded-light.csv), [EPIC-210423938.01_transits.csv](EPIC-210423938.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: EPIC 210423938, TIC 242994397, Gaia DR3 and DR4 38953983282748416, 2MASS J04012935+1400006, WISE J040129.36+140000.5.
- Alternate spellings: EPIC-210423938, EPIC210423938, TIC-242994397, TIC242994397.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
