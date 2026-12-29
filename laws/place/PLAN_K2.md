# Kepler, second attempt: fixed before any answer was made for its test stars

Written 28 December 2026, after the first attempt failed (PLAN_K.md).

## What is new
p(place measured | light lost at a star d arcsec away) = a(d) x [the errors of the table around the star] + (1-a(d)) x [a normal law around r(d) x the way to the star, with one width along the way and one beside it]. a, r and the two widths are measured against the distance on named parents. For the target itself nothing changes. Everything else is as before, the guard 1/(planets+2) included.

## Who
- **Learning:** the 80 planets as before; the parents with the numbers 0 to 239 of the lot, those of the failed test included, for they have been looked at.
- **Test N:** the parents with the numbers 240 to 359. Not one answer was made for them. One thing has to be said: their measured places went into the summary of far.py that showed the kind of the law (not its numbers).
- **Test P:** the 15 planets with a mass that are left, then other confirmed planets of Kepler with an offset in DR25 by lot (seed 20261230), until 120. These have no measured mass, and most were validated with the help of this very offset, so they are the weaker half.

## Line
At most one wrong for each full 60 in each set, so 2 of 120.

## Addition, before any answer was made for a star of this test
Only pairs with the flag 0 count. The authors give 1 where "the listed parent is likely not the true physical parent, but another contaminated object", and 2 and 3 where the depth or the match is unusual (Coughlin et al. 2014, notes to table 2; read in the original). In 22 pairs the "parent" even loses less light than the KOI. Learning: 203 parents. Test: 106 at most, so **at most 1 wrong** is allowed there.
