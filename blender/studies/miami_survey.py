"""Pit divider clearance at the Turn 19 pinch in the Miami race survey."""


def taper(edge, wall):
    # The wall is the median here. At its narrowest the pit centre is
    # only 9.8 m to the right of the lap. Taper the track-side border
    # instead of moving either surveyed centreline.
    for i in range(5205, 5278):
        weight = min(1, (i - 5205) / 22, (5278 - i) / 30)
        edge[1][i] += (6.28 - edge[1][i]) * weight
        wall[1][i] += (7.18 - wall[1][i]) * weight


# Centres of the 2024 door groups in pit stations, in the order of travel
# (Red Bull, Mercedes, Ferrari, McLaren through Haas). The fixes are within
# two stations of their team-mates. The last group needs the eastern canopy.
GARAGES = (278, 301, 322, 345, 366, 389, 411, 434, 456, 477)
LIMITER = (136, 520)
