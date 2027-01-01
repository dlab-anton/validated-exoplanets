# TOI-1686.01: a statistically validated planet, 3.5 Earth radii, 6.7054 days (TIC 102672709)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

> Updated on 2026-12-31: corrected what other works say about the signal.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-1686.01 is a statistically validated planet around TOI-1686 (TIC 102672709), 205 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1686.01 | 6.70535 | 3.52 | 1.3 % | 0.49 % | 0.26 % | validated |

![Folded light and single transits of TOI-1686.01, period 6.70535 days](TOI-1686.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1686.01 was first listed by TESS project on 2020-01-30.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 10 repeating dips of TOI-1686.01 every 6.70535 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images rule out 23 of 26 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.26 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-1686.01 a false-positive probability of 0.04 (limit 0.015) and a nearby one of 0.00333 (limit 0.001). I use 3 newer TESS sectors (4 to 10 transits, signal-to-noise ratio 5.7 to 15.4), pixel images excluding 23 neighbours, and Gaia companion limits.
- TOI-1686.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): an observer note says more than one star shares this pixel.
- TOI-1686.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-1686.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-1686.01, [Zenodo record 14906878](https://zenodo.org/records/14906878): their list notes a wide companion of 0.466 solar masses and a mismatched planet radius.
- TOI-1686.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): their catalogue note says this star lies in a crowded field.
- TOI-1686.01, [Behmard et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022AJ....163..160B): a bound companion star lies 3260 astronomical units away.
- TOI-1686.01, [Michel and Mugrauer (2023)](https://ui.adsabs.harvard.edu/abs/2023AN....34430055M), [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- TOI-1686.01, [The page of the star on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=102672709): sharp infrared images show a fainter companion star 4.6 arcseconds away, inside the same pixel.
- TOI-1686.01, [Observer note on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=102672709): the star's speed varied by 226 metres per second with no clear orbital pattern.
- TOI-1686.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-1686.01, [The Washington Double Star Catalog](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/wds): a fainter star stands 15.7 arcseconds away.
- What I measure for TOI-1686.01: false-positive probability 0.26 percent, nearby false-positive probability 0.00016 percent, on-target probability 0.9524, signal-to-noise 15.4 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1686_TIC-102672709.json](TOI-1686_TIC-102672709.json).
- Public light-curve file list: [TOI-1686_TIC-102672709_light-curve-files.csv](TOI-1686_TIC-102672709_light-curve-files.csv).
- Folded light and transit tables: [TOI-1686.01_transit_folded_light.csv](TOI-1686.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1686.01_folded-light.csv](TOI-1686.01_folded-light.csv), [TOI-1686.01_transits.csv](TOI-1686.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1686, TIC 102672709, Gaia DR3 and DR4 489195267484624128, 2MASS J04065544+6607107, WISE J040655.46+660710.6.
- Alternate spellings: TOI1686, TIC-102672709, TIC102672709.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
