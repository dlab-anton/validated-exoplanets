# TIC 302377820.91: a statistically validated planet, 3.9 Earth radii, 29.9243 days

TIC 302377820.91 is a statistically validated planet around TIC 302377820, 190 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 302377820.91 | 29.92428 | 3.86 | 0.87 % | 0.28 % | 0.13 % | validated |

![Folded light and single transits of TIC 302377820.91, period 29.92428 days](TIC-302377820.91_transit.svg)

## Who found it

- In the lists I searched, TIC 302377820.91 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-13.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 4 repeating dips of TIC 302377820.91 every 29.92428 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.13 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 302377820.91, [Claybrook (2026)](<https://zenodo.org/records/25560509>) (3 findings, one shown): chance of another cause 0.02557, above my limit of 0.015. ([source](record/finding_sources.json))
- TIC 302377820.91, [AClaybrook/tess-planet-candidates](<https://github.com/AClaybrook/tess-planet-candidates/blob/c65bb2bb74a0/data/planet_candidates.csv>) (2 findings, one shown): chance of another cause 0.02557, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TIC 302377820.91: chance of another cause 0.1252%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TIC 302377820.91 — 2 more findings (2 works) could count against it: the chance of another cause. My own measurements answer each one. 5 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-302377820.json](TIC-302377820.json).
- Public light-curve file list: [TIC-302377820_light-curve-files.csv](TIC-302377820_light-curve-files.csv).
- Folded light and transit tables: [TIC-302377820.91_transit_folded_light.csv](TIC-302377820.91_transit_folded_light.csv) (the numbers of the picture), [TIC-302377820.91_folded-light.csv](TIC-302377820.91_folded-light.csv), [TIC-302377820.91_transits.csv](TIC-302377820.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 302377820, Gaia DR3 and DR4 6789294330819924608, 2MASS J21232921-2857564, WISE J212329.24-285756.7, TYC 6950-00633-1.
- Alternate spellings: TIC-302377820, TIC302377820.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
