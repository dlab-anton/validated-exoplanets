# KOI-4647.01: a statistically validated planet, 2.5 Earth radii, 37.9054 days (TIC 159300861)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

> Updated on 2026-12-31: misread code in Petigura et al. (2022) corrected: their search for the lines of a second star saw none.

KOI-4647.01 is a statistically validated planet around KOI-4647 (KIC 9947653, TIC 159300861), 1166 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-4647.01 | 37.90536 | 2.52 | 0.093 % | 0.051 % | 0.05 % | validated |

![Folded light and single transits of KOI-4647.01, period 37.90536 days](KOI-4647.01_transit.svg)

## Who found it

- In the lists I searched, KOI-4647.01 was first listed by Kepler project.

A search of 53 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Kepler recorded 31 usable dips for KOI-4647.01 (period 37.90536 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.05 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- I checked KOI-4647.01 against Kepler instrumental noise using Burke et al. (2019). With their wider signal-strength scatter test, the 95th-percentile noise chance rises to 5.8 percent, above my 1 percent limit.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star has lower surface gravity (log g 3.72), so that sample does not cover it directly.

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-4647.01 an ExoMiner score of 0.24 (below the 0.5 limit), using the same Kepler light. A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.986). My Kepler instrumental-noise test gives below 0.0001 percent (limit 1 percent). My test on false positives with such scores is still open.
- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-4647.01 a false-positive probability of 0.2 (limit 0.015) from the same 31 transits. Their main part (0.12, long) is an artificial test for transits longer than their simulated planets have around that star. They used 0.80 ± 0.04 solar radii; Gaia gives me 2.54 ± 0.12, and my rule "the length of the transit fits this star" holds. On-target pixels (0.9997, 28 neighbours excluded) and odd-even dips (1.3 sigma) answer their background eclipsing-binary part (0.069); my 0.05 percent still differs.
- KOI-4647.01, [Virtual Lab: Eksoplanet](https://zenodo.org/records/25200670), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- KOI-4647.01, [Kalafatis (2026)](https://zenodo.org/records/23751525): the false-positive chance came out at 20 per cent.
- KOI-4647.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- What I measure for KOI-4647.01: false-positive probability 0.05 percent, nearby false-positive probability 0 percent, on-target probability 0.9997, signal-to-noise 9.0 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-4647_TIC-159300861.json](KOI-4647_TIC-159300861.json).
- Public light-curve file list: [KOI-4647_TIC-159300861_light-curve-files.csv](KOI-4647_TIC-159300861_light-curve-files.csv).
- Folded light and transit tables: [KOI-4647.01_transit_folded_light.csv](KOI-4647.01_transit_folded_light.csv) (the numbers of the picture), [KOI-4647.01_folded-light.csv](KOI-4647.01_folded-light.csv), [KOI-4647.01_transits.csv](KOI-4647.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-4647, KIC 9947653, TIC 159300861, Gaia DR3 and DR4 2127819883269785088, 2MASS J19210223+4653064.
- Alternate spellings: KOI4647, KIC-9947653, KIC9947653, TIC-159300861, TIC159300861.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
