"""The prototype's keyframe curves (Main.dc.html `@keyframes`), as plain functions of the loop phase u in 0..1.

Pure Python, no Qt. A tile loops about 2.6 s (grading 1.3 times longer); the small preview plays each stage once.
"""
from __future__ import annotations

REST = 0.45                       # a tile at rest shows this phase (the prototype's -45 % animation delay)
LOOP_SECONDS = 2.6
GRADING_FACTOR = 1.3


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


def ease(t: float) -> float:
    t = clamp(t)
    return t * t * (3 - 2 * t)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def wipe_p(u: float) -> float:
    """cw / mw / lw: holds to 15 %, travels to 70 %, holds."""
    return ease((u - 0.15) / 0.55)


def line_on(u: float) -> bool:
    """lw fades the edge line out between 70 % and 85 %."""
    return u < 0.78


def flash(u: float) -> float:
    """fl: 0 to 20 %, rises to 30 %, full to 70 %, falls to 0 at 100 %."""
    if u < 0.2:
        return 0.0
    if u < 0.3:
        return (u - 0.2) / 0.1
    if u <= 0.7:
        return 1.0
    return 1.0 - (u - 0.7) / 0.3


def teaser(u: float) -> float:
    """ts: the comp shows for the first 45 % and is gone after 48 %."""
    return 1.0 if u < 0.45 else (0.0 if u > 0.48 else 1 - (u - 0.45) / 0.03)


def morph(u: float) -> float:
    """mo: 0 to 20 %, fades in to 80 %."""
    return ease((u - 0.2) / 0.6)


def flicker(t_seconds: float) -> bool:
    """fk: the 'after' picture shows in the second half of every 0.22 s."""
    return (t_seconds % 0.22) / 0.22 >= 0.5


def steps3(u: float) -> float:
    """st: steps(3, end), 0 / 1/3 / 2/3 of the way (the little progress bar of the Style pictures)."""
    return min(2, int(u * 3)) / 3 * 1.0


_SWING = [(0.0, 0.5), (0.08, 0.5), (0.30, 0.88), (0.60, 0.12), (0.78, 0.5), (0.92, 0.0), (1.0, 0.0)]


def swing(u: float) -> float:
    """sw / dv: where the before | after divider is (0..1 across); the comp shows to the right of it."""
    for (u0, a), (u1, b) in zip(_SWING, _SWING[1:]):
        if u <= u1:
            return lerp(a, b, ease((u - u0) / (u1 - u0))) if u1 > u0 else b
    return 0.0


def swing_line_opacity(u: float) -> float:
    return 1.0 if u < 0.92 else clamp(1 - (u - 0.92) / 0.08)
