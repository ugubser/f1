"""Monza · the 2024 Italian Grand Prix in the Royal Park."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import studio as s
import sopraelevata
import palazzina
import tribune
import parco
import architecture
from clearance import runoff_index
from events import Venue
from trackside import interpolate

if s.key != "Monza":
    raise ValueError("Expected the Italian Grand Prix")

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
GRAVEL = {int(d): m["gravel"] for d, m in s.data["margins"].items()}
CORNERS = [
    "T01   Prima Variante",
    "T02   Rettifilo",
    "T03   Biassono",
    "T04   Roggia",
    "T05   Seconda Variante",
    "T06   Lesmo 1",
    "T07   Lesmo 2",
    "T08   Ascari entry",
    "T09   Ascari",
    "T10   Ascari exit",
    "T11   Alboreto",
]

# Widths and sealed shoulders in metres. The banks of the old oval are
# physically separate. The GP course passes below them at station 3538.
# fmt: off
WIDTH = {
    0:14.5, 204:14.8, 404:14.1, 634:13.97, 786:14.2, 853:14.36, 880:13.71,
    903:13.56, 927:14.07, 966:13.35, 1018:12.23, 1298:12.27, 1415:12.56,
    1677:12.44, 1824:12.19, 2011:13.12, 2088:13.58, 2129:12.18, 2151:13.22,
    2256:12.38, 2420:12.95, 2492:12.2, 2577:12.48, 2694:12.1, 2811:12.17,
    2860:12.38, 3041:12.25, 3424:12.1, 3625:12.1, 3791:13.07, 3890:13.33,
    3922:13.15, 3990:12.29, 4093:12.7, 4171:12.61, 4240:12.26, 4428:12.31,
    4756:12.7, 4923:12.83, 5084:13.06, 5152:13.78, 5196:12.93, 5324:13.37,
    5426:14.42, 5559:14.68, 5611:14.21, 5672:14.11,
}
KERBS = [
    (867,902,1,1.38), (916,954,-1,1.42), (934,1033,1,1.83),
    (1217,1293,1,0.87), (1311,1457,1,1.1), (1544,1671,1,0.87),
    (1993,2063,1,1.2), (2071,2108,-1,1.48), (2122,2153,1,1.41),
    (2144,2237,-1,1.81), (2428,2478,-1,1.25), (2478,2538,1,1.28),
    (2528,2638,-1,1.74), (2736,2800,-1,1.13), (2802,2848,1,1.19),
    (2841,2974,-1,1.76), (3776,3873,1,1.37), (3873,3927,-1,1.62),
    (3956,4007,1,1.35), (3985,4038,-1,1.22), (4058,4119,-1,1.15),
    (4077,4198,1,1.53), (5030,5133,-1,1.32), (5133,5220,1,1.32),
    (5340,5473,-1,1.87),
]
PAVED = {
    -1: {0:3.4, 100:1.53, 267:1.04, 346:0, 813:0, 841:1.62, 1082:0, 1253:0,
         1298:1.8, 1749:1.64, 1892:0, 2024:0, 2060:2.73, 2095:5.31, 2157:3.17,
         2220:1.93, 2282:0, 2401:0, 2472:2.1, 2574:2.29, 2659:0, 2733:0, 2803:1.58,
         2875:1.83, 2982:1.33, 3010:0, 3811:0, 3874:2.51, 3926:5.74, 3971:2.6,
         4055:1.18, 4078:4.12, 4112:1.74, 4153:0, 4946:0, 5034:1.86, 5099:5.28,
         5132:10.33, 5167:14.37, 5218:11.85, 5304:8.47, 5406:5.83, 5491:4.07, 5641:2.8},
    1: {0:16, 315:16, 620:1.4, 661:0, 800:0, 846:4.5, 876:11.64, 910:5.25,
        961:2.2, 1031:1.6, 1102:0, 2010:0, 2067:11.37, 2095:30.86, 2110:24.19,
        2135:6.18, 2164:2.8, 2202:0, 3816:0, 3866:3.15, 3898:5.57, 3935:2.62,
        4021:1.37, 4099:2.83, 4170:1.65, 4228:0, 5451:0, 5616:15},
}
BOARDS = [
    (384, "tyre", "tyre"), (572, "tyre", None), (856, "tyre", "tyre"),
    (880,"tyre","event"), (952,"event","strip"), (1152,"exchange","exchange"),
    (1256,None,None), (1424,None,"air"), (1532,"energy",None), (1684,"energy","energy"),
    (1836,"energy",None), (1976,"energy","energy"), (2096,"energy","event"),
    (2228,"circuit","circuit"), (2352,"circuit","zero"), (2476,"event","sales"),
    (2552,"computer","event"), (2672,"computer","sales"), (2856,"computer","event"),
    (3012,"work","work"), (3132,"work",None), (3280,None,"consulting"),
    (3856,None,None), (3980,"sea","sea"), (4196,None,"sea"),
    (4376,None,None), (4548,"circuit",None), (4784,None,"circuit"), (5116,None,None),
    (5320,"event","event"), (5432,"tyre","consulting"), (5588,"bridge","consulting"), (5680,"event","air"),
    (5761,"tyre","air"),
]
# fmt: on


def boards(k, side):
    for end, left, right in BOARDS:
        if k < end:
            return left if side < 0 else right


def paddock(r):
    # Use the same divider for the concrete wall and the optional 3D
    # estimate. It changes offset gradually across the timing line.
    wall = interpolate(
        {
            5632: 8.53,
            5701: 8.79,
            0: 9.28,
            91: 10.14,
            176: 10.37,
            242: 10.84,
            293: 11.56,
            324: 11.48,
            353: 10.68,
            379: 9.11,
            403: 18.83,
        },
        s.N,
    )
    span = [*range(5632, s.N), *range(380)]
    for k in span:
        r.wall[1][k] = wall[k]
    s.scene["divider"] = [5632.0, 1.0, *[wall[k] - 1.32 for k in span]]
    lane = track.service_lane(r, 178, 573, 3.14, depth=10.2, taper=30, grade=(152, 660), markings=(64, 811))
    track.branches(r, lane, [(5480, 5632, 0, 152), (379, 661, 660, 943)], "Pit lane · split and rejoin")

    def foot(k):
        j = k - 5480
        return [r.roadside(k, 1, 0.23, -0.066), lane(j, -2.81, -0.028)]

    for k in range(5632, s.N + 379):
        s.poly(foot(k) + foot(k + 1)[::-1], r.pavement)
    s.flush("Pit wall · foot strip")
    for j in range(207, 553):
        for a, b, color in [
            (-3.12, -2.19, r.green),
            (-2.19, -2.03, s.white),
            (2.74, 4.16, r.apron),
            (4.16, 4.31, s.white),
        ]:
            s.poly(
                [lane(j, a, 0.011), lane(j, b, 0.011), lane(j + 1, b, 0.011), lane(j + 1, a, 0.011)], color
            )
        if j % 3 == 0:
            s.poly(
                [
                    lane(j, 2.74, 0.017),
                    lane(j, 4.16, 0.017),
                    lane(j + 1, 4.16, 0.017),
                    lane(j + 1, 2.74, 0.017),
                ],
                s.white,
            )
    s.flush("Box hatching")
    return lane


def rettifilo(r):
    """The escape lane runs almost straight through the first chicane.

    Clip it against each section of the asymmetric verge instead of bending
    the bypass around the chicane. Its rubber blocks alternate left/right.
    """
    road = r.pavement
    navy = s.mat("Painted gravel", "142b4a", grain=9)
    olive = s.mat("Turf · old straight", "8a8939", grain=6)
    mint = s.mat("Runoff paint", "4dc983", grain=7)

    def row(i):
        a = r.at(i, -r.limit(i, -1), -0.009)
        b = r.roadside(i, -1, 0.22, -0.077)
        left = 47.12

        def cross(p):
            return p.x - 0.078 * (p.y - 612.1)

        def clip(x):
            lo, hi = cross(b), cross(a)
            if hi <= lo:
                return a
            return a.lerp(b, min(1, max(0, (hi - x) / (hi - lo))))

        return a, clip(left + 10.94), clip(left), b

    for k in range(839, 1082):
        a, b = row(k), row(k + 1)
        middle = road if k < 944 else olive if k < 984 else navy if k < 1023 else r.grass
        for j, m in enumerate((middle, road, road if 885 <= k < 931 else r.grass)):
            if a[j] != a[j + 1] or b[j] != b[j + 1]:
                s.poly([a[j], b[j], b[j + 1], a[j + 1]], m)
    s.flush("Rettifilo · separate escape route")["exposed_surface"] = True
    u = s.unit(s.pt(0.078, -1))
    for j, i in enumerate((966, 987, 1009, 1031)):
        a, b = row(i)[1:3]
        for col in range(4):
            t = 0.085 + col * 0.103
            p = a.lerp(b, t if j % 2 else 1 - t)
            s.box(p + s.Z * 0.342, 1.03, 0.78, 0.712, s.black, s.left(u))
            s.box(p + s.Z * 0.691, 1.04, 0.794, 0.062, s.white, s.left(u))
            s.box(p - u * 0.395 + s.Z * 0.308, 0.87, 0.017, 0.117, s.red, s.left(u))
    track.stripes(r, -1, [(850, 0), (870, 2.2), (889, 6.27), (902, 4.9), (932, 3.72), (956, 0)], [mint])
    track.stripes(r, 1, [(822, 0), (853, 5.3), (866, 8.47), (894, 10.21), (903, 0)], [s.black])
    track.stripes(r, 1, [(862, 0), (877, 2.93), (897, 1.72), (902, 0)], [mint])
    for k in range(845, 866):

        def paint(i):
            return [r.at(i, r.limit(i, 1) + edge, 0.031) for edge in (0.18, 4.47)]

        a, b = paint(k), paint(k + 1)
        r.graphics.quad([b[0], a[0], a[1], b[1]], "bridge", (865 - k) / 21, (866 - k) / 21)
    s.flush("Rettifilo · paint and escape blocks")


def surface(r):
    s.group("02   /   Gran Premio d’Italia")
    lane = paddock(r)
    track.shoulders(
        r,
        PAVED,
        GRAVEL,
        lambda i, side: 839 <= i < 1082 if side < 0 else 379 <= i < 661 or 5480 <= i < 5632,
    )
    rettifilo(r)
    track.stripes(r, 1, [(2041, 0), (2074, 3.8), (2088, 8.42), (2102, 10.6), (2136, 0)], [r.apron])
    track.stripes(r, -1, [(3864, 0), (3899, 5.17), (3940, 5.28), (3968, 0)], [r.apron])
    track.stripes(
        r, -1, [(5010, 0), (5092, 2.52), (5120, 3.24), (5167, 2.9), (5231, 1.59), (5253, 0)], [r.apron]
    )
    track.stripes(r, -1, [(5377, 0), (5434, 4.02), (5476, 3.3), (5578, 1.39), (84 + s.N, 0)], [r.apron])
    s.flush("Verde · escape zones")
    r.kerbs(KERBS, (s.red, s.white, r.green, s.white))
    r.marking(0, s.N, lambda i: -r.limit(i, -1) + 0.091, 0.17)
    for a, b in ((0, 422), (622, 5480), (5598, s.N)):
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.091, 0.17)
    for a, b in ((422, 622), (5480, 5598)):
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.091, 0.17, period=5, paint=2)
    r.grid(269, 20)
    r.walls(
        lambda i, d: d > 0 and (379 <= i < 403 or 5616 <= i < 5632),
        boards,
        lambda i, d: (d < 0 or 403 <= i < 5616) and not 3525 <= i < 3552,
    )
    track.distance_boards(
        r,
        [
            (870, -1, [150, 100, 50]),
            (2082, 1, [150, 100, 50]),
            (2487, -1, [100, 50]),
            (2807, -1, [100, 50]),
            (3881, 1, [150, 100, 50]),
            (5148, -1, [150, 100, 50]),
        ],
    )
    r.signs([(3249, 1, "zone"), (4394, 1, "zone")])
    track.facing_rail(
        r,
        [
            (418, 572, 1),
            (1160, 1394, -1),
            (1148, 1256, 1),
            (1424, 1532, 1),
            (1684, 1836, 1),
            (3132, 3856, -1),
            (3280, 3856, 1),
            (3980, 4376, -1),
            (4200, 4548, 1),
            (4548, 5116, -1),
            (4784, 5116, 1),
        ],
        s.steel,
    )
    return lane


def finish():
    s.finish(
        [
            ("Rettifilo", s.at(5759, -1.5, 4.8), s.at(123, 2.2, 6.43), 28),
            ("Prima Variante", s.pt(72, -759, 60), s.pt(76, -603, 9), 42),
            ("Lesmo", s.pt(1342, -1470, 182), s.pt(1163, -1295, 10), 33),
            ("Serraglio", s.pt(681, -632, 42), s.pt(623, -646, 9), 32),
            ("Parabolica", s.pt(200, 924, 164), s.pt(49, 742, 0), 32),
            ("Parco di Monza", s.pt(1921, 2540, 1920), s.pt(570, -331, 5), 37),
        ],
        list(zip(s.data["turns"], CORNERS, strict=True)),
        s.native_dir,
        sun_position=s.pt(-310, 340, 568),
        notes="MONZA.md",
    )


track.start_survey("monza", service=(246, 475))
floor = track.landscape(WALL)
road = track.Autodrome(WIDTH, WALL, floor, "monza")
road.grass.diffuse_color = s.rgb("707d38")
road.sand.diffuse_color = s.rgb("d6c69f")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
sopraelevata.build(venue)
staff = palazzina.build(venue)
tribune.spectators(venue)
tribune.wedges(venue, lane)
palazzina.hospitality(venue, staff)
palazzina.helipad(venue)
tribune.walkways(venue)
tribune.crews(venue, staff)
s.group("08   /   Cascine e paesi della Brianza")
architecture.city(venue, omit=(34404652, 193647797, 193647800, 194458105, 219396377, 194458106))
parco.build(venue)
road.graphics.flush()
finish()
