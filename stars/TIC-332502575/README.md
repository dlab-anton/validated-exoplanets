# TIC 332502575.91: a statistically validated planet, 2.5 Earth radii, 26.7741 days

TIC 332502575.91 is a statistically validated planet around TIC 332502575, 378 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 332502575.91 | 26.77412 | 2.54 | 4.8 % | 1.4 % | 0.81 % | validated |

![Folded light and single transits of TIC 332502575.91, period 26.77412 days](TIC-332502575.91_transit.svg)

## Who found it

- In the lists I searched, TIC 332502575.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 30 repeating dips of TIC 332502575.91 every 26.77412 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.81 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.8 % and 1.9 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 18 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 81 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 40 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 17 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 80 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 82 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 21 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their estimate of the false-alarm chance used only 3 sectors of observations.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 26 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 84 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 20 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their automated check put the false-positive chance at 3 per cent.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 14 their check suggested the dimming was off centre.
- TIC 332502575.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 78 their check suggested the dimming was off centre.
- What I measure for TIC 332502575.91: false-positive probability 0.81 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.6 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-332502575.json](TIC-332502575.json).
- Public light-curve file list: [TIC-332502575_light-curve-files.csv](TIC-332502575_light-curve-files.csv).
- Folded light and transit tables: [TIC-332502575.91_transit_folded_light.csv](TIC-332502575.91_transit_folded_light.csv) (the numbers of the picture), [TIC-332502575.91_folded-light.csv](TIC-332502575.91_folded-light.csv), [TIC-332502575.91_transits.csv](TIC-332502575.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 332502575, Gaia DR3 and DR4 1417257087906136320, 2MASS J17481999+5411514, WISE J174820.00+541151.7, APASS 56277287.
- Alternate spellings: TIC-332502575, TIC332502575.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
