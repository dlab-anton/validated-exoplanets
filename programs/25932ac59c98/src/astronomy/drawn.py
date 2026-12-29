"""Reads a curve of limits out of a picture made of dots of light, where the telescope gives nothing else.

The 2.5 m telescope of the Sternberg institute (SAI) puts its limits into ExoFOP as a PNG that one program draws, always alike: a frame, ticks, black dots joined by a line, and a small image in the
corner. Nobody has to guess a scale: the dots stand 2, 5, 8 ... pixels of the camera from the star, and the archive gives the size of a pixel. The long ticks at the side are 1 or 2 magnitudes apart,
counted from 0 at the top. And the archive states the limit at one arcsecond in words: a curve that does not say the same there is not used.
"""
import math
import struct
import zlib


def pixels(body):
    """The darkness of a PNG with 8 bits and without interlacing: rows of bytes, the largest of the three colours for each pixel."""
    if body[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("no PNG")
    at, data, head = 8, b"", None
    while at < len(body):
        size, kind = struct.unpack(">I4s", body[at:at+8])
        piece = body[at+8:at+8+size]
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", piece)
        elif kind == b"IDAT":
            data += piece
        at += size+12
    wide, high, bits, colour, _, _, woven = head
    n = {0: 1, 2: 3, 6: 4}.get(colour)
    if bits != 8 or n is None or woven or wide*high > 4e6:
        raise ValueError("a kind of PNG that is not read")
    raw, row, rows, step = zlib.decompress(data), bytearray(wide*n), [], wide*n+1
    for y in range(high):
        how, line = raw[y*step], bytearray(raw[y*step+1:(y+1)*step])
        if how == 1:
            for i in range(n, len(line)):
                line[i] = (line[i]+line[i-n]) & 255
        elif how == 2:
            line = bytearray((a+b) & 255 for a, b in zip(line, row))
        elif how == 3:
            for i in range(len(line)):
                line[i] = (line[i]+((line[i-n] if i >= n else 0)+row[i])//2) & 255
        elif how == 4:
            for i in range(len(line)):
                a, b, c = line[i-n] if i >= n else 0, row[i], row[i-n] if i >= n else 0
                p, q, r = abs(b-c), abs(a-c), abs(a+b-2*c)
                line[i] = (line[i]+(a if p <= q and p <= r else b if q <= r else c)) & 255
        row = line
        rows.append(bytes(map(max, line[0::n], line[1::n], line[2::n])) if n > 1 else bytes(line))
    return rows


def runs(values, least):
    """(first, last) of every stretch of True that is long enough."""
    out, start = [], None
    for i, v in enumerate([*values, False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i-start >= least:
                out.append((start, i-1))
            start = None
    return out


def limits(body, pixel, stated):
    """[(arcsec, magnitudes)] from a picture of SAI. pixel: arcsec per pixel of the camera. stated: (magnitudes, arcsec) as the archive says it in words."""
    rows = pixels(body)
    high, wide = len(rows), len(rows[0])
    def need(ok, why):
        if not ok:
            raise ValueError(why)
    # the frame: its lines are dark all along
    level = [y for y in range(high) if sum(v < 90 for v in rows[y]) > .7*wide]
    upright = [x for x in range(wide) if sum(rows[y][x] < 90 for y in range(high)) > .7*high]
    need(len(level) > 1 and len(upright) > 1, "the picture has no frame")
    group = lambda v: [sum(g)/len(g) for g in (lambda out: out)(_groups(v))]
    ys, xs = group(level), group(upright)
    need(len(ys) == 2 and len(xs) == 2 and ys[1]-ys[0] > .5*high, "the picture has another frame")
    (top, bottom), (left, right) = ys, xs
    # whole magnitudes: the ticks at the left side that are twice as long as the others
    ink = lambda x, y: rows[y][x] < 90
    long_ = []
    for a, b in runs([ink(int(left)+22, y) for y in range(int(top)+8, int(bottom)-7)], 2):
        long_.append((a+b)/2+int(top)+8)
    need(len(long_) >= 2, "no ticks at the side")
    unit = (long_[-1]-long_[0])/(len(long_)-1)
    need(all(abs(b-a-unit) < 2 for a, b in zip(long_, long_[1:])) and abs(long_[0]-top-unit) < 3, "the ticks at the side are not even")
    # the dots: black, and wider than the line. The small image has a frame of its own, and nothing is read inside of it
    black = lambda x, y: rows[y][x] < 14
    disc = [(i, j) for i in range(-5, 6) for j in range(-5, 6) if i*i+j*j <= 27]
    inside = _picture(rows, int(left), int(right), int(top), int(bottom))
    found = []
    for x in range(int(left)+6, int(right)-6):
        for y in range(int(top)-1, int(bottom)-6):
            if black(x, y) and not (inside and inside[0]-45 <= x <= inside[1]+12 and inside[2]-12 <= y <= inside[3]+45):
                if all(black(x+i, y+j) for i, j in ((-5, 0), (5, 0), (0, 5), (0, -5) if y > top+6 else (0, 4), (-3, 3), (3, 3))):
                    found.append((sum(black(x+i, y+j) for i, j in disc if y+j >= 0), x, y))
    dots = []
    for _, x, y in sorted(found, reverse=True):
        if all(abs(x-a) > 8 for a, _, _ in dots):
            near = [(p, q) for _, p, q in found if abs(p-x) < 5 and abs(q-y) < 5]
            dots.append((sum(p for p, _ in near)/len(near), sum(q for _, q in near)/len(near), len(near)))
    dots.sort()
    need(len(dots) > 8, f"only {len(dots)} dots are found")
    step = sorted(b[0]-a[0] for a, b in zip(dots, dots[1:]))[len(dots)//2]
    step = (dots[-1][0]-dots[0][0])/round((dots[-1][0]-dots[0][0])/step)
    need(all(abs(b[0]-a[0]-step) < 4 for a, b in zip(dots, dots[1:])), "a dot is missing in the row")
    need(abs((dots[0][0]-left)/step-2/3) < .12, "the first dot does not stand at two pixels")
    # A long tick is worth 1 magnitude, or 2 where the curve goes deep, or half of one. The words of the archive say which: no two of these fit them.
    mag, sep = stated
    told = {}
    for worth in (.5, 1., 2.):
        curve = [(round(pixel*(2+3*k), 4), round(max(0., worth*(y-top)/unit), 3)) for k, (_, y, _) in enumerate(dots)]
        near = next((u+(v-u)*(sep-a)/(b-a) for (a, u), (b, v) in zip(curve, curve[1:]) if a <= sep <= b), None)
        if near is not None and abs(near-mag) <= .35:
            return curve
        told[worth] = near
    raise ValueError(f"the archive says {mag:g} mag at {sep:g} arcsec, the picture {'nothing' if told[1.] is None else f'{told[1.]:.1f}'}")


def _groups(v):
    out = []
    for x in v:
        if out and x-out[-1][-1] <= 2:
            out[-1].append(x)
        else:
            out.append([x])
    return out


def _picture(rows, left, right, top, bottom):
    """The small coloured image in the corner: (x from, x to, y from, y to), or None. Its frame is a dark line of at least a quarter of the width, away from the large frame."""
    lines = []
    for y in range(top+12, bottom-12):
        for a, b in runs([rows[y][x] < 90 for x in range(left+40, right-20)], (right-left)//4):
            lines.append((y, a+left+40, b+left+40))
    if not lines:
        return None
    return min(a for _, a, _ in lines), max(b for _, _, b in lines), min(y for y, _, _ in lines), max(y for y, _, _ in lines)


# ---- a summary that is only a photograph of words
# Robo-AO gave ExoFOP one page for each star of its survey of red dwarfs, and in it nothing but a picture: the night, the number of the star in Gaia DR2 and what was seen stand there as drawn letters. One program drew
# them all, so every figure stands at the same place. The number of the star is the proof that the reading is right.
FIGURES = """
000001e007f806180c0c0c0c0c0c0c0c1c0e1c0e0c0c0c0c0c0c0c1c061807f801e0
000003c00fc00cc000c000c000c000c000c000c000c000c000c000c000c007fc07fc
000007e00ff80838001c001c001c00180038007000e001c0038007000e000ffc0ffc
000003e00ff80c38001c000c001c001803f003f0001c000c000c000c081c0ff807e0
00000070007000f001b001b00330063004300c3018301ffe1ffe0030003000300030
00000ff80ff80c000c000c000fe00ff00838001c000c000c000c001c08380ff007e0
000000f003fc07080e000c000c000df00ff80e1c0c0c0c0e0c0e0c0c061c03f801f0
00000ffc0ffc0018001800180030003000700060006000c000c001c0018001800300
000003f007f80e1c0c0c0c0c0c0c061803f007f80e1c0c0c0c0c0c0c0e1c07f803f0
000003e007f00e180c1c1c0c1c0c0c0c0e1c07fc03ec000c000c001c04380ff003c0
""".split()    # 0 to 9, 17 rows of 14 points each, the mean of the 135 figures in five of these pages
NOBODY = (88, 99, 103, 113, 123, 132, 135, 145, 149, 166, 170, 180, 183, 193, 197, 206, 211, 212, 216, 226, 230, 239, 243, 251, 261, 271, 275, 285, 289, 295, 298, 308, 312, 321, 324, 330, 333, 343, 347, 357)    # first and last column of each letter of "No companions detected"
ZIGZAG = [8*i+d-i if d % 2 else i+8*(d-i) for d in range(15) for i in range(8) if 0 <= d-i < 8]
WAVES = [[(.5**.5 if u == 0 else 1.)/2*math.cos((2*x+1)*u*math.pi/16) for u in range(8)] for x in range(8)]


def photograph(body, until):
    """The brightness of the first rows of a JPEG of the plain kind (baseline, Huffman), as rows of numbers from 0 to 255."""
    tables, codes, at, shape = {}, {}, 2, None
    while True:
        if body[at] != 255:
            raise ValueError("a kind of JPEG that is not read")
        kind, size = body[at+1], int.from_bytes(body[at+2:at+4], "big")
        piece, at = body[at+4:at+2+size], at+2+size
        if kind == 0xDB:
            while piece:
                if piece[0] >> 4:
                    raise ValueError("a kind of JPEG that is not read")
                tables[piece[0]], piece = piece[1:65], piece[65:]
        elif kind == 0xC4:
            while piece:
                code, k, book = 0, 17, {}
                for length, n in enumerate(piece[1:17], 1):
                    for _ in range(n):
                        book[length, code] = piece[k]
                        code, k = code+1, k+1
                    code *= 2
                codes[piece[0]], piece = book, piece[k:]
        elif kind == 0xC0:
            shape = int.from_bytes(piece[1:3], "big"), int.from_bytes(piece[3:5], "big"), {piece[i]: (piece[i+1] >> 4, piece[i+1] & 15, piece[i+2]) for i in range(6, len(piece), 3)}
        elif 0xC1 <= kind <= 0xCF or kind == 0xDD:
            raise ValueError("a kind of JPEG that is not read")
        elif kind == 0xDA:
            order = [(piece[i], piece[i+1] >> 4, 16+(piece[i+1] & 15)) for i in range(1, 1+2*piece[0], 2)]
            break
    high, wide, parts = shape
    data, first = body[at:].split(b"\xff\xd9")[0].replace(b"\xff\0", b"\xff"), order[0][0]
    across, down = max(p[0] for p in parts.values()), max(p[1] for p in parts.values())
    if parts[first][:2] != (across, down):
        raise ValueError("a kind of JPEG that is not read")
    here, store, held, last = 0, 0, 0, dict.fromkeys(parts, 0)

    def take(n):
        nonlocal here, store, held
        while held < n:
            store, held, here = store << 8 | (data[here] if here < len(data) else 0), held+8, here+1
        held -= n
        out, store = store >> held, store & (1 << held)-1
        return out

    def symbol(book):
        code = 0
        for length in range(1, 17):
            code = code << 1 | take(1)
            if (length, code) in book:
                return book[length, code]
        raise ValueError("the JPEG is broken")

    def signed(n):
        v = take(n) if n else 0
        return v if not n or v >> n-1 else v-(1 << n)+1
    rows = [[0]*(-(-wide//(8*across))*8*across) for _ in range(-(-min(until, high)//(8*down))*8*down)]
    for y in range(0, len(rows), 8*down):
        for x in range(0, len(rows[0]), 8*across):
            for who, dc, ac in order:
                h, v, q = parts[who]
                for b in range(h*v):
                    block, k = [0]*64, 1
                    last[who] += signed(symbol(codes[dc]))
                    block[0] = last[who]*tables[q][0]
                    while k < 64:
                        s = symbol(codes[ac])
                        if not s & 15 and s != 0xF0:
                            break
                        k += s >> 4
                        block[ZIGZAG[k]] = signed(s & 15)*tables[q][k]
                        k += 1
                    if who == first:
                        half = [[sum(w*c for w, c in zip(wave, block[8*j:8*j+8]) if c) for wave in WAVES] for j in range(8)]
                        for i, wave in enumerate(WAVES):
                            rows[y+8*(b//h)+i][x+8*(b % h):x+8*(b % h)+8] = [min(255, max(0, round(128+sum(w*half[j][m] for j, w in enumerate(wave))))) for m in range(8)]
    return rows


def summary(body):
    """(night, number in Gaia DR2, True if it says that nobody stands beside the star) from the page of Robo-AO for one star."""
    at = body.find(b"\xff\xd8\xff")
    if b"/DCTDecode" not in body or at < 0:
        raise ValueError("the summary is no picture of the kind that is known")
    rows = photograph(body[at:], 128)
    if len(rows) < 127 or len(rows[0]) < 1010:
        raise ValueError("the summary has another size than those that are known")

    def figures(x, count):
        out = ""
        for x in range(x, x+14*count, 14):
            seen = int("".join("1" if v > 128 else "0" for y in range(69, 86) for v in rows[y][x:x+14]), 2)
            if not seen and len(out) > 16:
                break    # a number of Gaia can have one figure less
            off = sorted((bin(seen ^ int("".join(f"{int(f[i:i+4], 16):014b}" for i in range(0, 68, 4)), 2)).count("1"), n) for n, f in enumerate(FIGURES))
            if off[0][0] > 25 or off[1][0]-off[0][0] < 15:
                raise ValueError("a figure of the summary cannot be read")
            out += str(off[0][1])
        return out
    day, star = figures(357, 8), figures(736, 19)
    letters = [i for i in range(84, 700) if (max(rows[y][i] for y in range(103, 127)) > 128) != (max(rows[y][i-1] for y in range(103, 127)) > 128)]
    ends = [i-k % 2 for k, i in enumerate(letters)]
    return f"{day[:4]}-{day[4:6]}-{day[6:]}", star, len(ends) == len(NOBODY) and all(abs(a-b) < 2 for a, b in zip(ends, NOBODY))
