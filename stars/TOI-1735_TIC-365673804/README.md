# TOI-1735.01: a statistically validated planet, 2.6 Earth radii, 10.3858 days (TIC 365673804)

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-1735.01 is a statistically validated planet around TOI-1735 (TIC 365673804), 99 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1735.01 | 10.38576 | 2.64 | 1 % | 0.21 % | 0.102 % | validated |

![Folded light and single transits of TOI-1735.01, period 10.38576 days](TOI-1735.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1735.01 was first listed by TESS project on 2020-02-27.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 29 repeating dips of TOI-1735.01 every 10.38576 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.102 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-1735.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the field around the star is crowded.
- TOI-1735.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-1735.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-1735.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-1735.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): the field is crowded, with scattered light and a possible second dip.
- TOI-1735.01, [The page of the star on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=365673804): a star 7.4 magnitudes fainter lies 4.4 arcseconds away.
- TOI-1735.01, [The page of the star on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=365673804): a star 7.9 magnitudes fainter lies 8.3 arcseconds away.
- TOI-1735.01, [The page of the star on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=365673804): a star 7.4 magnitudes fainter lies 4.7 arcseconds away.
- TOI-1735.01, [Observer note 5144 on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=365673804): the star's speed scatters by 460 metres per second, with an out-of-phase shift.
- TOI-1735.01, [Observer note 4711 on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=365673804): the star's measured speed may show a long-term drift.
- TOI-1735.01, [Observer note 4628 on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=365673804): two speed measurements show an out-of-phase shift of 273 metres per second.
- TOI-1735.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-1735.01, [Collier and Derfer (2026)](https://auto-fpp.com/): their table counts one unresolved companion star.
- What I measure for TOI-1735.01: false-positive probability 0.1 percent, nearby false-positive probability 1.3e-60 percent, on-target probability 0.9951, signal-to-noise 29.5 sigma (`fpp_01.json`). All rules hold, also those for a second dip, the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1735_TIC-365673804.json](TOI-1735_TIC-365673804.json).
- Public light-curve file list: [TOI-1735_TIC-365673804_light-curve-files.csv](TOI-1735_TIC-365673804_light-curve-files.csv).
- Folded light and transit tables: [TOI-1735.01_transit_folded_light.csv](TOI-1735.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1735.01_folded-light.csv](TOI-1735.01_folded-light.csv), [TOI-1735.01_transits.csv](TOI-1735.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1735, TIC 365673804, Gaia DR3 and DR4 2197103787427997056, 2MASS J20532129+6413440, WISE J205321.36+641344.7.
- Alternate spellings: TOI1735, TIC-365673804, TIC365673804.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
