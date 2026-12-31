"""gen-005 Made in God’s Image, option A"""

from ..glass import *
from ..people import *

IDEA = 'The first man and woman, side by side in the light from above.'
STATUS = 'option'  # not chosen; kept in case the user wants it


def scene() -> Win:
    w = Win((52, 18, 105))
    w.add(arch(), ['ffe27a', 'fbc64a', 'fff0b0', '9fdcee'], rays(52, 12, 26, (34, 62)), pick=lambda c: (c % 1000) + c//1000)
    w.add(ell(52, 12, 13, 13), ['fffdf0', 'fff6c8'], rays(52, 12, 8))
    w.add(under((-4, 96), (24, 88), (52, 94), (80, 88), (108, 96)), ['86c74a', '6db442', 'a3d656'], shards(40, 17))
    for who, cx, cy in (('adam', 30, 68), ('eve', 74, 70)):
        # Shoulders; the garden hides the rest.
        w.add(blob((cx - 20, cy + 42), (cx - 18, cy + 24), (cx - 6, cy + 17), (cx + 6, cy + 17), (cx + 18, cy + 24), (cx + 20, cy + 42)), CAST[who]['robe'])
        head(w, cx, cy, who)
    bush = under((-4, 104), (8, 98), (22, 106), (36, 102), (52, 109), (68, 102), (82, 106), (96, 98), (108, 104))
    w.add(bush, ['3f9b4a', '2f7f3f', '5fb648', '78c24f'], shards(130, 6))
    for x, y, c in ((12, 116, 'e8372f'), (34, 122, 'ffd447'), (56, 118, 'f08fc0'), (78, 124, 'e8372f'), (94, 114, 'ffd447'), (22, 136, 'f08fc0'), (62, 138, 'ffd447'), (88, 138, 'f08fc0')):
        w.add(ell(x, y, 4, 4), c, fine=True)
        w.dot(ell(x, y, 1.2, 1.2), 'fff8d8')
    return w
