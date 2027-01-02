# TIC 32396415.91: a statistically validated planet, 1.5 Earth radii, 1.6092 days

TIC 32396415.91 is a statistically validated planet around TIC 32396415, 152 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 32396415.91 | 1.60924 | 1.46 | 7.8 % | 2.6 % | 1.3 % | validated |

![Folded light and single transits of TIC 32396415.91, period 1.60924 days](TIC-32396415.91_transit.svg)

## Who found it

- TIC 32396415.91 was reported earlier by AClaybrook/tess-planet-candidates on GitHub (2026) and Claybrook in Zenodo record 25143369 (2026). The order of the reports is unknown. eumemic/exoplanets on GitHub (2026) detected the signal too.

A search of 43 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Public TESS light curves show 63 repeating dips of TIC 32396415.91 every 1.60924 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (7.8 % and 0.26 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 32396415.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 32396415.91, [Claybrook (2026)](<https://zenodo.org/records/25737370>): chance of another cause 0.08201, above my limit of 0.015. ([source](record/finding_sources.json))
- TIC 32396415.91, [AClaybrook/tess-planet-candidates](<https://github.com/AClaybrook/tess-planet-candidates/blob/c65bb2bb74a0/data/planet_candidates.csv>): chance of another cause 0.08201, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TIC 32396415.91: chance of another cause 1.345%, below my limit of 1.5%. Chance of a nearby source 0.05569%, below my limit of 0.1%. ([source](record/finding_sources.json))
- TIC 32396415.91, [AClaybrook/tess-planet-candidates](<https://github.com/AClaybrook/tess-planet-candidates/blob/c65bb2bb74a0/data/candidates.json>): chance of another cause 0.08201, above my limit of 0.015. `nfpp` = 0.00323 (chance of a nearby source), above my limit of 0.001. ([source](record/finding_sources.json))

TIC 32396415.91 — 2 more findings (1 work) could count against it: the place of the dip. My own measurements answer each one. Shift in the pixel image not measured. Chance the dip is on this star 0.999, above the threshold for a clear location (about 0.9933). ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-32396415.json](TIC-32396415.json).
- Public light-curve file list: [TIC-32396415_light-curve-files.csv](TIC-32396415_light-curve-files.csv).
- Folded light and transit tables: [TIC-32396415.91_transit_folded_light.csv](TIC-32396415.91_transit_folded_light.csv) (the numbers of the picture), [TIC-32396415.91_folded-light.csv](TIC-32396415.91_folded-light.csv), [TIC-32396415.91_transits.csv](TIC-32396415.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TIC 32396415, Gaia DR3 and DR4 5021708649049172096, 2MASS J01443837-3127473, WISE J014438.30-312747.7, WISE J014438.31-312747.8.
- Alternate spellings: TIC-32396415, TIC32396415.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
