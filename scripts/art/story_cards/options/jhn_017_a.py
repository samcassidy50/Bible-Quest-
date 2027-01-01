"""jhn-017 The Woman at the Well, option A"""

from ..animals import *
from ..glass import *
from ..john_a import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = '“The well is deep. Where do You get this living water?”'
STATUS = 'option'


def scene() -> Win:
    w = Win((52, 30, 105))
    w.add(arch(), ['bfe9f5', '8fd3ec', 'fff3cf'], rays(20, -8, 26, (44,)), pick=lambda c: c % 1000 + c // 1000)
    figure(w, 52, 34, 'samaritan', .74, 'open', arms=(None, None))
    w.add(box(-4, 68, 108, 154), ['b87a4a', 'a86c3e', 'c88a58', '98603a'], shards(75, 6))
    w.add(box(31, 64, 73, 154), ['a89c88', 'b8ac98'], bricks(8, 46))
    w.add(box(38, 66, 66, 154), ['2a2444', '332c52'], Y // 17)
    w.add(box(27, 60, 77, 68), ['c8bca8', 'b8ac98'], X // 12)
    w.add(stroke(1.8, (52, 66), (52, 96)), 'e8c878', fine=1.0)
    jar(w, 52, 122, .95, 'c8643a')
    w.add(box(38, 130, 66, 154), ['3aa0cf', '68c4e8', '2486c2'], waves(6, 1.2, 20, 14))
    for k in (-1, 1):
        arm(w, At(52, 34, .74), CAST['samaritan'], k * 12.5, (k * 3, 42), k, True)
    return w
