# TOI-7825.01: a statistically validated planet, 5.7 Earth radii, 4.8576 days (TIC 193096383)

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

TOI-7825.01 is a statistically validated planet around TOI-7825 (TIC 193096383), 344 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7825.01 | 4.85764 | 5.74 | 2.6 % | 1.1 % | 0.73 % | validated |

![Folded light and single transits of TOI-7825.01, period 4.85764 days](TOI-7825.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7825.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user salinas on 2025-03-25.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 30 repeating dips of TOI-7825.01 every 4.85764 days. One dip of TOI-7825.01, on barycentric Julian day 2460028.40, reads 6,655 ± 713 parts per million where the others give 3,165. Something else may overlap it, or the dip may be missing.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.73 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7825.01, [Brown (2026)](https://zenodo.org/records/23297362): their study labels the star an eccentric, likely blended pair of eclipsing stars.
- TOI-7825.01, [The catalogue of the fast box search](https://zenodo.org/records/24093964): their automated check warned that the dip lasts too long and is pointed.
- TOI-7825.01, [Hunt v2](https://zenodo.org/records/24571362): the centre of the light seemed to move away from the star.
- TOI-7825.01, [tess-open-tois](https://github.com/nrolabs/tess-open-tois): their classifier gave an unsure planet score of 0.737, below its limit.
- TOI-7825.01, [tess-open-tois](https://github.com/nrolabs/tess-open-tois): the centre of the light shifted 5.34 arcseconds, with a possible second dip.
- TOI-7825.01, [tess-open-tois](https://github.com/nrolabs/tess-open-tois): their study lists it as inconclusive, with a 4.3 per cent false-positive chance.
- TOI-7825.01, [tess-open-tois](https://github.com/nrolabs/tess-open-tois): their test gave a false-positive chance of about 1 to 5 per cent.
- TOI-7825.01, [tess-open-tois](https://github.com/nrolabs/tess-open-tois): their classifier left it unselected, with false-positive odds around 1 to 5 per cent.
- TOI-7825.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-7825.01, [Hunt v2](https://zenodo.org/records/24571362): a possible bright neighbour and a 2.12 standard-deviation shift in the light centre.
- TOI-7825.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-7825.01: false-positive probability 0.73 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 28.9 sigma (`fpp_01.json`). All rules hold, also those for a second dip, the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7825_TIC-193096383.json](TOI-7825_TIC-193096383.json).
- Public light-curve file list: [TOI-7825_TIC-193096383_light-curve-files.csv](TOI-7825_TIC-193096383_light-curve-files.csv).
- Folded light and transit tables: [TOI-7825.01_transit_folded_light.csv](TOI-7825.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7825.01_folded-light.csv](TOI-7825.01_folded-light.csv), [TOI-7825.01_transits.csv](TOI-7825.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7825, TIC 193096383, Gaia DR3 and DR4 5468665245341684224, 2MASS J10272970-2730560, WISE J102729.68-273055.9.
- Alternate spellings: TOI7825, TIC-193096383, TIC193096383.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
