# TOI-6898.91: a statistically validated planet, 1.5 Earth radii, 5.4687 days (TIC 441158994)

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TOI-6898.91 is a statistically validated planet around TOI-6898 (TIC 441158994), 57 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6898.91 | 5.46871 | 1.49 | 2.5 % | 0.4 % | 0.3 % | validated |

![Folded light and single transits of TOI-6898.91, period 5.46871 days](TOI-6898.91_transit.svg)

## Who found it

- In the lists I searched, TOI-6898.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-07, and as a planet candidate by Rollo on 2026-10-10 in Zenodo record 23288559.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 3 earlier works for this signal, notably [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62), [zenodo:25210787](https://zenodo.org/records/25210788;zenodo:25210787), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TOI-6898.91 every 5.46871 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 % and 0.18 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TOI-6898.91, [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/vetted_signals_toi_hosts.csv.gz#L202) (2026-11-04) noted: the strength of the single transits is not consistent. I measure 18 transits, depth 530 parts per million, signal-to-noise 9.1 sigma, false-positive probability 0.3 percent (`planet_91.json; fpp_91.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6898_TIC-441158994.json](TOI-6898_TIC-441158994.json).
- Public light-curve file list: [TOI-6898_TIC-441158994_light-curve-files.csv](TOI-6898_TIC-441158994_light-curve-files.csv).
- Folded light and transit tables: [TOI-6898.91_transit_folded_light.csv](TOI-6898.91_transit_folded_light.csv) (the numbers of the picture), [TOI-6898.91_folded-light.csv](TOI-6898.91_folded-light.csv), [TOI-6898.91_transits.csv](TOI-6898.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6898, TIC 441158994, Gaia DR3 and DR4 6626368113699333248, 2MASS J22123743-2412323, WISE J221237.41-241233.7.
- Alternate spellings: TOI6898, TIC-441158994, TIC441158994.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
