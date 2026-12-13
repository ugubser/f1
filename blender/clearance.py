"""Lateral clearance along the lap, measured from the driving line."""


def constrained(divider, length, index, signed):
    """Mirror the replay's pit divider limit when aiming or checking a camera."""
    if not divider or not 0 <= index < length:
        return signed
    side = divider[1]
    j = (index - int(divider[0])) % length
    if side * signed <= 0 or j + 2 >= len(divider):
        return signed
    return side * min(abs(signed), divider[j + 2])
