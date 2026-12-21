"""Sixteen performances.

Every pose has two methods. The one that ends in _act says how he moves at the moment t
of his loop, with t running from 0 to 1. The other one draws that moment. Before the
first frame the whole loop is acted once, and the springs in his braids, feather, hair
and cape are solved from it. That is why they always arrive a little late, and why no
loop has a seam.

Layers: B is behind the figure, F is the figure, T is in front.
"""

import math

import numpy as np

from engine import (
    INK,
    MINT,
    PINE,
    STEEL,
    TAU,
    WHITE,
    Puppet,
    Sym,
    back,
    blink,
    breath,
    bump,
    ease,
    glow,
    new,
    over,
    poly_mask,
    ribbon,
    ribbon_poly,
    seg,
    sm,
    soft,
    solid,
    spring,
    star,
    tint,
    wrap,
)
from props import (
    GOLD,
    apple,
    bubble,
    bulb,
    cat,
    cecilia,
    clef,
    dandelion,
    ehe,
    fade,
    fivestar,
    fluff,
    flutter,
    heart,
    lyre,
    note,
    petal,
    plume,
    puff,
    shape,
    snooze,
    stroke,
)

# An open eye to borrow for the poses that are drawn with his eyes shut.
OPEN_L = [(222.5, 141), (229, 138.8), (238, 138.3), (246, 141), (253.2, 147), (251.8, 149.5), (252, 156), (248, 163.5), (240.5, 167.5), (232.5, 166), (227, 160), (225, 152), (226.5, 145.5), (223.8, 144.8)]  # fmt: skip
OPEN_R = [(276.8, 145), (282, 139.5), (289.5, 136.3), (298, 136), (306.5, 138.3), (306, 141.5), (301.5, 141.5), (304.3, 147.5), (304.5, 155), (300.5, 161.5), (293, 165), (285, 162.5), (279.5, 156), (278, 148.5)]  # fmt: skip


def rig(org, neck, feet, hair, hat, flower, left, right, feather, hot, **k):
    return dict(
        org=org, neck=neck, feet=feet, hair=hair, hat=hat, flower=flower,
        left=left, right=right, feather=feather, hot=hot, **k,
    )  # fmt: skip


RIG = {
    "normal": rig(
        (95, 13), (252, 183), 289, (257, 60, 98), (262, 62, 76, 22), (323, 99),
        ((196.1, 163.5), (189.7, 212.5)), ((313.3, 169.8), (319.8, 215.8)),
        ((338.2, 97.8), (330.6, 43.5)), (106.5, 22.5),
        cape=[(206, 236, 16, 24, -1), (314, 236, 16, 24, 1)],
    ),
    "help": rig(
        (102, 10), (252, 180), 289, (258, 55, 95), (257, 58, 74, 22), (318, 102),
        ((194.8, 160.0), (187.9, 204.2)), ((309.2, 167.8), (310.2, 210.5)),
        ((331.3, 104.8), (326.6, 42.5)), (117, 26),
        cape=[(209, 234, 15, 24, -1), (306, 234, 14, 24, 1)],
        eyes=[
            dict(
                poly=[(207.3, 142.6), (223, 142.6), (236, 144), (241, 147), (239.5, 150), (237.5, 151), (236.5, 158), (231, 163.5), (225, 165), (218, 163.5), (212.5, 157), (210.5, 149), (207.5, 146.5)],
                lash=((209, 144.5), (224, 145.2), (239.5, 147)), shut=((210.5, 154.5), (224, 160.5), (238.5, 155)),
            ),
            dict(
                poly=[(263.5, 147), (268, 145.5), (285, 145.7), (296, 147.5), (299, 149.5), (299, 153), (293, 152.6), (292.5, 159), (288, 165.5), (280, 169), (272, 166.5), (267.5, 160), (266, 151.5)],
                lash=((265.3, 148), (281.5, 148), (298, 151)), shut=((266, 157.5), (280, 164), (294.5, 159.5)),
            ),
        ],
    ),
    "working": rig(
        (100, 13), (262, 184), 289, (270, 55, 92), (266, 58, 74, 22), (323, 104),
        ((203.1, 165.8), (199.1, 207.5)), ((310.1, 174.2), (307.5, 216.2)),
        ((341.2, 106.0), (334.8, 42.5)), (144.8, 56.6),
        cape=[(230, 232, 10, 18, -1), (312, 232, 17, 24, 1)],
        eyes=[
            dict(
                poly=[(210, 143), (217, 139.6), (225, 138.6), (232, 140), (238, 144), (239.2, 152), (238.6, 162), (235, 168.5), (230, 171), (224, 168.5), (220.5, 162), (219, 150), (212, 149)],
                lash=((211, 144.5), (224, 141), (237.5, 145)), shut=((213.5, 156.5), (226, 162), (238.5, 157.5)),
            ),
            dict(
                poly=[(264.8, 150), (270, 145.5), (280, 142.8), (289, 143.5), (296, 147.5), (299, 151), (299, 158), (297.5, 167), (292, 174), (286, 175.6), (279.5, 172), (275.5, 163), (275.5, 152.5), (267, 152.3)],
                lash=((266, 149.3), (281, 145.7), (298.5, 151.4)), shut=((269, 160.5), (284, 166.5), (298, 162.5)),
            ),
        ],
    ),
    "busy": rig(
        (100, 10), (252, 183), 289, (258, 58, 95), (257, 60, 74, 22), (317, 103),
        ((200.7, 170.2), (196.3, 213.2)), ((310.1, 170.5), (310.6, 213.2)),
        ((333.1, 101.0), (325.5, 43.5)), (134.8, 56.6),
        cape=[(216, 232, 14, 24, -1), (293, 232, 14, 24, 1)],
        eyes=[
            dict(
                poly=[(208.8, 148.5), (225, 148.3), (237, 149.5), (240.5, 152), (239.5, 156), (238, 162), (233, 168.5), (227, 171.3), (220, 168.8), (216, 161.5), (215, 156.5), (209, 155.5)],
                lash=((210.5, 152), (225, 152), (238, 152.8)), shut=((212, 159), (226, 165), (239, 160)), th=5.0,
            ),
            dict(
                poly=[(263, 154.5), (270, 150.2), (285, 149.6), (299.5, 148.6), (300.5, 152), (299, 155.2), (291, 156), (290.3, 163), (286, 169), (279.5, 172), (273, 169.5), (268, 163), (267, 157)],
                lash=((266, 153.6), (282, 152.6), (299, 151.5)), shut=((266, 160.5), (280.5, 166.5), (295, 161)), th=5.0,
            ),
        ],
    ),
    "precision": rig(
        (95, 13), (245, 175), 289, (268, 50, 92), (266, 52, 68, 20), (328, 103),
        ((196.0, 142.8), (183.9, 190.8)), ((297.4, 178.8), (295.6, 225.5)),
        ((343.0, 105.8), (341.6, 46.0)), (138.4, 57.9), cut=15,
        cape=[(186, 206, 13, 18, -1), (262, 224, 9, 14, 1)],
        eyes=[
            dict(
                poly=[(212, 121.5), (220, 118.5), (229, 118.5), (238, 122.5), (245, 129), (246.8, 133), (243.9, 134), (243.8, 141), (240.5, 148), (234, 152.6), (227, 152.8), (220.5, 148.5), (217, 141), (216.8, 132), (219, 126), (213.5, 125)],
                lash=((214.5, 123.5), (230, 121), (245, 131)), shut=((216.5, 137), (229.5, 143.5), (243.5, 141.5)),
            ),
            dict(
                poly=[(271.5, 144.5), (275, 140.8), (284, 139.8), (293, 143), (299, 149), (302.5, 153.5), (299.5, 153.8), (292.5, 149.5), (292.8, 158), (290, 166), (284, 171.3), (277, 172), (270, 168), (265.8, 160), (265.5, 151)],
                lash=((273, 144), (285, 141.5), (301, 152)), shut=((266, 158), (278.5, 164.5), (292, 162.5)),
            ),
        ],
    ),
    "text": rig(
        (92, 13), (250, 206), 289, (260, 75, 104), (257, 70, 76, 24), (318, 114),
        ((199.6, 192.2), (200.8, 225.8)), ((298.6, 183.8), (311.5, 235.8)),
        ((334.9, 112.0), (327.0, 48.2)), (122.4, 59.4),
        cape=[(316, 254, 18, 20, 1)],
        eyes=[
            dict(
                poly=[(198, 170.5), (199.5, 165), (206, 163.5), (213, 166), (218.5, 171.5), (221.8, 180), (222, 188), (219, 194), (214, 196), (209.5, 194), (206, 190), (203, 183), (201, 176)],
                lash=((199.5, 167), (207, 165.5), (217.5, 171.5)), shut=((204, 181), (212, 186), (221.5, 183)),
            ),
            dict(
                poly=[(242.2, 168.5), (247, 163), (255, 159), (264, 158.4), (272, 161), (278, 165.5), (278, 168.2), (270, 164.8), (271.5, 173), (271, 182), (266.5, 189.5), (259, 193), (251.5, 191), (246, 184.5), (243.8, 176), (244.8, 169.5)],
                lash=((244, 167.5), (258, 161.2), (276, 165.8)), shut=((245, 177), (258, 183.5), (271.5, 178.5)),
            ),
        ],
    ),
    "handwriting": rig(
        (104, 13), (272, 177), 289.5, (270, 55, 84), (258, 66, 66, 24), (322, 92),
        ((228.3, 166.2), (226.5, 207.2)), ((321.8, 157.8), (326.4, 204.8)),
        ((325.3, 92.8), (320.2, 43.8)), (118.4, 21.8), cut=-3,
        cape=[(236, 232, 14, 22, -1), (313, 232, 14, 22, 1)],
        eyes=[
            dict(
                poly=[(231.8, 142.5), (240, 140), (250, 138.6), (261, 137.6), (264.5, 139), (264.3, 143.5), (263.9, 149.5), (260.5, 155.5), (254.3, 158.7), (248, 156), (244.2, 149), (243.5, 145.2), (233, 147.2), (231.8, 145.5)],
                lash=((233, 144.3), (248.1, 141.4), (263.1, 140.4)), shut=((237.5, 147.5), (251.5, 153), (264, 147.5)),
            ),
            dict(
                poly=[(284.8, 135.5), (293, 134), (303, 133), (313.5, 132.3), (315, 134), (312.5, 137.5), (312, 144), (308.5, 150.5), (302.5, 153.4), (297, 150), (294, 144), (293.7, 139.8), (285, 140)],
                lash=((286.3, 137.5), (300, 135.6), (313.5, 134.5)), shut=((288.5, 142.5), (301.5, 147.8), (312.5, 142.5)),
            ),
        ],
    ),
    "unavailable": rig(
        (104, 10), (245, 178), 289.5, (265, 60, 90), (268, 60, 68, 20), (314, 99),
        ((201.0, 179.0), (184.5, 185.0)), ((311.1, 173.8), (327.5, 213.8)),
        ((329.6, 99.0), (327.1, 42.5)), (145.9, 54.6), cut=6,
        cape=[(220, 224, 10, 18, -1), (306, 228, 18, 24, 1)],
    ),
    "vertical": rig(
        (86.5, 11.8), (212, 206), 233, (217, 85, 88), (206, 88, 72, 22), (268, 124),
        ((161.5, 187.5), (155.3, 222.5)), ((262.4, 185.5), (264.9, 226.0)),
        ((278.7, 125.8), (274.4, 68.5)), (230.4, 155.6),
        eyes=[
            dict(
                poly=[(168.6, 167.2), (183, 167), (197.3, 167), (197.5, 170.5), (195.6, 173), (194.8, 179.5), (190.5, 185.5), (184.5, 187.2), (178.5, 185), (174.5, 178.5), (173.8, 172.7), (169, 172.5)],
                lash=((169.5, 169.9), (183, 169.9), (196.4, 169.9)), shut=((170.5, 176), (184, 182), (197, 176.5)),
            ),
            dict(
                poly=[(218.3, 168.5), (221.5, 165.9), (235, 165.6), (251.5, 165.6), (252.3, 168), (251, 171), (246.3, 171.3), (245.6, 178), (241, 184.3), (234.5, 186.3), (227.5, 184), (223, 177.5), (222.3, 171.5)],
                lash=((221, 168.9), (236, 168.4), (251, 168.4)), shut=((221, 175.5), (235, 181.5), (249, 175.5)),
            ),
        ],
    ),
    "horizontal": rig(
        (92, 22), (218, 173), 272, (235, 60, 92), (240, 56, 58, 18), (289, 94),
        ((166.0, 148.8), (160.6, 193.5)), ((267.1, 160.5), (274.8, 205.8)),
        ((307.3, 96.8), (306.0, 43.8)), (235.9, 165.9), cut=7,
        cape=[(265, 220, 17, 22, 1)],
        eyes=[
            dict(
                poly=[(178.5, 120.5), (184, 117), (191, 115.8), (198, 117.4), (201.3, 121), (199.8, 125), (198.6, 131), (195, 137.5), (190, 139.8), (186, 137), (182, 131), (180, 123.5)],
                lash=((180.5, 120.8), (190, 118), (200.3, 121)), shut=((183, 128.5), (191.5, 133.5), (200.5, 129)), th=4.0,
            ),
            dict(
                poly=[(222.5, 124.5), (228, 121.2), (237, 119.6), (246, 121), (254, 125.5), (260, 131), (262, 135), (258, 136), (256, 142), (250.5, 147.3), (243.5, 148.6), (236.5, 146.5), (229, 142), (224, 134)],
                lash=((225.5, 124), (240, 121), (260, 131.5)), shut=((226.5, 133), (241, 140), (257.5, 137)),
            ),
        ],
    ),
    "diagonal1": rig(
        (90.7, 11.5), (240, 169), 246, (240, 50, 85), (236, 46, 68, 22), (311, 86),
        ((203.9, 160.2), (188.0, 196.0)), ((288.5, 158.0), (284.8, 199.8)),
        ((319.3, 90.2), (320.0, 35.8)), (234.6, 155.4),
        cape=[(196, 226, 24, 26, -1)],
        eyes=[
            dict(
                poly=[(242.7, 133), (247, 129.8), (256, 128), (264, 128.4), (271, 131), (275.3, 138), (271, 137), (268.6, 135.5), (268.8, 143), (266, 149.5), (259, 153), (252.5, 149.5), (249.5, 143), (249.8, 134.5)],
                lash=((244, 132.3), (259, 129.5), (274, 136)), shut=((247.5, 140.5), (259.5, 146.5), (271, 142)),
            ),
        ],
    ),
    "diagonal2": rig(
        (90.8, 11.3), (212, 168), 264, (217, 50, 95), (220, 52, 68, 20), (275, 88),
        ((156.9, 146.8), (148.7, 193.5)), ((265.4, 155.0), (273.0, 200.8)),
        ((289.4, 88.5), (283.0, 33.2)), (234.8, 155.3), cut=2,
        cape=[(165, 214, 14, 20, -1), (246, 228, 14, 14, 1)],
        eyes=[
            dict(
                poly=[(168.3, 126), (173, 121.5), (180, 120.9), (188, 123.5), (195.5, 128.5), (195, 130.5), (194.3, 138), (190, 146.5), (183, 150.2), (176, 147.5), (171.4, 140), (171.3, 131), (173.3, 127.3), (169, 128)],
                lash=((169.8, 125.5), (180, 122.6), (194.5, 129)), shut=((171, 136), (183, 142), (195, 138)),
            ),
        ],
    ),
    "move": rig(
        (90, 14), (234, 192), 248, (235, 80, 84), (232, 80, 66, 20), (287, 112),
        ((186.1, 178.0), (178.8, 214.0)), ((282.3, 175.2), (290.9, 213.0)),
        ((295.4, 113.8), (291.2, 60.8)), (233.8, 158.0),
        cape=[(190, 222, 10, 16, -1), (278, 220, 11, 18, 1)],
    ),
    "alternate": rig(
        (96, 14), (264, 187), 290, (265, 55, 98), (262, 58, 76, 24), (324, 97),
        ((207.9, 174.5), (203.7, 219.0)), ((323.7, 164.5), (324.9, 211.5)),
        ((339.1, 95.0), (329.4, 37.8)), (107.8, 24.0), cut=-3,
        cape=[(220, 234, 16, 24, -1), (310, 232, 16, 24, 1)],
    ),
    "link": rig(
        (100, 10), (266, 181), 290, (263, 50, 92), (258, 58, 74, 24), (320, 93),
        ((211.0, 166.5), (198.9, 209.8)), ((322.1, 160.5), (338.1, 204.5)),
        ((332.0, 92.2), (321.1, 35.5)), (112.0, 23.8),
        cape=[(220, 228, 16, 22, -1), (308, 228, 16, 22, 1)],
        eyes=[
            dict(poly=OPEN_L, lash=((224, 141.5), (237, 139.8), (251.5, 147)), shut=((225, 152.5), (238.5, 159), (253, 156))),
            dict(poly=OPEN_R, lash=((278.5, 144), (290, 138.2), (305, 139.8)), shut=((278, 151), (291.5, 157), (305.5, 151.5))),
        ],
    ),
    "extra": rig(
        (96, 13.5), (254, 184), 289.5, (258, 60, 98), (263, 62, 76, 22), (323, 100),
        ((197.0, 164.2), (190.6, 213.2)), ((314.5, 170.8), (320.9, 217.0)),
        ((339.1, 98.5), (331.3, 44.5)), (106.6, 24.4),
        cape=[(207, 237, 16, 24, -1), (315, 237, 16, 24, 1)],
        eyes=[
            dict(
                poly=[(210.5, 150.5), (213, 149), (224, 151.5), (236, 148.6), (239.5, 150.5), (238.5, 154), (232, 158.6), (223, 160.2), (215, 158.6), (211, 155)],
                lash=((211, 141), (225, 137.5), (238.5, 143.5)), shut=((213, 153), (225, 157), (237, 152)),
                **{"from": ("link", OPEN_L, -13.5, 0.0)},
            ),
            dict(
                poly=[(268, 150.5), (270, 148.6), (281, 152.6), (291, 153), (298, 151.8), (300, 153.6), (297.5, 158), (289, 161.5), (280, 160), (272, 156.6)],
                lash=((269, 144), (282, 137.8), (297, 140)), shut=((270, 151.5), (284, 157.5), (298, 154)),
                **{"from": ("link", OPEN_R, -8.5, 0.5)},
            ),
        ],
    ),
}
# frames in one loop, every frame lasts 50 ms
FRAMES = dict(
    normal=64,
    help=64,
    working=64,
    busy=80,
    precision=60,
    text=48,
    handwriting=64,
    unavailable=72,
    vertical=48,
    horizontal=48,
    diagonal1=56,
    diagonal2=52,
    move=60,
    alternate=68,
    link=48,
    extra=80,
)
STEPS = 120


def wave(t, k=1, o=0.0):
    return math.sin(TAU * (k * t + o))


def lilt(t, k=1, o=0.0):
    """A sway that lingers at both ends, the way a person sways and a metronome does not."""
    x = TAU * (k * t + o)
    return math.sin(x + 0.32 * math.sin(2 * x))


def hold(t, a, b, c, d):
    """Rises from a to b, stays, falls from c to d."""
    return float(sm(t, a, b) * (1 - sm(t, c, d)))


def orbit(back_, front, cx, cy, rx, ry, head, span, w, a=1.0, tilt=0.0, n=60):
    """comet of wind circling the body: far half goes behind the figure, near half in front"""
    u = np.linspace(0, 1, n)
    an = TAU * (head - span * (1 - u))
    W = w * np.sin(np.pi * np.clip(u * 0.94 + 0.03, 0, 1) ** 1.6) ** 0.9 * (1 + 0.35 * np.sin(an))
    x = rx * np.cos(an)
    y = ry * np.sin(an)
    c, k = math.cos(tilt), math.sin(tilt)
    P = np.c_[cx + x * c - y * k, cy + x * k + y * c]
    near = np.sin(an) >= 0
    i = 0
    while i < n:
        j = i
        while j < n and near[j] == near[i]:
            j += 1
        q0, q1 = max(i - 1, 0), min(j + 1, n)
        if q1 - q0 > 2:
            ribbon(front if near[i] else back_, P[q0:q1], W[q0:q1], a)
        i = j


def gust(L, P, w, head, span=0.5, a=1.0):
    """A stroke of wind running along the path P. head goes from 0 to 1 + span."""
    u = np.linspace(max(head - span, 0), min(head, 1), 60)
    if u[-1] - u[0] < 0.04:
        return
    P = np.asarray(P, float)
    k = np.linspace(0, 1, len(P))
    q = np.clip((u - head + span) / span, 0, 1)
    W = w * np.sin(np.pi * q**1.4) ** 0.9 * np.sin(np.pi * np.clip(u * 0.96 + 0.02, 0, 1)) ** 0.5
    ribbon(L, np.c_[np.interp(u, k, P[:, 0]), np.interp(u, k, P[:, 1])], W, a)


class Scene:
    def __init__(self, n):
        self.n = n
        self.r = RIG[n]
        self.ch = Puppet(n, self.r)
        self.org = self.r["org"]
        self.sym = Sym(n, self.org)
        h = self.r["hot"]
        self.hot0 = self.hot = (h[0] - self.org[0], h[1] - self.org[1])
        self.centred = n in ("vertical", "horizontal", "diagonal1", "diagonal2", "move")
        self.memo = (None, None)
        self.solve()

    def act(self, t):
        p = dict(br=0, head=0, hx=0, hy=0, eyes=(0,) * len(self.r.get("eyes", [])), t=t)
        p.update(getattr(self, self.n + "_act")(t))
        return p

    def solve(self):
        """Act the loop once and let everything that dangles answer to it."""
        ts = np.arange(STEPS) / STEPS
        ps = [self.act(t) for t in ts]
        T = FRAMES[self.n] * 0.05

        def path(q):
            return np.array([self.ch.fwd(*q, p) for p in ps]).T

        wind = np.radians([p.get("wind", 0) for p in ps])
        loose = ps[0].get("loose", 1.0)
        lx, ly = path(self.r["left"][0])
        rx, ry = path(self.r["right"][0])
        fx, fy = path(self.r["feather"][0])
        nx, ny = self.r["neck"]
        hx, hy = path((nx, ny - 70))
        bx, by = path((nx, ny + 28))
        k = max(round(T * 0.62), 1)

        def drift(w, hz, zeta):
            f = np.fft.rfftfreq(STEPS, T / STEPS)
            return np.fft.irfft(np.fft.rfft(w) * hz * hz / (hz * hz - f * f + 2j * zeta * hz * f), STEPS)

        self.loose = {}
        for key, x, y, out, ph in (("left", lx, ly, 1, 0.0), ("right", rx, ry, -1, 0.17)):
            root = spring(x, T, 1.45, 0.16, 0.0085 * loose, 0.020 * loose)
            root += out * spring(y, T, 1.7, 0.18, 0.0085 * loose)
            root += 0.055 * np.sin(TAU * (k * ts + ph)) - drift(wind, 1.5, 0.2)
            root = soft(root, 0.42)
            tip = soft(1.55 * drift(root, 1.15, 0.24), 0.60)
            self.loose[key] = (root, tip)
        root = -spring(fx, T, 2.5, 0.14, 0.0050 * loose, 0.010) - 0.5 * spring(fy, T, 2.7, 0.14, 0.004)
        root += 0.035 * np.sin(TAU * (k * ts + 0.3)) + 0.55 * drift(wind, 2.3, 0.16)
        root = soft(root, 0.30)
        self.loose["feather"] = (root, soft(1.2 * drift(root, 2.0, 0.2), 0.34))
        w = np.degrees(wind)
        self.loose["gust"] = soft(-spring(hx, T, 2.2, 0.2, 0.055) + 0.16 * drift(w, 2.0, 0.2), 7)
        self.loose["flare"] = soft(spring(hy, T, 2.4, 0.2, 0.040), 6)
        self.loose["capex"] = soft(-spring(bx, T, 1.7, 0.2, 0.10) + 0.22 * drift(w, 1.6, 0.2), 9)
        self.loose["capey"] = soft(spring(by, T, 1.8, 0.2, 0.085), 9)
        self.loose["haty"] = soft(-spring(hy, T, 2.8, 0.18, 0.050), 6)
        self.loose["hatx"] = soft(-spring(hx, T, 2.6, 0.2, 0.030), 4)
        self.loose["bloom"] = soft(np.degrees(-spring(fx, T, 3.2, 0.16, 0.0045)), 12)

    def pose(self, t):
        p = self.act(t)
        u = np.arange(STEPS + 1) / STEPS

        def at(v):
            return float(np.interp(t % 1, u, np.r_[v, v[:1]]))

        for key in ("gust", "flare", "capex", "capey", "haty", "hatx", "bloom"):
            p[key] = at(self.loose[key]) + p.get(key, 0)
        turn = math.radians(p.get("head", 0))
        for key in ("left", "right", "feather"):
            root, tip = self.loose[key]
            p[key] = (turn if key == "feather" else 0.35 * turn, at(root), at(tip))
        p.setdefault("ripple", 1.6)
        return p

    def frame(self, t, opt=1.0):
        # The symbol grows away from the corner, so it never leaves the canvas.
        sh = (0.0, 0.0)
        if not self.centred:
            sh = tuple((opt - 1) * max(v - 8, 0) for v in self.hot0)
        self.sym.shift = sh
        self.hot = (self.hot0[0] + sh[0], self.hot0[1] + sh[1])
        self.t = t
        B, F, T = new(), new(), new()
        getattr(self, self.n)(t, self.pose(t), B, F, T, opt)
        return B, F, T

    def fig(self, F, p):
        if self.memo[0] != self.t:
            self.memo = (self.t, self.ch.render(p))
        return over(F, self.memo[1])

    def at(self, x, y, p=None):
        """Canvas position of a point of the drawing, following him when a pose is given."""
        if p:
            return self.ch.fwd(x, y, p)
        return x - self.org[0], y - self.org[1]

    def blush(self, F, p, spots, a, r=(15, 9)):
        for x, y in spots:
            X, Y = self.at(x, y, p)
            tint(F, X, Y, *r, (1.0, 0.44, 0.44), a)

    # 1. He hums. The dangling foot keeps the beat and two notes wander off.
    def normal_act(self, t):
        beat = max(wave(t, 4, -0.10), 0) ** 1.3
        return dict(
            br=1.5 * breath(t),
            lean=3.4 * lilt(t, 2),
            head=4.4 * lilt(t, 2, -0.07),
            hy=1.3 * (0.5 - 0.5 * wave(t, 4, 0.25)),
            bones=[(272, 243, 27, 21, 245, 231, -11 * beat, 0, 0)],
        )

    def normal(self, t, p, B, F, T, o):
        self.fig(F, p)
        for k in (0, 1):
            u = (t + 0.5 * k + 0.08) % 1
            x = 58 - 34 * sm(u, 0, 0.7) + 6 * math.sin(u * 7 + 2 * k)
            note(
                B if u < 0.12 else T,
                x,
                214 - 92 * u,
                (1.0 if k else 0.94) * back(seg(u, 0, 0.18)) * (1 - sm(u, 0.84, 1)),
                0.22 * math.sin(u * 9 + k),
                pair=k == 1,
            )
        c = 1 + 0.035 * bump(t, 0.9, 0.09)
        self.sym.draw(F, 0, piv=self.r["hot"], sx=c, shine=seg(t, 0.84, 1.0), opt=o)

    # 2. Three taps on the chin, a long tilt, and then the light goes on.
    def help_act(self, t):
        tap = max(bump(t, c, 0.036) for c in (0.09, 0.17, 0.25))
        think = hold(t, 0.02, 0.18, 0.44, 0.50)
        dip = bump(t, 0.475, 0.05)
        h = seg(t, 0.49, 0.62)
        hop = 4 * h * (1 - h)
        land = bump(t, 0.635, 0.05)
        glad = hold(t, 0.50, 0.58, 0.84, 0.96)
        return dict(
            br=1.6 * breath(t),
            head=-6.5 * think + 4.0 * glad + 1.0 * wave(t),
            lean=-2.4 * think + 1.8 * glad,
            hy=-1.0 * tap + 1.6 * dip,
            sq=-0.040 * dip + 0.030 * hop - 0.040 * land,
            gy=-9.0 * hop,
            eyes=(max(blink(t, 0.36, w=0.03), 0.9 * dip, blink(t, 0.90, w=0.03)),) * 2,
            bones=[(240, 188, 21, 19, 224, 206, 0, 0, -3.6 * tap)],
        )

    def help(self, t, p, B, F, T, o):
        self.fig(F, p)
        on = back(seg(t, 0.49, 0.57)) * (1 - sm(t, 0.88, 0.95))
        if on > 0.03:
            lit = sm(t, 0.52, 0.56) * (1 - sm(t, 0.86, 0.90))
            glow(B, 31, 148, 44, (1.0, 0.90, 0.45), 0.50 * lit)
            bulb(T, 31, 150 - 3 * wave(t, 3), 0.86 * on, lit, 0.10 * wave(t, 5))
        for k in range(3):  # while he thinks, three dots
            u = seg(t, 0.12 + 0.09 * k, 0.17 + 0.09 * k) * (1 - sm(t, 0.44, 0.48))
            r = 4.2 * back(u) if u else 0
            if r > 0.3:
                y = 150 - 4 * max(wave(t, 5, -0.12 * k), 0)
                shape(T, [[(16 + 13 * k + r * math.cos(v), y + r * math.sin(v)) for v in np.linspace(0, TAU, 20)]], STEEL, 2.0)
        h = bump(t, 0.55, 0.10)
        # He turns the mark by its dot, but it has to grow from the spot that clicks.
        self.sym.draw(
            F,
            0,
            piv=(139, 91),
            rot=5.5 * wave(t, 3) * hold(t, 0.0, 0.1, 0.40, 0.48),
            sy=1 - 0.08 * h,
            sx=1.0,
            dx=(139 - self.r["hot"][0]) * (o - 1) + 5 * (o - 1),
            dy=(91 - self.r["hot"][1]) * (o - 1),
            shine=seg(t, 0.60, 0.80),
            opt=o,
        )

    # 3. He found an apple. Nobody has to know.
    def working_act(self, t):
        eat = hold(t, 0.10, 0.14, 0.72, 0.76)
        chew = wave(t, 8, -0.2)
        bite = max(bump(t, c, 0.030) for c in (0.16, 0.36, 0.56))
        side = hold(t, 0.20, 0.23, 0.40, 0.43) - hold(t, 0.60, 0.63, 0.80, 0.83)
        new_ = bump(t, 0.90, 0.07)
        return dict(
            br=1.2 * breath(t),
            head=2.2 * lilt(t, 2, -0.1) + 2.0 * side,
            lean=2.0 * lilt(t, 2),
            hy=1.1 * eat * chew + 2.4 * bite,
            sq=0.022 * new_ - 0.012 * bite,
            look=(2.2 * side, 0.4 * new_),
            eyes=(max(blink(t, 0.50, 0.83, w=0.028), 0.30 * eat * max(chew, 0)),) * 2,
            bones=[
                (244, 188, 38, 22, 244, 202, 0, 0, -1.8 * eat * max(chew, 0) - 3.0 * bite - 2.0 * new_),
                (246, 172, 62, 20, 246, 178, 0, 0, 0, 1 + 0.030 * eat * chew),
            ],
        )

    def working(self, t, p, B, F, T, o):
        self.fig(F, p)
        self.blush(F, p, ((214, 171), (290, 180)), 0.45)
        x, y = self.at(244, 176, p)
        n = sum(ease(seg(t, c, c + 0.025)) for c in (0.16, 0.36, 0.56))
        s = 1 - ease(seg(t, 0.72, 0.77)) if t < 0.84 else back(seg(t, 0.85, 0.94))
        if s > 0.04:
            apple(F, x, y - 2, 1.08 * s, 0.10 * wave(t, 3), n if t < 0.84 else 0)
            fists = [(231.5, 187.5, 14.5, 13.5, 0), (255.5, 189.5, 15, 14, 0)]
            low = [(x0, y0 + 3.5, rx, ry - 2, r) for x0, y0, rx, ry, r in fists]
            over(F, self.ch.cutout(p, low))
        for i, c in enumerate((0.16, 0.36, 0.56)):  # crumbs
            u = seg(t, c, c + 0.16)
            if 0 < u < 1:
                for k in range(3):
                    v = -2.5 + 0.9 * k + 0.4 * i
                    q = (x + 24 * u * math.cos(v), y - 6 + 24 * u * math.sin(v) + 26 * u * u)
                    r = 2.4 * (1 - u) + 0.6
                    shape(T, [[(q[0] + r * math.cos(w), q[1] + r * math.sin(w)) for w in np.linspace(0, TAU, 14)]], (1, 0.93, 0.70), 1.4)
        self.ring(F, t, o)

    def ring(self, F, t, o):
        cx, cy = self.hot
        for k in range(12):
            an = TAU * k / 12 - TAU / 4
            d = ((3 * t * 12 - k) % 12) / 12
            v = (1 - d) ** 1.8
            r = 27.8 * o
            L, W = (7.4 + 1.6 * v) * o, (4.9 + 1.5 * v) * o
            w, s, m = np.array(WHITE), np.array(STEEL), np.array((0.30, 0.86, 0.76))
            col = w * (1 - v) + s * v if v < 0.55 else s * (1 - (v - 0.55) / 0.45) + m * (v - 0.55) / 0.45

            def cap(L, W):
                q = np.linspace(-math.pi / 2, math.pi / 2, 9)
                a = [(math.sin(i) * W, -L + W - math.cos(i) * W) for i in q]
                a += [(math.sin(i) * W, L - W + math.cos(i) * W) for i in q[::-1]]
                c, k2 = math.cos(an + TAU / 4), math.sin(an + TAU / 4)
                bx, by = cx + r * math.cos(an), cy + r * math.sin(an)
                return [(bx + x * c - y * k2, by + x * k2 + y * c) for x, y in a]

            over(F, solid(poly_mask([cap(L, W)]), INK))
            over(F, solid(poly_mask([cap(L - 2.5 * o, max(W - 2.5 * o, 0.9))]), tuple(col)))

    # 4. He nods off while the sand runs. The glass turns and he was awake the whole time.
    def busy_act(self, t):
        d = hold(t, 0.03, 0.30, 0.785, 0.80)
        nod = bump(t, 0.17, 0.05)
        snore = 0.5 - 0.5 * math.cos(TAU * (t - 0.30) / 0.25) if 0.30 < t < 0.80 else 0
        h = seg(t, 0.80, 0.88)
        jump = 4 * h * (1 - h)
        land = bump(t, 0.895, 0.04)
        shake = hold(t, 0.89, 0.91, 0.95, 0.99)
        lid = max(sm(t, 0.02, 0.12) * 0.55 - 0.45 * bump(t, 0.20, 0.05), sm(t, 0.20, 0.30)) * (1 - sm(t, 0.79, 0.805))
        return dict(
            br=1.4 * breath(4 * t),
            head=7.0 * d + 1.2 * snore - 2.5 * nod + 3.0 * shake * wave(t, 14),
            hy=4.5 * d - 1.0 * snore - 2.4 * nod - 1.5 * jump,
            lean=3.0 * d,
            sq=-0.010 * d + 0.012 * snore + 0.034 * jump - 0.045 * land,
            gy=-8.5 * jump,
            eyes=(max(lid, blink(t, 0.945, w=0.018)),) * 2,
        )

    def busy(self, t, p, B, F, T, o):
        self.fig(F, p)
        if 0.31 < t < 0.80:
            k = 0.5 - 0.5 * math.cos(TAU * (t - 0.30) / 0.25)
            x, y = self.at(255, 171, p)
            bubble(F, x, y, (4.5 + 9.5 * k) * sm(t, 0.31, 0.36))
        x, y = self.at(263, 180, p)
        for k in range(6):  # pop
            v, u = TAU * k / 6 + 0.3, seg(t, 0.795, 0.835)
            if 0 < u < 1:
                P = [(x + r * math.cos(v), y + r * math.sin(v)) for r in (9 + 7 * u, 15 + 8 * u)]
                stroke(T, P, 5.0 * (1 - 0.7 * u), (0.10, 0.36, 0.50))
                stroke(T, P, 2.2 * (1 - 0.7 * u), (0.78, 0.94, 1.0))
        for k in range(3):
            on = hold(t, 0.32, 0.38, 0.76, 0.80)
            u = ((t - 0.30) / 0.375 + k / 3) % 1
            if on:
                snooze(T, 52 - 26 * u + 5 * math.sin(6 * u), 196 - 76 * u, (0.55 + 0.75 * u) * fade(u, 0.15, 0.2) * on, -0.12 + 0.2 * math.sin(4 * u))
        z = back(seg(t, 0.81, 0.85)) * (1 - sm(t, 0.93, 0.97))
        if z > 0.02:
            self.spark(T, p, (344, 118), (-1.0, -0.45, 0.10), z)
        f = seg(t, 0.80, 0.93)
        self.glass(
            F,
            *self.hot,
            sand=seg(t, 0, 0.80),
            rot=180 * ease(f) if f < 1 else 180,
            flow=t * 12,
            o=o * (1 - 0.36 * math.sin(math.pi * f)),
        )

    def spark(self, T, p, at, angles, z, col=GOLD, edge=(0.55, 0.32, 0.02)):
        x, y = self.at(*at, p)
        for q, ln in zip(angles, (13, 18, 13)):
            r = np.linspace(8, 8 + ln * z, 10)
            W = 5.4 * np.sin(np.pi * np.linspace(0.12, 0.9, 10)) * z
            ribbon(T, np.c_[x + r * math.cos(q), y + r * math.sin(q)], W, 1.0, core=col, edge=edge, hi=False)

    def glass(self, L, cx, cy, sand, rot, flow, o):
        """hourglass drawn from scratch: bulb profile w(y), sand volume solved by integration"""
        if rot >= 180:
            rot = 0
            sand = 0.0
        a = math.radians(rot)
        c, k = math.cos(a), math.sin(a)

        def X(Q):
            return [(cx + (x * c - y * k) * o, cy + (x * k + y * c) * o) for x, y in Q]

        H = 26.0
        y = np.linspace(0, H, 60)
        # half width of the glass, from the neck (0) to the cap (H)
        w = 2.2 + 15.2 * sm(y / H, 0.06, 0.80) * (1 - 0.10 * sm(y / H, 0.8, 1))

        def body(e):
            side = [(-(ww + e), -yy) for yy, ww in zip(y[::-1], w[::-1])]
            side += [(-(ww + e), yy) for yy, ww in zip(y, w)]
            return side + [(-x, yy) for x, yy in side[::-1]]

        over(L, solid(poly_mask([X(body(2.8))]), INK))
        over(L, solid(poly_mask([X(body(0))]), STEEL))
        cum = np.cumsum(w)
        cum /= cum[-1]
        full = 0.60
        top = np.interp(full * (1 - sand), cum, y)
        bot = np.interp(1 - full * sand, cum, y)
        i = y <= top
        W2 = w - 1.3
        if i.sum() > 2:
            dip = 3.2 * min(1, sand * 4) * min(1, top / 8)
            q = [(-ww, -yy) for yy, ww in zip(y[i], W2[i])]
            e = W2[i][-1]
            q += [(xx, -top + dip * (1 - abs(xx / e))) for xx in np.linspace(-e, e, 9)]
            q += [(ww, -yy) for yy, ww in zip(y[i][::-1], W2[i][::-1])]
            over(L, solid(poly_mask([X(q)]), INK))
        j = y >= bot
        if j.sum() > 1 and sand > 0.01:
            e = W2[j][0]
            pk = min(6.5, 14 * sand) * (1 - 0.25 * sand)
            q = [(xx, bot - pk * (1 - abs(xx / e)) + pk * 0.45) for xx in np.linspace(-e, e, 13)]
            q += [(ww, yy) for yy, ww in zip(y[j], W2[j])]
            q += [(-ww, yy) for yy, ww in zip(y[j][::-1], W2[j][::-1])]
            over(L, solid(poly_mask([X([(xx, min(yy, H)) for xx, yy in q])]), INK))
        if 0 < sand < 1 and rot == 0:
            q = [(-1.1, -2), (1.1, -2), (1.0, bot - 1), (-1.0, bot - 1)]
            over(L, solid(poly_mask([X(q)]), INK))
            for g in range(3):
                v = (flow + g / 3) % 1
                yy = 2 + (bot - 5) * v
                q = [(-1.0, yy), (0, yy - 1.6), (1.0, yy), (0, yy + 1.6)]
                over(L, solid(poly_mask([X(q)]), STEEL, 0.9))
        Q = [(-(ww - 3.6), -yy) for yy, ww in zip(y[30:54], w[30:54])]
        over(L, solid(poly_mask([X(ribbon_poly(Q, np.linspace(0.6, 2.4, len(Q))))]), WHITE, 0.85))
        for sg in (-1, 1):
            q = np.linspace(-math.pi / 2, math.pi / 2, 9)
            hw, hh, yy = 25.2, 4.4, sg * (H + 4.2)
            cap = [(hw - hh + math.cos(i) * hh, yy + math.sin(i) * hh) for i in q]
            cap += [(-hw + hh - math.cos(i) * hh, yy - math.sin(i) * hh) for i in q]
            over(L, solid(poly_mask([X(cap)]), INK))
            ya, yb = yy - 1.2 * sg - 0.6, yy - 1.2 * sg + 0.6
            q = [(-hw + 6, ya), (hw - 14, ya), (hw - 14, yb), (-hw + 6, yb)]
            over(L, solid(poly_mask([X(q)]), STEEL, 0.55))

    # 5. A crystalfly loops around the cross and he forgets that he was aiming.
    def fly(self, t):
        return 46 + 16 * math.cos(TAU * t), 153 + 46 * math.sin(TAU * t) + 9 * math.sin(2 * TAU * t)

    def precision_act(self, t):
        x, y = self.fly(t - 0.03)
        v = (y - 153) / 54
        hit = bump(t, 0.55, 0.08)
        return dict(
            br=1.4 * breath(t),
            head=-3.8 * v + 1.0 * wave(t, 2),
            lean=-2.6 - 1.8 * (x - 46) / 16,
            look=(-1.0 + 0.9 * (x - 46) / 16, 1.7 * v),
            sq=0.020 * hit,
            hy=-1.6 * hit,
            eyes=(blink(t, 0.30, 0.90, w=0.028),) * 2,
            bones=[(230, 232, 34, 18, 230, 214, 0, 0.8 * wave(t, 2), 1.4 * wave(t, 4))],
        )

    def precision(self, t, p, B, F, T, o):
        self.fig(F, p)
        self.blush(F, p, ((214, 158), (290, 176)), 0.30)
        x, y = self.fly(t)
        x2, y2 = self.fly(t + 0.01)
        hd = math.atan2(y2 - y, x2 - x)
        for k in range(7):
            q = self.fly(t - 0.03 - 0.022 * k)
            star(T, q[0], q[1] + 1.5 * k * (k % 2), 4.6 - 0.55 * k, 1.0 - 0.1 * k, k=0.45, ew=1.3)
        flutter(T, x, y, 1.12, 0.5 * math.cos(hd), 0.5 + 0.5 * wave(t, 15))
        k = ease(seg(t, 0.44, 0.60))
        hit = bump(t, 0.60, 0.09)
        for ex, ey in ((230, 134), (279, 153)):  # stars in his eyes
            X, Y = self.at(ex, ey, p)
            star(F, X, Y, 9.5 * hold(t, 0.56, 0.61, 0.76, 0.84), 1.0, edge=(0.02, 0.30, 0.36), rot=0.6 * wrap(t - 0.66), k=0.30, ew=1.0)
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            rot=90 * k if k < 1 else 0,
            sx=1 + 0.07 * hit,
            tcol=MINT,
            ta=0.85 * hit,
            opt=o,
        )

    # 6. To him every keyboard is an instrument.
    def text_act(self, t):
        ty = hold(t, 0.02, 0.06, 0.40, 0.45) + hold(t, 0.53, 0.58, 0.88, 0.94)
        a, b = max(wave(t, 8), 0), max(wave(t, 8, 0.5), 0)
        end = bump(t, 0.90, 0.05)
        return dict(
            br=1.4 * breath(2 * t),
            head=3.2 * lilt(t, 2, -0.05),
            lean=2.0 * lilt(t, 2),
            hy=1.0 * ty * (a + b) - 1.4 * end,
            eyes=(max(blink(t, 0.485, w=0.03), 0.8 * end),) * 2,
            bones=[
                (210, 228, 15, 13, 210, 250, 0, 0, -5.0 * ty * a),
                (241, 232, 15, 13, 241, 252, 0, 0, -5.0 * ty * b),
                (216, 241, 56, 15, 216, 252, 0.8 * ty * (a - b), 0, 1.0 * ty * (a + b)),
            ],
        )

    def text(self, t, p, B, F, T, o):
        self.fig(F, p)
        tones = (MINT, WHITE, GOLD, WHITE)
        for k in range(4):
            u = (t * 1.0 + k / 4) % 1
            born = (-k / 4) % 1
            if 0.42 < born < 0.52:
                continue
            x = 78 - 46 * sm(u, 0, 0.6) + 9 * math.sin(u * 8 + 1.7 * k)
            y = 218 - 118 * u
            s = back(seg(u, 0, 0.12)) * (1 - sm(u, 0.80, 1)) * 0.95
            note(T, x, y, s, 0.28 * math.sin(u * 10 + k), pair=k % 2 == 0, col=tones[k])
        X, Y = self.at(186, 233, p)
        for k in range(3):
            u = (8 * t + k / 3) % 1
            star(T, X + 6 * k, Y - 7 - 9 * u, 4.2 * fade(u) * (1 if p["bones"][0][8] or p["bones"][1][8] else 0), k=0.4, ew=1.2)
        c = 0.5 + 0.5 * math.cos(TAU * 2 * t)
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sy=1 + 0.035 * c,
            tcol=MINT,
            ta=0.55 * sm(c, 0.3, 1),
            opt=o,
        )

    # 7. The nib writes one treble clef, then the notes jump out of it.
    def handwriting_act(self, t):
        wr = hold(t, 0.02, 0.08, 0.50, 0.56)
        tap = max(wave(t, 8), 0) * wr
        yes = bump(t, 0.60, 0.05) + 0.7 * bump(t, 0.70, 0.05)
        return dict(
            br=1.6 * breath(t),
            head=2.6 * lilt(t, 2) + 1.5 * yes,
            lean=1.6 * lilt(t, 2, 0.05),
            hy=2.4 * yes,
            look=(-1.2 * hold(t, 0.06, 0.12, 0.48, 0.54), 0.8 * wr),
            eyes=(max(blink(t, 0.34, w=0.028), 0.95 * hold(t, 0.57, 0.60, 0.78, 0.82)),) * 2,
            bones=[(250, 202, 20, 13, 270, 206, 0, 0, -2.6 * tap)],
        )

    def handwriting(self, t, p, B, F, T, o):
        self.fig(F, p)
        P = clef() * 0.98 + np.array([37, 200])
        hd = ease(seg(t, 0.04, 0.54))
        tl = ease(seg(t, 0.86, 0.99))
        u = np.linspace(0, 1, len(P))
        i = (u <= hd) & (u >= tl)
        if i.sum() > 3:
            q = P[i]
            hop = bump(t, 0.60, 0.06)
            q = q + np.array([0, -5 * hop])
            stroke(F, q, 9.0, PINE)
            stroke(F, q, 4.6, MINT)
            stroke(F, q + np.array([-0.7, -0.7]), 1.5, WHITE, 0.9)
            if 0.02 < hd < 1:
                star(T, *q[-1], 10, 1.0, rot=t * 12)
        for k, (dx, dy, c) in enumerate(((44, -48, 0.58), (52, 14, 0.62), (-20, -74, 0.66))):
            v = seg(t, c, c + 0.30)
            if 0 < v < 1:
                e = 1 - (1 - v) ** 2
                note(T, 37 + dx * (0.4 + 0.6 * e), 196 + dy * (0.4 + 0.6 * e) - 8 * math.sin(math.pi * v), 0.9 * back(seg(v, 0, 0.3)) * (1 - sm(v, 0.8, 1)), 0.25 * wave(v, 1.5, k / 3), pair=k == 1)
        wr = hold(t, 0.02, 0.08, 0.50, 0.56)
        self.sym.draw(F, 0, piv=self.r["hot"], rot=6 * wave(t, 6) * wr, shine=seg(t, 0.72, 0.92), opt=o)

    # 8. Cats adore him. He sneezes as soon as one comes close.
    def unavailable_act(self, t):
        no = hold(t, 0.12, 0.17, 0.40, 0.46)
        up = hold(t, 0.44, 0.58, 0.595, 0.615)
        choo = sm(t, 0.60, 0.625) * (1 - sm(t, 0.68, 0.86))
        shiver = hold(t, 0.48, 0.54, 0.59, 0.61) * wave(t, 28)
        return dict(
            br=1.2 * breath(t),
            head=6.0 * no * wave(t, 7) + 8.0 * up - 9.0 * choo + 1.0 * wave(t),
            hx=3.4 * no * wave(t, 7, 0.03) + 0.7 * shiver,
            hy=-3.0 * up + 5.0 * choo,
            lean=6.0 * up - 9.0 * choo,
            sq=0.032 * up - 0.055 * choo,
            gy=-3.0 * bump(t, 0.635, 0.03),
            wind=-10 * choo,
        )

    def unavailable(self, t, p, B, F, T, o):
        cx, cy = 33, 274
        s = back(seg(t, 0.02, 0.09)) * (1 - ease(seg(t, 0.635, 0.70)))
        if s > 0.03:
            gone = seg(t, 0.625, 0.70)
            sway = 0.05 * wave(t, 6) + 0.30 * bump(t, 0.625, 0.03)
            shut = 1.0 if 0.24 < t < 0.40 else 0.0
            cat(T, cx - 5 * gone, cy, 0.90 * s, sway * 0.6, 1.5 * wave(t, 4), shut, wave(t, 7) * 0.5)
        if 0.24 < t < 0.44:
            u = seg(t, 0.24, 0.44)
            heart(T, 30 + 5 * math.sin(6 * u), 206 - 26 * u, 0.85 * back(seg(u, 0, 0.25)) * (1 - sm(u, 0.75, 1)), 0.2 * math.sin(7 * u))
        self.fig(F, p)
        self.blush(F, p, ((214, 166), (258, 172)), 0.30 + 0.45 * hold(t, 0.44, 0.58, 0.80, 0.95), (17, 10))
        u = seg(t, 0.605, 0.80)
        if 0 < u < 1:
            x, y = self.at(214, 172, p)
            e = 1 - (1 - u) ** 3
            for dx, dy, r in ((-54, 22, 15), (-36, 50, 13), (-66, 64, 11), (-22, 76, 9)):
                puff(T, x - 6 + dx * e, y + dy * e, r * (0.5 + 0.7 * e) * (1 - sm(u, 0.55, 1)), 1.0)
            for k in range(3):
                v = 2.2 + 0.35 * k
                q = (x - 6 + (60 + 8 * k) * e * math.cos(v), y + 78 * e * math.sin(v) - 18 * u)
                plume(T, *q, 0.95 * (1 - sm(u, 0.75, 1)) * (0.5 + 0.5 * e), 2.6 + 3 * u + k)
        al = max(bump(t, 0.20, 0.06), bump(t, 0.34, 0.06), 1.2 * bump(t, 0.63, 0.08))
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1 + 0.10 * al,
            tcol=(0.96, 0.27, 0.33),
            ta=min(0.95 * al, 1),
            shine=seg(t, 0.78, 0.95),
            opt=o,
        )

    # Resize family: the arrows push outward and he rides the same beat.
    def push(self, F, T, t, o, n=2, am=6.0, phase=None):
        for i, q in enumerate(self.sym.parts):
            vx, vy = q["cx"] - self.r["hot"][0], q["cy"] - self.r["hot"][1]
            L = math.hypot(vx, vy)
            vx /= L
            vy /= L
            u = (n * t + (phase(vx, vy) if phase else 0)) % 1
            k = ease(seg(u, 0, 0.30)) * (1 - ease(seg(u, 0.42, 0.95)))
            d = am * (k - 0.80)
            x, y = q["cx"] - self.org[0] + vx * d, q["cy"] - self.org[1] + vy * d
            a = ease(seg(u, 0.02, 0.2)) * (1 - sm(u, 0.28, 0.6))
            for m, ln in ((-9, 13), (0, 19), (9, 13)):
                tl = 22 + 4 * (1 - a)
                P0 = np.array([x - vx * tl - vy * m, y - vy * tl + vx * m])
                P1 = P0 - np.array([vx, vy]) * ln * a
                g = np.linspace(0, 1, 10)[:, None]
                W = 3.0 * np.sin(np.pi * np.linspace(0.06, 0.94, 10))
                ribbon(T, P0 * (1 - g) + P1 * g, W, a, hi=False, ew=1.2)
            self.sym.draw(
                F,
                i,
                sx=1 + 0.07 * k,
                dx=vx * d,
                dy=vy * d,
                tcol=MINT,
                ta=0.75 * k,
                opt=1 + (o - 1) * 0.7,
            )

    # 9. Flat on his belly, kicking his feet.
    def vertical_act(self, t):
        a, b = wave(t, 2), wave(t, 2, 0.5)
        return dict(
            br=1.0 * breath(2 * t),
            head=4.0 * lilt(t, 1),
            hx=1.6 * lilt(t, 1),
            hy=0.9 * (0.5 - 0.5 * wave(t, 2, 0.25)),
            gy=-1.8 * (0.5 + 0.5 * wave(t, 2, -0.2)),
            eyes=(max(blink(t, 0.62, w=0.045), blink(t, 0.72, w=0.04)),) * 2,
            bones=[
                (320, 168, 34, 28, 304, 190, 4 + 15 * a, 0, 0),
                (326, 209, 27, 16, 302, 209, -3 + 8 * b, 0, 0),
            ],
        )

    def vertical(self, t, p, B, F, T, o):
        self.fig(F, p)
        for k in (0, 1):
            u = (t + 0.5 * k) % 1
            x, y = self.at(333, 142)
            s = back(seg(u, 0, 0.15)) * (1 - sm(u, 0.75, 1)) * 0.95
            note(T, x + 6 * math.sin(6 * u + k), y - 62 * u, s, 0.25 * math.sin(8 * u), pair=k == 1)
        self.push(F, T, t, o)

    # 10. A little parade with hands on hips.
    def horizontal_act(self, t):
        s = lilt(t, 1)
        st = abs(wave(t, 1))
        flat = (1 - st) ** 4
        return dict(
            br=0.8 * breath(2 * t),
            lean=6.5 * s,
            head=-3.6 * lilt(t, 1, -0.10),
            sq=0.012 * st - 0.030 * flat,
            gy=-3.0 * st,
            eyes=(max(blink(t, 0.27, w=0.03), 0),) * 2,
            bones=[
                (190, 256, 24, 26, 200, 232, 9 * max(s, 0), 0, -4.0 * max(s, 0)),
                (245, 256, 24, 26, 234, 232, 9 * min(s, 0), 0, 4.0 * min(s, 0)),
            ],
        )

    def horizontal(self, t, p, B, F, T, o):
        self.fig(F, p)
        self.blush(F, p, ((188, 148), (244, 156)), 0.30)
        for k in (0, 1):
            u = (t + 0.5 * k) % 1
            g = 1 if k else -1
            x = 144 + g * (70 + 58 * u)
            y = 236 - 20 * math.sin(math.pi * u) + 8 * u
            plume(T, x, y, 0.95 * fade(u), g * (0.4 + 1.4 * u) + (0 if k else math.pi))
        self.push(F, T, t, o)

    # 11. Back turned, humming to himself, but he is listening.
    def diagonal1_act(self, t):
        glance = hold(t, 0.52, 0.60, 0.80, 0.90)
        return dict(
            br=1.6 * breath(t),
            lean=3.6 * lilt(t, 2),
            head=4.0 * lilt(t, 2, -0.08) - 3.0 * glance,
            hy=1.0 * (0.5 - 0.5 * wave(t, 4, 0.25)),
            look=(-1.6 * glance, 0),
            eyes=(blink(t, 0.50, 0.95, w=0.028),),
            ripple=3.4,
            beat=2,
            bones=[(300, 226, 24, 20, 284, 229, 8 * wave(t, 4), 0, 0)],
        )

    def diagonal1(self, t, p, B, F, T, o):
        self.fig(F, p)
        for k in range(3):
            u = (t + k / 3) % 1
            if k < 2:
                x, y = 60 - 26 * u + 6 * math.sin(7 * u + k), 236 - 74 * u
            else:
                x, y = 259 + 4 * math.sin(7 * u), 128 - 70 * u
            s = back(seg(u, 0, 0.14)) * (1 - sm(u, 0.80, 1))
            note(T, x, y, (0.86 if k == 2 else 0.98) * s, 0.25 * math.sin(9 * u + k), pair=k == 0)
        self.push(F, T, t, o)

    # 12. A wink with a star on it.
    def diagonal2_act(self, t):
        w = hold(t, 0.42, 0.47, 0.62, 0.68)
        pop = bump(t, 0.47, 0.08)
        return dict(
            br=1.5 * breath(t),
            lean=2.4 * lilt(t, 1),
            head=3.4 * lilt(t, 1, -0.08) + 5.0 * w,
            hy=-2.6 * pop + 1.4 * bump(t, 0.40, 0.05),
            sq=0.024 * pop - 0.018 * bump(t, 0.39, 0.05),
            eyes=(max(0.12 * w, blink(t, 0.36, 0.88, w=0.028)),),
            bones=[
                (196, 246, 24, 30, 197, 212, 8 * wave(t, 2), 0, 0),
                (198, 167, 15, 13, 198, 180, 0, 0, -2.4 * max(wave(t, 4), 0) * (1 - w)),
            ],
        )

    def diagonal2(self, t, p, B, F, T, o):
        self.fig(F, p)
        self.blush(F, p, ((184, 158), (244, 152)), 0.28 + 0.3 * hold(t, 0.44, 0.50, 0.70, 0.85))
        x, y = self.at(247, 138, p)
        u = seg(t, 0.46, 0.84)
        if 0 < u < 1:
            e = 1 - (1 - u) ** 2.4
            gold = dict(col=GOLD, edge=(0.62, 0.36, 0.03))
            X, Y = x + 4 + 46 * e, y - 6 - 10 * math.sin(math.pi * u) + 22 * u * u
            fivestar(T, X, Y, 12.5 * back(seg(u, 0, 0.2)) * (1 - sm(u, 0.72, 1)), 3.5 * e)
            star(T, x + 26 * e, y + 17 * e, 7 * fade(u, 0.1, 0.5), 1.0, **gold)
            star(T, x + 30 * e, y - 26 * e, 6 * fade(u, 0.1, 0.5), 1.0, **gold)
        self.push(F, T, t, o)

    # 13. The wind carries him, cross legged and giggling.
    def move_act(self, t):
        giggle = hold(t, 0.10, 0.16, 0.36, 0.44) + hold(t, 0.60, 0.66, 0.86, 0.94)
        g = wave(t, 12)
        return dict(
            br=0.8 * breath(2 * t),
            zoom=0.90,
            gy=-9 + 3.2 * wave(t, 1),
            rot=4.2 * lilt(t, 1, 0.20),
            head=3.0 * lilt(t, 1, 0.10) + 0.8 * giggle * g,
            hy=1.5 * giggle * abs(g),
            sq=0.010 * giggle * g,
            wind=5 * wave(t, 2),
            bones=[(234, 177, 22, 14, 234, 172, 0, 0, 0, 1 + 0.10 * giggle * max(g, 0))],
        )

    def move(self, t, p, B, F, T, o):
        cx, cy = 145, 233 + 1.2 * wave(t)
        near = new()
        for h, w, rx in ((0, 7.0, 74), (0.5, 5.4, 62)):
            orbit(B, near, cx, cy, rx, 12, t * 2 + h, 0.36, w, 0.95)
        glow(B, cx, cy, 70, (0.55, 0.97, 0.88), 0.30)
        self.fig(F, p)
        over(F, near)
        self.blush(F, p, ((204, 172), (263, 170)), 0.35)
        for k in range(5):
            an = TAU * (t + k / 5)
            L = T if math.sin(an) > -0.05 else B
            x = cx + 92 * math.cos(an)
            y = cy - 26 + 16 * math.sin(an) - 16 * math.sin(2 * an + k)
            if k % 2:
                plume(L, x, y, 0.92, 0.5 * math.sin(an) + (math.pi if math.sin(an) > 0 else 0))
            else:
                petal(L, x, y, 0.95, an * 2 + k, math.cos(2 * an))
        self.push(F, T, t, o, n=1, am=6, phase=lambda x, y: -((math.atan2(y, x) / TAU + 0.25) % 1))

    # 14. One dandelion, one wish.
    def alternate_act(self, t):
        inn = hold(t, 0.20, 0.36, 0.40, 0.44)
        blow = sm(t, 0.40, 0.45) * (1 - sm(t, 0.62, 0.76))
        return dict(
            br=1.6 * breath(t) + 2.0 * inn,
            head=4.0 * inn - 6.5 * blow + 1.2 * wave(t),
            lean=3.0 * inn - 5.5 * blow,
            hy=-2.6 * inn + 2.8 * blow,
            sq=0.030 * inn - 0.018 * blow,
            wind=-3 * blow,
            bones=[
                (264, 202, 30, 18, 264, 214, 0, 0, -1.6 * inn),
                (267, 176, 20, 10, 267, 178, 0, -1.5 * blow, 0, 1 - 0.16 * blow),
            ],
        )

    def alternate(self, t, p, B, F, T, o):
        self.fig(F, p)
        self.blush(F, p, ((228, 178), (300, 172)), 0.28 + 0.25 * hold(t, 0.3, 0.45, 0.65, 0.8))
        foot = self.at(262, 214, p)
        blow = hold(t, 0.40, 0.45, 0.62, 0.76)
        top = self.at(222, 186, p)
        top = (top[0] - 5 * blow + 1.5 * wave(t, 2), top[1] + 1.0 * wave(t, 2, 0.2))
        grown = back(seg(t, 0.86, 0.97)) if t > 0.8 else 1.0
        full = 1 - seg(t, 0.44, 0.60) if t < 0.8 else 1.0
        if t < 0.80 or grown > 0.02:
            k = 1.0 if t < 0.80 else grown
            k *= 1 - sm(t, 0.74, 0.80) if t < 0.80 else 1.0
            q = (foot[0] + (top[0] - foot[0]) * k, foot[1] + (top[1] - foot[1]) * k)
            if k > 0.05:
                dandelion(F, foot, q, 15.5 * k, full)
                over(F, self.ch.cutout(p, [(255.5, 201, 11.5, 13, 0), (274.5, 201, 11.5, 13, 0)]))
        # seven seeds, each with its own way to travel
        paths = [(-96, -26), (-70, -62), (-104, 18), (-62, 40), (-90, 62), (-52, -16), (-74, 88)]
        for k, (dx, dy) in enumerate(paths):
            c = 0.44 + 0.022 * k
            u = seg(t, c, c + 0.40)
            if 0 < u < 1:
                e = 1 - (1 - u) ** 1.8
                x = top[0] - 4 + dx * e + 4 * math.sin(8 * u + k)
                y = top[1] - 4 + dy * e - 12 * u * u + 3 * math.sin(6 * u + 2 * k)
                s = back(seg(u, 0, 0.12)) * (1 - sm(u, 0.78, 1))
                fluff(T, x, y, 0.95 * s, -0.6 * (1 - u) + 0.30 * math.sin(7 * u + k))
        self.sym.draw(F, 0, piv=self.r["hot"], sx=1 + 0.05 * bump(t, 0.48, 0.1), rot=-3 * wave(t, 3) * bump(t, 0.50, 0.16), shine=seg(t, 0.80, 0.97), opt=o)

    # 15. Poke, poke. "Ehe."
    def link_act(self, t):
        b = abs(wave(t, 1))
        flat = (1 - b) ** 4
        s = lilt(t, 1)
        poke = max(wave(t, 4, -0.1), 0) ** 1.5
        wink = hold(t, 0.30, 0.34, 0.46, 0.50)
        return dict(
            head=5.0 * lilt(t, 1, -0.07),
            lean=3.2 * s,
            sq=0.020 * b - 0.036 * flat,
            zoom=0.91,
            gy=-5.5 * b,
            eyes=(max(blink(t, 0.80, w=0.03), 0.0), max(wink, blink(t, 0.80, w=0.03))),
            bones=[
                (221, 186, 23, 22, 212, 200, 0, 3.2 * poke, -0.8 * poke),
                (307, 186, 23, 22, 318, 200, 0, -3.2 * poke, -0.8 * poke),
                (266, 171, 17, 13, 266, 164, 3 * wave(t, 4), 0, 0.8 * poke, 1 + 0.06 * poke),
            ],
        )

    def link(self, t, p, B, F, T, o):
        self.fig(F, p)
        poke = max(wave(t, 4, -0.1), 0) ** 1.5
        self.blush(F, p, ((233, 172), (298, 171)), 0.40 + 0.25 * poke, (16, 10))
        s = back(seg(t, 0.06, 0.16)) * (1 - sm(t, 0.80, 0.90))
        if s > 0.03:
            hop = [5 * max(math.sin(TAU * (2 * t - 0.09 * k)), 0) for k in range(3)]
            ehe(T, 37, 152, 0.93 * s, -0.16 + 0.05 * wave(t, 2), hop)
        x, y = self.at(306, 150, p)
        u = seg(t, 0.32, 0.62)
        if 0 < u < 1:
            fivestar(T, x + 26 * (1 - (1 - u) ** 2), y - 10 - 12 * u, 9.5 * back(seg(u, 0, 0.2)) * (1 - sm(u, 0.65, 1)), 2.6 * u)
        ck = max(bump(t, 0.10, 0.055), bump(t, 0.24, 0.055))
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1 - 0.12 * ck,
            tcol=MINT,
            ta=0.9 * ck,
            shine=seg(t, 0.40, 0.60),
            opt=o,
        )

    # 16. The wind picks up his lyre and plays along. He peeks to see if you like it.
    PLUCKS = (0.06, 0.14, 0.22, 0.30, 0.34, 0.42, 0.50)

    def extra_act(self, t):
        g = hold(t, 0.04, 0.20, 0.72, 0.92)
        peek = hold(t, 0.58, 0.62, 0.78, 0.81)
        beat = max(wave(t, 5, -0.10), 0) ** 1.3
        return dict(
            br=1.6 * breath(2 * t),
            lean=(3.0 + 2.0 * g) * lilt(t, 2.0),
            head=(3.6 + 2.0 * g) * lilt(t, 2.0, -0.07) + 4.0 * peek,
            hy=1.3 * (0.5 - 0.5 * wave(t, 5, 0.25)) - 1.5 * bump(t, 0.61, 0.04),
            eyes=(1.0, 1.0 - peek),
            wind=(5 + 5 * wave(t, 4)) * g,
            shine=0.75 * g * (0.55 + 0.45 * wave(t, 5)),
            sq=0.016 * bump(t, 0.61, 0.05),
            bones=[(273, 244, 27, 21, 246, 232, -11 * beat, 0, 0)],
        )

    def extra(self, t, p, B, F, T, o):
        g = hold(t, 0.02, 0.12, 0.84, 0.97)
        s = back(seg(t, 0.02, 0.12)) * (1 - ease(seg(t, 0.86, 0.96)))
        x, y = 44, 192 - 5 * wave(t, 2)
        glow(B, 158, 160, 110, (0.55, 0.97, 0.88), 0.34 * g)
        for k, (cy, rx, w) in enumerate(((246, 74, 7.6), (205, 90, 6.6))):
            orbit(B, T, 160, cy, rx, 18, 2 * t + 0.45 * k, 0.36, w * g, min(1, 1.6 * g), tilt=-0.08 + 0.12 * k)
        for c in self.PLUCKS:  # every pluck sends out a ring, like the one in the game
            u = seg(t, c, c + 0.13)
            if 0 < u < 1:
                r = 21 + 18 * (1 - (1 - u) ** 2)
                v = np.linspace(-0.9, 0.9, 30)
                for side in (0, math.pi):
                    P = np.c_[x + r * np.cos(v + side) * 0.95, y + r * np.sin(v + side)]
                    ribbon(B if side == 0 else T, P, 4.4 * np.sin(np.pi * np.linspace(0.05, 0.95, 30)) * (1 - u), 1 - u * u, hi=False)
        self.fig(F, p)
        if s > 0.03:
            hum = []
            for i in range(5):
                v = 0.0
                for j, c in enumerate(self.PLUCKS):
                    if (j * 2) % 5 == i or (j * 2 + 1) % 5 == i:
                        d = t - c
                        if 0 <= d < 0.2:
                            v += 3.4 * math.exp(-d * 18) * math.sin(TAU * d * 24)
                hum.append(v)
            lyre(T, x, y, 0.90 * s, 0.10 * wave(t, 2, 0.1) - 0.06, hum, g)
        for k, c in enumerate((0.08, 0.24, 0.40, 0.52)):
            u = seg(t, c, c + 0.36)
            if 0 < u < 1:
                X = 38 + 11 * math.sin(3 * u + 1.6 * k)
                note(T, X, 152 - 58 * u, 0.86 * back(seg(u, 0, 0.15)) * (1 - sm(u, 0.7, 1)), 0.25 * math.sin(9 * u), pair=k % 2 == 1, col=(WHITE, MINT)[k % 2])
        X, Y = self.at(283, 152, p)
        star(T, X + 26, Y - 20, 12 * bump(t, 0.65, 0.07), 1.0, rot=0.8 * wrap(t - 0.65))
        star(T, X + 38, Y - 6, 6.5 * bump(t, 0.69, 0.06), 1.0)
        if t > 0.80:
            u = seg(t, 0.84, 0.99)
            for k in range(4):
                v = TAU * k / 4 + 0.6
                cecilia(T, x + 30 * u * math.cos(v), y + 30 * u * math.sin(v), 0.34 * fade(u, 0.1, 0.5), 2 * u)
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1 + 0.06 * bump(t, 0.61, 0.08),
            tcol=MINT,
            ta=0.80 * g * (0.7 + 0.3 * wave(t, 5)),
            shine=seg(t, 0.58, 0.76),
            opt=o,
        )
