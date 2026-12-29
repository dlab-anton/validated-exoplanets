# The same step for Kepler: fixed before any answer was made

Written 28 December 2026. Kepler has measured the place of the lost light itself, with the shape of a star at each spot of the chip and over all quarters (Bryson et al. 2013). The last table (DR25, NASA Exoplanet Archive, q1_q17_dr25_koi) gives it for each signal as two numbers with errors: koi_dikco_mra and koi_dikco_mdec, from the place of the star in the Kepler Input Catalog. 1,532 of the 1,603 open small candidates of the bulk list have them. So no pixel is fetched.

## The equation
As in where.py: chance of a star ~ odds beforehand(eclipse that it needs) x p(place measured | light lost at that star). Three things differ:
1. p(place) = a normal law with the errors of the table, spread by a systematic error with wide feet (Student, one width, one number of degrees of freedom), learned here.
2. How much of a neighbour's light falls into the aperture is not known without pixels. It is measured: Coughlin et al. (2014) name the parent of 638 false KOIs by its period, with distance, brightness and both depths. From that follows the share of light against the distance, and its scatter. Learned from the parents that are not in the test.
3. Stars brighter than Kp 11.5 fill their pixels, and the method then says nothing (Bryson et al. 2013, section 5): their place is not used.

## Who
- **P, target must win:** KOIs whose planet has a measured mass (NASA, "Mass" or "Msini": speeds or transit times). Lot, seed 20261229; the first 80 teach the systematic error, the next 120 are the test.
- **N, the named parent must win:** KOIs of Coughlin et al. (2014, table 2), "Direct PRF", parent 2 to 60 arcsec away. The parent was found by its period, not by the place of the light. Lot, same seed; the first 120 are the test, all others teach the share of light. A KOI whose star has a planet with a mass, or that is in both sets, is left out.
- No signal without an offset in DR25 counts; it is replaced and counted.

## Line
At most 2 wrong of 120 in each set, as for TESS. Reported too: how often the likeliest star is the named one (within 1.5 arcsec), the share not decided, honesty, by brightness.

## Addition, after the learning stars and before any answer was made for a star of the test
The 74 learning planets fainter than Kp 11.5 ask for no systematic error beside the errors of the table (which hold a floor already), and none lies farther than 3.1 errors away. So instead of wide feet the law gets the same guard as a sector of TESS: a place that is wrong altogether, anywhere within 60 arcsec, with the chance 1/(planets+2).

## Result of this test, 28 December 2026: it does not hold
P: 113 of 120 right, 0 wrong, 7 not decided. N: 56 of 119 right, **9 wrong**, 54 not decided. (The line "named parent: 0 of 119" of result_k.txt is a fault of the evaluation: the column RAh of the table is in degrees and not in hours. The answers do not use it.)
Why: a parent farther than about 10 arcsec stands outside of the pixels that Kepler kept for the star. Its wings are seen, and the project's single-star fit then puts the light somewhere on the way: at half the way for 15-20 arcsec, at a seventh for 30-45, and near the target for 45-60 (far.py, the 239 parents outside of this test). The equation took the measured place as the place of the star. Some of the "parents" are also no parents: K03564 loses 23 % and K03821 59 % of its light at its own place.
