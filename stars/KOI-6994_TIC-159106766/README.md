# KOI-6994.01: a statistically validated planet, 0.9 Earth radii, 4.2590 days (TIC 159106766)

KOI-6994.01 is a statistically validated planet around KOI-6994 (KIC 8227464, TIC 159106766), 633 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-6994.01 | 4.25897 | 0.88 | 0.45 % | 0.25 % | 0.21 % | validated |

![Folded light and single transits of KOI-6994.01, period 4.25897 days](KOI-6994.01_transit.svg)

## Who found it

- In the lists I searched, KOI-6994.01 was first listed by Kepler project.

A search of 53 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Kepler recorded 268 usable dips for KOI-6994.01 (period 4.25897 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.21 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-6994.01 a false-positive probability of 0.02 (limit 0.015) from the same 268 transits. Most of their number (0.008) is their boxy part, an artificial test for dips with steeper sides than their simulated planets have, not an eclipsing binary. All their eclipsing-binary parts sum to 0.00702. My radius ratio (0.00499) and impact parameter (0.33) make ingress 0.56 percent of the transit, as a small planet near the middle of the star does. The signal is 9.5 times the noise, outside the Kepler instrumental-noise region (period 4.26 days); my probability (0.21 percent) still differs from theirs.
- KOI-6994.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- KOI-6994.01, [Planetary candidates observed by Kepler VII. The (2016)](https://ui.adsabs.harvard.edu/abs/2016ApJS..224...12C): their automated vetting asked for a check by eye but kept it a candidate.
- What I measure for KOI-6994.01: false-positive probability 0.21 percent, nearby false-positive probability 0 percent, on-target probability 0.9994, signal-to-noise 9.5 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-6994_TIC-159106766.json](KOI-6994_TIC-159106766.json).
- Public light-curve file list: [KOI-6994_TIC-159106766_light-curve-files.csv](KOI-6994_TIC-159106766_light-curve-files.csv).
- Folded light and transit tables: [KOI-6994.01_transit_folded_light.csv](KOI-6994.01_transit_folded_light.csv) (the numbers of the picture), [KOI-6994.01_folded-light.csv](KOI-6994.01_folded-light.csv), [KOI-6994.01_transits.csv](KOI-6994.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-6994, KIC 8227464, TIC 159106766, Gaia DR3 and DR4 2126905841211988992, 2MASS J19190509+4408239.
- Alternate spellings: KOI6994, KIC-8227464, KIC8227464, TIC-159106766, TIC159106766.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
