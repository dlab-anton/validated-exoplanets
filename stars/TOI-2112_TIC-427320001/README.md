# WITHDRAWN (TOI-2112.03): TOI-2112: 1 statistically validated planet, .01 (14.0110 days) (TIC 427320001)

> **TOI-2112.03 was withdrawn on 2026-12-31.** A more precise look now finds a small dip halfway between the transits. It has 20 percent of the transit's depth, 87 ± 5 parts per million. That is 17.5 sigma by the formal error. Both numbers are above the limits of Collier et al. (2026, section 4.2.2), 10 percent and 3 sigma. My earlier look found no dip there (-37 ± 34 parts per million). The formal error leaves out the slow waves in this star's light, which may cause the dip. Nothing shows that TOI-2112.03 is a pair of stars. It stays a candidate. The earlier record stays below and nothing was deleted.

> Updated on 2026-12-30: corrected who first listed the signal.

> Updated on 2026-12-30: explained waves beside the dip for TOI-2112.01.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

TOI-2112 (TIC 427320001), 86 parsecs away, has 1 statistically validated planet and 1 withdrawn signal from the Transiting Exoplanet Survey Satellite (TESS).

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2112.01 | 14.01099 | 4.14 | 1.1 % | 0.25 % | 0.18 % | validated |
| TOI-2112.03 | 28.37145 | 3.79 | 1 % | 0.28 % | 0.21 % | withdrawn |

![Folded light and single transits of TOI-2112.01, period 14.01099 days](TOI-2112.01_transit.svg)

![Folded light and single transits of TOI-2112.03, period 28.37145 days](TOI-2112.03_transit.svg)

## Who found it

- In the lists I searched, TOI-2112.01 was first listed by TESS project on 2020-07-28.
- In the lists I searched, TOI-2112.03 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user osborn on 2022-12-22.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar, GitHub, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 22 earlier works for this signal, notably [zenodo:25532748](https://zenodo.org/records/25532749), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 14 dips of TOI-2112.01 (14.01099 days) and 8 dips of TOI-2112.03 (28.37145 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.18 percent and 0.21 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- For .01: waves beside the dip come from pulsations of the host star; removing them leaves all 14 transits on the star with the same depth and duration.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- Valizadegan et al. (2025, TESS sectors 14 to 60) gave TOI-2112.01 an ExoMiner score of 0.0331 (below the 0.5 limit). A classifier score is not a false-positive probability. I also use 4 newer TESS sectors (10 to 14 transits, signal-to-noise ratio 14.0 to 17.8), pixel images excluding 49 neighbours, and Gaia companion limits.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2112_TIC-427320001.json](TOI-2112_TIC-427320001.json).
- Public light-curve file list: [TOI-2112_TIC-427320001_light-curve-files.csv](TOI-2112_TIC-427320001_light-curve-files.csv).
- Folded light and transit tables: [TOI-2112.01_transit_folded_light.csv](TOI-2112.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2112.01_folded-light.csv](TOI-2112.01_folded-light.csv), [TOI-2112.01_transits.csv](TOI-2112.01_transits.csv), [TOI-2112.03_transit_folded_light.csv](TOI-2112.03_transit_folded_light.csv) (the numbers of the picture), [TOI-2112.03_folded-light.csv](TOI-2112.03_folded-light.csv), [TOI-2112.03_transits.csv](TOI-2112.03_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2112, HD 216925, HIP 113195, TIC 427320001, Gaia DR3 and DR4 2225859933504206080.
- Alternate spellings: TOI2112, HD-216925, HD216925, HIP-113195, HIP113195, TIC-427320001.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
