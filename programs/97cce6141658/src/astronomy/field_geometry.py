"""Catalogue geometry without the light-curve stack, also used by readers.

Keep these two scalar operations identical to standalone measure.py.
"""
import math

REDDEST, BLUEST = 1.8, .4    # G-RP of the reddest dwarfs of type M and L, and RP-G of the hottest stars


def red_light(g, rp):
    """How bright a neighbour is in red light. Gaia measures RP over 3.5 arcseconds, so beside a bright star a faint one gets its light: TOI-4424 has one with G 20.4 and RP 14.9.
    No star has such a colour. It then counts as bright as the reddest star of its G would be, which is more than it is and never less."""
    return rp if g is None or rp is None or not (math.isfinite(g) and math.isfinite(rp)) else max(min(rp, g+BLUEST), g-REDDEST)


def apart(a, b):
    """Offset of b from a in arcsec, along right ascension and declination."""
    return ((b[0]-a[0]+180) % 360-180)*math.cos(math.radians(a[1]))*3600, (b[1]-a[1])*3600
