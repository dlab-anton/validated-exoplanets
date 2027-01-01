# TOI-1805.01: a statistically validated planet, 3.0 Earth radii, 24.0511 days (TIC 165763244)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

TOI-1805.01 is a statistically validated planet around TOI-1805 (TIC 165763244), 143 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1805.01 | 24.05106 | 3.02 | 1.8 % | 0.6 % | 0.35 % | validated |

![Folded light and single transits of TOI-1805.01, period 24.05106 days](TOI-1805.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1805.01 was first listed by TESS project on 2020-04-15.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 10 repeating dips of TOI-1805.01 every 24.05106 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.35 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.8 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-1805.01 a false-positive probability of 0.03 (limit 0.015) and a nearby one of 0.0014 (limit 0.001). I use 6 newer TESS sectors (5 to 10 transits, signal-to-noise ratio 8.8 to 16.4), pixel images excluding 8 neighbours, and Gaia companion limits.
- TOI-1805.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): multiple stars share the pixel, and events in sector 76 were contaminated by scattered light.
- TOI-1805.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-1805.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-1805.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): their catalogue marks the sector 22 signal as possibly instrument noise.
- TOI-1805.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-1805.01, [Burt et al. (2025)](https://ui.adsabs.harvard.edu/abs/2025AJ....170..216B): their table marked this signal with an uncertain label.
- TOI-1805.01, [Cacciapuoti et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022MNRAS.513..102C): their sector 22 table flagged a field star in the central pixel.
- TOI-1805.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-1805.01: false-positive probability 0.35 percent, nearby false-positive probability 3.6e-41 percent, on-target probability 0.9987, signal-to-noise 16.4 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1805_TIC-165763244.json](TOI-1805_TIC-165763244.json).
- Public light-curve file list: [TOI-1805_TIC-165763244_light-curve-files.csv](TOI-1805_TIC-165763244_light-curve-files.csv).
- Folded light and transit tables: [TOI-1805.01_transit_folded_light.csv](TOI-1805.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1805.01_folded-light.csv](TOI-1805.01_folded-light.csv), [TOI-1805.01_transits.csv](TOI-1805.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1805, TIC 165763244, Gaia DR3 and DR4 1601127631440423424, 2MASS J15283360+5511075, WISE J152833.68+551107.2.
- Alternate spellings: TOI1805, TIC-165763244, TIC165763244.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
