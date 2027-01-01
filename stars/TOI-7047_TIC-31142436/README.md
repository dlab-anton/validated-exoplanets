# TOI-7047.01: a statistically validated planet, 2.9 Earth radii, 5.2730 days (TIC 31142436)

> Updated on 2026-12-29: added earlier doubt notes and measurements for TOI-7047.01.

> Updated on 2026-12-30: corrected who first listed the signal.

> Updated on 2026-12-31: corrected who listed the signal first.

TOI-7047.01 is a statistically validated planet around TOI-7047 (TIC 31142436), 216 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7047.01 | 5.27300 | 2.89 | 1.55 % | 0.55 % | 0.25 % | validated |

![Folded light and single transits of TOI-7047.01, period 5.27300 days](TOI-7047.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7047.01 was first listed by Yu et al. 2019.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 18 earlier works for this signal, notably [github:mariyaholic/ad_astra](https://github.com/mariyaholic/ad_astra/blob/f22b96861b596d63ea79453c6cdeea85bc05b2b2/reports/handback-cloud-b548f0b5b1bf110a/REPORT.md), [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 25 repeating dips of TOI-7047.01 every 5.27300 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.25 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.55 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TOI-7047.01, [zenodo:25532748](https://zenodo.org/records/25532749) (2026-12-23) noted: ranked as not a planet by machine learning (planet chance 0.18). I measure false-positive probability 0.25 percent, nearby false-positive probability 0 percent, signal-to-noise 17.6 sigma (`fpp_01.json`). These data cannot settle it.
- For TOI-7047.01, [Agola (2026)](https://github.com/macrogrants/skydex/blob/main/findings/followups/validated-planets-batch-001/all-130-dips-hold-three-planets-need-a-second-look.md) noted: the transit lasts longer than a circular orbit around this star allows. The transit fits stars of at most 1.05 g/cm3, and this star has 2.40 g/cm3. An orbit with an eccentricity of about 0.27 explains this, or 0.17 at the error limit of the star. The false-positive probability of 0.25 percent includes eccentric orbits. A velocity curve would settle it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7047_TIC-31142436.json](TOI-7047_TIC-31142436.json).
- Public light-curve file list: [TOI-7047_TIC-31142436_light-curve-files.csv](TOI-7047_TIC-31142436_light-curve-files.csv).
- Folded light and transit tables: [TOI-7047.01_transit_folded_light.csv](TOI-7047.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7047.01_folded-light.csv](TOI-7047.01_folded-light.csv), [TOI-7047.01_transits.csv](TOI-7047.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7047, TIC 31142436, Gaia DR3 and DR4 2957061240717417856, 2MASS J05253542-2531018, WISE J052535.44-253102.2.
- Alternate spellings: TOI7047, TIC-31142436, TIC31142436.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
