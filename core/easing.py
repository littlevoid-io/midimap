from __future__ import annotations

import math
from collections.abc import Callable

Curve = Callable[[float], float]

BACK = 1.70158
ELASTIC_PERIOD = 5 * math.pi
BOUNCE = 7.5625


def power(exponent: int) -> dict[str, Curve]:
    """Quadratic .. Quintic: In, Out, InOut mirror each other."""
    return {
        "In": lambda t: t**exponent,
        "Out": lambda t: 1 - (1 - t) ** exponent,
        "InOut": lambda t: 0.5 * (2 * t) ** exponent if t < 0.5 else 1 - 0.5 * (2 - 2 * t) ** exponent,
    }


BOUNCE_STEPS = ((1 / 2.75, 0, 0), (2 / 2.75, 1.5 / 2.75, 0.75), (2.5 / 2.75, 2.25 / 2.75, 0.9375), (math.inf, 2.625 / 2.75, 0.984375))


def bounceOut(t: float) -> float:
    _, center, offset = next(step for step in BOUNCE_STEPS if t < step[0])
    return BOUNCE * (t - center) ** 2 + offset


def elasticIn(t: float) -> float:
    return t if t in (0, 1) else -(2 ** (10 * (t - 1))) * math.sin((t - 1.1) * ELASTIC_PERIOD)


def elasticOut(t: float) -> float:
    return t if t in (0, 1) else 2 ** (-10 * t) * math.sin((t - 0.1) * ELASTIC_PERIOD) + 1


def elasticInOut(t: float) -> float:
    if t in (0, 1):
        return t
    t *= 2
    wave = math.sin((t - 1.1) * ELASTIC_PERIOD)
    return -0.5 * 2 ** (10 * (t - 1)) * wave if t < 1 else 0.5 * 2 ** (-10 * (t - 1)) * wave + 1


def backInOut(t: float) -> float:
    s = BACK * 1.525
    t *= 2
    return 0.5 * t * t * ((s + 1) * t - s) if t < 1 else 0.5 * ((t - 2) ** 2 * ((s + 1) * (t - 2) + s) + 2)


FAMILIES: dict[str, dict[str, Curve]] = {
    "Quadratic": power(2),
    "Cubic": power(3),
    "Quartic": power(4),
    "Quintic": power(5),
    "Sinusoidal": {
        "In": lambda t: 1 - math.sin((1 - t) * math.pi / 2),
        "Out": lambda t: math.sin(t * math.pi / 2),
        "InOut": lambda t: 0.5 * (1 - math.sin(math.pi * (0.5 - t))),
    },
    "Exponential": {
        "In": lambda t: 0.0 if t == 0 else 1024 ** (t - 1),
        "Out": lambda t: 1.0 if t == 1 else 1 - 2 ** (-10 * t),
        "InOut": lambda t: t if t in (0, 1) else 0.5 * 1024 ** (2 * t - 1) if t < 0.5 else 0.5 * (2 - 2 ** (-10 * (2 * t - 1))),
    },
    "Circular": {
        "In": lambda t: 1 - math.sqrt(1 - t * t),
        "Out": lambda t: math.sqrt(1 - (t - 1) ** 2),
        "InOut": lambda t: 0.5 * (1 - math.sqrt(1 - (2 * t) ** 2)) if t < 0.5 else 0.5 * (math.sqrt(1 - (2 * t - 2) ** 2) + 1),
    },
    "Elastic": {"In": elasticIn, "Out": elasticOut, "InOut": elasticInOut},
    "Back": {
        "In": lambda t: 1.0 if t == 1 else t * t * ((BACK + 1) * t - BACK),
        "Out": lambda t: 0.0 if t == 0 else (t - 1) ** 2 * ((BACK + 1) * (t - 1) + BACK) + 1,
        "InOut": backInOut,
    },
    "Bounce": {
        "In": lambda t: 1 - bounceOut(1 - t),
        "Out": bounceOut,
        "InOut": lambda t: (1 - bounceOut(1 - 2 * t)) * 0.5 if t < 0.5 else bounceOut(2 * t - 1) * 0.5 + 0.5,
    },
}


def outIn(curves: dict[str, Curve]) -> Curve:
    """`Out` over the first half, `In` over the second: fast at both ends, slow through the middle (0.5 at 0.5)."""
    out, into = curves["Out"], curves["In"]
    return lambda t: 0.5 * out(2 * t) if t < 0.5 else 0.5 + 0.5 * into(2 * t - 1)


# Penner easings by tween.js name `<Family>.<In|Out|InOut>`, and `<Family>.OutIn` (the inverse of `InOut`); linear once,
# as `Linear.None`. Back and Elastic overshoot.
EASINGS: dict[str, Curve] = {"Linear.None": lambda t: t}
EASINGS.update({f"{family}.{kind}": curve for family, curves in FAMILIES.items() for kind, curve in curves.items()})
EASINGS.update({f"{family}.OutIn": outIn(curves) for family, curves in FAMILIES.items()})
