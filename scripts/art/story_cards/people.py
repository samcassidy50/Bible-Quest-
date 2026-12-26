"""
The people on the story cards. Each one looks the same on every card: take colours from CAST, and
add a person here before drawing them for the first time. God is never in this list: He is shown
only as light.
"""

from __future__ import annotations

import numpy as np

from .glass import GH, GW, Win, X, Y, blob, ell

# skin: face; shade: neck; hair (and beard, when they have one); robe: main colours.
CAST: dict[str, dict] = {
    'adam': dict(skin='b9774a', shade='a9683f', hair=['3a2418', '4a2f1f'], beard=['3a2418'], robe=['a9683f']),
    'eve': dict(skin='c98757', shade='b97749', hair=['5a3320', '6b3f26'], long=True, robe=['b97749']),
    'noah': dict(skin='c98757', shade='b97749', hair=['f4f1ea', 'dfe3ee'], beard=['ffffff', 'eef0f4'], robe=['2b6fc2', '3d8ad6']),
    # The robe of many colours is his until his brothers take it (Genesis 37:23).
    'joseph': dict(skin='c98757', shade='b97749', hair=['3a2418', '4a2f1f', '5a3320'], robe=['d8342e', 'f7b733', '2b6fc2', '3f9b4a', '8a48b0', 'f58a1f']),
}


def eyes(w: Win, cx: float, cy: float, gap: float = 4.5) -> None:
    for s in (-1, 1):
        ex = int(cx + s * gap)
        w.dot((X >= ex - 1) & (X <= ex) & (Y >= cy - 3) & (Y <= cy - 1), '2a1a16')
        w.dot((X == ex - 1) & (Y == int(cy - 3)), 'ffffff')


def mouth(w: Win, cx: float, y: float, mood: str = 'smile', col: str = 'a3392f') -> None:
    """mood: smile, sad or flat."""
    c, y = int(cx), int(y)
    m = (Y == y) & (abs(X - c) <= 2)
    if mood != 'flat':
        m |= (Y == y + (-1 if mood == 'smile' else 1)) & (abs(X - c) == 3)
    w.dot(m, col)


def head(w: Win, cx: float, cy: float, who: str, mood: str = 'smile') -> None:
    """A head about 26 wide and 32 high, facing us, with its neck. Paint the clothes first."""
    p = CAST[who]
    locks = (X - cx + 90) // 9
    long, beard = p.get('long'), p.get('beard')
    if long:
        w.add(blob((cx - 15, cy - 4), (cx, cy - 19), (cx + 15, cy - 4), (cx + 17, cy + 18), (cx + 12, cy + 34), (cx - 12, cy + 34), (cx - 17, cy + 18)), p['hair'], locks)
    w.add(blob((cx - 5, cy + 9), (cx + 5, cy + 9), (cx + 6, cy + 20), (cx, cy + 23), (cx - 6, cy + 20)), p['shade'])
    w.add(ell(cx, cy, 11.5, 13.5), p['skin'], var=0.02)
    if beard:
        w.add(blob((cx - 12, cy + 2), (cx - 11, cy + 12), (cx, cy + 18), (cx + 11, cy + 12), (cx + 12, cy + 2), (cx + 6, cy + 6), (cx - 6, cy + 6)), beard, (X - cx + 60) // 12)
    if long:
        w.add(blob((cx - 13, cy + 3), (cx - 12, cy - 11), (cx, cy - 17), (cx + 12, cy - 11), (cx + 13, cy + 3), (cx + 7, cy - 7), (cx - 3, cy - 9)), p['hair'], locks)
    else:
        w.add(blob((cx - 14, cy), (cx - 15, cy - 11), (cx - 9, cy - 17), (cx - 1, cy - 20), (cx + 8, cy - 18), (cx + 15, cy - 11), (cx + 14, cy), (cx + 9, cy - 7), (cx + 2, cy - 9), (cx - 6, cy - 8)), p['hair'], locks)
    eyes(w, cx, cy + (0 if beard or long else 1))
    dark = beard and sum(int(beard[0][i : i + 2], 16) for i in (0, 2, 4)) < 300
    mouth(w, cx, cy + (9 if beard else 7), mood, 'f0c2a0' if dark else 'a3392f')


def coat(w: Win, m: np.ndarray, who: str = 'joseph', band: int = 9, start: int = 0, along=None) -> None:
    """Joseph's robe of many colours: one jewel colour to each band."""
    d = along if along is not None else Y + (X - 52) ** 2 // 90
    w.add(m, CAST[who]['robe'], d.astype(int) // band, var=0.05, pick=lambda c: c + start)


__all__ = ['CAST', 'eyes', 'mouth', 'head', 'coat', 'GW', 'GH']
