"""
The people on the story cards. Each one looks the same on every card: take colours from CAST, and
add a person here before drawing them for the first time. God is never in this list: He is shown
only as light.
"""

from __future__ import annotations

import numpy as np

from .glass import GH, GW, At, Win, X, Y, blob, ell, line_for, stroke

BLACK = ['2a1c18', '35241d']
BROWN = ['3a2418', '4a2f1f']
GREY = ['b9b3ac', 'cfcac2']
WHITE = ['f4f1ea', 'dfe3ee']
WIG = ['1d1a2c', '2a2640']

# skin: face; shade: neck; hair (and beard, when they have one); robe: main colours.
# For `figure`: sash and cloak colours; hat: cloth, nemes (Pharaoh), wig (Egyptians), cap or crown;
# hatcol and band: the hat's colours; collar: an Egyptian's wide gold collar.
# A list for the sash makes it wide and striped, with a band over the shoulder: only Joseph has one.
STRIPES = ['d8342e', 'f7b733', '2b6fc2', '3f9b4a', '8a48b0', 'f58a1f']
CAST: dict[str, dict] = {
    'adam': dict(skin='b9774a', shade='a9683f', hair=['3a2418', '4a2f1f'], beard=['3a2418'], robe=['a9683f']),
    'eve': dict(skin='c98757', shade='b97749', hair=['5a3320', '6b3f26'], long=True, robe=['b97749']),
    'adam-leaf': dict(skin='b9774a', shade='a9683f', hair=['3a2418', '4a2f1f'], beard=['3a2418'], robe=['5a8a3a', '4a7a34', '6e9c44'], sleeve='b9774a'),
    'eve-leaf': dict(skin='c98757', shade='b97749', hair=['5a3320', '6b3f26'], long=True, robe=['6e9c44', '5a8a3a', '7eac50'], sleeve='c98757'),
    # Noah and his family
    'noah': dict(skin='c98757', shade='b97749', hair=['f4f1ea', 'dfe3ee'], beard=['ffffff', 'eef0f4'], robe=['2b6fc2', '3d8ad6'], sash='f7c04a'),
    'noah-wife': dict(skin='c98757', shade='b97749', hair=GREY, long=True, robe=['a04a8c', 'b45a9e'], sash='f7d98a', hat='cloth', hatcol=['e8c8dc', 'd8b0cc'], band='a04a8c'),
    'shem': dict(skin='b9774a', shade='a9683f', hair=BROWN, beard=BROWN, robe=['3f9b4a', '54b060'], sash='f7d98a'),
    'ham': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['d8752a', 'e8883a'], sash='5a3320'),
    'japheth': dict(skin='c98757', shade='b97749', hair=['7a4a26', '8f5a2e'], beard=['7a4a26'], robe=['c23a3a', 'd4504a'], sash='f7d98a'),
    'wife-1': dict(skin='b9774a', shade='a9683f', hair=BLACK, long=True, robe=['2fa08c', '40b49e'], sash='f7d98a'),
    'wife-2': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, long=True, robe=['e8a030', 'f0b044'], sash='c23a3a', hat='cloth', hatcol=['fff0c8', 'f0deb0'], band='c23a3a'),
    'wife-3': dict(skin='c98757', shade='b97749', hair=['7a4a26', '8f5a2e'], long=True, robe=['7a6ac8', '8c7cd8'], sash='f7d98a'),
    'child-1': dict(skin='b9774a', shade='a9683f', hair=BROWN, robe=['f0b040', 'f7c05a'], sash='c23a3a'),
    'child-2': dict(skin='c98757', shade='b97749', hair=BROWN, long=True, robe=['e86a6a', 'f07c7c'], sash='fff0c8'),
    'child-3': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, robe=['4fa0d8', '64b0e4'], sash='fff0c8'),
    # Sodom
    'lot': dict(skin='b9774a', shade='a9683f', hair=GREY, beard=['a8a29a', 'b9b3ac'], robe=['4a8a6a', '5a9c7a'], cloak=['8a5a34', '9c6a40'], sash='e8c878'),
    'lot-wife': dict(skin='c98757', shade='b97749', hair=BROWN, long=True, robe=['8a5ab0', '9a6ac0'], sash='e8c878', hat='cloth', hatcol=['cdb4e4', 'bda0d8'], band='8a5ab0'),
    'daughter-1': dict(skin='c98757', shade='b97749', hair=BROWN, long=True, robe=['e08a9c', 'ec9cac'], sash='fff0c8'),
    'daughter-2': dict(skin='c98757', shade='b97749', hair=['5a3320', '6b3f26'], long=True, robe=['f0b040', 'f7c05a'], sash='fff0c8'),
    'angel-1': dict(skin='b9774a', shade='a9683f', hair=BROWN, robe=['fffaf0', 'f4ead0'], sash='f7c04a'),
    'angel-2': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, robe=['f4f7ff', 'dfe8fb'], sash='7ab8e8'),
    'young-man-1': dict(skin='c98757', shade='b97749', hair=BROWN, robe=['c8742c', 'd8843c'], sash='5a3320'),
    'young-man-2': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, robe=['4a5a8c', '5a6a9c'], sash='e8c878'),
    'salt': dict(lip='9aa6bc', skin='e4e9f2', shade='ccd4e4', hair=['f4f7fc', 'dde4f0'], long=True, robe=['ffffff', 'e4eaf4'], hat='cloth', hatcol=['f8fafe', 'dde4f0'], band='ccd6e6'),
    'abraham': dict(skin='c08050', shade='b07244', hair=WHITE, beard=['f4f1ea', 'e2e0dc'], robe=['b04a34', 'c05a40'], cloak=['e8d8b0', 'd8c89c'], sash='5a3320', hat='cloth', hatcol=['f4ecd8', 'e4dac0'], band='b04a34'),
    # Babel
    'builder-1': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['d8752a', 'e8883a'], sash='5a3320'),
    'builder-2': dict(skin='c98757', shade='b97749', hair=BROWN, long=True, robe=['8a5ab0', '9a6ac0'], sash='f7d98a'),
    'builder-3': dict(skin='b9774a', shade='a9683f', hair=['7a4a26', '8f5a2e'], beard=['7a4a26'], robe=['2f8f5a', '40a06a'], sash='f7d98a'),
    'builder-4': dict(skin='c08050', shade='b07244', hair=GREY, long=True, robe=['2b6fc2', '3d8ad6'], sash='f7c04a', hat='cloth', hatcol=['bcd8f0', 'a4c8e8'], band='1f4f8c'),
    # Jacob's family. The robe of many colours is Joseph's until his brothers take it (Genesis 37:23).
    'joseph': dict(skin='c98757', shade='b97749', hair=['3a2418', '4a2f1f', '5a3320'], robe=['d8342e', 'f7b733', '2b6fc2', '3f9b4a', '8a48b0', 'f58a1f'], coat=True),
    'joseph-tunic': dict(skin='c98757', shade='b97749', hair=['3a2418', '4a2f1f', '5a3320'], robe=['e8dcc0', 'd8c8a4'], sash='a8743c'),
    # In Egypt he always wears a sash in the colours of his lost robe. His hair stays brown until he
    # shaves and changes his clothes to stand before Pharaoh (Genesis 41:14).
    'joseph-servant': dict(skin='c98757', shade='b97749', hair=['3a2418', '4a2f1f', '5a3320'], robe=['e8dcc0', 'd8c8a4'], sash=STRIPES),
    'joseph-egypt': dict(skin='c98757', shade='b97749', hair=WIG, robe=['ffffff', 'eef2f8'], sash=STRIPES, hat='wig', collar=['f7c04a', '2b8fb8', 'f7c04a']),
    'jacob': dict(skin='c08050', shade='b07244', hair=WHITE, beard=['f4f1ea', 'e2e0dc'], robe=['7a4a8c', '8a5a9c'], cloak=['c8a060', 'b89050'], sash='f0dca8', hat='cloth', hatcol=['f0e4c8', 'e0d0ac'], band='7a4a8c'),
    'reuben': dict(skin='b9774a', shade='a9683f', hair=BROWN, beard=BROWN, robe=['b03a34', 'c04a40'], sash='e8c878', hat='cloth', hatcol=['d87a5a', 'c86a4c'], band='5a2420'),
    'simeon': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['5a6a34', '6a7a40'], sash='c8a060', hat='cloth', hatcol=['a8b070', '98a060'], band='3a4420'),
    'levi': dict(skin='b9774a', shade='a9683f', hair=BLACK, beard=BLACK, robe=['4a5a8c', '5a6a9c'], sash='c8a060', hat='cloth', hatcol=['9aa8d0', '8a98c0'], band='2a3560'),
    'judah': dict(skin='b9774a', shade='a9683f', hair=['5a3320', '6b3f26'], beard=['5a3320', '6b3f26'], robe=['1f7a8c', '2f8c9c'], sash='f7c04a', hat='cloth', hatcol=['f0c870', 'e0b45c'], band='1f5a6c'),
    'dan': dict(skin='c98757', shade='b97749', hair=BROWN, beard=BROWN, robe=['c88a30', 'd89a40'], sash='5a3320', hat='cloth', hatcol=['f0dca8', 'e0cc94'], band='8a5a1c'),
    'gad': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['7a5a48', '8a6a56'], sash='d8a860'),
    'naphtali': dict(skin='c98757', shade='b97749', hair=['7a4a26', '8f5a2e'], beard=['7a4a26'], robe=['8a9a3a', '9aaa4a'], sash='5a3320'),
    'asher': dict(skin='b9774a', shade='a9683f', hair=BLACK, beard=BLACK, robe=['a84a7c', 'b85a8c'], sash='f0dca8', hat='cloth', hatcol=['e8b8d0', 'd8a4c0'], band='7a2f58'),
    'issachar': dict(skin='9a5f3a', shade='8a5230', hair=BROWN, beard=BROWN, robe=['3a7a5a', '4a8a6a'], sash='f0dca8', hat='cloth', hatcol=['b8dcc4', 'a4ccb2'], band='1f5a3c'),
    'zebulun': dict(skin='c98757', shade='b97749', hair=BROWN, beard=BROWN, robe=['3a5ab0', '4a6ac0'], sash='e8c878'),
    'benjamin': dict(skin='c98757', shade='b97749', hair=['6b3f26', '7a4a2e'], robe=['4fb0a0', '64c0b0'], sash='f0a040'),
    'manasseh': dict(skin='b9774a', shade='a9683f', hair=WIG, robe=['ffffff', 'eef2f8'], sash='c23a3a', collar=['f7c04a', 'c23a3a']),
    'ephraim': dict(skin='c98757', shade='b97749', hair=BLACK, robe=['ffffff', 'eef2f8'], sash='3f9b4a', collar=['f7c04a', '3f9b4a']),
    # Traders and Egyptians
    'trader': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['6a3a8c', '7a4a9c'], cloak=['d8a040', 'c89030'], sash='e8504a', hat='cloth', hatcol=['fff0d0', 'f0dcb0'], band='c23a3a'),
    'potiphar': dict(skin='a56a40', shade='955c34', hair=BLACK, beard=BLACK, robe=['e8a08a', 'd88c78'], sash='c23a3a', hat='cap', hatcol=['c23a3a', 'd8504a'], collar=['c23a3a', 'f7c04a']),
    'potiphar-wife': dict(skin='b9774a', shade='a9683f', hair=WIG, long=True, robe=['e0508c', 'ec649c'], sash='f7c04a', collar=['f7c04a', '2fa8a0']),
    'jailer': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['b8a888', 'a89878'], sash='5a3a2a'),
    'cupbearer': dict(skin='b9774a', shade='a9683f', hair=BLACK, beard=BLACK, robe=['f0e4ff', 'dccaf4'], sash='8a3ab0', hat='cap', hatcol=['8a3ab0', '9a4ac0'], collar=['8a3ab0', 'f7c04a']),
    'baker': dict(skin='c98757', shade='b97749', hair=BLACK, beard=BLACK, robe=['f7e0b0', 'e8cc94'], sash='a8642c', hat='cap', hatcol=['ffffff', 'eee6d8']),
    'pharaoh': dict(skin='a56a40', shade='955c34', hair=WIG, robe=['fffaf0', 'f4ead0'], sash='f7c04a', hat='nemes', hatcol=['f7c04a', '2b5fa8'], collar=['2b5fa8', 'f7c04a', 'c23a3a'], pharaoh=True),
    'asenath': dict(skin='a56a40', shade='955c34', hair=WIG, long=True, robe=['ffe8b8', 'f7d898'], sash='2fa8a0', collar=['2fa8a0', 'f7c04a', 'c23a3a']),
    'wise-man-1': dict(skin='a56a40', shade='955c34', hair=GREY, beard=['a8a29a', 'b9b3ac'], robe=['3a3a78', '4a4a8c'], sash='f7c04a', hat='cap', hatcol=['3a3a78', '4a4a8c']),
    'wise-man-2': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['6a2f5a', '7a3a68'], sash='f7c04a', hat='cap', hatcol=['6a2f5a', '7a3a68']),
    'steward': dict(skin='a56a40', shade='955c34', hair=BLACK, robe=['e0f0ec', 'c8e0da'], sash='2f8a7a', hat='cloth', hatcol=['a8dcd0', '8accc0'], band='2f8a7a', collar=['2f8a7a', 'f7c04a']),
    'egyptian': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, robe=['f4e8d0', 'e4d4b4'], sash='c88a30'),
    'egyptian-wife': dict(skin='b9774a', shade='a9683f', hair=WIG, long=True, robe=['f4e8d0', 'e4d4b4'], sash='2f8a7a', collar=['2f8a7a']),
    # John. Jesus is never here: He is never drawn.
    # Short wild hair and a pale camel-hair cloak, so that nobody takes him for Jesus.
    'baptist': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['7a4a26', '8a5a32'], cloak=['d8b070', 'c49a58', 'e4c088'], sash='3a2418'),
    # Grey, as old paintings show him, so that nobody takes him for Jesus.
    'peter': dict(skin='b9774a', shade='a9683f', hair=GREY, beard=['dfdcd6', 'c9c4bd'], robe=['2b6fc2', '3d8ad6'], sash='f0dca8'),
    'andrew': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['3f8a4a', '4f9a5a'], sash='e8c878'),
    'john': dict(skin='c98757', shade='b97749', hair=['7a4a26', '8f5a2e'], robe=['c23a3a', 'd04a46'], sash='f0dca8'),
    'james': dict(skin='b9774a', shade='a9683f', hair=BROWN, beard=BROWN, robe=['c8762c', 'd8863c'], sash='5a3320'),
    'philip': dict(skin='c98757', shade='b97749', hair=BROWN, beard=BROWN, robe=['2fa8a0', '3fb8b0'], sash='f7d98a'),
    'nathanael': dict(skin='b9774a', shade='a9683f', hair=BLACK, beard=BLACK, robe=['8a9a3a', '9aaa4a'], sash='f0e4c8', hat='cloth', hatcol=['f0e4c8', 'e0d0ac'], band='5a6a24'),
    'thomas': dict(skin='9a5f3a', shade='8a5230', hair=BROWN, beard=BROWN, robe=['7a4a9c', '8a5aac'], sash='e8c878'),
    'judas': dict(skin='b9774a', shade='a9683f', hair=BLACK, beard=BLACK, robe=['6a6a48', '7a7a54'], sash='3a3424', hat='cloth', hatcol=['a8a078', '98906a'], band='4a4630'),
    'mary-mother': dict(skin='b9774a', shade='a9683f', hair=BROWN, long=True, robe=['3a6ab8', '4a7ac8'], sash='e8eef8', hat='cloth', hatcol=['dfe8f8', 'c8d6f0'], band='3a6ab8'),
    'mary-magdalene': dict(skin='c98757', shade='b97749', hair=['6b2f1e', '7a3a26'], long=True, robe=['b0345a', 'c0446a'], sash='f0dca8', hat='cloth', hatcol=['f0b8a8', 'e0a494'], band='8a2444'),
    'martha': dict(skin='b9774a', shade='a9683f', hair=BLACK, long=True, robe=['c8862c', 'd8963c'], sash='fff0d0', hat='cloth', hatcol=['fff0d0', 'eedcb4'], band='a8642c'),
    'mary-bethany': dict(skin='c98757', shade='b97749', hair=BROWN, long=True, robe=['5a9a8a', '6aaa9a'], sash='f0dca8'),
    # No beard: coming out of his tomb, he must not look like the risen Jesus.
    'lazarus': dict(skin='b9774a', shade='a9683f', hair=BLACK, robe=['9ab84a', 'aac85a'], sash='5a3320'),
    'samaritan': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, long=True, robe=['d8603c', 'e8704c'], sash='2fa8a0', hat='cloth', hatcol=['f0c04a', 'e0b03c'], band='2f8a8a'),
    'nicodemus': dict(skin='b9774a', shade='a9683f', hair=GREY, beard=['dfdcd6', 'c9c4bd'], robe=['2f3f78', '3f4f88'], cloak=['d8d0b8', 'c8c0a8'], sash='f7c04a', hat='cloth', hatcol=['f4ecd8', 'e0d6bc'], band='2f3f78'),
    'pharisee': dict(skin='b9774a', shade='a9683f', hair=BLACK, beard=BLACK, robe=['ece4d0', 'd8cfb8'], sash='3a3a68', hat='cloth', hatcol=['3a3a68', '4a4a7c'], band='f0dca8'),
    'pharisee-2': dict(skin='9a5f3a', shade='8a5230', hair=GREY, beard=['b9b3ac', 'a8a29a'], robe=['d8cfc4', 'c4b8ac'], sash='6a2f3a', hat='cloth', hatcol=['6a2f3a', '7c3c48'], band='f0dca8'),
    'high-priest': dict(skin='b9774a', shade='a9683f', hair=GREY, beard=['dfdcd6', 'c9c4bd'], robe=['2f5fb0', '3f6fc0'], sash='c23a3a', hat='cap', hatcol=['fffaf0', 'f0e6cc'], collar=['f7c04a', 'c23a3a', '2b5fa8']),
    'pilate': dict(skin='c98757', shade='b97749', hair=GREY, robe=['fffaf0', 'f0e8dc'], cloak=['8a2a4a', '9a3a5a'], sash='f7c04a'),
    'soldier': dict(skin='c98757', shade='b97749', hair=BROWN, robe=['b03a34', 'c04a40'], sash='8a6a3a', hat='cap', hatcol=['b8bcc8', 'a0a6b4'], collar=['b8bcc8', '8a90a0']),
    'temple-guard': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, beard=BLACK, robe=['4a5a6a', '5a6a7a'], sash='c8a060', hat='cap', hatcol=['8a6a3a', '9a7a4a']),
    # A young man with no beard, so that nobody takes him for Jesus.
    'blind-man': dict(skin='9a5f3a', shade='8a5230', hair=BLACK, robe=['a89878', 'b8a888'], sash='6a5a44'),
    'lame-man': dict(skin='b9774a', shade='a9683f', hair=GREY, beard=['a8a29a', 'b9b3ac'], robe=['7a8a9a', '8a9aaa'], sash='5a4a3a'),
    'official': dict(skin='b9774a', shade='a9683f', hair=BLACK, beard=BLACK, robe=['2f7a6a', '3f8a7a'], cloak=['c88a30', 'b87a28'], sash='f7c04a', hat='cap', hatcol=['c88a30', 'd89a40']),
    'servant': dict(skin='c98757', shade='b97749', hair=BROWN, robe=['e0d4b8', 'd0c2a2'], sash='8a5a2e'),
    'bread-boy': dict(skin='b9774a', shade='a9683f', hair=BLACK, robe=['f0a040', 'f8b050'], sash='3a6ab8'),
    'arimathea': dict(skin='9a5f3a', shade='8a5230', hair=GREY, beard=GREY, robe=['6a8a4a', '7a9a5a'], cloak=['5a3a5a', '6a4a6a'], sash='f7c04a', hat='cloth', hatcol=['e8dcc0', 'd6c8a8'], band='5a3a5a'),
}
# The older brothers, who may stand in a group without being named.
BROTHERS = ['reuben', 'simeon', 'levi', 'judah', 'dan', 'gad']

# The ten who went to Egypt the first time.
TEN = ['reuben', 'simeon', 'levi', 'judah', 'dan', 'naphtali', 'gad', 'asher', 'issachar', 'zebulun']


def eyes(w: Win, cx: float, cy: float, gap: float = 4.5, s: float = 1, shut: bool = False) -> None:
    for k in (-1, 1):
        x, y = cx + k * gap * s, cy - 1.4 * s
        if shut:
            w.dot(stroke(0.9 * s, (x - 2 * s, y), (x, y + 1.2 * s), (x + 2 * s, y)), '2a1a16')
            continue
        w.dot(ell(x, y, 1.35 * s, 1.8 * s), '2a1a16')
        w.dot(ell(x - 0.45 * s, y - 0.75 * s, 0.5 * s, 0.5 * s), 'ffffff')


def mouth(w: Win, cx: float, y: float, mood: str = 'smile', col: str = 'a3392f', s: float = 1) -> None:
    """mood: smile, sad, flat or open (speaking, or amazed)."""
    if mood == 'open':
        w.dot(ell(cx, y + 0.6 * s, 2 * s, 2.1 * s), '7a2420' if col == 'a3392f' else col)
        return
    bend = {'smile': 1, 'sad': -1, 'flat': 0}[mood] * s
    w.dot(stroke(1.05 * s, (cx - 3.4 * s, y + 0.5 * s - bend), (cx, y + 0.5 * s + bend * 0.8), (cx + 3.4 * s, y + 0.5 * s - bend)), col)


def head(w: Win, cx: float, cy: float, who: str, mood: str = 'smile', s: float = 1, look: float = 0, shut: bool = False, hat: bool = True) -> None:
    """A head about 26 wide and 32 high at s = 1, with its neck. Paint the clothes first.
    `look` moves the face sideways: -3 looks left, 3 looks right. `shut`: eyes closed."""
    p = CAST[who]
    t = At(cx, cy, s)
    fine = line_for(s)
    locks = np.floor((X - cx + 90 * s) / (9 * s))
    long, beard, on = p.get('long'), p.get('beard'), p.get('hat') if hat else None
    add = lambda m, cols, cut=None, **k: w.add(m, cols, cut, fine=fine, **k)
    if long:
        add(t.blob((-15, -4), (0, -19), (15, -4), (17, 18), (12, 34), (-12, 34), (-17, 18)), p['hair'], locks)
    if on == 'cloth':
        add(t.blob((-15, -6), (0, -21), (15, -6), (18, 12), (17, 27), (-17, 27), (-18, 12)), p['hatcol'], locks)
    if on == 'nemes':
        add(t.poly((-13, -14), (13, -14), (22, 12), (17, 27), (9, 27), (9, 10), (-9, 10), (-9, 27), (-17, 27), (-22, 12)), p['hatcol'], t.down(4), var=0.03, pick=lambda c: c)
    if on == 'wig':
        add(t.blob((-14, -10), (0, -20), (14, -10), (17, 8), (15, 17), (-15, 17), (-17, 8)), p['hair'], locks)
    add(t.blob((-5, 9), (5, 9), (6, 20), (0, 23), (-6, 20)), p['shade'])
    add(ell(cx, cy, 11.5 * s, 13.5 * s), p['skin'], var=0.02)
    if beard:
        add(t.blob((-12, 2), (-11, 12), (0, 18), (11, 12), (12, 2), (6, 6), (-6, 6)), beard, np.floor((X - cx + 60 * s) / (12 * s)))
    if on in ('cloth', 'cap', 'nemes'):
        if on == 'cloth':
            add(t.blob((-14, 2), (-15, -9), (-8, -18), (0, -20), (8, -18), (15, -9), (14, 2), (10, -5), (0, -8), (-10, -5)), p['hatcol'], locks)
            add(t.stroke(3.4, (-13.5, -6), (-7, -9.5), (0, -10.6), (7, -9.5), (13.5, -6)), p['band'])
        elif on == 'cap':
            add(t.blob((-13, -5), (-14, -14), (-8, -21), (0, -22), (8, -21), (14, -14), (13, -5), (0, -8)), p['hatcol'], locks)
        else:
            add(t.blob((-14, -3), (-14, -13), (-6, -20), (6, -20), (14, -13), (14, -3), (0, -8)), p['hatcol'], locks, var=0.03, pick=lambda c: c)
            add(t.blob((-2, -9), (-3, -17), (0, -24), (3, -17), (2, -9)), 'f7c04a')
    elif long:
        add(t.blob((-13, 3), (-12, -11), (0, -17), (12, -11), (13, 3), (7, -7), (-3, -9)), p['hair'], locks)
    elif on == 'wig':
        add(t.blob((-13, 4), (-14, -10), (-6, -19), (6, -19), (14, -10), (13, 4), (10, -5), (0, -7), (-10, -5)), p['hair'], locks)
    else:
        add(t.blob((-14, 0), (-15, -11), (-9, -17), (-1, -20), (8, -18), (15, -11), (14, 0), (9, -7), (2, -9), (-6, -8)), p['hair'], locks)
    fx = cx + look * s
    eyes(w, fx, cy + (0 if beard or long else 1) * s, s=s, shut=shut)
    if p.get('pharaoh'):
        add(t.poly((-2, 12), (2, 12), (2.6, 21), (-2.6, 21)), 'f7c04a')
    dark = beard and sum(int(beard[0][i : i + 2], 16) for i in (0, 2, 4)) < 330
    mouth(w, fx, cy + (9 if beard else 7) * s, mood, p.get('lip') or ('f0c2a0' if dark else 'a3392f'), s)


def coat(w: Win, m: np.ndarray, who: str = 'joseph', band: float = 9, start: int = 0, along=None, fine: bool | float = False) -> None:
    """Joseph's robe of many colours: one jewel colour to each band."""
    d = along if along is not None else Y + (X - 52) ** 2 / 90
    w.add(m, CAST[who]['robe'], np.floor(d / band), var=0.05, pick=lambda c: c + start, fine=fine)


def figure(w: Win, x: float, y: float, who: str, s: float = 0.6, mood: str = 'smile', tall: float = 88, arms=((-5, 48), (5, 48)), look: float = 0, shut: bool = False, wide: float = 1, hat: bool = True) -> None:
    """
    A whole person in a long robe: the head's centre at (x, y), the hem `tall` below it. `arms` are
    the two hands, left then right, measured from the head before scaling; None leaves one out.
    Shoulders are 26 below the head, a relaxed hand 50, a raised one about -10.
    """
    p = CAST[who]
    t = At(x, y, s)
    fine = line_for(s)
    robe = t.blob((-7, 18), (0, 17), (7, 18), (15 * wide, 24), (17 * wide, 45), (20 * wide, tall), (0, tall + 1.5), (-20 * wide, tall), (-17 * wide, 45), (-15 * wide, 24))
    if p.get('coat'):
        coat(w, robe, who, 9 * s, along=Y - y + (X - x) ** 2 / (90 * s) + 100, fine=fine)
    else:
        w.add(robe, p['robe'], t.across(13), fine=fine)
    if p.get('cloak'):
        for k in (-1, 1):
            w.add(t.blob((k * 6, 19), (k * 16 * wide, 23), (k * 21 * wide, 50), (k * 24 * wide, tall - 3), (k * 13 * wide, tall - 2), (k * 10 * wide, 48)), p['cloak'], t.down(24), fine=fine)
    if p.get('collar'):
        n = len(p['collar'])
        for i, col in enumerate(p['collar']):
            k = 1 - i / n * 0.75
            w.add(t.ell(0, 21, 16.5 * k * wide, 14 * k) & robe, col, fine=1.0)
    if isinstance(p.get('sash'), list):
        w.add(t.stroke(6.5, (-13, 26), (0, 40), (17 * wide, 53)) & robe, p['sash'], t.across(5.5), var=0.03, pick=lambda c: c, fine=fine and 1.0)
        if tall > 56:
            w.add(t.poly((-17 * wide, 49), (17 * wide, 49), (17.7 * wide, 58), (-17.7 * wide, 58)) & robe, p['sash'], t.across(5.5), var=0.03, pick=lambda c: c, fine=fine and 1.0)
    elif p.get('sash') and tall > 56:
        w.add(t.poly((-17 * wide, 50), (17 * wide, 50), (17.5 * wide, 56), (-17.5 * wide, 56)) & robe, p['sash'], fine=fine and 1.0)
    head(w, x, y, who, mood, s, look, shut, hat)
    for k, hand in zip((-1, 1), arms):
        if hand:
            arm(w, t, p, k * 12.5 * wide, hand, k, fine)


def arm(w: Win, t: At, p: dict, sx: float, hand, k: int, fine: bool | float) -> None:
    hx, hy = hand
    ex, ey = (sx + hx) / 2 + k * 5, (27 + hy) / 2 + 4
    cols = p.get('cloak') or p['robe']
    w.add(t.ell(hx, hy, 4.2, 4.2) | t.stroke(5.5, ((ex + hx) / 2, (ey + hy) / 2), (hx, hy)), p['skin'], var=0.02, fine=fine)
    sleeve = t.stroke(9.5, (sx, 27), (ex, ey), (hx + (ex - hx) * 0.42, hy + (ey - hy) * 0.42))
    if p.get('coat'):
        w.add(sleeve, cols, np.floor(np.hypot(X - t.x - sx * t.s, Y - t.y - 20 * t.s) / (8 * t.s)), var=0.05, pick=lambda c: c + 4, fine=fine)
    else:
        w.add(sleeve, p.get('sleeve') or cols[-1], fine=fine)
    w.add(t.ell(hx, hy, 4, 4), p['skin'], var=0.02, fine=fine)


def bowing(w: Win, x: float, y: float, who: str, s: float = 0.6, face: int = 1) -> None:
    """Someone bowed to the ground, seen from the side: (x, y) is the ground under the knees; the
    head is towards `face` (1 right, -1 left)."""
    p = CAST[who]
    t = At(x, y, s, face)
    fine = line_for(s)
    cols = p.get('cloak') or p['robe']
    w.add(t.blob((-24, 0), (-25, -14), (-14, -27), (2, -27), (17, -17), (22, -4), (18, 0)), p['robe'], t.across(13), fine=fine)
    if p.get('sash'):
        many = isinstance(p['sash'], list)
        w.add(t.stroke(7 if many else 4, (-8, -27), (-5, -14), (-8, -1)), p['sash'], t.down(5) if many else None, pick=(lambda c: c) if many else None, fine=fine and 1.0)
    w.add(t.ell(43, -2.5, 4.5, 3), p['skin'], fine=fine)
    w.add(t.ell(27, -11, 10, 10), p.get('hatcol') or p['hair'], t.across(8), fine=fine)
    if p.get('band'):
        w.add(t.stroke(3, (24, -20), (31, -14), (35, -7)), p['band'], fine=1.0)
    w.add(t.stroke(9, (13, -15), (22, -4), (36, -3)), cols[-1], fine=fine)


def back(w: Win, x: float, y: float, who: str, s: float = 0.6, tall: float = 88) -> None:
    """Someone seen from behind."""
    p = CAST[who]
    t = At(x, y, s)
    fine = line_for(s)
    w.add(t.blob((-7, 14), (0, 13), (7, 14), (17, 24), (19, 45), (21, tall), (-21, tall), (-19, 45), (-17, 24)), p.get('cloak') or p['robe'], t.across(13), fine=fine)
    w.add(t.blob((-14, -4), (-9, -17), (0, -20), (9, -17), (14, -4), (12, 13), (0, 17), (-12, 13)), p.get('hatcol') or p['hair'], t.across(9), fine=fine)


def empty_coat(w: Win, x: float, y: float, s: float = 1, turn: float = 0) -> None:
    """Joseph's robe with nobody in it, held up or lying down; (x, y) is the neck."""
    t = At(x, y, s, 1, turn)
    m = t.blob((-6, 0), (0, 4), (6, 0), (16, 4), (32, 22), (25, 31), (14, 21), (16, 40), (20, 66), (0, 69), (-20, 66), (-16, 40), (-14, 21), (-25, 31), (-32, 22), (-16, 4))
    coat(w, m, 'joseph', 1, along=t.down(9 if s > .5 else 11) + 100, fine=line_for(s))


def hug(w: Win, x: float, y: float, who: str, other: str, s: float = 0.8, k: int = 1, mood: str = 'smile', other_mood: str = 'smile', shut: bool = True, drop: float = 4, gap: float = 25, tall: float = 88) -> None:
    """`who`, at (x, y), holds `other`, who is on the right (k = 1) or left, with the head `drop` lower."""
    figure(w, x + k * gap * s, y + drop, other, s, other_mood, tall, arms=(None, None), look=-3 * k, shut=shut)
    hands = (None, (30, 40)) if k > 0 else ((-30, 40), None)
    figure(w, x, y, who, s, mood, tall, arms=(None, None), look=3 * k, shut=shut)
    arm(w, At(x, y, s), CAST[who], k * 8, hands[1] if k > 0 else hands[0], k, line_for(s))
    arm(w, At(x + k * gap * s, y + drop, s), CAST[other], k * 11, (-k * 16, 48), k, line_for(s))


def crowd(w: Win, spots, s: float = 0.4, mood: str = 'smile', **k) -> None:
    """Several figures, back to front: spots are (x, y, who)."""
    for x, y, who in sorted(spots, key=lambda q: q[1]):
        figure(w, x, y, who, s, mood, **k)


__all__ = ['CAST', 'BROTHERS', 'eyes', 'mouth', 'head', 'coat', 'figure', 'bowing', 'back', 'empty_coat', 'hug', 'TEN', 'crowd', 'arm', 'GW', 'GH']
