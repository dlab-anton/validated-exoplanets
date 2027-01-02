# TIC 302515524.91: a statistically validated planet, 2.6 Earth radii, 10.4886 days

TIC 302515524.91 is a statistically validated planet around TIC 302515524, 192 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 302515524.91 | 10.48855 | 2.62 | 2 % | 0.63 % | 0.31 % | validated |

![Folded light and single transits of TIC 302515524.91, period 10.48855 days](TIC-302515524.91_transit.svg)

## Who found it

- TIC 302515524.91 was reported earlier by AClaybrook/tess-planet-candidates on GitHub (2026) and Claybrook in Zenodo record 25143369 (2026). The order of the reports is unknown.

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TIC 302515524.91 every 10.48855 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.31 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2 % and 0.17 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- A second star moves with this one, 160.3 arcsec away and 0.2 mag fainter (El-Badry et al. 2021).

## What others doubted, and what I found

- TIC 302515524.91, [Claybrook (2026)](<https://zenodo.org/records/25560509>) (4 findings, one shown): chance of another cause 0.01918, above my limit of 0.015. ([source](record/finding_sources.json))
- TIC 302515524.91, [AClaybrook/tess-planet-candidates](<https://github.com/AClaybrook/tess-planet-candidates/blob/c65bb2bb74a0/data/candidates.json>): chance of another cause 0.01918, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TIC 302515524.91: chance of another cause 0.3119%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TIC 302515524.91 — 7 more findings (4 works) could count against it: the chance of another cause. My own measurements answer each one. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-302515524.json](TIC-302515524.json).
- Public light-curve file list: [TIC-302515524_light-curve-files.csv](TIC-302515524_light-curve-files.csv).
- Folded light and transit tables: [TIC-302515524.91_transit_folded_light.csv](TIC-302515524.91_transit_folded_light.csv) (the numbers of the picture), [TIC-302515524.91_folded-light.csv](TIC-302515524.91_folded-light.csv), [TIC-302515524.91_transits.csv](TIC-302515524.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TIC 302515524, Gaia DR3 and DR4 5146627016938316928, 2MASS J02203770-1437396, WISE J022037.72-143739.6, TYC 5284-02398-1.
- Alternate spellings: TIC-302515524, TIC302515524.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
