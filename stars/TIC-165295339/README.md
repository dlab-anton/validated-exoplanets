# TIC 165295339: 2 statistically validated planets, .91 (8.8115 days), .92 (36.9890 days)

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TIC 165295339, 124 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 165295339.91 | 8.81149 | 2.20 | 2.9 % | 0.76 % | 0.41 % | validated |
| TIC 165295339.92 | 36.98904 | 2.69 | 2.3 % | 0.64 % | 0.33 % | validated |

![Folded light and single transits of TIC 165295339.91, period 8.81149 days](TIC-165295339.91_transit.svg)

![Folded light and single transits of TIC 165295339.92, period 36.98904 days](TIC-165295339.92_transit.svg)

## Who found it

- In the lists I searched, TIC 165295339.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-10.
- In the lists I searched, TIC 165295339.92 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-15.

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 13 dips of TIC 165295339.91 (8.81149 days) and 5 dips of TIC 165295339.92 (36.98904 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.41 percent and 0.33 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (2.9 %); Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (2.3 % and 0.18 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 165295339.91, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test is not clear.
- TIC 165295339.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the light taken every two minutes the signal is weak.
- TIC 165295339.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 165295339.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 165295339.91, [The list of eclipsing pairs of Gaia](https://ui.adsabs.harvard.edu/abs/2023A%26A...674A..16M): a pair of stars 148 arcseconds away eclipses at half the period, perhaps by chance.
- What I measure for TIC 165295339.91: false-positive probability 0.41 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 13.5 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal, the period and the odds.
- TIC 165295339.92, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- What I measure for TIC 165295339.92: false-positive probability 0.33 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.4 sigma (`fpp_92.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-165295339.json](TIC-165295339.json).
- Public light-curve file list: [TIC-165295339_light-curve-files.csv](TIC-165295339_light-curve-files.csv).
- Folded light and transit tables: [TIC-165295339.91_transit_folded_light.csv](TIC-165295339.91_transit_folded_light.csv) (the numbers of the picture), [TIC-165295339.91_folded-light.csv](TIC-165295339.91_folded-light.csv), [TIC-165295339.91_transits.csv](TIC-165295339.91_transits.csv), [TIC-165295339.92_transit_folded_light.csv](TIC-165295339.92_transit_folded_light.csv) (the numbers of the picture), [TIC-165295339.92_folded-light.csv](TIC-165295339.92_folded-light.csv), [TIC-165295339.92_transits.csv](TIC-165295339.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 165295339, Gaia DR3 and DR4 3460866681270428928, 2MASS J11563362-3637512, WISE J115633.55-363752.3, TYC 7230-00845-1.
- Alternate spellings: TIC-165295339, TIC165295339.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
