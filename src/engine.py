"""A paper puppet made of layers, with real springs in the braids.

Each pose is a drawing cut into four sheets: the feather, the body and two braids.
The body bends with a displacement field. The braids, the feather, the hair and the
cape are never keyed by hand. They hang from the head like pendulums, and the head
drags them around. Coordinates are in pixels of the original 468x311 cell. The master
canvas is C x C, drawn at M times that size and scaled down per cursor size.
"""

import math
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as nd

ART = Path(__file__).resolve().parent.parent / "art"
M = 4
C = 288
R = C * M
TAU = 2 * math.pi
MINT = (0.50, 0.95, 0.82)
PINE = (0.03, 0.42, 0.40)
STEEL = (0.36, 0.58, 0.70)
INK = (0.03, 0.03, 0.06)
WHITE = (1, 1, 1)


# ---------- easing ----------
def sm(x, a=0.0, b=1.0):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def wrap(d):
    return (d + 0.5) % 1 - 0.5


def bump(t, c, w):
    d = abs(wrap(t - c)) / w
    return 0.0 if d >= 1 else (math.cos(math.pi * d) + 1) / 2


def seg(t, a, b):
    return min(max((t - a) / (b - a), 0.0), 1.0)


def ease(x):
    return x * x * x * (x * (6 * x - 15) + 10)


def back(x, s=1.9):
    x = x - 1
    return 1 + (s + 1) * x**3 + s * x * x


def breath(t):  # slow inhale, quicker exhale
    t %= 1
    return (
        math.sin(math.pi * (t / 0.56 - 0.5))
        if t < 0.56
        else math.sin(math.pi * (0.5 - (t - 0.56) / 0.44))
    )


def blink(t, *cs, w=0.036):
    v = 0.0
    for c in cs:
        d = wrap(t - c)
        v = max(v, 1 - sm(-d, w * 0.35, w * 1.0) if d < 0 else 1 - sm(d, w * 0.55, w * 2.0))
    return float(v)


# ---------- layers (premultiplied float RGBA) ----------
def new():
    return np.zeros((R, R, 4), np.float32)


def over(dst, src):
    if isinstance(src, tuple):  # flat colour through a uint8 mask, only inside its bbox
        m, col, a = src
        x, y, w, h = cv2.boundingRect(m)
        if w == 0:
            return dst
        k = (m[y : y + h, x : x + w].astype(np.float32) * (a / 255))[..., None]
        d = dst[y : y + h, x : x + w]
        d *= 1 - k
        d += k * np.array((*col, 1.0), np.float32)
        return dst
    dst *= 1 - src[..., 3:]
    dst += src
    return dst


def solid(mask, col, a=1.0):
    return (mask, col, float(a))


def pt(P):
    return np.round(np.asarray(P, np.float32) * M * 16).astype(np.int32)


def poly_mask(polys):
    m = np.zeros((R, R), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [pt(p).reshape(-1, 1, 2)], 255, cv2.LINE_AA, 4)
    return m


def ribbon_poly(P, W):
    P = np.asarray(P, float)
    W = np.asarray(W, float)
    d = np.gradient(P, axis=0)
    n = np.c_[-d[:, 1], d[:, 0]]
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
    return np.r_[P + n * W[:, None] / 2, (P - n * W[:, None] / 2)[::-1]]


def ribbon(L, P, W, a=1.0, core=MINT, edge=PINE, ew=1.6, hi=True):
    """tapered wind stroke: dark edge so it reads on white, bright core so it reads on black"""
    if a <= 0.01 or len(P) < 3:
        return L
    W = np.asarray(W, float)
    over(
        L,
        solid(
            poly_mask([ribbon_poly(P, np.maximum(W + 2 * ew * np.clip(W / 3, 0, 1), 0.05))]),
            edge,
            a,
        ),
    )
    over(L, solid(poly_mask([ribbon_poly(P, np.maximum(W, 0.05))]), core, a))
    if hi:
        over(L, solid(poly_mask([ribbon_poly(P, np.maximum(W * 0.38, 0.03))]), WHITE, a * 0.85))
    return L


def star(L, x, y, r, a=1.0, col=WHITE, edge=PINE, rot=0.0, k=0.17, ew=1.7):
    if r <= 0.4 or a <= 0.01:
        return L

    def S(r):
        return [
            (
                x + math.cos(rot + i * TAU / 8 - TAU / 4) * (r if i % 2 == 0 else r * k),
                y + math.sin(rot + i * TAU / 8 - TAU / 4) * (r if i % 2 == 0 else r * k),
            )
            for i in range(8)
        ]

    m = poly_mask([S(r)])
    k2 = int(ew * M) * 2 + 1
    bx, by, bw, bh = cv2.boundingRect(m)
    if bw == 0:
        return L
    e = np.zeros_like(m)
    q = k2 + 2
    Y0, X0 = max(by - q, 0), max(bx - q, 0)
    Y1, X1 = min(by + bh + q, R), min(bx + bw + q, R)
    e[Y0:Y1, X0:X1] = cv2.dilate(
        m[Y0:Y1, X0:X1], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k2, k2))
    )
    over(L, solid(e, edge, a))
    return over(L, solid(m, col, a))


def glow(L, x, y, r, col, a):
    if a <= 0.01:
        return L
    x, y, r = x * M, y * M, r * M
    x0, x1, y0, y1 = int(max(x - r, 0)), int(min(x + r, R)), int(max(y - r, 0)), int(min(y + r, R))
    if x1 <= x0 or y1 <= y0:
        return L
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1) ** 2 * a
    s = L[y0:y1, x0:x1]
    s *= 1 - m[..., None]
    for i in range(3):
        s[..., i] += m * col[i]
    s[..., 3] += m
    return L


# ---------- springs ----------
def spring(x, period, hz, zeta, drag, inertia=0.0):
    """Steady answer of a damped pendulum to a looping push.

    Solved per frequency, so the last frame flows into the first one without a seam.
    x is the path of the point it hangs from, drag is how much air it catches.
    """
    n = len(x)
    f = np.fft.rfftfreq(n, period / n)
    X = np.fft.rfft(np.asarray(x, float) - np.mean(x))
    w = TAU * f
    top = drag * 1j * w * X * hz * hz - inertia * X * f * f
    return np.fft.irfft(top / (hz * hz - f * f + 2j * zeta * hz * f), n)


def soft(x, limit):
    return limit * np.tanh(np.asarray(x) / limit)


# ---------- character ----------
def load(n):
    c = cv2.imread(str(n), -1).astype(np.float32) / 255
    return c[..., [2, 1, 0, 3]].copy()


def quad(P, u):
    P = np.asarray(P, float)
    u = u[:, None]
    return P[0] * (1 - u) * (1 - 2 * u) + P[1] * 4 * u * (1 - u) + P[2] * u * (2 * u - 1)


def cell_mask(shape, poly):
    m = np.zeros(shape[:2], np.uint8)
    q = np.round(np.asarray(poly, float) * 4 * 16).astype(np.int32).reshape(-1, 1, 2)
    cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 4)
    return m


def whole(mask, seed):
    """The connected pieces of mask that reach into seed."""
    lab, n = nd.label(mask)
    hit = np.zeros(n + 1, bool)
    hit[np.unique(lab[mask & seed])] = True
    hit[0] = False
    return hit[lab]


class Sheet:
    """A loose part. It hangs from a and ends at z, and bends like a rope between them."""

    def __init__(self, path, a, z):
        im = load(path)
        x, y, w, h = cv2.boundingRect((im[..., 3] > 0.004).astype(np.uint8))
        self.im = im[max(y - 4, 0) : y + h + 4, max(x - 4, 0) : x + w + 4].copy()
        self.x0, self.y0 = max(x - 4, 0) / 4, max(y - 4, 0) / 4
        self.a, self.z = np.array(a, float), np.array(z, float)
        self.len = float(np.hypot(*(self.z - self.a)))
        self.e = (self.z - self.a) / self.len

    def bend(self, turn, root, tip):
        """Centre line and local angle for a base turn, a bend near the root and one at the tip."""
        u = np.linspace(-0.4, 1.5, 96)
        th = turn + root * sm(u, 0.0, 0.55) + tip * sm(u, 0.25, 1.1)
        ex = self.e[0] * np.cos(th) - self.e[1] * np.sin(th)
        ey = self.e[0] * np.sin(th) + self.e[1] * np.cos(th)
        step = (u[1] - u[0]) * self.len
        cx, cy = np.cumsum(ex) * step, np.cumsum(ey) * step
        return u, th, cx - np.interp(0, u, cx), cy - np.interp(0, u, cy)


class Puppet:
    def __init__(self, name, rig, donor=None):
        self.im = load(ART / f"{name}_body.png")
        self.r = rig
        self.ox, self.oy = rig["org"]
        self.parts = {k: Sheet(ART / f"{name}_{k}.png", *rig[k]) for k in ("feather", "left", "right")}
        self.cache = {}
        self.eyes = [self.eye(e, donor) for e in rig.get("eyes", [])]
        yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
        self.X, self.Y = xx + 0.5, yy + 0.5

    # -- eyes. The open eye is folded towards the line where the lids meet.
    def eye(self, e, donor):
        im = self.im
        m = cell_mask(im.shape, e["poly"])
        x, y, w, h = cv2.boundingRect(m)
        x0, y0, x1, y1 = x - 8, y - 8, x + w + 8, y + h + 8
        q = 70
        c = (slice(max(y0 - q, 0), y1 + q), slice(max(x0 - q, 0), x1 + q))
        px, al, mm = im[c][..., :3], im[c][..., 3], m[c]
        # Everything in the outline is eye, and so is any stray ink right next to it.
        # A line that belongs to the hair stays, or his fringe would lose its corners.
        skin = (px[..., 0] > 0.88) & (px.min(2) > 0.66) & (al > 0.95)
        hair = (np.ptp(px, 2) > 0.06) & (px[..., 2] < 0.40) & (px[..., 1] - px[..., 0] < 0.09)
        hair = nd.binary_opening(hair & (px[..., 0] < 0.24), iterations=3)
        near = cv2.dilate(mm, np.ones((17, 17), np.uint8)) > 0
        hair = whole(hair, ~near)
        fringe = nd.distance_transform_edt(~hair) < 14 if hair.any() else np.zeros_like(hair)
        keep = fringe & (px.max(2) < 0.45)
        stray = ~skin & (mm <= 60) & ~keep
        eye = ((mm > 60) & ~keep) | (stray & near & ~whole(stray, ~near))
        eye = nd.binary_opening(eye, iterations=1)
        out = ~(cv2.dilate(eye.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & skin
        f, g = np.zeros_like(px), np.zeros(px.shape[:2], np.float32)
        for sigma, weight in ((14, 1.0), (45, 0.02)):
            f += weight * cv2.GaussianBlur(px * out[..., None], (0, 0), sigma)
            g += weight * cv2.GaussianBlur(out.astype(np.float32), (0, 0), sigma)
        tone = f / np.maximum(g, 1e-5)[..., None]
        a = cv2.dilate(eye.astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
        a = cv2.GaussianBlur(a, (0, 0), 1.0).astype(np.float32)[..., None] / 255
        healed = im[..., :3].copy()
        healed[c] = px * (1 - a) + tone * a
        x0, y0, x1, y1 = x0 - 6, y0 - 6, x1 + 6, y1 + 6
        bare = healed[y0:y1, x0:x1]
        if "from" in e:
            pose, poly, dx, dy = e["from"]
            src = load(ART / f"{pose}_body.png")
            dm = cell_mask(src.shape, poly)
            A = np.float32([[1, 0, dx * 4], [0, 1, dy * 4]])
            size = (im.shape[1], im.shape[0])
            src, dm = cv2.warpAffine(src, A, size), cv2.warpAffine(dm, A, size)
        else:
            src, dm = im, m
        x2, y2, w2, h2 = cv2.boundingRect(dm)
        box = (min(x0, x2 - 6), min(y0, y2 - 6), max(x1, x2 + w2 + 6), max(y1, y2 + h2 + 6))
        s = (slice(box[1], box[3]), slice(box[0], box[2]))
        full = im[s][..., :3].copy()
        full[y0 - box[1] : y1 - box[1], x0 - box[0] : x1 - box[0]] = bare
        patch = np.dstack([src[s][..., :3], cv2.GaussianBlur(dm, (0, 0), 0.8)[s] / 255])
        core = cv2.distanceTransform((dm[s] > 128).astype(np.uint8), cv2.DIST_L2, 5) / 4
        return dict(
            e, s=s, bare=full, patch=patch.astype(np.float32), box=box, own="from" not in e,
            core=sm(core, 1.0, 7.0).astype(np.float32),
        )  # fmt: skip

    def face(self, cs, look):
        key = tuple(round(float(np.clip(c, 0, 1)) * 10) / 10 for c in cs)
        lk = (round(look[0] * 4) / 4, round(look[1] * 4) / 4)
        if (key, lk) in self.cache:
            return self.cache[key, lk]
        im = self.im.copy()
        for e, c in zip(self.eyes, key):
            if c == (0 if e["own"] else 1) and lk == (0, 0) or c >= 1 and not e["own"]:
                continue
            x0, y0, x1, y1 = e["box"]
            h, w = y1 - y0, x1 - x0
            shut = quad(e["shut"], np.linspace(0, 1, 30))
            line = shut[15, 1] * 4 - y0
            out = e["bare"].copy()
            if c < 0.97:
                k = 1 - 0.94 * c
                A = np.float32([[1, 0, 0], [0, k, line * (1 - k)]])
                p = e["patch"].copy()
                if lk != (0, 0):
                    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
                    g = e["core"] * 4
                    q = cv2.remap(p, xx - lk[0] * g, yy - lk[1] * g, cv2.INTER_LINEAR)
                    p[..., :3] = q[..., :3]
                p[..., :3] *= p[..., 3:]
                p = cv2.warpAffine(p, A, (w, h), flags=cv2.INTER_AREA)
                out = out * (1 - p[..., 3:]) + p[..., :3]
            a = float(sm(c, 0.02, 0.18))
            if a > 0:
                u = np.linspace(0, 1, 30)
                K = quad(e["lash"], u) * (1 - c) + shut * c
                wd = e.get("th", 4.6) * (0.74 + 0.36 * np.sin(np.pi * u))
                big = np.zeros((h * 2, w * 2), np.uint8)
                P = ribbon_poly(K, wd) * 8 - np.array([x0, y0]) * 2
                cv2.fillPoly(big, [np.round(P * 16).astype(np.int32).reshape(-1, 1, 2)], 255, cv2.LINE_AA, 4)
                for j in (0, -1):
                    o = np.round((K[j] * 8 - np.array([x0, y0]) * 2) * 16).astype(int)
                    cv2.circle(big, tuple(o.tolist()), int(wd[j] * 4 * 16), 255, -1, cv2.LINE_AA, 4)
                g = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)
                g = cv2.GaussianBlur(g, (0, 0), 0.9).astype(np.float32)[..., None] / 255 * a
                out = out * (1 - g) + np.array(INK) * g
            im[e["s"]][..., :3] = out
        self.cache[key, lk] = im
        return im

    # -- body
    def disp(self, x, y, p):
        """Where a point of the drawing wants to go, before the whole figure moves."""
        r = self.r
        nx, ny = r["neck"]
        fy = r["feet"]
        u = np.clip((fy - y) / (fy - ny), 0, 1.4)
        dx = (
            p.get("chest", 0) * (x - nx) * np.exp(-(((u - 0.72) / 0.3) ** 2))
            + p.get("lean", 0) * u**1.6
        )
        dy = -p.get("br", 0) * np.minimum(u, 1)
        # The head is rigid about the neck. A tilted line cuts it off with a soft blend.
        a = math.radians(r.get("cut", 0))
        sd = (x - nx) * math.sin(a) - (y - ny) * math.cos(a)
        wh = sm(sd, -10, 9)
        th = math.radians(p.get("head", 0))
        cx, cy = x - nx, y - ny
        c, sn = math.cos(th), math.sin(th)
        dx = dx + wh * (cx * (c - 1) - cy * sn + p.get("hx", 0))
        dy = dy + wh * (cx * sn + cy * (c - 1) + p.get("hy", 0))
        # Outer locks lag behind and whip more toward the tips.
        hc, hy, hr = r["hair"]
        lat = (x - hc) / hr
        s2 = np.clip((y - hy) / (ny - hy), 0, 1.25)
        wl = wh * sm(np.abs(lat), 0.42, 1.0) * s2**1.3
        dx = dx + wl * (p.get("gust", 0) + p.get("flare", 0) * np.sign(lat))
        dy = dy - wl * (0.35 * abs(p.get("gust", 0)) + 0.9 * p.get("flare", 0))
        # The beret is soft. It sinks and puffs a moment after the head.
        bx, by, rx, ry = r["hat"]
        w = np.exp(-(((x - bx) / rx) ** 2) - ((y - by) / ry) ** 2)
        dx = dx + w * p.get("hatx", 0)
        dy = dy + w * p.get("haty", 0)
        for cx0, cy0, rx, ry, side in r.get("cape", []):
            w = np.exp(-(((x - cx0) / rx) ** 2) - ((y - cy0) / ry) ** 2)
            sway = p.get("capex", 0) + p.get("ripple", 0) * math.sin(
                TAU * p.get("t", 0) * p.get("beat", 1) - 1.4 - side * 0.8
            )
            out = p.get("capey", 0)
            dx = dx + w * (sway + side * out)
            dy = dy - w * (abs(sway) * 0.3 + 0.8 * out)
        fx0, fy0 = r["flower"]
        bones = [(fx0, fy0, 25, 25, fx0, fy0, p.get("bloom", 0), 0, 0), *p.get("bones", [])]
        for bx, by, rx, ry, px, py, ang, tx, ty, *zoom in bones:
            w = 1 - sm(np.hypot((x - bx) / rx, (y - by) / ry), 0.55, 1.0)
            an = math.radians(ang)
            z = zoom[0] if zoom else 1.0
            qx, qy = x - px, y - py
            dx = dx + w * (qx * (z * math.cos(an) - 1) - qy * z * math.sin(an) + tx)
            dy = dy + w * (qx * z * math.sin(an) + qy * (z * math.cos(an) - 1) + ty)
        return dx, dy

    def G(self, p):
        sq = p.get("sq", 0)
        z = p.get("zoom", 1.0)
        return (
            p.get("gx", 0), p.get("gy", 0), z * (1 - sq * 0.65), z * (1 + sq),
            math.radians(p.get("rot", 0)),
        )  # fmt: skip

    def world(self, x, y, p):
        gx, gy, sx, sy, ro = self.G(p)
        fx, fy = self.r.get("fx", self.r["neck"][0]), self.r["feet"]
        X, Y = (x - fx) * sx, (y - fy) * sy
        c, k = math.cos(ro), math.sin(ro)
        return X * c - Y * k + fx + gx - self.ox, X * k + Y * c + fy + gy - self.oy

    def fwd(self, x, y, p):
        dx, dy = self.disp(np.float32(x), np.float32(y), p)
        return self.world(x + float(dx), y + float(dy), p)

    def inverse(self, X, Y, p):
        gx, gy, sx, sy, ro = self.G(p)
        fx, fy = self.r.get("fx", self.r["neck"][0]), self.r["feet"]
        x, y = X + self.ox - fx - gx, Y + self.oy - fy - gy
        c, k = math.cos(-ro), math.sin(-ro)
        return (x * c - y * k) / sx + fx, (x * k + y * c) / sy + fy

    def warp(self, im, p):
        x, y = self.inverse(self.X, self.Y, p)
        dx, dy = self.disp(x, y, p)
        for _ in range(3):  # a few fixed point steps give the true inverse of the bend
            dx, dy = self.disp(x - dx, y - dy, p)

        def up(v):
            return cv2.resize(v.astype(np.float32), (R, R), interpolation=cv2.INTER_LINEAR) * 4 - 0.5

        o = cv2.remap(im, up(x - dx), up(y - dy), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        o[..., :3] *= o[..., 3:]
        return o

    def hang(self, L, key, p):
        """Draw a loose part where the body carries it, bent by its spring."""
        s = self.parts[key]
        turn, root, tip = p.get(key, (0, 0, 0))
        ax, ay = s.a
        dx, dy = self.disp(np.float32(ax), np.float32(ay), p)
        ax, ay = ax + float(dx), ay + float(dy)
        X, Y = self.world(ax, ay, p)
        reach = s.len + 26
        x0, x1 = int(max((X - reach) * M, 0)), int(min((X + reach) * M, R))
        y0, y1 = int(max((Y - reach) * M, 0)), int(min((Y + reach) * M, R))
        if x1 <= x0 or y1 <= y0:
            return L
        yy, xx = np.mgrid[y0:y1:2, x0:x1:2].astype(np.float32)
        x, y = self.inverse((xx + 1) / M, (yy + 1) / M, p)
        vx, vy = x - ax, y - ay
        u, th, cx, cy = s.bend(turn, root, tip)
        ex, ey = s.e
        mean = turn + 0.6 * (root + tip)
        cm, sm_ = math.cos(-mean), math.sin(-mean)
        qx, qy = vx * cm - vy * sm_, vx * sm_ + vy * cm
        for _ in range(7):
            al = (qx * ex + qy * ey) / s.len
            ac = -qx * ey + qy * ex
            t = np.interp(al, u, th)
            fx = np.interp(al, u, cx) - np.sin(t) * ac * ex - np.cos(t) * ac * ey
            fy = np.interp(al, u, cy) + np.cos(t) * ac * ex - np.sin(t) * ac * ey
            rx, ry = vx - fx, vy - fy
            c, k = np.cos(-t), np.sin(-t)
            qx, qy = qx + rx * c - ry * k, qy + rx * k + ry * c
        size = (x1 - x0, y1 - y0)

        def up(v):
            return cv2.resize(v.astype(np.float32), size, interpolation=cv2.INTER_LINEAR) * 4 - 0.5

        o = cv2.remap(
            s.im,
            up(qx + s.a[0] - s.x0),
            up(qy + s.a[1] - s.y0),
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
        )
        o[..., :3] *= o[..., 3:]
        glow_ = p.get("shine", 0)
        if glow_ and key != "feather":  # his braids light up when he calls the wind
            f = np.clip((o[..., 2:3] - 0.35) / 0.25, 0, 1) * glow_
            o[..., :3] = o[..., :3] * (1 - f) + np.array((0.62, 1.0, 0.93), np.float32) * o[..., 3:] * f
        d = L[y0:y1, x0:x1]
        d *= 1 - o[..., 3:]
        d += o
        return L

    def render(self, p):
        im = self.face(p["eyes"], p.get("look", (0, 0))) if self.eyes else self.im
        L = self.hang(new(), "feather", p)
        over(L, self.warp(im, p))
        self.hang(L, "left", p)
        return self.hang(L, "right", p)

    def cutout(self, p, blobs):
        """Only the parts of the body inside these ellipses, for hands in front of a prop."""
        m = np.zeros(self.im.shape[:2], np.uint8)
        for x, y, rx, ry, rot in blobs:
            box = ((x * 4, y * 4), (rx * 8, ry * 8), rot)
            cv2.ellipse(m, box, 255, -1, cv2.LINE_AA)
        im = self.im.copy()
        im[..., 3] *= m / 255
        return self.warp(im, p)


def tint(L, x, y, rx, ry, col, a):
    """soft colour wash clipped to a layer's alpha (blush, screen light, vision glow)"""
    if a <= 0.005:
        return L
    x0, x1 = int(max((x - rx) * M, 0)), int(min((x + rx) * M, R))
    y0, y1 = int(max((y - ry) * M, 0)), int(min((y + ry) * M, R))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = np.clip(1 - np.hypot((xx / M - x) / rx, (yy / M - y) / ry), 0, 1)
    m = (m * m * (3 - 2 * m) * a)[..., None]
    s = L[y0:y1, x0:x1]
    s[..., :3] = s[..., :3] * (1 - m) + np.array(col, np.float32) * s[..., 3:] * m
    return L


# ---------- symbols ----------
class Sym:
    def __init__(self, name, org):
        im = load(ART / f"{name}_sym.png")
        self.org = org
        self.shift = (0.0, 0.0)
        lab, k = nd.label(im[..., 3] > 0.4, np.ones((3, 3)))
        self.parts = []
        for i, o in enumerate(nd.find_objects(lab), 1):
            if (lab[o] == i).sum() < 800:
                continue
            y0, y1, x0, x1 = (
                max(o[0].start - 10, 0),
                o[0].stop + 10,
                max(o[1].start - 10, 0),
                o[1].stop + 10,
            )
            c = im[y0:y1, x0:x1].copy()
            c[..., 3] *= nd.binary_dilation(lab[y0:y1, x0:x1] == i, iterations=5)
            f = (
                np.clip((c[..., 2] - 0.30) / 0.2, 0, 1) * c[..., 3]
            )
            self.parts.append(
                dict(
                    im=c,
                    fill=cv2.GaussianBlur(f, (0, 0), 0.8),
                    x0=x0 / 4,
                    y0=y0 / 4,
                    cx=(o[1].start + o[1].stop) / 8,
                    cy=(o[0].start + o[0].stop) / 8,
                )
            )

    def draw(
        self,
        L,
        i=0,
        piv=None,
        rot=0.0,
        sx=1.0,
        sy=None,
        dx=0.0,
        dy=0.0,
        tcol=None,
        ta=0.0,
        shine=None,
        alpha=1.0,
        opt=1.0,
        free=False,
    ):
        if not free:
            dx += self.shift[0]
            dy += self.shift[1]
        q = self.parts[i]
        sy = sx if sy is None else sy
        px, py = piv or (q["cx"], q["cy"])
        sx *= opt
        sy *= opt
        im = q["im"].copy()
        f = q["fill"][..., None]
        if ta > 0:
            im[..., :3] = im[..., :3] * (1 - f * ta) + np.array(tcol, np.float32) * f * ta
        if shine is not None and 0 < shine < 1:
            h, w = im.shape[:2]
            yy, xx = np.mgrid[0:h, 0:w]
            d = (xx + yy * 0.55) / (w + h * 0.55)
            b = np.exp(-(((d - (shine * 1.5 - 0.25)) / 0.085) ** 2))[..., None] * f * 0.95
            im[..., :3] = im[..., :3] * (1 - b) + b
        im[..., :3] *= im[..., 3:]
        a = math.radians(rot)
        c, k = math.cos(a), math.sin(a)
        A = np.array([[c * sx, -k * sy], [k * sx, c * sy]])
        o = np.array([q["x0"] - px, q["y0"] - py])
        t = (A @ o + np.array([px + dx - self.org[0], py + dy - self.org[1]])) * M
        h, w = im.shape[:2]
        co = (A * M / 4) @ np.array([[0, w, 0, w], [0, 0, h, h]], float) + t[:, None]
        x0, y0 = np.maximum(np.floor(co.min(1)).astype(int) - 2, 0)
        x1, y1 = np.minimum(np.ceil(co.max(1)).astype(int) + 2, R)
        if x1 <= x0 or y1 <= y0:
            return L
        A2 = np.c_[A * M / 4, t - np.array([x0, y0])].astype(np.float32)
        big = (
            cv2.warpAffine(
                im,
                A2,
                (int(x1 - x0), int(y1 - y0)),
                flags=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_CONSTANT,
            )
            * alpha
        )
        d = L[y0:y1, x0:x1]
        d *= 1 - big[..., 3:]
        d += big
        return L


# ---------- output ----------
def finish(back, fig, front, size, rim=1.0):
    """fig gets a hairline white rim: invisible on white, keeps the black ink readable on dark UIs"""
    k = 4
    S = size * k
    a = cv2.resize(fig[..., 3], (S, S), interpolation=cv2.INTER_AREA)
    r = max(int(round(rim * k)), 1)
    d = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    d = cv2.GaussianBlur(d, (0, 0), 0.8)

    def ds(L):
        return cv2.resize(L, (size, size), interpolation=cv2.INTER_AREA)

    B, Fg, Fr = ds(back), ds(fig), ds(front)
    d = cv2.resize(d, (size, size), interpolation=cv2.INTER_AREA) * 0.94
    o = B
    o *= 1 - d[..., None]
    o += d[..., None]
    o *= 1 - Fg[..., 3:]
    o += Fg
    o *= 1 - Fr[..., 3:]
    o += Fr
    if size <= 96:
        amt = {32: 0.55, 40: 0.5, 48: 0.45, 64: 0.38, 80: 0.3, 96: 0.22}.get(size, 0.2)
        bl = cv2.GaussianBlur(o, (0, 0), 0.8)
        o[..., :3] += amt * (o[..., :3] - bl[..., :3]) * (o[..., 3:] > 0.5)
    A = np.clip(o[..., 3:], 0, 1)
    rgb = np.where(A > 1 / 255, o[..., :3] / np.maximum(A, 1 / 255), 0)
    return (np.dstack([np.clip(rgb, 0, 1), A]) * 255 + 0.5).astype(np.uint8)
