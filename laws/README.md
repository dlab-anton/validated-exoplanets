# Where the measured numbers come from

Each number in these files was learned from data with known answers. Not every folder here can be re-run from the bundled files alone: some carry the scripts, frozen plans and recorded results, while the raw archive data or private training sets stay outside. Each section below states whether it can be run here or carries its result only.

## period_law

`src/astronomy/period_law.json`: how often a settled period is wrong although the equation is sure of it. Planets were planted into the real light of 663 stars, and the programs were asked blind. The table has the 3,087 settled answers, 87 of them wrong. `python3 learn.py` gives the numbers of the program from it. Twelve answers of the second program came after the numbers were made; they are empty in the table. The stars have running numbers here: some answers are signals of real stars that nobody has listed.

**Re-running:** Carries its scripts, plan and result only (needs raw archive data or inputs not bundled here to re-run).

- [period_law/honest.py](period_law/honest.py)
- [period_law/quantities.py](period_law/quantities.py)
- [period_law/kin.py](period_law/kin.py)
- [period_law/named.py](period_law/named.py)
- [period_law/two_causes.py](period_law/two_causes.py)
- [period_law/pairs.json](period_law/pairs.json)
- [period_law/draw3.py](period_law/draw3.py)
- [period_law/learn.py](period_law/learn.py)
- [period_law/periods.json.gz](period_law/periods.json.gz)

## pairs_kepler

`src/astronomy/pairs_kepler.json`: how the periods of two planets of one star stand to each other, from the cumulative list of Kepler at the NASA Exoplanet Archive (fetched 26 December 2026).

**Re-running:** Carries its scripts, plan and result only (needs raw archive data or inputs not bundled here to re-run).

- [pairs_kepler/pairs_kepler.py](pairs_kepler/pairs_kepler.py)
- [pairs_kepler/koi_plane.csv](pairs_kepler/koi_plane.csv)

## orbits

`src/astronomy/orbits.json`: how well Gaia DR4 knows the path of a quiet star, from 377 of them, and what a hidden companion would do to it. The passages themselves come from ESA's archive by the numbers in `ids_quiet.json`.

**Re-running:** Carries its scripts, plan and result only (needs raw archive data or inputs not bundled here to re-run).

- [orbits/PLAN.md](orbits/PLAN.md)
- [orbits/learn.py](orbits/learn.py)
- [orbits/orbit.py](orbits/orbit.py)
- [orbits/path.py](orbits/path.py)
- [orbits/to_json.py](orbits/to_json.py)
- [orbits/ids_quiet.json](orbits/ids_quiet.json)
- [orbits/quiet.json](orbits/quiet.json)
- [orbits/relation.json](orbits/relation.json)
- [orbits/law.json](orbits/law.json)
- [orbits/result.txt](orbits/result.txt)
- [orbits/result_truth.txt](orbits/result_truth.txt)

## pictures

`src/astronomy/pictures.json`: what the pictures of Gaia DR4 show of a close companion. Learned on stars that published surveys saw single, tested on published pairs. The programs tell it and do not let it decide.

**Re-running:** Carries its scripts, plan and result only (needs raw archive data or inputs not bundled here to re-run).

- [pictures/PLAN.md](pictures/PLAN.md)
- [pictures/learn_pic.py](pictures/learn_pic.py)
- [pictures/law.py](pictures/law.py)
- [pictures/pic.py](pictures/pic.py)
- [pictures/band.py](pictures/band.py)
- [pictures/to_json.py](pictures/to_json.py)
- [pictures/split.json](pictures/split.json)
- [pictures/band.json](pictures/band.json)
- [pictures/law_pic.json](pictures/law_pic.json)
- [pictures/result_test.txt](pictures/result_test.txt)

## place

`src/astronomy/where.json`, `where_kepler.json`: how far the measured place of the lost light lies from the true one. Learned on planets with a measured mass; tested on 240 others and 240 signals of neighbours, `signals.csv`. The images are the public pixel files of MAST.

**Re-running:** Carries its scripts, plan and result only (needs raw archive data or inputs not bundled here to re-run).

- [place/PLAN.md](place/PLAN.md)
- [place/PLAN2.md](place/PLAN2.md)
- [place/PLAN_G.md](place/PLAN_G.md)
- [place/learng.py](place/learng.py)
- [place/grid.py](place/grid.py)
- [place/result2.txt](place/result2.txt)
- [place/result3.txt](place/result3.txt)
- [place/PLAN_K.md](place/PLAN_K.md)
- [place/PLAN_K2.md](place/PLAN_K2.md)
- [place/learnk2.py](place/learnk2.py)
- [place/testk2.py](place/testk2.py)
- [place/result_k2.txt](place/result_k2.txt)
- [place/signals.csv](place/signals.csv)

## place_prior

`src/astronomy/where_prior.json`: how often a star is an eclipsing pair, and how deep its dips are. From the tables of Kirk et al. 2016 (VizieR J/AJ/151/68) and Prsa et al. 2022 (VizieR J/ApJS/258/16), which the script reads as `kepler_eb.tsv` and `tess_eb.tsv`. They are to be had there and are not copied.

**Re-running:** Carries its scripts, plan and result only (needs raw archive data or inputs not bundled here to re-run).

- [place_prior/prior_table2.py](place_prior/prior_table2.py)

## exam_2

The exam behind the word "covered by exam 2": the plan as it was frozen before anybody knew the seed, the hashes, and the result. 1,478 stars got one planted planet each; of 812 released periods one was wrong.

**Re-running:** Carries its scripts, plan and result only (needs raw archive data or inputs not bundled here to re-run).

- [exam_2/PLAN.md](exam_2/PLAN.md)
- [exam_2/FREEZE.txt](exam_2/FREEZE.txt)
- [exam_2/result.txt](exam_2/result.txt)
