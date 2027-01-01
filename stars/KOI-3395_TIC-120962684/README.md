# KOI-3395.02: a statistically validated planet, 1.5 Earth radii, 5.0397 days (TIC 120962684)

> Updated on 2026-12-31: corrected what other works say about the signal.

KOI-3395.02 is a statistically validated planet around KOI-3395 (KIC 3219037, TIC 120962684), 1653 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-3395.02 | 5.03966 | 1.52 | 0.54 % | 0.36 % | 0.32 % | validated |

![Folded light and single transits of KOI-3395.02, period 5.03966 days](KOI-3395.02_transit.svg)

## Who found it

- In the lists I searched, KOI-3395.02 was first listed by Kepler project.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Kepler recorded 243 usable dips for KOI-3395.02 (period 5.03966 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.32 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- KOI-3395.02, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165): the score for a planet is low or unsure.
- KOI-3395.02, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- KOI-3395.02, [The Kepler follow-up observation program. I. A (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F): light of the companion star changes the radius by a factor of 1.0206.
- KOI-3395.02, [The Kepler follow-up observation program. I. A (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F): one fainter companion star is listed near the host.
- KOI-3395.02, [The Kepler follow-up observation program. I. A (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F): one companion star is listed for this host.
- KOI-3395.02, [The Kepler follow-up observation program. I. A (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F), [The page of the star on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=120962684): a fainter companion star lies 3.689 arcseconds away.
- KOI-3395.02, [ExoFOP observing note](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=120962684): a possible companion star was seen 3.69 arcseconds away.
- KOI-3395.02, [martindevora/exoml](https://github.com/martindevora/exoml): their classifier gives a low planet score of 0.389258.
- KOI-3395.02, [Morton et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M): they give a false-positive probability of 0.08 percent and keep it a candidate.
- KOI-3395.02, [The Washington Double Star Catalog](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/wds): a fainter star stands 3.7 arcseconds away.
- What I measure for KOI-3395.02: false-positive probability 0.32 percent, nearby false-positive probability 0.00017 percent, on-target probability 0.9959, signal-to-noise 7.3 sigma (`fpp_02.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-3395_TIC-120962684.json](KOI-3395_TIC-120962684.json).
- Public light-curve file list: [KOI-3395_TIC-120962684_light-curve-files.csv](KOI-3395_TIC-120962684_light-curve-files.csv).
- Folded light and transit tables: [KOI-3395.02_transit_folded_light.csv](KOI-3395.02_transit_folded_light.csv) (the numbers of the picture), [KOI-3395.02_folded-light.csv](KOI-3395.02_folded-light.csv), [KOI-3395.02_transits.csv](KOI-3395.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-3395, KIC 3219037, TIC 120962684, Gaia DR3 and DR4 2099979389861133696, 2MASS J19060969+3819573.
- Alternate spellings: KOI3395, KIC-3219037, KIC3219037, TIC-120962684, TIC120962684.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
