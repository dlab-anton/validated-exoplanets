# KOI-2009.01: a statistically validated planet, 2.5 Earth radii, 86.7492 days (TIC 137817482)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

KOI-2009.01 is a statistically validated planet around KOI-2009 (KIC 2449431, TIC 137817482), 647 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-2009.01 | 86.74920 | 2.50 | 0.91 % | 0.5 % | 0.39 % | validated |

![Folded light and single transits of KOI-2009.01, period 86.74920 days](KOI-2009.01_transit.svg)

## Who found it

- In the lists I searched, KOI-2009.01 was first listed by Kepler project.

A search of 53 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 14 usable dips for KOI-2009.01 (period 86.74920 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images rule out 105 of 106 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.39 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, KOI-2009.01 still has a false-positive probability of 0.38 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-2009.01 a false-positive probability of 0.8 (limit 0.015) from the same 14 transits. Most of their number (0.8) is their boxy part, an artificial test for dips with steeper sides than their simulated planets have, not an eclipsing binary. All their eclipsing-binary parts sum to 0. My radius ratio (0.0212) and impact parameter (0.11) make ingress 2.1 percent of the transit, as a small planet near the middle of the star does. The signal is 29.7 times the noise, above the Kepler instrumental-noise region (signal strength 29.1, limit 15); my probability (0.39 percent) still differs from theirs.
- KOI-2009.01, [Observers on ExoFOP](https://exofop.ipac.caltech.edu/kepler/edit_target.php?id=2009): a fainter star stands 1.5 arcseconds away.
- What I measure for KOI-2009.01: false-positive probability 0.39 percent, nearby false-positive probability 0 percent, on-target probability 0.9774, signal-to-noise 29.7 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-2009_TIC-137817482.json](KOI-2009_TIC-137817482.json).
- Public light-curve file list: [KOI-2009_TIC-137817482_light-curve-files.csv](KOI-2009_TIC-137817482_light-curve-files.csv).
- Folded light and transit tables: [KOI-2009.01_transit_folded_light.csv](KOI-2009.01_transit_folded_light.csv) (the numbers of the picture), [KOI-2009.01_folded-light.csv](KOI-2009.01_folded-light.csv), [KOI-2009.01_transits.csv](KOI-2009.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-2009, KIC 2449431, TIC 137817482, Gaia DR3 2051853525392393344, Gaia DR3 and DR4 2051853525399301888.
- Alternate spellings: KOI2009, KIC-2449431, KIC2449431, TIC-137817482, TIC137817482.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
