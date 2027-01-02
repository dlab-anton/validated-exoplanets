# KOI-4818.01: a statistically validated planet, 1.1 Earth radii, 3.7990 days (TIC 159049890)

KOI-4818.01 is a statistically validated planet around KOI-4818 (KIC 9459162, TIC 159049890), 913 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-4818.01 | 3.79898 | 1.07 | 1.9 % | 1 % | 0.82 % | validated |

![Folded light and single transits of KOI-4818.01, period 3.79898 days](KOI-4818.01_transit.svg)

## Who found it

- In the lists I searched, KOI-4818.01 was first listed by the Kepler project (reported in 2014); newly validated here.

A search of 54 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 327 usable dips for KOI-4818.01 (period 3.79898 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.82 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.
- A second star moves with this one, 5.7 arcsec away and 3.8 mag fainter (El-Badry et al. 2021).
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star is hotter (6398 kelvin), so that sample does not cover it directly.

## What others doubted, and what I found

- KOI-4818.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.601`. ([source](record/finding_sources.json))
- What I measure for KOI-4818.01: chance of another cause 0.817%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-4818.01 — 3 more findings (3 works) could count against it: the chance of another cause. My own measurements answer each one. 10 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-4818_TIC-159049890.json](KOI-4818_TIC-159049890.json).
- Public light-curve file list: [KOI-4818_TIC-159049890_light-curve-files.csv](KOI-4818_TIC-159049890_light-curve-files.csv).
- Folded light and transit tables: [KOI-4818.01_transit_folded_light.csv](KOI-4818.01_transit_folded_light.csv) (the numbers of the picture), [KOI-4818.01_folded-light.csv](KOI-4818.01_folded-light.csv), [KOI-4818.01_transits.csv](KOI-4818.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: KOI-4818, KIC 9459162, TIC 159049890, Gaia DR3 and DR4 2127315894627849344, 2MASS J19172359+4603168.
- Alternate spellings: KOI4818, KIC-9459162, KIC9459162, TIC-159049890, TIC159049890.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
