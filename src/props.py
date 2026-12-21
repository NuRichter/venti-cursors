"""The small things around him, all drawn from curves so they stay crisp at any size.

Every prop takes canvas coordinates, a scale and a turn in radians. Each one gets a
thick dark line around it, the same as the drawings, so it still reads at 32 pixels.
"""

import math

import cv2
import numpy as np

from engine import (
    INK,
    MINT,
    PINE,
    TAU,
    WHITE,
    M,
    R,
    over,
    poly_mask,
    pt,
    ribbon_poly,
    sm,
    solid,
)

WOOD = (0.72, 0.44, 0.24)
WOOD_L = (0.90, 0.64, 0.38)
LEAF = (0.63, 0.69, 0.34)
CREAM = (1.0, 0.97, 0.88)
GOLD = (1.0, 0.84, 0.36)
RED = (0.93, 0.27, 0.27)
PINK = (1.0, 0.60, 0.66)
GINGER = (0.98, 0.72, 0.42)


def put(P, x, y, s=1.0, rot=0.0, sx=1.0, sy=1.0):
    P = np.asarray(P, float) * np.array([sx, sy])
    c, k = math.cos(rot), math.sin(rot)
    return np.c_[x + s * (P[:, 0] * c - P[:, 1] * k), y + s * (P[:, 0] * k + P[:, 1] * c)]


def oval(x, y, rx, ry, rot=0.0, n=40, a0=0.0, a1=TAU):
    t = np.linspace(a0, a1, n)
    return put(np.c_[rx * np.cos(t), ry * np.sin(t)], x, y, 1.0, rot)


def curve(P, n=14):
    """Closed smooth outline through the given points."""
    P = np.asarray(P, float)
    k = len(P)
    out = []
    for i in range(k):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % k], P[(i + 2) % k]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(
            0.5
            * (
                2 * b
                + (c - a) * t
                + (2 * a - 5 * b + 4 * c - d) * t**2
                + (3 * b - a - 3 * c + d) * t**3
            )
        )
    return np.concatenate(out)


def grow(m, r):
    x, y, w, h = cv2.boundingRect(m)
    q = int(r * M) + 3
    e = np.zeros_like(m)
    if w == 0:
        return e
    s = (slice(max(y - q, 0), min(y + h + q, R)), slice(max(x - q, 0), min(x + w + q, R)))
    k = 2 * int(round(r * M)) + 1
    e[s] = cv2.dilate(m[s], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    return e


def shape(L, polys, fill, line=2.3, edge=INK, a=1.0):
    """Filled shape with an even line around it."""
    if a <= 0.01:
        return L
    m = poly_mask(polys)
    if line > 0:
        over(L, solid(grow(m, line), edge, a))
    return over(L, solid(m, fill, a))


def stroke(L, P, w, col, a=1.0):
    P = np.asarray(P, float)
    if a <= 0.01 or w <= 0.05:
        return L
    m = np.zeros((R, R), np.uint8)
    cv2.polylines(m, [pt(P).reshape(-1, 1, 2)], False, 255, max(int(round(w * M)), 1), cv2.LINE_AA, 4)
    return over(L, solid(m, col, a))


def line(L, P, w, col, edge=INK, ew=2.0, a=1.0):
    stroke(L, P, w + 2 * ew, edge, a)
    return stroke(L, P, w, col, a)


# ---------- music ----------
def note(L, x, y, s=1.0, rot=0.0, pair=False, a=1.0, col=WHITE, edge=PINE):
    """One quaver, or two joined by a beam. The head is where x and y point."""
    if s <= 0.05 or a <= 0.01:
        return L
    if pair:
        heads = [oval(-8, 8, 5.6, 4.3, -0.35), oval(8, 5, 5.6, 4.3, -0.35)]
        stems = [
            [(-4.6, 8), (-4.6, -12), (-2.0, -12), (-2.0, 8)],
            [(11.2, 5), (11.2, -15), (13.8, -15), (13.8, 5)],
            [(-4.6, -12), (13.8, -16), (13.8, -9.5), (-4.6, -5.5)],
        ]
    else:
        heads = [oval(-3, 9, 6.2, 4.8, -0.35)]
        flag = curve([(0.6, -13), (4.5, -8), (10, -4), (8.5, 4), (7.2, -0.5), (0.8, -4)])
        stems = [[(0.4, 9), (0.4, -14), (3.3, -14), (3.3, 9)], flag]
    polys = [put(q, x, y, s, rot) for q in heads + stems]
    return shape(L, polys, col, 2.5 * min(s, 1.15) ** 0.5, edge, a)


def clef(n=170):
    """One stroke of a treble clef, from the curl in the middle to the hook at the foot."""
    P = [
        (2, 8), (-7, 6), (-8, -4), (2, -9), (13, -2), (12, 13), (-1, 19), (-16, 11), (-18, -6),
        (-7, -23), (6, -38), (10, -54), (4, -65), (-4, -55), (-4, -36), (2, -6), (8, 24), (9, 37),
        (1, 44), (-8, 40), (-6, 33),
    ]  # fmt: skip
    P = np.array(P, float)
    P = np.r_[P[:1], P, P[-1:]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1 : i + 3]
        t = np.linspace(0, 1, 16, endpoint=False)[:, None]
        out.append(
            0.5
            * (
                2 * b
                + (c - a) * t
                + (2 * a - 5 * b + 4 * c - d) * t**2
                + (3 * b - a - 3 * c + d) * t**3
            )
        )
    Q = np.concatenate(out)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    k = np.linspace(0, d[-1], n)
    return np.c_[np.interp(k, d, Q[:, 0]), np.interp(k, d, Q[:, 1])]


def lyre(L, x, y, s=1.0, rot=0.0, strum=(0, 0, 0, 0, 0), shine=0.0, a=1.0):
    """His lyre, with a cecilia on one arm. strum bows each string sideways."""

    def P(q):
        return put(q, x, y, s, rot)

    arm = np.array(
        [(-9, 30), (-19, 22), (-23, 8), (-20, -6), (-15, -17), (-16, -28), (-23, -34), (-28, -30)],
        float,
    )
    t = np.linspace(0, len(arm) - 1, 60)
    ax = np.interp(t, range(len(arm)), arm[:, 0])
    ay = np.interp(t, range(len(arm)), arm[:, 1])
    k = np.ones(9) / 9
    ax = np.convolve(np.pad(ax, 4, "edge"), k, "valid")
    ay = np.convolve(np.pad(ay, 4, "edge"), k, "valid")
    w = np.linspace(9.5, 5.0, 60)
    arms = [P(ribbon_poly(np.c_[g * ax, ay], w)) for g in (-1, 1)]
    curls = [P(oval(g * 28, -30, 4.2, 4.2)) for g in (-1, 1)]
    base = P(curve([(-14, 24), (0, 21), (14, 24), (17, 32), (9, 38), (0, 39.5), (-9, 38), (-17, 32)]))
    bar = P([(-19, -24), (19, -24), (19, -18.6), (-19, -18.6)])
    for polys in (arms + curls + [base, bar],):
        over(L, solid(grow(poly_mask(polys), 2.4 * s), INK, a))
    for i, b in enumerate(strum):
        gx = -8 + 4 * i
        u = np.linspace(0, 1, 14)
        q = P(np.c_[gx + b * np.sin(np.pi * u) * 1.0, -21 + 47 * u])
        stroke(L, q, 3.4 * s, INK, 0.85 * a)
        stroke(L, q, 1.7 * s, (0.80, 1, 0.94) if abs(b) > 0.4 else (1, 0.95, 0.80), a)
    over(L, solid(poly_mask(arms + curls), WOOD, a))
    over(L, solid(poly_mask([base, bar]), WOOD_L, a))
    for g in (-1, 1):
        q = np.c_[g * ax, ay][8:40] + np.array([-1.6, 0])
        stroke(L, P(q), 1.5 * s, WOOD_L, 0.9 * a)
    shape(L, [P(curve([(-20, 4), (-31, -2), (-37, 7), (-28, 11)]))], LEAF, 1.9 * s, INK, a)
    x2, y2 = P([(-21, 9)])[0]
    cecilia(L, x2, y2, 0.80 * s, rot + 0.2, a)
    if shine > 0.01:
        gx, gy = P([(0, 31)])[0]
        shape(L, [oval(gx, gy, 4 * s, 4 * s)], MINT, 1.4 * s, PINE, a)
    return L


# ---------- things that fly ----------
def cecilia(L, x, y, s=1.0, rot=0.0, a=1.0, line=1.9):
    """The white flower from his hat."""
    petals = []
    for i in range(5):
        q = curve([(0, 1), (4.4, -6), (2.2, -13.5), (0, -16), (-2.2, -13.5), (-4.4, -6)], 6)
        petals.append(put(q, x, y, s, rot + i * TAU / 5))
    shape(L, petals, CREAM, line * min(s, 1) ** 0.5, INK, a)
    return over(L, solid(poly_mask([oval(x, y, 3.4 * s, 3.4 * s)]), (1.0, 0.80, 0.25), a))


def petal(L, x, y, s=1.0, rot=0.0, flip=1.0, a=1.0):
    q = curve([(0, 8), (5, 1), (3, -6), (0, -9), (-3, -6), (-5, 1)], 8)
    return shape(L, [put(q, x, y, s, rot, sx=max(abs(flip), 0.25))], CREAM, 1.8, INK, a)


def plume(L, x, y, s=1.0, rot=0.0, a=1.0, col=(0.86, 1.0, 0.95), edge=PINE):
    """A feather. His wind always comes with a few, he likes anything that looks light."""
    if s < 0.3:
        return L
    q = curve(
        [(-13, 6), (-7, -2), (1, -6), (10, -6), (15, -3), (9, 2.5), (6, 1.8), (3, 4.4), (-5, 4.6)], 8
    )
    shape(L, [put(q, x, y, s, rot)], col, 1.9, edge, a)
    u = np.linspace(0, 1, 10)
    rib = np.c_[-17 + 27 * u, 7.5 - 10.5 * u + 2.0 * np.sin(np.pi * u)]
    return stroke(L, put(rib, x, y, s, rot), 1.5 * s, edge, a)


def fluff(L, x, y, s=1.0, rot=0.0, a=1.0):
    """One dandelion seed under its parasol."""
    if s <= 0.05 or a <= 0.01:
        return L
    tips = [(math.sin(v) * 9.5, -9 - math.cos(v) * 7.5) for v in np.linspace(-1.25, 1.25, 5)]
    for w, col in ((4.6, PINE), (1.9, WHITE)):
        stroke(L, put([(0, 7), (0, -9)], x, y, s, rot), w * s, col, a)
        for q in tips:
            stroke(L, put([(0, -8), q], x, y, s, rot), w * s, col, a)
    dots = [put(oval(qx, qy, 2.0, 2.0, n=12), x, y, s, rot) for qx, qy in tips]
    over(L, solid(poly_mask(dots), WHITE, a))
    return shape(L, [put(oval(0, 8, 1.7, 3.2, n=14), x, y, s, rot)], (0.55, 0.38, 0.22), 1.0, INK, a)


def dandelion(L, foot, top, r, full=1.0, a=1.0):
    """The whole flower on its stem. full runs from a bare head (0) to a round puff (1)."""
    f, t = np.asarray(foot, float), np.asarray(top, float)
    u = np.linspace(0, 1, 20)[:, None]
    mid = (f + t) / 2 + np.array([3.0, 1.0])
    P = f * (1 - u) ** 2 + mid * 2 * u * (1 - u) + t * u**2
    line(L, P, 2.6, LEAF, INK, 1.8, a)
    x, y = t
    n = 11
    k = int(round(n * full))
    if k:
        rays = [TAU * i * 0.381966 for i in range(n)][:k]
        lobes = [oval(x + math.cos(v) * r * 0.72, y + math.sin(v) * r * 0.72, r * 0.36, r * 0.36, n=20) for v in rays]
        stems = [ribbon_poly(np.array([(x, y), (x + math.cos(v) * r * 0.4, y + math.sin(v) * r * 0.4), (x + math.cos(v) * r * 0.8, y + math.sin(v) * r * 0.8)]), np.full(3, 2.4)) for v in rays]
        core = [oval(x, y, r * 0.66, r * 0.66)] if full > 0.85 else []
        shape(L, lobes + stems + core, WHITE, 2.1, PINE, a)
        for v in rays:
            q = [(x + math.cos(v) * z, y + math.sin(v) * z) for z in (r * 0.34, r * 0.86)]
            stroke(L, q, 1.2, (0.62, 0.86, 0.80), a)
    return shape(L, [oval(x, y, 3.4, 3.4)], (0.72, 0.56, 0.32), 1.4, INK, a)


def flutter(L, x, y, s=1.0, rot=0.0, flap=1.0, a=1.0):
    """A crystalfly. flap closes the wings from 1 (open) to 0."""
    f = 0.30 + 0.70 * flap
    up = curve([(0, 0), (6, -10), (16, -13), (17, -3), (9, 3)], 8)
    low = curve([(0, 1), (9, 4), (12, 11), (6, 14), (1, 7)], 8)
    wings = [put(q * np.array([g * f, 1]), x, y, s, rot) for q in (up, low) for g in (-1, 1)]
    shape(L, wings, MINT, 2.0, PINE, a)
    inner = [put(q * np.array([g * f * 0.55, 0.55]), x, y, s, rot) for q in (up, low) for g in (-1, 1)]
    over(L, solid(poly_mask(inner), WHITE, 0.8 * a))
    return stroke(L, put([(0, -6), (0, 9)], x, y, s, rot), 2.8 * s, PINE, a)


def swirl(n=40, turns=1.6):
    """Spiral of wind, from the outside in."""
    u = np.linspace(0, 1, n)
    v = TAU * turns * u
    r = 1 - 0.86 * u
    return np.c_[r * np.cos(v), r * np.sin(v) * 0.9]


# ---------- small jokes ----------
def apple(L, x, y, s=1.0, rot=0.0, bites=0.0, a=1.0):
    """bites counts from 0 (whole) to 3 (nearly gone)."""
    q = curve([(0, -9), (6, -12), (13, -8), (13.5, 2), (8, 12), (0, 11), (-8, 12), (-13.5, 2), (-13, -8), (-6, -12)])
    m = poly_mask([put(q, x, y, s, rot)])
    holes = np.zeros_like(m)
    for i, (bx, by, br) in enumerate([(-10, -9, 8.4), (9.5, -10, 8.6), (0, -8, 9.4)]):
        g = min(max(bites - i, 0.0), 1.0)
        if g > 0:
            ring = [oval(bx + br * 0.62 * math.cos(v), by + br * 0.62 * math.sin(v), br * 0.52, br * 0.52, n=14) for v in np.linspace(0, TAU, 7)]
            c = [put(np.asarray(h) * 1.0, x, y, s * (0.4 + 0.6 * g), rot) for h in [*ring, oval(bx, by, br * 0.7, br * 0.7)]]
            holes = np.maximum(holes, poly_mask(c))
    body = cv2.bitwise_and(m, 255 - holes)
    over(L, solid(grow(body, 2.3), INK, a))
    over(L, solid(body, RED, a))
    if holes.any():
        rim = cv2.bitwise_and(grow(holes, 2.6 * s), body)
        over(L, solid(rim, (1.0, 0.95, 0.74), a))
    hi = put(oval(-7, 1, 2.0, 4.4, 0.35), x, y, s, rot)
    over(L, solid(cv2.bitwise_and(poly_mask([hi]), body), (1, 0.80, 0.74), 0.9 * a))
    if bites < 2.6:
        line(L, put([(0, -8), (1.5, -15)], x, y, s, rot), 2.0 * s, WOOD, INK, 1.3, a)
        shape(L, [put(curve([(2, -14), (8, -19), (13, -16), (7, -12)], 8), x, y, s, rot)], LEAF, 1.6, INK, a)
    return L


def cat(L, x, y, s=1.0, squash=0.0, tail=0.0, blink=0.0, ear=0.0, a=1.0):
    """A small ginger cat that sits on the point x, y. It means well."""
    sx, sy = s * (1 + 0.55 * squash), s * (1 - squash)

    def P(q, dy=0.0):
        q = np.asarray(q, float)
        return np.c_[x + q[:, 0] * sx, y + (q[:, 1] + dy) * sy]

    u = np.linspace(0, 1, 18)
    tl = np.c_[13 + 11 * np.sin(u * 1.9), -5 - 21 * u + 0.0 * u] + np.c_[
        5 * u * math.sin(tail) * u, 2 * u * np.cos(tail + 2 * u)
    ]
    line(L, P(tl), 6.0 * s, GINGER, INK, 2.2, a)
    body = curve([(-15, 0), (-14, -13), (-7, -20), (7, -20), (14, -13), (15, 0), (0, 1.2)])
    shape(L, [P(body)], GINGER, 2.3, INK, a)
    shape(L, [P(oval(0, -5, 7.5, 6))], CREAM, 0, INK, a)
    for g in (-1, 1):
        shape(L, [P(oval(g * 6, -1.5, 4.6, 3.2))], CREAM, 1.5, INK, a)
    ears = []
    for g in (-1, 1):
        lift = 2.5 * ear
        ears.append(curve([(g * 5, -45), (g * 11, -49), (g * (18 + lift), -57 + lift), (g * 20, -44), (g * 18, -36)], 8))
    head = curve([(0, -48), (12, -46), (20, -36), (19, -25), (9, -18), (0, -17), (-9, -18), (-19, -25), (-20, -36), (-12, -46)])
    shape(L, [P(e) for e in ears] + [P(head)], GINGER, 2.4, INK, a)
    for g in (-1, 1):
        q = [(g * 11.5, -46.5), (g * 16.6, -52), (g * 17.6, -42.5)]
        shape(L, [P(q)], PINK, 0, INK, a)
    for sx0 in (-4.6, 0, 4.6):
        stroke(L, P([(sx0, -46.5), (sx0 * 0.8, -40.5)]), 2.0 * s, (0.80, 0.45, 0.18), a)
    shape(L, [P(oval(0, -25, 8.5, 5.6))], CREAM, 0, INK, a)
    for g in (-1, 1):
        if blink < 0.5:
            shape(L, [P(oval(g * 9, -32, 2.9, 3.9))], INK, 0, INK, a)
            shape(L, [P(oval(g * 9 - 1.0, -33.6, 1.2, 1.4, n=12))], WHITE, 0, INK, a)
        else:
            v = np.linspace(math.pi, TAU, 10)
            stroke(L, P(np.c_[g * 9 + 3.6 * np.cos(v), -30.5 + 3.2 * np.sin(v)]), 1.9 * s, INK, a)
        shape(L, [P(oval(g * 14, -26.5, 3.4, 2.0))], PINK, 0, INK, 0.75 * a)
        v = np.linspace(0, math.pi, 10)
        stroke(L, P(np.c_[g * 2.6 + 2.6 * np.cos(v), -26.0 + 2.6 * np.sin(v)]), 1.6 * s, INK, a)
        for k in (0, 1):
            stroke(L, P([(g * 18, -29 + 4 * k), (g * 26, -31 + 6.5 * k)]), 1.5 * s, INK, a)
    return shape(L, [P(oval(0, -27.6, 2.0, 1.4, n=14))], (0.92, 0.42, 0.46), 0, INK, a)


def bulb(L, x, y, s=1.0, lit=1.0, spin=0.0, a=1.0):
    """The idea."""
    for i in range(7):
        v = -math.pi / 2 + (i - 3) * 0.62 + spin
        q = [(x + math.cos(v) * r * s, y - 3 * s + math.sin(v) * r * s) for r in (20, 20 + 7 * lit)]
        if lit > 0.05:
            line(L, q, 2.6 * s, GOLD, (0.62, 0.36, 0.05), 1.5, a)
    glass = curve([(-5.5, 9), (-7, 4), (-13, -4), (-9, -14), (0, -17), (9, -14), (13, -4), (7, 4), (5.5, 9)])
    warm = tuple(np.array((0.95, 0.95, 0.88)) * (1 - lit) + np.array((1.0, 0.86, 0.34)) * lit)
    shape(L, [put(glass, x, y, s)], warm, 2.4, INK, a)
    shape(L, [put([(-5.5, 9), (5.5, 9), (4.5, 16), (-4.5, 16)], x, y, s)], (0.62, 0.68, 0.72), 2.2, INK, a)
    stroke(L, put([(-3.6, 6), (-3, -4), (0, 0), (3, -4), (3.6, 6)], x, y, s), 1.7 * s, (0.80, 0.44, 0.08), a)
    return shape(L, [put(oval(-6.5, -9, 1.9, 3.6, 0.6), x, y, s)], WHITE, 0, INK, 0.9 * a)


def bubble(L, x, y, r, a=1.0):
    """Nose bubble. It hangs from the point x, y."""
    if r < 0.8:
        return L
    cx, cy = x + r * 0.72, y + r * 0.72
    shape(L, [oval(cx, cy, r, r * 0.97)], (0.78, 0.94, 1.0), 1.7, (0.10, 0.36, 0.50), 0.94 * a)
    return shape(L, [oval(cx - r * 0.36, cy - r * 0.36, r * 0.24, r * 0.17, -0.7)], WHITE, 0, INK, a)


def snooze(L, x, y, s=1.0, rot=0.0, a=1.0):
    P = [(-7, -8), (7, -8), (7, -4), (-1, 4), (7, 4), (7, 8.5), (-7.5, 8.5), (-7.5, 4.5), (0.5, -3.6), (-7, -3.6)]
    return shape(L, [put(P, x, y, s, rot)], (0.93, 0.95, 1.0), 2.4 * min(s, 1), (0.36, 0.38, 0.66), a)


def heart(L, x, y, s=1.0, rot=0.0, a=1.0):
    t = np.linspace(0, TAU, 40)
    q = np.c_[16 * np.sin(t) ** 3, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))]
    return shape(L, [put(q * 0.62, x, y, s, rot)], (1.0, 0.50, 0.58), 2.2, (0.50, 0.08, 0.20), a)


def ehe(L, x, y, s=1.0, rot=0.0, hop=(0, 0, 0), a=1.0):
    """His favourite answer, written by hand."""
    v = np.linspace(0, 1, 30)
    e = np.r_[
        np.c_[-6 + 12 * v[::3], 0.5 - 1.6 * v[::3]],
        np.c_[6.6 * np.cos(-0.18 - 4.75 * v), 7.0 * np.sin(-0.18 - 4.75 * v)],
    ]
    arch = np.c_[-1.2 - 5.0 * np.cos(math.pi * v) + 0.8, 1.4 - 6.4 * np.sin(math.pi * v)]
    h = [np.array([(-6.2, -15), (-6.0, 8)]), np.r_[arch, [(4.8, 8)]]]
    parts = [(-19, [e]), (1, h), (20, [e])]
    for w, col in ((9.2, INK), (4.6, GOLD)):
        for (dx, strokes), up in zip(parts, hop):
            for q in strokes:
                stroke(L, put(q + np.array([dx, -up]), x, y, s, rot), w * s, col, a)
    return L


def fivestar(L, x, y, r, rot=0.0):
    """The round yellow star from his stickers."""
    if r < 0.6:
        return L
    P = []
    for i in range(10):
        a = rot - TAU / 4 + i * TAU / 10
        q = r if i % 2 == 0 else r * 0.55
        P.append((x + q * math.cos(a), y + q * math.sin(a)))
    m = cv2.GaussianBlur(poly_mask([P]), (0, 0), 0.10 * r * 4)
    m = np.clip((m.astype(np.float32) - 96) * 4, 0, 255).astype(np.uint8)
    over(L, solid(grow(m, 2.2), (0.60, 0.34, 0.03)))
    return over(L, solid(m, GOLD))


def puff(L, x, y, r, a=1.0, col=WHITE, edge=PINE):
    """Little cloud that opens and thins out."""
    lobes = [oval(x + math.cos(v) * r * 0.62, y + math.sin(v) * r * 0.45, r * 0.52, r * 0.46, n=24) for v in np.linspace(0, TAU, 7)[:-1]]
    return shape(L, [*lobes, oval(x, y, r * 0.7, r * 0.5)], col, 2.0, edge, a)


def fade(u, inn=0.15, out=0.3):
    return float(sm(u, 0, inn) * sm(1 - u, 0, out))
