"""gen-151 Carts from Pharaoh, option C"""

from ..animals import *
from ..glass import *
from ..nature import *
from ..people import *
from ..props import *

IDEA = 'New clothes for everyone, but five sets for Benjamin!'
STATUS = 'option'  # one of the three the user chooses from


def scene() -> Win:
    w = Win((52, 50, 92))
    palace(w, 122)
    figure(w, 14, 66, 'judah', .58, arms=((-5, 46), (8, 44)), look=2)
    figure(w, 90, 66, 'reuben', .58, arms=((-8, 44), (5, 46)), look=-2)
    figure(w, 52, 64, 'benjamin', .84, 'open', arms=((-17, 42), (17, 42)))
    for k, cols in enumerate((['3d8ad6', '2b6fc2'], ['e8b040', 'd89a2c'], ['c23a3a', 'd8504a'], ['4fb04a', '3f9b4a'], ['8a48b0', '9a5ac0'])):
        y = 128 - k * 8
        w.add(blob((31, y), (32, y - 7), (52, y - 8.5), (72, y - 7), (73, y), (52, y + 1.5)), cols, X // 11, fine=True)
    bag(w, 88, 144, 1.3)
    for x, y in ((18, 142), (27, 145), (22, 135)):
        coin(w, x, y, 4)
    return w
