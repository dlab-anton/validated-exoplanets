# TIC 126790589.91: a statistically validated planet, 2.6 Earth radii, 27.6764 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected what other works say about the signal.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TIC 126790589.91 is a statistically validated planet around TIC 126790589, 118 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 126790589.91 | 27.67637 | 2.64 | 8.4 % | 0.6 % | 0.33 % | validated |

![Folded light and single transits of TIC 126790589.91, period 27.67637 days](TIC-126790589.91_transit.svg)

## Who found it

- In the lists I searched, TIC 126790589.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 46 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TIC 126790589.91 every 27.67637 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.33 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (8.4 % and 6.5 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their sector comparison gave a 3.08 mismatch, with no signal in newer data.
- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 62 an unlabelled table showed an unusual 102.3 and 97.7 pair.
- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the light taken every two minutes the signal is weak.
- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in several sectors, their unlabelled light-centre table leaves offset units unclear.
- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their automated summary names a neighbouring star 26.73 arcseconds away.
- TIC 126790589.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): an unlabelled table shows an apparent false-positive chance up to 4.08 per cent.
- TIC 126790589.91, [macrogrants/skydex](https://github.com/macrogrants/skydex): a star catalogue lists a wide companion about 36.8 arcseconds away.
- TIC 126790589.91, [The Washington Double Star Catalog](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/wds): a fainter star stands 36.8 arcseconds away.
- TIC 126790589.91, [transit-trials](https://github.com/derek/transit-trials), [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 37 arcseconds away moves with this one.
- TIC 126790589.91, [transit-trials](https://github.com/derek/transit-trials): a table lists a wide companion 36.8 arcseconds away, with an unclear flag.
- What I measure for TIC 126790589.91: false-positive probability 0.33 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.3 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-126790589.json](TIC-126790589.json).
- Public light-curve file list: [TIC-126790589_light-curve-files.csv](TIC-126790589_light-curve-files.csv).
- Folded light and transit tables: [TIC-126790589.91_transit_folded_light.csv](TIC-126790589.91_transit_folded_light.csv) (the numbers of the picture), [TIC-126790589.91_folded-light.csv](TIC-126790589.91_folded-light.csv), [TIC-126790589.91_transits.csv](TIC-126790589.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 126790589, HD 78837, Gaia DR3 and DR4 5326698090671028352, 2MASS J09083592-4841111, WISE J090835.84-484110.7.
- Alternate spellings: TIC-126790589, TIC126790589, HD-78837, HD78837.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
