# TIC 435924571.91: a statistically validated planet, 2.6 Earth radii, 11.4229 days

> Updated on 2026-12-31: corrected what other works say about the signal.

TIC 435924571.91 is a statistically validated planet around TIC 435924571, 95 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 435924571.91 | 11.42289 | 2.57 | 3.6 % | 0.81 % | 0.45 % | validated |

![Folded light and single transits of TIC 435924571.91, period 11.42289 days](TIC-435924571.91_transit.svg)

## Who found it

- In the lists I searched, TIC 435924571.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 12 repeating dips of TIC 435924571.91 every 11.42289 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.45 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.6 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets), [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their check flagged a neighbouring star 18 arcseconds away.
- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 71 the dimming appeared far from the centre of the light.
- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the nearest star that could mimic the dip lay 71.92 arcseconds away.
- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 70 the dimming seemed off centre.
- TIC 435924571.91, [Planet Candidates](https://zenodo.org/records/25737370), [Claybrook (2026)](https://zenodo.org/records/25560509) ([another record](https://zenodo.org/records/25648885)), [AClaybrook/tess-planet-candidates](https://github.com/AClaybrook/tess-planet-candidates): their automated check gave a false-alarm chance of 5.9 per cent.
- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their false-alarm chance fell to 1.26 per cent after limits on companion stars.
- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their test put the odds of a false alarm at 4.1 per cent.
- TIC 435924571.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their automated check put the dimming 4.98 off centre.
- TIC 435924571.91, [The Washington Double Star Catalog](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/wds): a fainter star is listed as a very wide partner, at least 999.9 arcseconds away.
- What I measure for TIC 435924571.91: false-positive probability 0.45 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.7 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-435924571.json](TIC-435924571.json).
- Public light-curve file list: [TIC-435924571_light-curve-files.csv](TIC-435924571_light-curve-files.csv).
- Folded light and transit tables: [TIC-435924571.91_transit_folded_light.csv](TIC-435924571.91_transit_folded_light.csv) (the numbers of the picture), [TIC-435924571.91_folded-light.csv](TIC-435924571.91_folded-light.csv), [TIC-435924571.91_transits.csv](TIC-435924571.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 435924571, Gaia DR3 and DR4 3307090668636350976, 2MASS J04222525+1153258, WISE J042225.35+115325.6, LP 475-440.
- Alternate spellings: TIC-435924571, TIC435924571.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
