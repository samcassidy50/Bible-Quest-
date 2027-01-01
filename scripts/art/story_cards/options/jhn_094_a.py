"""jhn-094 Laid in the Tomb, option A"""

from ..animals import *
from ..glass import *
from ..john_d import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'Joseph and Nicodemus are brave now. They bring linen and sweet spices to bury Jesus with care.'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 40, 90))
    sky(w, ('e8a070', 'f4c890', 'd88a78', 'f8dcae'), 52, -10)
    hills(w, 94, ['7a9a5a', '6a8a4e', '8aaa66'], 5, 50, 4)
    figure(w, 30, 62, 'arimathea', .9, 'sad', arms=(None, None), look=2)
    figure(w, 76, 66, 'nicodemus', .88, 'sad', arms=(None, None), look=-2)
    for y in (116, 109.5, 103):
        w.add(blob((15, y), (16, y - 5), (30, y - 6), (45, y - 5), (46, y), (30, y + 1.5)), ['fffaf0', 'eee8f4'], X // 15, fine=True)
    jar(w, 76, 124, 1.25, 'e8e0ec', 'b88ac8')
    for x, y, s, a, hands in ((30, 62, .9, 'arimathea', ((-16, 55), (16, 55))), (76, 66, .88, 'nicodemus', ((-10, 50), (10, 50)))):
        for sx, hand, k in zip((-12.5, 12.5), hands, (-1, 1)):
            arm(w, At(x, y, s), CAST[a], sx, hand, k, False)
    return w
