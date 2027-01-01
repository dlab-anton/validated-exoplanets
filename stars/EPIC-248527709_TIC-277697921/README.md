# EPIC 248527709.02: a statistically validated planet, 2.4 Earth radii, 10.4715 days (TIC 277697921)

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 248527709.02 is a statistically validated planet around EPIC 248527709 (TIC 277697921), 156 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 248527709.02 | 10.47154 | 2.36 | 2 % | 0.59 % | 0.31 % | validated |

![Folded light and single transits of EPIC 248527709.02, period 10.47154 days](EPIC-248527709.02_transit.svg)

## Who found it

- In the lists I searched, EPIC 248527709.02 was first listed by ProtoJeb21 on Zooniverse on 2018-01-04 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/487915?comment=853361); newly validated here. Also listed by zoo3hans on Zooniverse, 2018-05-12 (UTC), https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/533119?comment=1048237; Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026. eumemic/exoplanets on GitHub (2026) detected the signal too.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 5 usable dips for EPIC 248527709.02 (period 10.47154 days). TESS could not show their recurrence. I left out 1 K2 measurement because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.31 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found


EPIC 248527709.02 — 1 more finding (1 work) could count against it: the strength of the signal. My own measurements answer it. Signal above the noise 13.75 sigma, above my limit of 7 sigma. 4 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-248527709_TIC-277697921.json](EPIC-248527709_TIC-277697921.json).
- Public light-curve file list: [EPIC-248527709_TIC-277697921_light-curve-files.csv](EPIC-248527709_TIC-277697921_light-curve-files.csv).
- Folded light and transit tables: [EPIC-248527709.02_transit_folded_light.csv](EPIC-248527709.02_transit_folded_light.csv) (the numbers of the picture), [EPIC-248527709.02_folded-light.csv](EPIC-248527709.02_folded-light.csv), [EPIC-248527709.02_transits.csv](EPIC-248527709.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 248527709, TOI-5161, TIC 277697921, Gaia DR3 and DR4 3860737963411851008, 2MASS J10132400+0357364.
- Alternate spellings: EPIC-248527709, EPIC248527709, TOI5161, TIC-277697921, TIC277697921.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
