# TIC 230065842.01: a statistically validated planet, 6.2 Earth radii, 4.3790 days

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 230065842.01 is a statistically validated planet around TIC 230065842, 647 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 230065842.01 | 4.37902 | 6.22 | 0.93 % | 0.48 % | 0.41 % | validated |

![Folded light and single transits of TIC 230065842.01, period 4.37902 days](TIC-230065842.01_transit.svg)

## Who found it

- In the lists I searched, TIC 230065842.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 4 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [Yavuz 2026](https://zenodo.org/records/23680707), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 105 repeating dips of TIC 230065842.01 every 4.37902 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.41 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 230065842.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 182 arcseconds away seems to move with this one, but by their measure it may be chance (1.1, likely pairs stay below 0.1).
- What I measure for TIC 230065842.01: false-positive probability 0.41 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 29.3 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-230065842.json](TIC-230065842.json).
- Public light-curve file list: [TIC-230065842_light-curve-files.csv](TIC-230065842_light-curve-files.csv).
- Folded light and transit tables: [TIC-230065842.01_transit_folded_light.csv](TIC-230065842.01_transit_folded_light.csv) (the numbers of the picture), [TIC-230065842.01_folded-light.csv](TIC-230065842.01_folded-light.csv), [TIC-230065842.01_transits.csv](TIC-230065842.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 230065842, Gaia DR3 and DR4 1695940443248627840, 2MASS J15223919+7049237, WISE J152239.17+704923.5, APASS 60071593.
- Alternate spellings: TIC-230065842, TIC230065842.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
